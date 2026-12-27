"""Férias e afastamentos: no início as responsabilidades passam ao substituto e, no fim, voltam a quem saiu.
O dia vira à meia-noite no fuso da fábrica. `virar` recebe a hora, então o teste controla o relógio."""
from datetime import date,datetime,timezone
from psycopg.types.json import Jsonb
import people,responsaveis
from catalog import dict_row,require
from listas import wrong

AREA='Estrutura'
OPEN=('Programado','Em curso')
EVENTO='Afastamento'


def log(c,org,actor,action,info):
    import admin
    admin.log(c,org,actor,AREA,action,info)


def shown(project,r):
    return dict(id=str(r['id']),pessoa=r['person'],pessoa_nome=people.label(project,r['person']),substituto=r['substitute'],substituto_nome=people.label(project,r['substitute']),inicio=r['since'],fim=r['until'],
        motivo=r['reason'],situacao=r['state'],passadas=len(r['items']),registrado=people.label(project,r['created_by']),comecou=r['started'],terminou=r['ended'])


def listing(c,project,args):
    """Em aberto primeiro, depois os cinquenta últimos encerrados."""
    require(not args,422,'Verifique os campos')
    rows=c.execute("(SELECT * FROM absences WHERE state=ANY(%s) ORDER BY since,id LIMIT 200) UNION ALL (SELECT * FROM absences WHERE state<>ALL(%s) ORDER BY ended DESC NULLS LAST,id LIMIT 50)",(list(OPEN),list(OPEN))).fetchall()
    return dict(itens=[shown(project,r) for r in rows],hoje=today(project))


def today(project,at=None):return (at or datetime.now(timezone.utc)).astimezone(people.ZoneInfo(people.factory(project).zone)).date()


def replaced(c,person):
    """Quem está fora agora e tem esta pessoa como substituta."""
    return {r['person'] for r in c.execute("SELECT person FROM absences WHERE substitute=%s AND state='Em curso'",(person,))}


def able(c,project,person):return any(r['person']==person and r['active'] and not r['blocked'] for r in people.factory(project).rows)


def register(c,org,project,actor,cmd,at=None):
    """Registra o período. Se ele já começou, a passagem acontece agora."""
    who,to,why=cmd['owner'],cmd['substitute'] or '',cmd['scope'].strip();since,until=cmd['since'],cmd['until'];bad={}
    if who not in people.jobs(project):bad['owner']='Escolha uma pessoa ativa da fábrica'
    if to not in people.jobs(project):bad['substitute']='Escolha uma pessoa ativa da fábrica'
    elif to==who:bad['substitute']='O substituto precisa ser outra pessoa'
    if not since:bad['since']='Informe o primeiro dia'
    if not until:bad['until']='Informe o último dia'
    elif until<today(project,at):bad['until']='O último dia já passou'
    elif since and until<since:bad['until']='O último dia vem depois do primeiro'
    elif since and (until-since).days>366:bad['until']='Use até um ano por afastamento'
    if len(why)<3:bad['scope']='Escreva o motivo'
    if bad:wrong(**bad)
    cross=lambda p:c.execute("SELECT 1 FROM absences WHERE person=%s AND state=ANY(%s) AND since<=%s AND until>=%s",(p,list(OPEN),until,since)).fetchone()
    require(not cross(who),409,'Esta pessoa já tem um afastamento neste período')
    require(not cross(to),409,f'{people.label(project,to)} também estará fora neste período. Escolha outro substituto')
    require(not c.execute("SELECT 1 FROM absences WHERE substitute=%s AND state=ANY(%s) AND since<=%s AND until>=%s",(who,list(OPEN),until,since)).fetchone(),409,f'{people.label(project,who)} substitui outra pessoa neste período. Troque aquele substituto antes')
    row=c.execute('INSERT INTO absences(org,person,substitute,since,until,reason,created_by) VALUES(%s,%s,%s,%s,%s,%s,%s) RETURNING id',(org,who,to,since,until,why,actor)).fetchone();key=str(row['id'])
    turn(c,org,project,at,only=key)
    return dict(id=key)


def finish(c,org,project,actor,key,at=None):
    """Antecipa a volta de quem está fora ou cancela o que ainda não começou."""
    r=c.execute('SELECT * FROM absences WHERE id::text=%s FOR UPDATE',(key,)).fetchone();require(r,404,'Afastamento não encontrado');require(r['state'] in OPEN,409,'Este afastamento já terminou')
    if r['state']=='Programado':c.execute("UPDATE absences SET state='Cancelado',ended=now() WHERE org=%s AND id=%s",(org,r['id']));return dict(id=key,situacao='Cancelado')
    require(able(c,project,r['person']),409,f"{people.label(project,r['person'])} está sem acesso. Reative antes de devolver as responsabilidades")
    n=back(c,org,project,actor,r);return dict(id=key,situacao='Encerrado',devolvidas=n)


def give(c,org,project,actor,r):
    """Passa o que está aberto. O substituto do próprio setor vem antes do geral; quem não pode receber não recebe."""
    items=responsaveis.of(c,org,project,r['person'])
    if not items:return 0
    own={str(n['id']):n['substitute'] for n in c.execute('SELECT id,substitute FROM nodes WHERE substitute IS NOT NULL AND id::text=ANY(%s)',([i['id'] for i in items if i['grupo']=='Setores'],))};lots={}
    for i in items:
        to=own.get(i['id']) if i['grupo']=='Setores' else None
        lots.setdefault(to if to and to!=r['person'] and able(c,project,to) else r['substitute'],[]).append(i)
    moved=[]
    for to,batch in lots.items():
        left=responsaveis.hand(c,org,project,actor,r['person'],to,batch);moved+=[dict(grupo=i['grupo'],id=i['id'],nome=i['nome'],para=to) for i in batch if i not in left]
    if moved:c.execute('UPDATE absences SET items=items||%s WHERE org=%s AND id=%s',(Jsonb(moved),org,r['id']));notice(c,org,project,actor,r,moved)
    return len(moved)


def back(c,org,project,actor,r):
    """Volta só o que ainda está com quem recebeu. O que mudou de mãos no período fica como está."""
    n=0;held={}
    for i in r['items']:held.setdefault(i['para'],{})[(i['grupo'],i['id'])]=i
    for to,items in held.items():
        now=[x for x in responsaveis.of(c,org,project,to) if (x['grupo'],x['id']) in items]
        if now:n+=len(now)-len(responsaveis.hand(c,org,project,actor,to,r['person'],now))
    c.execute("UPDATE absences SET state='Encerrado',ended=now() WHERE org=%s AND id=%s",(org,r['id']))
    log(c,org,actor,'fim do afastamento',dict(id=str(r['id']),pessoa=r['person'],devolvidas=n,ficaram=len(r['items'])-n));return n


def notice(c,org,project,actor,r,moved):
    """Aviso no portal a quem recebeu."""
    import admin,notify45,time
    from uuid import uuid4
    for to in dict.fromkeys(i['para'] for i in moved):
        n=sum(i['para']==to for i in moved)
        admin.log(c,org,actor,notify45.AREA,'pedido',dict(id=str(uuid4()),env=notify45.ENV,pref='afastamento:'+str(r['id']),person=to,code='',event=EVENTO,severity='Média',revision=0,state='Entregue',channel='Interna',
            reason=f"Você responde por {n} item(ns) de {people.label(project,r['person'])} até {r['until'].strftime('%d/%m/%Y')}.",level=0,due=time.time()))


def turn(c,org,project,at=None,only=None):
    """Começa e encerra o que o dia pede. Repetir não muda nada: cada linha é travada e conferida de novo."""
    day=today(project,at);out=dict(comecaram=0,terminaram=0,esperam=0)
    for r in c.execute("SELECT * FROM absences WHERE org=%s AND state=ANY(%s) AND since<=%s AND (%s::text IS NULL OR id::text=%s) ORDER BY until,since,id FOR UPDATE",(org,list(OPEN),day,only,only)).fetchall():
        actor=r['created_by']
        if r['until']<day:
            if r['state']=='Programado':
                c.execute("UPDATE absences SET state='Cancelado',ended=now() WHERE org=%s AND id=%s",(org,r['id']));log(c,org,actor,'afastamento perdido',dict(id=str(r['id']),pessoa=r['person']));continue
            # Sem acesso, a pessoa não recebe de volta: continua com o substituto, e a prontidão avisa.
            if not able(c,project,r['person']):out['esperam']+=1;continue
            back(c,org,project,actor,r);out['terminaram']+=1;continue
        if not able(c,project,r['substitute']):out['esperam']+=1;continue
        n=give(c,org,project,actor,r)
        if r['state']=='Programado':
            c.execute("UPDATE absences SET state='Em curso',started=now() WHERE org=%s AND id=%s",(org,r['id']));log(c,org,actor,'início do afastamento',dict(id=str(r['id']),pessoa=r['person'],substituto=r['substitute'],passadas=n));out['comecaram']+=1
    return out


# ---------- Relógio do executor ----------
def tick(connect,at=None):
    """Uma fábrica por transação: a falha em uma não impede as outras."""
    with connect() as db:
        c=db.cursor(row_factory=dict_row);people.system(c)
        due=c.execute("SELECT DISTINCT o.project,a.org FROM absences a JOIN lab_orgs o ON o.org_id=a.org WHERE a.state=ANY(%s)",(list(OPEN),)).fetchall()
    for f in due:
        try:
            with connect() as db:
                c=db.cursor(row_factory=dict_row);people.system(c);who=next((p for p in (people._load(c,'WHERE f.project=%s',(f['project'],))[f['project']].jobs)),None)
                if not who:continue
                # Quem registrou pode ter saído: basta alguém ativo para abrir o contexto; o registro guarda o autor do afastamento.
                people.enter(c,f['project'],who);c.execute('SELECT pg_advisory_xact_lock(hashtext(%s))',(str(f['org']),));turn(c,f['org'],f['project'],at)
        except Exception as error:print('Afastamentos:',type(error).__name__,flush=True)
