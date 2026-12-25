"""Local human seats. Business responsibilities remain independently mandatory."""
import os
import secrets
import hashlib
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


def fingerprint(code):
    return hashlib.sha256(code.encode()).hexdigest()


def issue(c,person):
    code=secrets.token_urlsafe(32)
    require(c.execute("""UPDATE principals SET ticket=%s,deadline=now()+interval '10 minutes'
        WHERE person=%s AND NOT blocked RETURNING person""",(fingerprint(code),person)).fetchone())
    return {'convite':person+'.'+code}


def authenticate(wanted,code,project=None):
    """Identidade da sessão: pessoa, fábrica ativa, geração, função e as fábricas em que ela pode entrar."""
    require(isinstance(wanted,str) and (project is None or isinstance(project,str)))
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        found=people.login(c,wanted)
        require(found and found['status']=='Ativo' and found['factories'])
        person,factories=found['person'],found['factories']
        project=project or factories[0]['project']
        require(project in [f['project'] for f in factories])
        r=row(c,project,person) if ACTIVE else dict(blocked=False,generation=0)
        require(not r['blocked'])
        if code is not None:
            require(c.execute("""UPDATE principals SET ticket=NULL,deadline=NULL
                WHERE person=%s AND ticket=%s AND deadline>clock_timestamp() RETURNING person""",
                (person,fingerprint(code))).fetchone())
        if not ACTIVE:
            context(c,project,person)
        editorial=c.execute('SELECT role FROM members WHERE project=%s AND person=%s',(project,person)).fetchone()
        return dict(person=person,project=project,generation=r['generation'],factories=factories,name=people.label(project,person),factory=people.factory(project).name,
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
        if op=='invite':
            result=issue(c,p)
        else:
            require(op in ('role','block','unblock','revoke'),422)
            if op=='role':
                require(d['role'] in BASE)
                c.execute("UPDATE principals SET roles=%s WHERE person=%s",([d['role']],p))
            if op in ('block','unblock'):
                c.execute("UPDATE principals SET blocked=%s WHERE person=%s",(op=='block',p))
            c.execute("UPDATE principals SET generation=generation+1,ticket=NULL,deadline=NULL WHERE person=%s",(p,))
    require(any({'Acesso','Ler'}<=set(r['effective']) for r in snapshot()),409,'Último administrador')
    log(c,org,actor,AREA,op,d)
    return result


def bootstrap(c,project):
    found=people.system(c).get(project)
    require(found,404,'Fábrica inexistente')
    person=people.pick(found,'Produto')
    account=row(c,project,person)
    require(ADMIN in account['roles'] and not account['blocked'])
    require(not c.execute("SELECT 1 FROM admin_log WHERE area=%s AND action='bootstrap'",(AREA,)).fetchone(),
            409,'Administrador já inicializado')
    c.execute('''INSERT INTO admin_log(org,actor,area,action,info)
        SELECT org_id,%s,%s,'bootstrap','{}' FROM lab_orgs''',(person,AREA))
    return issue(c,person)


if __name__=='__main__':
    import sys
    require(os.getenv("FORGEIA_ENV")!="production")
    require(ACTIVE and os.getenv('FORGEIA_SIMULATION')!='local' and sys.stdout.isatty())
    with connect() as db:
        invitation=bootstrap(db.cursor(row_factory=dict_row),sys.argv[1])
    print(invitation['convite'])
