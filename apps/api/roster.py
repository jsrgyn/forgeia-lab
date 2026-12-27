import os
"""Scoped logical agents and dispatch records, independent from worker leases."""
from uuid import uuid4,uuid5,NAMESPACE_URL
from typing import Literal
from pydantic import BaseModel,Field,ConfigDict
from psycopg.types.json import Jsonb
from agents import SPECIALTIES
from catalog import require
import access,library,listas
from sementes import base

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
    """Agentes que a transação enxerga. Os de exemplo saem do código, então o alcance é aplicado aqui também."""
    records={}
    only=None
    if access.confined(c):only=set(c.execute('SELECT lab_agents() a').fetchone()['a'])
    for name,kind,n,*level in base.AGENTS if project in base.FACTORIES else []:
        if name==base.PROGRAMMER and os.getenv("FORGEIA_FIXTURE_29")=="empty":
            continue
        key=str(uuid5(NAMESPACE_URL,str(org)+name))
        spec=Profile(name=name,function=kind,level=(level or ['Executor'])[0],human=base.AGENT_OWNER[project],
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
    return {k:r for k,r in records.items() if only is None or k in only}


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
        library.serves(library.items(c),r['tool'],r['function'])
    return [dict(agent=r['id'],author=r['name'],service=r['service'])]


# ---------- Tela ----------
STATES=('Ativo','Pausado','Drenando','Inativo')
ORDERS=dict(nome='nome',funcao='funcao',nivel='nivel',setor='setor',situacao='situacao',responsavel='responsavel_nome')
def mark(r,node):
    """Impressão do registro que a pessoa viu. Mudança em outro agente não atrapalha a gravação deste."""
    from catalog import digest
    return digest([r,node or ''])[:20]
def places(c):return {x['agent']:str(x['node']) for x in c.execute('SELECT agent,node FROM agent_nodes')}
def sectors(c):return {str(n['id']):n for n in c.execute('SELECT id,name,kind,archived FROM nodes ORDER BY kind,name,id')}
def named(project,p):return access.people.label(project,p) if p else ''


def listing(c,org,project,args):
    nodes,where=sectors(c),places(c);rows=[]
    for r in roster(c,org,project).values():
        n=nodes.get(where.get(r['id']))
        rows.append(dict(id=r['id'],nome=r['name'],funcao=r['function'],nivel=r['level'],setor=n['name'] if n else 'Fábrica inteira',lugar=where.get(r['id'],''),responsavel=r['human'],responsavel_nome=named(project,r['human']),situacao=r['status'],capacidade=r['capacity']))
    same=lambda k:lambda x,v:x[k]==v
    p=listas.Pedido(args,ORDERS,dict(funcao=tuple(SPECIALTIES),nivel=tuple(LEVELS),situacao=STATES,responsavel=None,lugar=None),'nome')
    out=listas.recorte(p,rows,'id',ORDERS,('nome','funcao','setor'),{k:same(k) for k in ('funcao','nivel','situacao','responsavel','lugar')})
    return dict(out,opcoes=dict(funcao=list(SPECIALTIES),nivel=LEVELS,situacao=list(STATES),responsavel=[dict(id=x,nome=named(project,x)) for x in dict.fromkeys(r['responsavel'] for r in rows)],lugar=[dict(id=k,nome=n['name']) for k,n in nodes.items() if k in set(where.values())]))


def chiefs(c,org,project):
    """Quem pode ser chefia: ativo e acima de executor. O da fábrica inteira vale para todo setor, mesmo fora do alcance de quem cadastra."""
    out={k:r for k,r in roster(c,org,project).items() if r['status']=='Ativo' and r['level']!='Executor'}
    if access.confined(c):
        everyone,where=access.aberta(c,lambda:(roster(c,org,project),places(c)))
        out.update({k:r for k,r in everyone.items() if r['status']=='Ativo' and r['level']!='Executor' and k not in where})
    return out
def options(c,org,project):
    """O que os campos de escolha oferecem. Chefia: só quem está ativo e acima do nível escolhido."""
    return dict(funcoes=[dict(id=k,nome=k,setor=v) for k,v in SPECIALTIES.items()],niveis=LEVELS,pessoas=[dict(id=p,nome=named(project,p),funcao=j) for p,j in access.jobs(project).items() if j in access.SECTOR],
        chefes=[dict(id=r['id'],nome=r['name'],nivel=r['level']) for r in chiefs(c,org,project).values()],
        lugares=[dict(id=k,nome=n['name'],tipo=n['kind']) for k,n in sectors(c).items() if not n['archived'] and n['kind']!='Unidade'],
        ferramentas=[dict(id=x['id'],nome=x['name'],funcoes=x['functions']) for x in library.items(c).values() if x['tab']=='Ferramentas' and x['status']=='Publicado'],repositorios=['fixtures/clientes'] if access.ambiente.trial() else [])


def record(c,org,project,key):
    pool=roster(c,org,project);r=pool.get(key);require(r,404,'Agente indisponível');where=places(c);nodes=sectors(c);n=nodes.get(where.get(key));busy=[j for j in work(c) if owner(j)==key]
    return dict(id=key,versao=mark(r,where.get(key)),nome=r['name'],funcao=r['function'],nivel=r['level'],responsavel=r['human'],responsavel_nome=named(project,r['human']),superior=r['superior'],superior_nome=(pool.get(r['superior']) or chiefs(c,org,project).get(r['superior']) or {}).get('name',''),
        lugar=where.get(key,''),setor=n['name'] if n else '',area=r['area'],turno=r['shift'],capacidade=r['capacity'],prioridade=r['priority'],habilidades=r['skills'],limites=r['limits'],documentos=r['documents'],ferramenta=r['tool'],
        ferramenta_nome=(library.items(c).get(r['tool']) or {}).get('name',''),repositorio=r['repo'],situacao=r['status'],validado=r['validated'],servico=r['service'],git=r['git'],
        equipe=[dict(id=x['id'],nome=x['name'],situacao=x['status']) for x in pool.values() if x['superior']==key][:100],trabalhos=[dict(id=j['id'],codigo=j['code'],estado=j['state']) for j in busy][:100],
        substitutos=[dict(id=x['id'],nome=x['name']) for x in pool.values() if x['id']!=key and x['function']==r['function'] and x['level']==r['level'] and x['status']=='Ativo'])


def locate(c,org,r,node):
    require(c.execute('SELECT 1 FROM nodes WHERE id::text=%s AND NOT archived',(node,)).fetchone(),404,'Lugar indisponível nesta fábrica')
    c.execute('INSERT INTO agent_nodes(org,agent,node) VALUES(%s,%s,%s) ON CONFLICT(org,agent) DO UPDATE SET node=excluded.node',(org,r['id'],node))


def usable(c,project,r):
    """Confere o que o agente precisa para trabalhar: responsável liberado e ferramenta publicada."""
    require(r['human'] in access.jobs(project) and not access.row(c,project,r['human'])['blocked'],409,'O responsável deste agente não está ativo. Escolha outro')
    if r['tool']:library.serves(library.items(c),r['tool'],r['function'])


def described(c,records,spec,people,chiefs,own=''):
    bad={};above={**records,**chiefs}
    if spec.function not in SPECIALTIES:bad['function']='Escolha uma função da lista'
    if spec.human not in people:bad['human']='Escolha uma pessoa ativa com função no processo'
    if spec.superior and not (spec.superior in above and spec.superior!=own and LEVELS.index(above[spec.superior]['level'])>LEVELS.index(spec.level)):bad['superior']='A chefia precisa ser de um nível acima'
    if bad:listas.wrong(**bad)
    if any(r['name'].casefold()==spec.name.casefold() and r['id']!=own for r in records.values()):listas.wrong(name='Já existe um agente com este nome')
    if spec.tool:
        require(library.items(c).get(spec.tool,{}).get('tab')=='Ferramentas');library.serves(library.items(c),spec.tool,spec.function)


def manage(c,org,project,actor,cmd,version,log):
    op,d=cmd.op,dict(cmd.args)
    if op=='lista':return listing(c,org,project,d)
    if op=='opcoes':return options(c,org,project)
    if op=='ver':
        require(set(d)=={'id'},422,'Escolha um agente');return record(c,org,project,str(d['id']))
    records=roster(c,org,project);chave=str(d.pop('chave','') or '');seen=d.pop('versao','')
    before=listas.repetido(c,AREA,actor,chave)
    if before:return before
    jobs=work(c)
    people=[p for p,j in access.jobs(project).items() if j in access.SECTOR]
    if op=='list':
        return dict(version=version,records=list(records.values()),people=people,levels=LEVELS,functions=list(SPECIALTIES),
            jobs=[dict(id=j['id'],code=j['code'],state=j['state'],agent=owner(j)) for j in jobs],
            places={x['agent']:str(x['node']) for x in c.execute('SELECT agent,node FROM agent_nodes')},lugares=[dict(id=str(n['id']),name=n['kind']+' · '+n['name']) for n in c.execute('SELECT id,name,kind FROM nodes WHERE NOT archived ORDER BY kind,name')],
            tools=[r for r in library.items(c).values() if r['tab']=='Ferramentas' and r['status']=='Publicado'],
            audit=c.execute('SELECT seq,actor,action,created FROM admin_log WHERE area=%s ORDER BY seq DESC LIMIT 30',(AREA,)).fetchall())
    access.check(c,project,actor,'Gerenciar modelo')
    # Quem informa a versão do agente, ou a chave de um envio novo, não depende do que mudou no resto da fábrica.
    if seen:require(d.get('id') in records and mark(records[d['id']],places(c).get(d['id']))==seen,409,'Outra pessoa mudou este agente enquanto você editava')
    require(seen or (chave and op=='create') or cmd.expected==version,409,'Atualize o cadastro')
    if op=='create':
        limited=access.confined(c);inside=c.execute('SELECT lab_nodes() n').fetchone()['n'] if limited else []
        node,live=str(d.pop('node','') or ''),d.pop('ativar',False);spec=Profile.model_validate(d);described(c,records,spec,people,chiefs(c,org,project))
        # Quem cuida só de alguns lugares cadastra dentro do primeiro deles; quem cuida só de agentes escolhidos não cria outros.
        require(not limited or inside,403,'Seu alcance é de agentes escolhidos. Peça a um administrador para cadastrar outro')
        require(not limited or not node or node in inside,403,'Este lugar está fora do seu alcance')
        r=profile(org,project,spec,str(uuid4()));node=node or (inside[0] if inside else '')
        if node:locate(c,org,r,node)
        if live:usable(c,project,r);activate(r)
    elif op=='edit':
        r=records.get(d.pop('id',''));require(r,404,'Agente indisponível');node=str(d.pop('node','') or '')
        # Os dados que decidem o trabalho só mudam com o agente parado: quem está ativo continua como foi conferido.
        require(r['status']=='Inativo',409,'Inative o agente para mudar os dados dele');spec=Profile.model_validate(d);described(c,records,spec,people,chiefs(c,org,project),r['id'])
        r=dict(profile(org,project,spec,r['id']),service=None);require(node or not access.confined(c),403,'Só quem cuida da fábrica inteira tira o agente de um setor')
        locate(c,org,r,node) if node else c.execute('DELETE FROM agent_nodes WHERE org=%s AND agent=%s',(org,r['id']))
    elif op=='place':
        r=records.get(d['id']);require(r and set(d)<={'id','node'},404)
        if d.get('node'):
            locate(c,org,r,d['node'])
        else:
            require(not access.confined(c),403,'Só quem cuida da fábrica inteira tira o agente de um setor')
            c.execute('DELETE FROM agent_nodes WHERE org=%s AND agent=%s',(org,r['id']))
        log(c,org,actor,AREA,op,dict(item=r,target=d.get('node')));return {'id':r['id']}
    else:
        r=records.get(d['id'])
        require(r,404)
        if op=='validate':
            require(r['status']=='Inativo',409)
            usable(c,project,r)
            r['validated']=True
        elif op=='activate':
            # `conferir` faz a conferência e a ativação no mesmo passo, como a tela oferece.
            require((r['validated'] or d.get('conferir') is True) and r['status']!='Ativo',409,'Revalide as permissões')
            usable(c,project,r)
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
    log(c,org,actor,AREA,op,dict(item=r,target=d.get('target'),**(dict(values=dict(chave=chave),result=dict(id=r['id'])) if chave else {})))
    return {'id':r['id']}
