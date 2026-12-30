from fastapi import HTTPException as access_denied
from uuid import uuid4
from psycopg.errors import LockNotAvailable
from psycopg.types.json import Jsonb
from agents import Contract

def scheduler(c):
    c.execute("SELECT set_config('lab.person','@worker',true),set_config('lab.project','@scheduler',true)")

# Quantos trabalhos ao mesmo tempo: comuns na instalação, e no máximo por fábrica, por setor da fábrica, por conexão e por ferramenta. A da emergência é sempre uma a mais.
VAGAS={'comuns':(1,30,6),'fabrica':(1,30,4),'setor':(1,30,3),'provedor':(1,30,4),'ferramenta':(1,30,4)}
def ambiente_ensaio():
    import ambiente
    return ambiente.trial()
def vagas(c):
    """A simulação fica com duas comuns, uma por especialidade, para os ensaios darem sempre o mesmo resultado. Nos outros ambientes a especialidade não limita nada: quem protege é o limite de cada agente, setor, fábrica, conexão e ferramenta."""
    if ambiente_ensaio():return dict(comuns=2,fabrica=2,setor=2,provedor=2,ferramenta=2)
    row=c.execute("SELECT value FROM instance_settings WHERE key='vagas'").fetchone();return {k:(row['value'] if row else {}).get(k,d) for k,(_,_,d) in VAGAS.items()}

def ocupa(c,job,coluna,chave,topo):
    """Vaga de conexão ou de ferramenta, contada no banco para valer entre todos os executores. Conta só trabalho em curso: quem termina, espera ou perde a posse deixa a vaga sem precisar avisar."""
    assert coluna in ('provedor','ferramenta');scheduler(c);c.execute('SELECT pg_advisory_xact_lock(51006)')
    if chave and c.execute(f"SELECT count(*) n FROM jobs WHERE state='executando' AND {coluna}=%s AND id<>%s AND lease>clock_timestamp()",(chave,job['id'])).fetchone()['n']>=topo:return False
    c.execute(f"UPDATE jobs SET {coluna}=%s WHERE id=%s AND token=%s",(chave,job['id'],job['token']));return True
def igual(c,job,chave):
    """Outro trabalho em curso já faz este mesmo pedido? Quem chega depois espera a resposta dele em vez de pagar de novo."""
    scheduler(c);c.execute('SELECT pg_advisory_xact_lock(51006)')
    if c.execute("SELECT 1 FROM jobs WHERE state='executando' AND igual=%s AND id<>%s AND lease>clock_timestamp()",(chave,job['id'])).fetchone():return True
    c.execute("UPDATE jobs SET igual=%s WHERE id=%s AND token=%s",(chave,job['id'],job['token']));return False

def release_error(c,j,message,ms=0,fim=False,saida=None):
    error=Contract.model_validate(j['payload'])
    error.erro=message
    if saida:error.saida=dict(parcial=saida)
    error.duracao_ms=ms
    c.execute("""UPDATE jobs SET state=CASE WHEN attempts>=3 OR %s THEN 'falhas' ELSE 'fila' END,
      available=clock_timestamp()+interval '2 seconds'*power(2,attempts-1),
      audit=audit||jsonb_build_array(%s::jsonb),slot=NULL,lease=NULL,token=NULL
      WHERE id=%s AND token=%s""",(fim,Jsonb(error.model_dump()),j['id'],j['token']))

def primeiro(c,projects):
    """Quem grava pelo portal segura a fábrica e depois muda os trabalhos dela. Aqui vale a mesma ordem: ao contrário, um espera o outro e o banco derruba os dois.
    Fábrica ocupada espera a próxima volta, para não atrasar as outras: 200 ms por fábrica e 600 ms no total. Devolve as que ficaram livres."""
    import access
    if not access.ACTIVE:return set(projects)
    from time import monotonic
    end=monotonic()+.6;free=set();old=c.execute("SELECT current_setting('lock_timeout') v").fetchone()['v']
    for r in c.execute('SELECT project,org_id FROM lab_orgs WHERE project=ANY(%s) ORDER BY org_id',(list(projects),)).fetchall():
        c.execute('SAVEPOINT vez');c.execute("SELECT set_config('lock_timeout',%s,true)",(f'{max(1,min(200,int((end-monotonic())*1000)))}ms',))
        try:access.lock(c,r['org_id']);free.add(r['project'])
        except LockNotAvailable:c.execute('ROLLBACK TO SAVEPOINT vez')
        c.execute('RELEASE SAVEPOINT vez');c.execute("SELECT set_config('lock_timeout',%s,true)",(old,))
    return free

def claim(c):
    scheduler(c)
    c.execute("SELECT pg_advisory_xact_lock(51005)")
    late=[r['project'] for r in c.execute("SELECT DISTINCT project FROM jobs WHERE lease<=clock_timestamp()").fetchall()]
    late=list(primeiro(c,late))
    for stale in c.execute("SELECT * FROM jobs WHERE lease<=clock_timestamp() AND project=ANY(%s) FOR UPDATE",(late,)).fetchall():
        release_error(c,stale,'Prazo de posse expirado')
    v=vagas(c);busy=[];args=dict(v,ensaio=ambiente_ensaio(),ate=max(3,v['comuns']+1))
    while True:
        found=c.execute(NEXT.format('j.project','AND j.project<>ALL(%(fora)s)',''),dict(args,fora=busy)).fetchone()
        if not found:return None
        if primeiro(c,[found['project']]):break
        busy.append(found['project'])
    return c.execute('WITH candidate AS ('+NEXT.format('j.id,s.n','AND j.project=%(qual)s','FOR UPDATE OF j SKIP LOCKED')+""")
      UPDATE jobs SET state='executando',attempts=attempts+1,slot=candidate.n,provedor='',ferramenta='',igual='',
        token=%(token)s,claimed=clock_timestamp(),beat=clock_timestamp(),lease=clock_timestamp()+interval '8 seconds'
      FROM candidate WHERE jobs.id=candidate.id RETURNING jobs.*""",dict(args,qual=found['project'],token=uuid4())).fetchone()

# Ordem: emergência; depois a fábrica com menos trabalhos em curso; entre iguais, a que foi atendida há mais tempo; dentro da fábrica, prioridade, setor com menos em curso, prazo mais perto e chegada.
NEXT="""SELECT {} FROM jobs j CROSS JOIN generate_series(1,%(ate)s) AS s(n)
        WHERE j.state='fila' {} AND j.available<=clock_timestamp() AND j.attempts<3
          AND NOT EXISTS(SELECT 1 FROM factories f WHERE f.project=j.project AND NOT f.active)
          AND (j.tarefa='' OR NOT EXISTS(SELECT 1 FROM team_runs t WHERE t.project=j.project AND t.code=j.code AND t.estado<>'Executando'))
          AND (s.n<>2 OR %(comuns)s>1)
          AND (SELECT count(*) FROM jobs busy WHERE busy.state='executando' AND (%(ensaio)s OR busy.project=j.project)
               AND busy.payload->>'setor'=j.payload->>'setor')<%(setor)s
          AND (j.emergency OR (SELECT count(*) FROM jobs busy WHERE busy.state='executando' AND busy.project=j.project AND NOT busy.emergency)<%(fabrica)s)
          AND j.emergency=(s.n=3) AND NOT EXISTS(
            SELECT 1 FROM jobs busy WHERE busy.slot=s.n OR
              (%(ensaio)s AND busy.slot IS NOT NULL AND busy.specialty=j.specialty AND busy.emergency=j.emergency))
        ORDER BY j.emergency DESC,(SELECT count(*) FROM jobs busy WHERE busy.state='executando' AND busy.project=j.project),
          (SELECT max(b.claimed) FROM jobs b WHERE b.project=j.project) NULLS FIRST,j.priority DESC,
          (SELECT count(*) FROM jobs busy WHERE busy.state='executando' AND busy.project=j.project AND busy.payload->>'setor'=j.payload->>'setor'),j.prazo NULLS LAST,j.id,s.n LIMIT 1 {}"""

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
    waiting='pergunta' in result.saida;hold=[] if waiting else result.saida.pop('conferencia',[])
    # Entrega que uma regra segurou: espera alguém ler e liberar.
    if hold:
        output=result.model_dump();return c.execute("""UPDATE jobs SET state='aguardando',result=NULL,slot=NULL,token=NULL,lease=NULL,
            audit=audit||%s WHERE id=%s AND token=%s AND lease>clock_timestamp() RETURNING id""",(Jsonb([dict(conferir=hold,resultado=output)]),j['id'],j['token'])).fetchone()
    return c.execute("""UPDATE jobs SET state=%s,result=%s,slot=NULL,token=NULL,lease=NULL,
        audit=audit||%s WHERE id=%s AND token=%s AND lease>clock_timestamp() RETURNING id""",
        ('aguardando' if waiting else 'concluído',None if waiting else Jsonb(output),
         Jsonb([output] if waiting else []),j['id'],j['token'])).fetchone()
