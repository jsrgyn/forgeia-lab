"""Fábricas da instância: ficha, fuso, responsável e situação. Só o administrador; a criação é a mesma da primeira entrada, em `conta.factory`."""
import hashlib,json
from fastapi import Request
from psycopg import errors
import conta,convite,listas,people
from catalog import connect,dict_row,require,router
from usuarios import back_home,everywhere,inside,only,text

STATES=('Ativa','Inativa')
ORDERS=dict(nome=listas.PLAIN.format('nome'),situacao='situacao',criada='criada',pessoas='pessoas',lugares='lugares')
def zones():return [dict(id=k,nome=v) for k,v in people.ZONES.items()]
def mark(r):return hashlib.sha256(json.dumps([r[k] for k in ('name','about','line','zone','manager','active')],ensure_ascii=False).encode()).hexdigest()[:20]


def listing(c,actor,body):
    p=listas.Pedido(body,ORDERS,dict(situacao=STATES),'nome');everywhere(c)
    out=listas.consulta(c,p,"""SELECT f.project id,f.name nome,f.line ramo,f.zone fuso,CASE WHEN f.active THEN 'Ativa' ELSE 'Inativa' END situacao,f.created criada,u.name responsavel_nome,
        coalesce(q.active AND u.status='Ativo',false) responsavel_ativo,(SELECT count(*)::int FROM queue_members m WHERE m.project=f.project AND m.active) pessoas,(SELECT count(*)::int FROM nodes n JOIN lab_orgs o ON o.org_id=n.org WHERE o.project=f.project AND NOT n.archived AND n.kind<>'Projeto') lugares
        FROM factories f LEFT JOIN people u ON u.person=f.manager LEFT JOIN queue_members q ON q.project=f.project AND q.person=f.manager""",[],'id',ORDERS,('nome','ramo'),[('situacao=%s',[v]) for v in p.filters.values()])
    back_home(c)
    for r in out['itens']:r['fuso_nome']=people.ZONES.get(r['fuso'],r['fuso'])
    return out


def options(c,actor,body):only(body);return dict(fusos=zones(),funcoes=people.FUNCTIONS)


def one(c,project):
    require(isinstance(project,str) and 0<len(project)<=60,422,'Escolha uma fábrica');everywhere(c,project)
    row=c.execute('SELECT * FROM factories WHERE project=%s FOR UPDATE',(project,)).fetchone();back_home(c);require(row,404,'Fábrica não encontrada');return row


def record(c,actor,body):
    """Ficha com as pessoas que podem responder por ela, o tamanho e o que falta."""
    only(body,'id');r=one(c,body.get('id'))
    with inside(c,r['project']):
        f=people.factory(r['project']);on=[x for x in f.rows if x['active'] and not x['blocked']]
        kinds={x['kind']:x['n'] for x in c.execute('SELECT kind,count(*)::int n FROM nodes WHERE NOT archived GROUP BY kind')}
        open_=c.execute("SELECT count(*)::int n FROM (SELECT DISTINCT ON(code) event->>'state' s FROM demand_events ORDER BY code,version DESC) x WHERE s NOT IN ('Cancelada','Rejeitada','Publicada em laboratório')").fetchone()['n']
        waiting=c.execute("SELECT count(*)::int n FROM jobs WHERE state IN ('fila','executando')").fetchone()['n'];mine=actor in f.jobs
    ok=r['manager'] in [x['person'] for x in on];gone=[]
    if not ok:gone.append('O responsável está sem acesso nesta fábrica. Escolha outro.')
    if not kinds.get('Unidade'):gone.append('Nenhum escritório ativo.')
    if not kinds.get('Setor'):gone.append('Nenhum setor ativo.')
    return dict(id=r['project'],versao=mark(r),nome=r['name'],sobre=r['about'],ramo=r['line'],fuso=r['zone'],fuso_nome=people.ZONES.get(r['zone'],r['zone']),responsavel=r['manager'] or '',responsavel_nome=people_name(c,r['manager']),responsavel_ativo=ok,situacao=STATES[not r['active']],
        criada=r['created'],participo=mine,pessoas=[dict(id=x['person'],nome=x['name'],funcao=x['responsibility'] or 'Sem função') for x in on],fusos=zones(),numeros=dict(pessoas=len(on),escritorios=kinds.get('Unidade',0),setores=kinds.get('Setor',0),demandas=open_,trabalhos=waiting),falta=gone,
        historico=history(c,r['project']))


def people_name(c,person):
    if not person:return ''
    everywhere(c);r=c.execute('SELECT name FROM people WHERE person=%s',(person,)).fetchone();back_home(c);return r['name'] if r else person
SAID={'fábrica':'Criada','fábrica alterada':'Dados alterados','fábrica inativada':'Inativada','fábrica reativada':'Reativada'}
def history(c,project):
    everywhere(c);rows=c.execute("SELECT l.seq,l.created,l.action,coalesce(p.name,l.actor) quem,l.info FROM instance_log l LEFT JOIN people p ON p.person=l.actor WHERE l.info->>'fabrica'=%s AND l.action=ANY(%s) ORDER BY l.seq DESC LIMIT 50",(project,list(SAID))).fetchall();back_home(c)
    return [dict(seq=r['seq'],quando=r['created'],quem=r['quem'],acao=SAID[r['action']],motivo=r['info'].get('motivo','')) for r in rows]


def fresh(c,body):
    r=one(c,body.get('id'));require(body.get('versao')==mark(r),409,'Outra pessoa mudou esta fábrica. Atualize e confira antes de salvar');return r


def save(c,actor,body):
    only(body,'id','versao','nome','sobre','ramo','fuso','responsavel');r=fresh(c,body)
    new=dict(name=text(body,'nome',80,2),about=str(body.get('sobre') or '').strip(),line=text(body,'ramo',80),zone=body.get('fuso'),manager=body.get('responsavel'));bad={}
    if len(new['about'])>500:bad['sobre']='Use até 500 caracteres'
    if new['zone'] not in people.ZONES:bad['fuso']='Escolha um fuso da lista'
    with inside(c,r['project']):
        able=[x['person'] for x in people.factory(r['project']).rows if x['active'] and not x['blocked']]
        # Trocar só o nome não exige resolver antes um responsável suspenso; escolher outro, sim.
        if new['manager'] not in able and new['manager']!=r['manager']:bad['responsavel']='Escolha uma pessoa ativa desta fábrica'
        if bad:conta.wrong(**bad)
        try:c.execute('UPDATE factories SET name=%s,about=%s,line=%s,zone=%s,manager=%s WHERE project=%s',(*new.values(),r['project']))
        except errors.UniqueViolation:require(False,409,'Já existe fábrica com este nome')
    convite.log(c,actor,'fábrica alterada',None,dict(fabrica=r['project'],antes={k:r[k] for k in new if r[k]!=new[k]},depois={k:v for k,v in new.items() if r[k]!=v}));return dict(id=r['project'])


def state(c,actor,body):
    """Inativar para o que é novo. A fila espera e volta de onde estava quando a fábrica for reativada."""
    only(body,'id','versao','ativa','motivo');r=fresh(c,body);on=body.get('ativa');require(type(on) is bool,422,'Verifique os campos');require(on!=r['active'],409,'A fábrica já está nesta situação')
    why=text(body,'motivo',300,0 if on else 3)
    with inside(c,r['project']):c.execute('UPDATE factories SET active=%s WHERE project=%s',(on,r['project']))
    convite.log(c,actor,'fábrica reativada' if on else 'fábrica inativada',None,dict(fabrica=r['project'],motivo=why));return dict(id=r['project'])


OPS=dict(lista=listing,opcoes=options,ver=record,salvar=save,situacao=state)


@router.post('/fabricas/{op}')
def factories(op:str,request:Request,body:dict|None=None):
    row=conta.ready(request);require(op in OPS,404,'Operação inexistente')
    with connect() as db:
        c=db.cursor(row_factory=dict_row);conta.fuso(c,row);c.execute("SELECT set_config('lab.person',%s,true)",(row['person'],))
        require(c.execute('SELECT lab_instance() ok').fetchone()['ok'],403,'Só o administrador cuida das fábricas')
        if op in ('salvar','situacao'):c.execute("SELECT pg_advisory_xact_lock(hashtext('fabricas'))")
        return OPS[op](c,row['person'],body or {})
