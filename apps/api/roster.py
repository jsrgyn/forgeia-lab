import os
"""Scoped logical agents and dispatch records, independent from worker leases."""
from uuid import uuid4,uuid5,NAMESPACE_URL
from typing import Literal
from pydantic import BaseModel,Field,ConfigDict
from psycopg.types.json import Jsonb
from agents import SPECIALTIES
from catalog import require
import access,library

AREA='Pessoas e agentes'
LEVELS=['Executor','Líder','Orquestrador']


class Profile(BaseModel):
    model_config=ConfigDict(extra='forbid',str_strip_whitespace=True,str_max_length=100)
    name:str=Field(pattern=r'^[a-zA-ZÀ-ÿ0-9 -]{2,50}$')
    function:str
    level:Literal['Executor','Líder','Orquestrador']='Executor'
    human:str
    superior:str=''
    shift:str='Integral'
    capacity:int=Field(default=12,ge=1,le=100)
    priority:int=Field(default=1,ge=0,le=10)
    skills:str='Análise local'
    tool:str=''
    limits:str='Sem implantação'
    documents:str='DNA'
    repo:Literal['','fixtures/clientes']=''


def profile(org,project,spec,key):
    git=None
    if spec.repo:
        git=dict(author=spec.name+' <'+key[:8]+'@example.invalid>',bot='bot-'+key[:8],
                 repositories=[spec.repo],permission='leitura local',reference=None)
    return dict(**spec.model_dump(),id=key,scope=project,area=SPECIALTIES[spec.function],
                git=git,status='Inativo',service=None,validated=False)


def activate(r):
    r.update(status='Ativo',service=str(uuid4()),validated=True)
    if r['git']:
        r['git']['reference']=str(uuid4())


def roster(c,org,project):
    records={}
    for name,kind,n in [('João','Programador',10),('Maria','Analista',10),('Rosa','Programador',1),('Caio','Analista',1)]:
        if name=="João" and os.getenv("FORGEIA_FIXTURE_29")=="empty":
            continue
        key=str(uuid5(NAMESPACE_URL,str(org)+name))
        spec=Profile(name=name,function=kind,human='Ana' if project=='Aurora' else 'Bia',
                     repo='fixtures/clientes' if kind=='Programador' else '',priority=n)
        r=profile(org,project,spec,key)
        activate(r)
        r['service']=str(uuid5(NAMESPACE_URL,key+'service'))
        if r['git']:
            r['git']['reference']=str(uuid5(NAMESPACE_URL,key+'read'))
        records[key]=r
    for row in c.execute("SELECT info FROM admin_log WHERE area=%s ORDER BY seq",(AREA,)):
        r=row['info']['item']
        records[r['id']]=r
    return records


def work(c):
    return c.execute("""SELECT id,code,state,audit FROM jobs WHERE state IN
        ('fila','executando','pausado','falhas') ORDER BY id""").fetchall()


def owner(job):
    return next((a['agent'] for a in reversed(job['audit']) if 'agent' in a),None)


def dispatch(c,project,kind):
    org=c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id']
    c.execute('SELECT pg_advisory_xact_lock(hashtext(%s))',(str(org),))
    pool=[r for r in roster(c,org,project).values() if r['function']==kind and r['level']=='Executor']
    if not pool:
        return []
    assigned=[owner(j) for j in work(c)]
    choices=[r for r in pool if r['status']=='Ativo' and r['validated'] and assigned.count(r['id'])<r['capacity']]
    require(choices,409,'Sem executor disponível')
    r=min(choices,key=lambda x:(-x['priority'],assigned.count(x['id']),x['id']))
    if r['tool']:
        library.available(library.items(c),r['tool'])
    return [dict(agent=r['id'],author=r['name'],service=r['service'])]


def manage(c,org,project,actor,cmd,version,log):
    records=roster(c,org,project)
    op,d=cmd.op,cmd.args
    jobs=work(c)
    people=[p for p,j in access.ROLES[project].items() if j in access.SECTOR]
    if op=='list':
        return dict(version=version,records=list(records.values()),people=people,levels=LEVELS,functions=list(SPECIALTIES),
            jobs=[dict(id=j['id'],code=j['code'],state=j['state'],agent=owner(j)) for j in jobs],
            tools=[r for r in library.items(c).values() if r['tab']=='Ferramentas' and r['status']=='Publicado'],
            audit=c.execute('SELECT seq,actor,action,created FROM admin_log WHERE area=%s ORDER BY seq DESC LIMIT 30',(AREA,)).fetchall())
    access.check(c,project,actor,'Gerenciar modelo')
    require(cmd.expected==version,409,'Atualize o cadastro')
    if op=='create':
        spec=Profile.model_validate(d)
        require(spec.function in SPECIALTIES and spec.human in people,422)
        require(not any(r['name'].casefold()==spec.name.casefold() for r in records.values()),409)
        if spec.superior:
            require(spec.superior in records and LEVELS.index(records[spec.superior]['level'])>LEVELS.index(spec.level),422)
        if spec.tool:
            require(library.items(c).get(spec.tool,{}).get('tab')=='Ferramentas')
            library.available(library.items(c),spec.tool)
        r=profile(org,project,spec,str(uuid4()))
    else:
        r=records.get(d['id'])
        require(r,404)
        if op=='validate':
            require(r['status']=='Inativo',409)
            require(not access.row(c,project,r['human'])['blocked'])
            if r['tool']:
                library.available(library.items(c),r['tool'])
            r['validated']=True
        elif op=='activate':
            require(r['validated'] and r['status']!='Ativo',409,'Revalide as permissões')
            require(not access.row(c,project,r['human'])['blocked'])
            if r['tool']:
                library.available(library.items(c),r['tool'])
            activate(r)
        else:
            require(op in ('pause','drain','transfer','disable') and r['status']!='Inativo',409)
            pool=[x for x in records.values() if x['id']!=r['id'] and x['function']==r['function']
                  and x['level']==r['level'] and x['status']=='Ativo']
            require(pool,409,'Último responsável. Cadastre substituto.')
            owned=[j for j in jobs if owner(j)==r['id'] and not (op=='drain' and j['state']=='executando')]
            if owned or op=='transfer':
                dest=records.get(d.get('target'))
                require(dest in pool,409,'Selecione substituto habilitado')
                require(sum(owner(j)==dest['id'] for j in jobs)+len(owned)<=dest['capacity'],409)
                for j in owned:
                    event=dict(agent=dest['id'],author=dest['name'],service=dest['service'],previous=r['id'])
                    c.execute("""UPDATE jobs SET audit=audit||%s,slot=NULL,token=NULL,lease=NULL,
                        attempts=attempts-CASE WHEN state='executando' THEN 1 ELSE 0 END,
                        state=CASE WHEN state='executando' THEN 'fila' ELSE state END
                        WHERE id=%s AND state IN ('fila','executando','pausado','falhas')""",(Jsonb([event]),j['id']))
            r['status']={'pause':'Pausado','drain':'Drenando','disable':'Inativo','transfer':r['status']}[op]
            if op=='disable':
                r.update(service=None,validated=False)
                if r['git']:
                    r['git']['reference']=None
    log(c,org,actor,AREA,op,dict(item=r,target=d.get('target')))
    return {'id':r['id']}
