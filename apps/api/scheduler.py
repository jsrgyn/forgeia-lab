from fastapi import HTTPException as access_denied
from uuid import uuid4
from psycopg.types.json import Jsonb
from agents import Contract

def scheduler(c):
    c.execute("SELECT set_config('lab.person','@worker',true),set_config('lab.project','@scheduler',true)")

def release_error(c,j,message,ms=0):
    error=Contract.model_validate(j['payload'])
    error.erro=message
    error.duracao_ms=ms
    c.execute("""UPDATE jobs SET state=CASE WHEN attempts>=3 THEN 'falhas' ELSE 'fila' END,
      available=clock_timestamp()+interval '2 seconds'*power(2,attempts-1),
      audit=audit||jsonb_build_array(%s::jsonb),slot=NULL,lease=NULL,token=NULL
      WHERE id=%s AND token=%s""",(Jsonb(error.model_dump()),j['id'],j['token']))

def primeiro(c,projects):
    """Quem grava pelo portal segura a fábrica e depois muda os trabalhos dela. Aqui vale a mesma ordem: ao contrário, um espera o outro e o banco derruba os dois."""
    import access
    if access.ACTIVE and projects:
        for r in c.execute('SELECT org_id FROM lab_orgs WHERE project=ANY(%s) ORDER BY org_id',(list(projects),)).fetchall():access.lock(c,r['org_id'])

def claim(c):
    scheduler(c)
    c.execute("SELECT pg_advisory_xact_lock(51005)")
    late=[r['project'] for r in c.execute("SELECT DISTINCT project FROM jobs WHERE lease<=clock_timestamp()").fetchall()]
    primeiro(c,late)
    for stale in c.execute("SELECT * FROM jobs WHERE lease<=clock_timestamp() AND project=ANY(%s) FOR UPDATE",(late,)).fetchall():
        release_error(c,stale,'Prazo de posse expirado')
    # Uma vaga por especialidade, duas comuns e uma exclusiva para emergência.
    found=c.execute(NEXT.format('j.project','','')).fetchone()
    if not found:return None
    primeiro(c,[found['project']])
    return c.execute('WITH candidate AS ('+NEXT.format('j.id,s.n','AND j.project=%s','FOR UPDATE OF j SKIP LOCKED')+""")
      UPDATE jobs SET state='executando',attempts=attempts+1,slot=candidate.n,
        token=%s,beat=clock_timestamp(),lease=clock_timestamp()+interval '8 seconds'
      FROM candidate WHERE jobs.id=candidate.id RETURNING jobs.*""",(found['project'],uuid4())).fetchone()

NEXT="""SELECT {} FROM jobs j CROSS JOIN generate_series(1,3) AS s(n)
        WHERE j.state='fila' {} AND j.available<=clock_timestamp() AND j.attempts<3
          AND NOT EXISTS(SELECT 1 FROM factories f WHERE f.project=j.project AND NOT f.active)
          AND (SELECT count(*) FROM jobs busy WHERE busy.state='executando'
               AND busy.payload->>'setor'=j.payload->>'setor')<2
          AND j.emergency=(s.n=3) AND NOT EXISTS(
            SELECT 1 FROM jobs busy WHERE busy.slot=s.n OR
              (busy.slot IS NOT NULL AND busy.specialty=j.specialty AND busy.emergency=j.emergency))
        ORDER BY j.emergency DESC,j.priority DESC,j.id,s.n LIMIT 1 {}"""

def verify_package(c,j):
    import access,memories
    if not access.ACTIVE:
        return True
    try:
        access.check(c,j['project'],j['requested_by'],'Executar')
        ok=memories.recheck(c,j['project'],j['requested_by'],j['payload']['contexto']['documentos'])
    except access_denied:
        ok=False
    finally:
        scheduler(c)
    if not ok:
        c.execute("""UPDATE jobs SET state='pausado',slot=NULL,token=NULL,lease=NULL,attempts=attempts-1,
          audit=audit||%s WHERE id=%s AND token=%s""",
          (Jsonb([{'erro':'Avaliar acesso ou alteração crítica no DNA'}]),j['id'],j['token']))
    return ok


def renew(c,j):
    return c.execute("""UPDATE jobs SET beat=clock_timestamp(),lease=clock_timestamp()+interval '8 seconds'
      WHERE id=%s AND token=%s AND lease>clock_timestamp() RETURNING id""",(j['id'],j['token'])).fetchone()

def finish(c,j,output):
    import access
    if access.ACTIVE:
        try:
            access.check(c,j['project'],j['requested_by'],'Executar')
        except access_denied:
            scheduler(c)
            return c.execute("""UPDATE jobs SET state='cancelado',slot=NULL,token=NULL,lease=NULL,
                audit=audit||%s WHERE id=%s AND token=%s AND lease>clock_timestamp() RETURNING id""",
                (Jsonb([{'erro':'Permissão retirada'}]),j['id'],j['token'])).fetchone()
        finally:
            scheduler(c)
    if not verify_package(c,j):
        return None
    result=Contract.model_validate(output)
    if result.demanda.model_dump()!=j['payload']['demanda'] or result.contexto.model_dump()!=j['payload']['contexto']:
        raise ValueError('Pacote alterado')
    waiting='pergunta' in result.saida
    return c.execute("""UPDATE jobs SET state=%s,result=%s,slot=NULL,token=NULL,lease=NULL,
        audit=audit||%s WHERE id=%s AND token=%s AND lease>clock_timestamp() RETURNING id""",
        ('aguardando' if waiting else 'concluído',None if waiting else Jsonb(output),
         Jsonb([output] if waiting else []),j['id'],j['token'])).fetchone()
