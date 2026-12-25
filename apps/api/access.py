"""Local human seats. Business responsibilities remain independently mandatory."""
import os
from catalog import require, connect, dict_row
from backlog import context
import people
from people import jobs,job,holder,module,responsible

AREA='Pessoas e acesso'
ACTIVE=os.getenv('FORGEIA_ENSAIO')=='ciclo'
def extras(project):
    return ACTIVE and project not in os.getenv('FORGEIA_DISABLED_PROJECTS','').split(',')


ADMIN='Administrador'
BASE={'Leitor':{'Ler'},'Auditor':{'Exportar','Ver custo'},'Operador':{'Editar','Executar','Usar conexão'},
      'Gestor':{'Editar skill','Gerenciar modelo','Autorizar ferramenta'},
      'Aprovador':{'Aprovar entrega'},ADMIN:{'Acesso','Estrutura'}}
PARENT={'Auditor':'Leitor','Operador':'Leitor','Gestor':'Operador','Aprovador':'Leitor',ADMIN:'Leitor'}
ACTIONS=sorted(set.union(*BASE.values()))
SECTOR={'Produto':'Requisitos','Autoria':'Técnico','Engenharia':'Técnico','QA':'QA','Operações':'Implantação'}


def roles_for(function,admin=False):
    """Perfis iniciais conforme a função. Sem função, só leitura."""
    roles=['Operador','Auditor'] if function else ['Leitor']
    if admin or function=='Produto':
        roles.extend([ADMIN,'Gestor'])
    if function=='Operações':
        roles.append('Aprovador')
    return roles


def seed(c,org,project):
    for person,function in jobs(project).items():
        c.execute("""INSERT INTO principals(org,person,roles) VALUES(%s,%s,%s)
                     ON CONFLICT DO NOTHING""",(org,person,roles_for(function)))


def row(c,project,person):
    function=context(c,project,person)
    org=c.execute("SELECT org_id FROM lab_orgs").fetchone()['org_id']
    c.execute("SELECT pg_advisory_xact_lock(hashtext(%s))",(str(org),))
    r=c.execute("SELECT person,roles,blocked,generation FROM principals WHERE person=%s",(person,)).fetchone()
    require(r)
    return dict(**r,unit='Unidade padrão',sector=SECTOR.get(function,'Sem setor'),project=project)


def effective(c,r,classification='Interna'):
    subjects={r['person']}
    allow=set()
    deny=set()
    for role in r['roles']:
        while role:
            subjects.add(role)
            allow.update(BASE[role])
            role=PARENT.get(role)
    for g in c.execute("SELECT * FROM grants_lab"):
        if (g['subject'] in subjects and g['unit'] in ('*',r['unit'])
                and g['sector'] in ('*',r['sector']) and g['classification'] in ('*',classification)):
            (allow if g['allowed'] else deny).add(g['action'])
    if ADMIN not in subjects:
        deny.add('Acesso')
    if job(r['project'],r['person'])!='Operações':
        deny.add('Aprovar entrega')
    return sorted(allow-deny) if not r['blocked'] else []


def check(c,project,person,action,generation=None):
    if ACTIVE:
        r=row(c,project,person)
        require(generation is None or generation==r['generation'],401,'Sessão revogada')
        require(action in effective(c,r,'Restrita' if action in ('Exportar','Acesso','Aprovar entrega') else 'Interna'))


def entrance(wanted,project=None):
    """Identidade da sessão: pessoa, fábrica ativa, geração, função e as fábricas em que ela pode entrar."""
    require(isinstance(wanted,str) and (project is None or isinstance(project,str)))
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        found=people.login(c,wanted)
        require(found and found['status']=='Ativo')
        person,factories=found['person'],found['factories']
        c.execute("SELECT set_config('lab.person',%s,true)",(person,))
        own=c.execute('SELECT name,login,owner FROM people WHERE person=%s',(person,)).fetchone()
        if not factories:
            # Sem fábrica, só o dono entra: ele cria a primeira.
            require(own['owner'] and project is None,403,'Seu usuário ainda não participa de nenhuma fábrica. Peça a um administrador')
            return dict(person=person,project=None,generation=0,factories=[],name=own['name'],owner=True,factory='',job='',module='',editorial='')
        project=project or factories[0]['project']
        require(project in [f['project'] for f in factories])
        r=row(c,project,person) if ACTIVE else dict(blocked=False,generation=0)
        require(not r['blocked'])
        if not ACTIVE:
            context(c,project,person)
        editorial=c.execute('SELECT role FROM members WHERE project=%s AND person=%s',(project,person)).fetchone()
        return dict(person=person,project=project,generation=r['generation'],factories=factories,name=people.label(project,person),owner=own['owner'],factory=people.factory(project).name,
                    job=job(project,person),module=module(project),editorial=editorial['role'] if editorial else '')


def manage(c,org,project,actor,cmd,version,log):
    check(c,project,actor,'Acesso')
    everyone=list(jobs(project))
    def snapshot():
        result=[]
        for p in everyone:
            r=row(c,project,p)
            r['effective']=[a for a in effective(c,r) if a not in ('Exportar','Acesso','Aprovar entrega')]
            r['effective']+=[a for a in effective(c,r,'Restrita') if a in ('Exportar','Acesso','Aprovar entrega')]
            result.append(r)
        return result
    if cmd.op=='list':
        return dict(accounts=snapshot(),people=everyone,roles=list(BASE),parents=PARENT,actions=ACTIONS,
                    rules=c.execute('SELECT * FROM grants_lab ORDER BY subject,action').fetchall(),
                    version=version,audit=c.execute("SELECT * FROM admin_log WHERE area=%s ORDER BY seq DESC LIMIT 30",(AREA,)).fetchall())
    require(cmd.expected==version,409,'Atualize o módulo')
    d=cmd.args
    p=d.get('subject')
    op=cmd.op
    result={}
    require(p!=actor)
    if op=='rule':
        require(set(d)=={'subject','action','unit','sector','classification','effect'},422)
        require(p in everyone or p in BASE)
        require(d['unit'] in ('*','Unidade padrão') and d['sector'] in ['*',*SECTOR.values()])
        require(d['classification'] in ('*','Interna','Restrita') and d['effect'] in ('Permitir','Negar'))
        require(d['action'] in ACTIONS and d['action']!='Acesso')
        c.execute("""INSERT INTO grants_lab VALUES(%s,%s,%s,%s,%s,%s,%s)
            ON CONFLICT(org,subject,action,unit,sector,classification) DO UPDATE SET allowed=excluded.allowed""",
            (org,p,d['action'],d['unit'],d['sector'],d['classification'],d['effect']=='Permitir'))
    else:
        require(p in everyone and set(d)==({'subject','role'} if op=='role' else {'subject'}))
        require(op in ('role','block','unblock','revoke'),422)
        require(op in ('unblock','revoke') or not people.owner(c,p),409,'O dono da instância não pode ser bloqueado nem rebaixado')
        if op=='role':
            require(d['role'] in BASE)
            c.execute("UPDATE principals SET roles=%s WHERE person=%s",([d['role']],p))
        if op in ('block','unblock'):
            c.execute("UPDATE principals SET blocked=%s WHERE person=%s",(op=='block',p))
        c.execute("UPDATE principals SET generation=generation+1 WHERE person=%s",(p,))
    require(any({'Acesso','Ler'}<=set(r['effective']) for r in snapshot()),409,'Último administrador')
    log(c,org,actor,AREA,op,d)
    return result
