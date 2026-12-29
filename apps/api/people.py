"""Porta única para pessoas, funções e fábricas. Lê o banco uma vez por transação, no `enter`.
A chave da pessoa e a da fábrica são imutáveis e ficam nos eventos; nomes são só exibição."""
import hmac,secrets,string
from contextvars import ContextVar
from zoneinfo import ZoneInfo
from pathlib import Path
from fastapi import HTTPException

FUNCTIONS=['Produto','Autoria','Engenharia','QA','Operações']
# Papel no catálogo editorial derivado da função.
EDITORIAL={'Produto':'autor','Autoria':'autor','Engenharia':'revisor','QA':'revisor'}
_seen=ContextVar('forgeia_people',default=None)
# Fusos oferecidos no cadastro da fábrica. O primeiro vale enquanto não houver fábrica no contexto.
ZONES={'America/Sao_Paulo':'Brasília, São Paulo e Rio de Janeiro','America/Noronha':'Fernando de Noronha','America/Bahia':'Bahia','America/Fortaleza':'Ceará e Nordeste','America/Belem':'Pará (Belém) e Amapá','America/Cuiaba':'Mato Grosso',
    'America/Campo_Grande':'Mato Grosso do Sul','America/Manaus':'Amazonas (Manaus)','America/Porto_Velho':'Rondônia','America/Boa_Vista':'Roraima','America/Rio_Branco':'Acre','Europe/Lisbon':'Lisboa','UTC':'Tempo universal (UTC)'}
ZONE=next(iter(ZONES))
_zone=ContextVar('forgeia_zone',default=ZONE)


def zone():
    """Fuso da fábrica em que a transação está. Prazos, telas e relatórios leem daqui."""
    return _zone.get()
def tz():return ZoneInfo(zone())


def _no(status,text):raise HTTPException(status,text)


class Factory:
    def __init__(f,project,name,module,vault,rows,zone=ZONE,active=True,manager=None):
        f.zone,f.active,f.manager=zone,active,manager
        f.project,f.name,f.module,f.vault,f.rows=project,name,module,vault,rows
        f.jobs={r['person']:r['responsibility'] or '' for r in rows if r['active']}
        # Índices da mesma leitura: as listas procuram a pessoa milhares de vezes por tela.
        f.nomes,f.iguais={},{}
        for r in rows:
            f.nomes.setdefault(r['person'],r['name']);f.iguais.setdefault(r['name'].casefold(),[]).append(r['person'])


def _load(c,where='',args=()):
    out={}
    for r in c.execute("""SELECT f.project,f.name factory,f.module,f.vault,f.zone,f.active factory_active,f.manager,q.person,q.responsibility,q.active,q.lead,
        u.name,u.status,coalesce(a.blocked,false) blocked
        FROM factories f JOIN queue_members q ON q.project=f.project JOIN people u ON u.person=q.person
        LEFT JOIN lab_orgs o ON o.project=f.project LEFT JOIN principals a ON a.org=o.org_id AND a.person=q.person
        """+where+' ORDER BY f.created,f.project,q.seq',args):
        out.setdefault(r['project'],[]).append(dict(r,active=r['active'] and r['status']=='Ativo'))
    return {p:Factory(p,rows[0]['factory'],rows[0]['module'],rows[0]['vault'],rows,rows[0]['zone'],rows[0]['factory_active'],rows[0]['manager']) for p,rows in out.items()}


def enter(c,project,person):
    """Define o contexto da transação e devolve a função de quem age. Sem vínculo ativo, recusa."""
    same=c.execute("""SELECT current_setting('lab.project',true)=%s AND current_setting('lab.person',true)=%s same,
        set_config('lab.project',%s,true),set_config('lab.person',%s,true)""",(project,person,project,person)).fetchone()['same']
    seen=_seen.get() or {}
    if not same or project not in seen:
        found=_load(c,'WHERE f.project=%s',(project,)).get(project)
        if not found:_no(403,'Acesso negado')
        _seen.set({**seen,project:found})
    jobs=factory(project).jobs
    if person not in jobs:_no(403,'Acesso negado')
    zoned(c,factory(project).zone,not same)
    return jobs[person]


def zoned(c,value,tell=True):
    """Leva o fuso para as contas em Python e para as consultas do banco."""
    if tell or zone()!=value:c.execute("SELECT set_config('lab.zone',%s,true)",(value,))
    _zone.set(value)


def refresh(c,project):
    """Depois de alterar vínculo ou fábrica na mesma transação."""
    _seen.set({**(_seen.get() or {}),project:_load(c,'WHERE f.project=%s',(project,))[project]})


def factory(project):
    found=(_seen.get() or {}).get(project)
    if not found:_no(403,'Fábrica fora do contexto')
    return found


def jobs(project):
    """Pessoa → função, só vínculos ativos, na ordem de entrada. Função vazia: participa sem decidir."""
    return factory(project).jobs


def job(project,person):return jobs(project).get(person,'')
def names(project):return list(jobs(project))
def module(project):return factory(project).module
def label(project,person):return factory(project).nomes.get(person,person)


def pick(f,function):
    able=[r for r in f.rows if r['active'] and not r['blocked'] and r['responsibility']==function]
    if not able:_no(409,f'Cadastre uma pessoa com a função {function}')
    lead=[r for r in able if r['lead']] or (able if len(able)==1 else [])
    if not lead:_no(409,f'Há várias pessoas em {function}. Indique quem responde pela função')
    return lead[0]['person']


def holder(project,function):
    """Quem responde pela função em trabalhos automáticos. Com várias pessoas, a escolha é explícita (`lead`)."""
    return pick(factory(project),function)


def responsible(project,function,otherwise):
    """Quem responde pela função; enquanto não houver ninguém nela, responde quem pediu."""
    return holder(project,function) if function in jobs(project).values() else otherwise


def system(c):
    """Todas as fábricas, para rotinas da instância (relógio, cartão público, ambientes). Não abre dado de fábrica."""
    c.execute("SELECT set_config('lab.project','@scheduler',true),set_config('lab.person','@worker',true)")
    return _load(c)


def alone(c):
    """Só há uma pessoa ativa na instância. A contagem não abre dado de ninguém e devolve o contexto em seguida."""
    keys=('lab.project','lab.person');old=[c.execute("SELECT coalesce(current_setting(%s,true),'') v",(k,)).fetchone()['v'] for k in keys];put=lambda v:c.execute('SELECT set_config(%s,%s,true),set_config(%s,%s,true)',tuple(i for p in zip(keys,v) for i in p));put(('@scheduler','@worker'))
    try:return c.execute("SELECT count(*) n FROM people WHERE status='Ativo'").fetchone()['n']==1
    finally:put(old)


def everywhere():
    from catalog import connect,dict_row
    with connect() as db:return system(db.cursor(row_factory=dict_row))


def login(c,wanted):
    """Consulta anterior à fábrica: chave, situação e fábricas ativas. Nada mais sai daqui."""
    rows=c.execute('SELECT * FROM lab_login(%s)',(wanted,)).fetchall()
    if not rows:return None
    return dict(person=rows[0]['person'],status=rows[0]['status'],factories=[dict(project=r['project'],name=r['name']) for r in rows if r['project']])


def owner(c,person):
    found=c.execute('SELECT owner FROM people WHERE person=%s',(person,)).fetchone()
    return bool(found and found['owner'])


# ---------- Cofre por fábrica ----------
def vault_key(project,org):
    f=factory(project)
    path=Path('/run/secrets/library_'+project) if f.vault=='arquivo' else Path('/run/secrets/factory_master')
    if not path.is_file():_no(503,'Cofre indisponível')
    key=path.read_bytes()
    if len(key)!=32:_no(503,'Cofre indisponível')
    return key if f.vault=='arquivo' else hmac.digest(key,f'fabrica/{org}'.encode(),'sha256')


# ---------- Operações internas ----------
def new_key(prefix):return prefix+''.join(secrets.choice(string.ascii_lowercase) for _ in range(11))


def create_factory(c,creator,name,module='Geral',function=None,about='',line='',zone=ZONE):
    """Projeto, organização, módulo inicial, vínculo e acesso de quem criou. Exige administrador ativo; a transação é de quem chama."""
    name=name.strip();module=module.strip()
    if zone not in ZONES:_no(422,'Escolha um fuso da lista')
    if not 2<=len(name)<=80 or not 2<=len(module)<=60 or function not in (None,*FUNCTIONS):_no(422,'Informe nome, módulo e função válidos')
    project=new_key('F')
    c.execute("SELECT set_config('lab.project',%s,true),set_config('lab.person',%s,true)",(project,creator))
    if not c.execute('SELECT lab_instance() ok').fetchone()['ok']:_no(403,'Só um administrador da instância cria fábricas')
    c.execute('INSERT INTO projects VALUES(%s)',(project,))
    c.execute('INSERT INTO modules VALUES(%s,%s)',(project,module))
    from psycopg import errors
    try:c.execute('INSERT INTO factories(project,name,module,creator,manager,about,line,zone) VALUES(%s,%s,%s,%s,%s,%s,%s,%s)',(project,name,module,creator,creator,about,line,zone))
    except errors.UniqueViolation:_no(409,'Já existe fábrica com este nome')
    c.execute('INSERT INTO lab_orgs(project) VALUES(%s)',(project,))
    c.execute('INSERT INTO queue_members(project,person,responsibility,lead) VALUES(%s,%s,%s,%s)',(project,creator,function,bool(function)))
    if function in EDITORIAL:c.execute('INSERT INTO members VALUES(%s,%s,%s)',(project,creator,EDITORIAL[function]))
    enter(c,project,creator)
    org=c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id']
    import structure
    # Quem cria é administrador da instância: o perfil dele já vale aqui, sem outro.
    c.execute('INSERT INTO principals(org,person,roles) VALUES(%s,%s,%s)',(org,creator,[]))
    structure.seed(c,org,project,creator,name)
    return project


def add_person(c,project,name,login=None,email=None,person=None):
    """Cadastra a pessoa na instância. O vínculo é separado (`link`)."""
    person=person or new_key('P')
    from psycopg import errors
    try:c.execute('INSERT INTO people(person,name,login,email) VALUES(%s,%s,%s,%s)',(person,name.strip(),login,email))
    except errors.UniqueViolation:_no(409,'Chave, login ou e-mail já cadastrado')
    except errors.CheckViolation:_no(422,'Dados da pessoa inválidos')
    return person


def link(c,project,person,function=None,roles=None,lead=False,keep=False):
    """Cria, altera ou reativa o vínculo. Ficar como responsável pela função retira a marca de quem a tinha.
    `keep` mantém a sessão aberta: a função nova já vale na próxima chamada."""
    if function not in (None,*FUNCTIONS) or (lead and not function):_no(422,'Função inválida')
    import access
    if lead:c.execute('UPDATE queue_members SET lead=false WHERE project=%s AND responsibility=%s AND lead',(project,function))
    c.execute("""INSERT INTO queue_members(project,person,responsibility,lead) VALUES(%s,%s,%s,%s) ON CONFLICT(project,person)
        DO UPDATE SET responsibility=excluded.responsibility,lead=excluded.lead,active=true,ended=NULL""",(project,person,function,lead))
    if function in EDITORIAL:
        c.execute('INSERT INTO members VALUES(%s,%s,%s) ON CONFLICT(project,person) DO UPDATE SET role=excluded.role',(project,person,EDITORIAL[function]))
    # Sem escolha explícita, quem já tinha perfil continua com ele: mudar a função não muda o acesso.
    c.execute("""INSERT INTO principals(org,person,roles) SELECT org_id,%s,%s FROM lab_orgs WHERE project=%s ON CONFLICT(org,person)
        DO UPDATE SET roles=CASE WHEN %s THEN excluded.roles ELSE principals.roles END,generation=principals.generation+%s""",(person,access.roles_for(function) if roles is None else roles,project,roles is not None,0 if keep else 1))
    refresh(c,project)


def unlink(c,project,person):
    """Encerra o vínculo: a sessão cai, a pessoa deixa de decidir e o histórico continua com a chave dela."""
    done=c.execute('UPDATE queue_members SET active=false,lead=false,ended=now() WHERE project=%s AND person=%s AND active',(project,person)).rowcount
    if not done:_no(404,'Vínculo ativo não encontrado')
    c.execute('UPDATE principals SET generation=generation+1 WHERE person=%s',(person,))
    refresh(c,project)
