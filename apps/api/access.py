"""Local human seats. Business responsibilities remain independently mandatory."""
import ctypes,os
from contextlib import contextmanager
from contextvars import ContextVar
from threading import BoundedSemaphore
from catalog import require, connect, dict_row
from fastapi import HTTPException
from backlog import context
import ambiente,matriz,people
from people import jobs,job,holder,module,responsible

AREA='Pessoas e acesso'
ACTIVE=os.getenv('FORGEIA_ENSAIO')=='ciclo'
def sem_revisao(project,person,owner,regra):
    """Por que esta pessoa não revisa este item. Vazio quando pode. A tela mostra a mesma frase que a recusa."""
    return f'quem {regra}. Peça a uma pessoa de Engenharia.' if person==owner else '' if jobs(project).get(person)=='Engenharia' else 'a revisão é de quem tem a função Engenharia nesta fábrica.'


def extras(project):
    return ACTIVE and project not in os.getenv('FORGEIA_DISABLED_PROJECTS','').split(',')


ADMIN=matriz.ADMIN
ACTIONS=sorted(matriz.ACTIONS)
SECTOR={'Produto':'Requisitos','Autoria':'Técnico','Engenharia':'Técnico','QA':'QA','Operações':'Implantação'}


def roles_for(function):
    """Perfil inicial de quem entra na fábrica sem escolha explícita."""
    return ['operador'] if function else ['usuario']


def seed(c,org,project):
    trial=ambiente.trial()
    if trial:matriz.seed(c)
    for person,function in jobs(project).items():
        # As pessoas de exemplo mantêm o acesso amplo que os ensaios exigem.
        old=(['Operador','Auditor'] if function else ['Leitor'])+(['Aprovador'] if function=='Operações' else [])
        boss=c.execute('SELECT owner OR admin ok FROM people WHERE person=%s',(person,)).fetchone()['ok']
        c.execute("""INSERT INTO principals(org,person,roles) VALUES(%s,%s,%s)
                     ON CONFLICT DO NOTHING""",(org,person,[] if boss else [matriz.old_id(r) for r in old] if trial else roles_for(function)))


# Quadros que leem a fábrica inteira, três por vez. Dez juntos disputavam o banco e várias consultas passavam do limite ao mesmo tempo; na fila, todas respondem.
_vez=BoundedSemaphore(3)
_livre=getattr(ctypes.CDLL(None),'malloc_trim',None)
@contextmanager
def vez(vale=True,devolve=False):
    """`devolve`: a leitura passou por dezenas de milhares de registros. Sem pedir, a memória usada nela fica com o processo até ele reiniciar."""
    if vale and not _vez.acquire(timeout=5):raise HTTPException(503,'A plataforma está ocupada agora. Nada foi gravado. Tente de novo em instantes')
    try:yield
    finally:
        if vale:
            if devolve and _livre:_livre(0)
            _vez.release()


# Leitura divide a trava da organização com outras leituras; gravação continua sozinha. Quem recebe o pedido decide, antes de abrir a transação.
_reads=ContextVar('forgeia_leitura',default=False)
def reading(on):_reads.set(bool(on))
def lock(c,org):
    if not _reads.get():c.execute('SELECT pg_advisory_xact_lock(hashtext(%s))',(str(org),));return
    if c.execute('SELECT pg_try_advisory_xact_lock_shared(hashtext(%s)) ok',(str(org),)).fetchone()['ok']:return
    # Alguém está gravando. Com o disco lento, uma gravação passa dos 3 s de limite por consulta: só esta espera vai até 8 s.
    old=c.execute("SELECT current_setting('statement_timeout') v,set_config('statement_timeout','8s',true)").fetchone()['v']
    c.execute('SELECT pg_advisory_xact_lock_shared(hashtext(%s))',(str(org),));c.execute("SELECT set_config('statement_timeout',%s,true)",(old,))


def row(c,project,person):
    function=context(c,project,person)
    org=c.execute("SELECT org_id FROM lab_orgs").fetchone()['org_id']
    lock(c,org)
    r=c.execute("""SELECT a.person,a.roles,a.scopes,a.blocked,a.generation,(u.owner OR u.admin) AND u.status='Ativo' admin
        FROM principals a JOIN people u ON u.person=a.person WHERE a.person=%s""",(person,)).fetchone()
    require(r)
    return dict(**r,unit='Unidade padrão',sector=SECTOR.get(function,'Sem setor'),project=project)


def held(c,r):
    """Perfis em vigor: (perfil, alcance escolhido). O administrador da instância soma o dele em qualquer fábrica em que participa."""
    ids=[*([ADMIN] if r['admin'] else []),*[x for x in r['roles'] if x!=ADMIN]]
    found=matriz.find(c,ids)
    return [(p,r['scopes'].get(i,[]) if p.scope in matriz.LIMITED else None) for i,p in found.items()]


def effective(c,r,classification='Interna',resource=None,profiles=None):
    """Ações da pessoa no recurso. Sem recurso, a soma de todos: só para continuar um trabalho já autorizado na porta."""
    if r['blocked']:return []
    resource=resource or matriz.current()
    subjects={r['person'],*r['roles'],*([ADMIN] if r['admin'] else [])};allow=set();deny=set()
    for p,_ in profiles if profiles is not None else held(c,r):
        for k,actions in p.grants.items():
            if resource in (None,k):allow.update(actions)
    for g in c.execute("SELECT * FROM grants_lab"):
        if (g['subject'] in subjects and g['unit'] in ('*',r['unit'])
                and g['sector'] in ('*',r['sector']) and g['classification'] in ('*',classification)):
            (allow if g['allowed'] else deny).add(g['action'])
    if not r['admin']:deny.add('Acesso')
    if job(r['project'],r['person'])!='Operações':deny.add('Aprovar entrega')
    return sorted(allow-deny)


def strict(action):return 'Restrita' if action in ('Exportar','Acesso','Aprovar entrega') else 'Interna'


def givers(c):
    """Quem pode conceder acesso, pelo nome, entre as pessoas que quem pergunta já enxerga."""
    names=[r['name'] for r in c.execute("SELECT name FROM people WHERE (owner OR admin) AND status='Ativo' ORDER BY owner DESC,name LIMIT 3")]
    return ' ou '.join([', '.join(names[:-1]),names[-1]] if len(names)>1 else names) or 'um administrador da instância'


def refuse(c,r,action,resource):
    where=f' em {matriz.label(resource)}' if resource else ''
    if action=='Aprovar entrega' and job(r['project'],r['person'])!='Operações':
        raise HTTPException(403,'Aprovar entrega exige a função Operações no processo. Peça a quem tem essa função')
    raise HTTPException(403,f'Seu acesso não inclui {action}{where}. Quem pode conceder: {givers(c)}')


def check(c,project,person,action,generation=None):
    if ACTIVE:
        r=row(c,project,person)
        require(generation is None or generation==r['generation'],401,'Sessão revogada')
        # 'Acesso' é do administrador da instância e vale igual em qualquer módulo que o exija.
        place='acesso' if action=='Acesso' else matriz.current()
        if action not in effective(c,r,strict(action),place):refuse(c,r,action,place)


# ---------- Alcance ----------
def spread(c,chosen):
    """Os nós escolhidos e tudo o que está abaixo deles."""
    ids=[str(x) for x in chosen]
    return [str(x['id']) for x in c.execute("""WITH RECURSIVE down AS (SELECT id FROM nodes WHERE id::text=ANY(%s) AND NOT archived
        UNION SELECT n.id FROM nodes n JOIN down d ON n.parent=d.id) SELECT id FROM down""",(ids,))]


def reach(c,profiles,resource,actions):
    """None quando algum perfil concede na fábrica inteira; senão, os nós e agentes somados dos perfis limitados."""
    nodes,agents,limited=[],[],False
    for p,chosen in profiles:
        if not set(actions)&set(p.grants.get(resource,())):continue
        if chosen is None:return None
        limited=True
        (agents if p.scope=='agentes' else nodes).extend(chosen)
    if not limited:return None
    inside=spread(c,nodes) if nodes else []
    if inside:agents+=[r['agent'] for r in c.execute('SELECT agent FROM agent_nodes WHERE node::text=ANY(%s)',(inside,))]
    return dict(nodes=inside,agents=sorted({str(a) for a in agents}))


def confine(c,limit):
    """Leva o alcance para as políticas do banco. Vale até o fim da transação ou até a próxima porta."""
    on=limit is not None
    c.execute("""SELECT set_config('lab.reach',%s,true),set_config('lab.reach_nodes',%s,true),set_config('lab.reach_agents',%s,true),set_config('lab.reach_areas',%s,true)""",
        ('1' if on else '',','.join(limit['nodes']) if on else '',','.join(limit['agents']) if on else '','|'.join(matriz.SHARED) if on else ''))


def aberta(c,fn):
    """Lê sem o alcance da pessoa e devolve o alcance em seguida. Serve só para dizer que algo existe, nunca o quê."""
    keys=('lab.reach','lab.reach_nodes','lab.reach_agents','lab.reach_areas');old=[c.execute("SELECT coalesce(current_setting(%s,true),'') v",(k,)).fetchone()['v'] for k in keys]
    c.execute("SELECT set_config('lab.reach','',true)")
    try:return fn()
    finally:
        for k,v in zip(keys,old):c.execute('SELECT set_config(%s,%s,true)',(k,v))
def confined(c):return c.execute("SELECT coalesce(current_setting('lab.reach',true),'')='1' ok").fetchone()['ok']


def version(c):
    """Número da última mudança da fábrica. É o mesmo com alcance limitado: senão, ler com um perfil e gravar com outro daria conflito falso."""
    limited=confined(c)
    if limited:c.execute("SELECT set_config('lab.reach','',true)")
    n=(c.execute('SELECT seq FROM admin_log ORDER BY seq DESC LIMIT 1').fetchone() or {'seq':0})['seq']
    if limited:c.execute("SELECT set_config('lab.reach','1',true)")
    return n


def gate(c,project,person,resource,write,exporting=False,generation=None):
    """Porta de toda rota: confere o recurso, aplica o alcance na transação e, sem direito de gravar, deixa a transação só para leitura."""
    if not ACTIVE:return None
    r=row(c,project,person);confine(c,None)
    require(generation is None or generation==r['generation'],401,'Sessão revogada')
    profiles=held(c,r);mine=set(effective(c,r,'Interna',resource,profiles))|({'Exportar','Acesso','Aprovar entrega'}&set(effective(c,r,'Restrita',resource,profiles)))
    writes=mine&set(matriz.WRITE)
    if write and not writes and not (exporting and 'Exportar' in mine):
        raise HTTPException(403,f'Seu perfil só consulta {matriz.label(resource)}. Quem pode conceder: {givers(c)}' if 'Ler' in mine else f'Seu perfil não abre {matriz.label(resource)}. Quem pode conceder: {givers(c)}')
    if not write and 'Ler' not in mine:raise HTTPException(403,f'Seu perfil não abre {matriz.label(resource)}. Quem pode conceder: {givers(c)}')
    # Regra pessoal que permite vale na fábrica inteira; sem ela, o alcance é o dos perfis.
    confine(c,reach(c,profiles,resource,writes if write and writes else ('Ler',)))
    if not writes and not (exporting and 'Exportar' in mine):c.execute('SET TRANSACTION READ ONLY')
    return mine


def entrance(wanted,project=None):
    """Identidade da sessão: pessoa, fábrica ativa, geração, função e as fábricas em que ela pode entrar."""
    require(isinstance(wanted,str) and (project is None or isinstance(project,str)))
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        found=people.login(c,wanted)
        require(found and found['status']=='Ativo')
        person,factories=found['person'],found['factories']
        c.execute("SELECT set_config('lab.person',%s,true)",(person,))
        own=c.execute('SELECT name,login,owner,owner OR admin admin FROM people WHERE person=%s',(person,)).fetchone()
        if not factories:
            # Sem fábrica, só o dono entra: ele cria a primeira.
            require(own['admin'] and project is None,403,'Seu usuário ainda não participa de nenhuma fábrica. Peça a um administrador')
            return dict(person=person,project=None,generation=0,factories=[],name=own['name'],owner=own['owner'],admin=True,factory='',job='',module='',editorial='',zone=people.ZONE,open=True)
        project=project or factories[0]['project']
        require(project in [f['project'] for f in factories])
        # Só confere a pessoa: não espera uma tela pesada de outra terminar de carregar.
        mark=_reads.set(True)
        try:r=row(c,project,person) if ACTIVE else dict(blocked=False,generation=0)
        finally:_reads.reset(mark)
        require(not r['blocked'])
        if not ACTIVE:
            context(c,project,person)
        editorial=c.execute('SELECT role FROM members WHERE project=%s AND person=%s',(project,person)).fetchone()
        return dict(person=person,project=project,generation=r['generation'],factories=factories,name=people.label(project,person),owner=own['owner'],admin=own['admin'],factory=people.factory(project).name,zone=people.factory(project).zone,open=people.factory(project).active,
                    job=job(project,person),module=module(project),editorial=editorial['role'] if editorial else '')


def snapshot(c,project):
    out=[]
    for p in jobs(project):
        r=row(c,project,p);profiles=held(c,r);total=set()
        for k in matriz.RESOURCES:total.update(a for a in effective(c,r,'Interna',k,profiles) if strict(a)=='Interna');total.update(a for a in effective(c,r,'Restrita',k,profiles) if strict(a)=='Restrita')
        out.append(dict(r,name=people.label(project,p),effective=sorted(total),profiles=[x.name for x,_ in profiles]))
    return out


def manage(c,org,project,actor,cmd,version,log):
    check(c,project,actor,'Acesso')
    everyone=list(jobs(project));import perfis
    if cmd.op=='list':
        found=perfis.available(c)
        return dict(accounts=snapshot(c,project),people=[dict(id=p,name=people.label(project,p)) for p in everyone],profiles=[dict(id=p.id,name=p.name,scope=p.scope,summary=p.summary) for p in found if p.id!=ADMIN],
                    actions=ACTIONS,places=perfis.places(c,org,project),rules=c.execute('SELECT * FROM grants_lab ORDER BY subject,action').fetchall(),
                    version=version,audit=c.execute("SELECT * FROM admin_log WHERE area=%s ORDER BY seq DESC LIMIT 30",(AREA,)).fetchall())
    require(cmd.expected==version,409,'Atualize o módulo')
    d=cmd.args
    p=d.get('subject')
    op=cmd.op
    require(p!=actor,403,'Ninguém muda o próprio acesso. Peça a outro administrador')
    if op=='rule':
        require(set(d)=={'subject','action','unit','sector','classification','effect'},422)
        require(p in everyone or p in {x.id for x in perfis.available(c)})
        require(d['unit'] in ('*','Unidade padrão') and d['sector'] in ['*',*SECTOR.values()])
        require(d['classification'] in ('*','Interna','Restrita') and d['effect'] in ('Permitir','Negar'))
        require(d['action'] in ACTIONS and d['action']!='Acesso')
        # O administrador não perde o acesso por regra: a proteção do último administrador passa por aqui.
        require(p!=ADMIN and not (p in everyone and row(c,project,p)['admin']),409,'O acesso do administrador não é limitado por regra. Troque o perfil da pessoa')
        c.execute("""INSERT INTO grants_lab VALUES(%s,%s,%s,%s,%s,%s,%s)
            ON CONFLICT(org,subject,action,unit,sector,classification) DO UPDATE SET allowed=excluded.allowed""",
            (org,p,d['action'],d['unit'],d['sector'],d['classification'],d['effect']=='Permitir'))
    else:
        require(p in everyone and op in ('profiles','admin','block','unblock','revoke'),422)
        require(set(d)=={'profiles':{'subject','profiles','scopes'},'admin':{'subject','on'}}.get(op,{'subject'}),422)
        require(op not in ('block','admin') or not people.owner(c,p),409,'O dono da instância não pode ser bloqueado nem rebaixado')
        if op=='profiles':
            # Vale na próxima chamada da pessoa: a sessão continua, só o acesso muda.
            perfis.assign(c,org,project,p,d['profiles'],d['scopes'])
        elif op=='admin':
            require(type(d['on']) is bool,422)
            c.execute('UPDATE people SET admin=%s WHERE person=%s',(d['on'],p))
        else:
            if op in ('block','unblock'):
                c.execute("UPDATE principals SET blocked=%s WHERE person=%s",(op=='block',p))
            c.execute("UPDATE principals SET generation=generation+1 WHERE person=%s",(p,))
            # A sessão termina de verdade: só mudar a geração deixaria a pessoa voltar trocando de fábrica.
            if op!='unblock':
                import sessao
                sessao.end_all(c,p,'Acesso revogado' if op=='revoke' else 'Acesso bloqueado')
    log(c,org,actor,AREA,op,d)
    return {}
