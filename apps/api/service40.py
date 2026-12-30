"""Versioned external API. All grants are local, revocable and limited to the issuer."""
from typing import Literal
from collections import deque
from contextlib import contextmanager
from threading import RLock
from functools import wraps
import os,re,secrets,time
from fastapi import APIRouter, Request, HTTPException
from pydantic import BaseModel,Field
from graphql import build_schema, parse, validate, execute_sync
from graphql.language import FieldNode,OperationDefinitionNode
from graphql.error import GraphQLError
from catalog import require,connect,dict_row,digest
import access,admin,backlog,library,matriz,skills,roster,connectors,designer
from operations33 import allowed
import ambiente

AREA='Clientes da API'
router=APIRouter(prefix='/api/v1')
ENV=os.getenv('FORGEIA_ENV','')
AUD='forgeia-v1'
MCP='forgeia-mcp'
ISS='forgeia-'+ENV
tokens={}
lock=RLock()


def synchronized(function):
    @wraps(function)
    def guarded(*args,**kwargs):
        with lock:
            return function(*args,**kwargs)
    return guarded


scopes={'kit-run':'Executar','logs':'Exportar','read':'Ler','sectors':'Estrutura','agents':'Gerenciar modelo','skills':'Editar skill','tasks':'Editar','propose':'Editar','teams-run':'Executar','flows-run':'Executar'}
# Recurso da matriz que cada escopo ou tipo abre. A leitura depende do tipo pedido.
places={'kit-run':'ferramentas','logs':'registros','sectors':'estrutura','agents':'agentes','skills':'conhecimento','tasks':'demandas','propose':'ferramentas','teams-run':'agentes','flows-run':'agentes'}
reads={**{k:'estrutura' for k in 'organizations sectors teams supervisors'.split()},**{k:'agentes' for k in 'agents leaders orchestrators kits permissions approved_personas approved_kits'.split()},
    **{k:'demandas' for k in 'tasks activities queues metrics processes'.split()},**{k:'conhecimento' for k in 'skills documents instructions dna rules contracts'.split()},**{k:'ferramentas' for k in 'manifests connections proposals'.split()}}
kinds='organizations sectors teams agents leaders supervisors orchestrators tasks activities queues processes skills documents instructions dna rules manifests contracts connections metrics proposals kits permissions'.split()


@synchronized
def clients(c,org,project,actor,cmd,version,log):
    ambiente.gate(AREA)
    account=access.row(c,project,actor)
    permitted=[k for k,v in scopes.items() if v in access.effective(c,account,'Restrita' if k=='logs' else 'Interna',places.get(k)) or k=='read' and any('Ler' in access.effective(c,account,resource=r) for r in set(reads.values()))
               and (k!='tasks' or access.jobs(project)[actor]=='Autoria')]
    now=time.time()
    for k,x in list(tokens.items()):
        if x['exp']<=now:tokens.pop(k,None)
    own={k:v for k,v in tokens.items() if v['actor']==actor and v['org']==str(org)}
    if cmd.op=='list':
        rows=[{k:x[k] for k in ('client','name','scopes','exp','aud')} for x in own.values()]
        proposals=c.execute("SELECT seq,info->'proposal' proposal FROM admin_log WHERE area=%s AND action='propose' ORDER BY seq DESC LIMIT 500",(AREA,)).fetchall()
        return dict(version=version,records=rows,scopes=permitted,proposals=proposals,
            audit=c.execute('SELECT seq,actor,action,created FROM admin_log WHERE area=%s AND actor=%s ORDER BY seq DESC LIMIT 30',(AREA,actor)).fetchall())
    require(version==cmd.expected,409)
    d=cmd.args
    if cmd.op=='revoke':
        key=next((k for k,x in own.items() if x['client']==d['client']),None)
        require(key,404)
        tokens.pop(key,None)
        log(c,org,actor,AREA,'revoke',dict(client=d['client']))
        return {}
    require(cmd.op=='issue' and len(tokens)<256 and len(own)<12,429)
    require(re.fullmatch('[a-z][a-z0-9-]{1,32}',d['name']) and type(d['ttl']) is int and 1<=d['ttl']<=600,422)
    require(isinstance(d['scopes'],list) and d['scopes'] and set(d['scopes'])<=set(permitted))
    aud=d.get('aud',AUD)
    require(aud==AUD or (aud==MCP and 'read' in d['scopes'] and set(d['scopes'])<={'read','propose','logs','kit-run','teams-run','flows-run'}))
    raw=secrets.token_urlsafe(40)
    grant=dict(client=secrets.token_hex(12),name=d['name'],scopes=d['scopes'],exp=now+d['ttl'],
        actor=actor,generation=account['generation'],org=str(org),project=project,env=ENV,
        iss=ISS,aud=aud)
    log(c,org,actor,AREA,'issue',grant)
    if d.get('receiver')=='demo78':
        ambiente.only_trial()
        require('kit-run' in d['scopes'],403)
        # Somente para o receptor de demonstração em loopback. Nunca persistido no diário.
        grant['callback']=secrets.token_hex(32)
    tokens[digest(raw)]=dict(**grant,traffic=deque())
    return dict(bearer=raw,client=grant['client'],expires=grant['exp'],**({'callback':grant['callback']} if 'callback' in grant else {}))


@synchronized
def grant_for(request,project,scope,audience=AUD):
    h=request.headers.get('authorization','')
    grant=tokens.get(digest(h[7:])) if h.startswith('Bearer ') else None
    require(grant and grant['exp']>time.time() and grant['iss']==ISS and grant['aud']==audience
            and grant['env']==ENV,401,'Credencial ausente ou vencida')
    require(grant['project']==project and scope in grant['scopes'])
    require(allowed(grant['traffic'],90),429,'Limite por cliente')
    return grant


@contextmanager
def session(request,project,scope,audience=AUD,kind=None):
    g=grant_for(request,project,scope,audience)
    resource=places.get(scope) or reads.get(kind)
    with connect() as db,matriz.using(resource):
        c=db.cursor(row_factory=dict_row)
        # A credencial nunca passa do que a pessoa pode hoje: perfil e alcance são conferidos a cada chamada.
        if resource:access.gate(c,project,g['actor'],resource,scope not in ('read','logs'),scope=='logs',g['generation'])
        access.check(c,project,g['actor'],scopes[scope],g['generation'])
        org=c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id']
        require(str(org)==g['org'] and access.extras(project))
        require(g['exp']>time.time() and g is tokens.get(digest(request.headers['authorization'][7:])),401)
        version=access.version(c)
        # REST, GraphQL, kits e MCP passam por aqui. Leitura continua; escrita para junto com o setor.
        if scope not in ('read','logs'):
            import gov116
            gov116.stop(c,project,g['actor'])
        yield c,org,g,version


def query(request,project,kind,q='',cursor='',limit=20):
    require(kind in kinds and 1<=limit<=50 and len(q)<=80 and len(cursor)<=128,422)
    with session(request,project,'read',kind=kind) as (c,org,g,version):
        return page(c,org,project,g,version,kind,q,cursor,limit)


def page(c,org,project,g,version,kind,q='',cursor='',limit=20,target=None):
    actor=g['actor']
    result=[]
    def row(key,label,state=''):
        if target is None or target==str(key):
            result.append(dict(id=str(key),label=str(label),state=str(state)))
    if kind=='organizations':row(org,project)
    elif kind in ('sectors','teams'):
        for x in c.execute('SELECT id,name FROM nodes WHERE NOT archived AND kind=%s',('Setor' if kind=='sectors' else 'Equipe',)):row(x['id'],x['name'])
    elif kind in ('agents','leaders','orchestrators'):
        for x in roster.roster(c,org,project).values():
            if kind=='agents' or x['level']==('Líder' if kind=='leaders' else 'Orquestrador'):
                row(x['id'],x['label'],x['status'])
    elif kind=='supervisors':
        for x in c.execute('SELECT id,owner_name FROM nodes WHERE NOT archived'):row(x['id'],x['owner_name'])
    elif kind=='tasks':
        for code,events in backlog.history(c).items():
            x=events[-1];row(code,x['content']['problema'],x['state'])
    elif kind in ('activities','queues'):
        for x in c.execute('SELECT id,specialty,state FROM jobs'):
            if kind=='activities' or x['state']=='fila':row(x['id'],x['specialty'],x['state'])
    elif kind in ('skills','instructions','processes'):
        area=designer.AREA if kind=='processes' else skills.AREA
        records=admin.manage(c,project,actor,admin.Operation(area=area))['records']
        for x in records:
            if 'done' not in x and (kind!='instructions' or x['status']=='Ativa'):
                row(x['id'],x['instructions'] if kind=='instructions' else x['name'],x['status'])
    elif kind in ('documents','dna'):
        require(c.execute('SELECT 1 FROM members WHERE project=%s AND person=%s',(project,actor)).fetchone())
        for x in c.execute("""SELECT id,data FROM ledger d WHERE kind='document' AND EXISTS
            (SELECT FROM ledger a WHERE a.kind='approval' AND (a.data->>'document')::bigint=d.id)"""):
            row(x['id'],x['data']['key'],x['data']['version'])
    elif kind in ('rules','contracts'):
        for x in library.items(c).values():
            if x['tab']==('Regras' if kind=='rules' else 'Capacidades'):row(x['id'],x['name'],x['status'])
    elif kind in ('connections','manifests'):
        access.check(c,project,actor,'Usar conexão')
        for alias,x in connectors.records(c).items():
            if access.row(c,project,actor)['sector']==x['sector']:
                row(alias,alias if kind=='connections' else x['definition']['name'],x['definition']['version'])
    elif kind in ('approved_personas','approved_kits'):
        import kits57
        st=kits57.state(c,project)
        if st['enabled']:
            for x in st['items'][kind[9:-1]].values():
                if x['status']=='Ativo':row(x['id'],x['name'],x['status'])
    elif kind in ('kits','permissions'):
        import kits57
        st=kits57.state(c,project)
        if kind=='kits':
            for x in st['items']['kit'].values():row(x['id'],x['name'],x['status'])
        else:
            agents=roster.roster(c,org,project)
            for k in agents:
                e=kits57.effective(st,k,agents)
                for t,n in zip(e['tools'],e['tool_names']):row(k+':'+t,e['agent_name']+' · '+n,'permitido')
    elif kind=='metrics':
        for x in c.execute('SELECT state,count(*) n FROM jobs GROUP BY state'):row(x['state'],x['state'],x['n'])
    else:
        for x in c.execute("SELECT seq,info FROM admin_log WHERE actor=%s AND area=%s AND action='propose'",(actor,AREA)):
            row(x['info']['result']['id'],x['info']['proposal']['name'],'Pendente')
    rows=sorted([x for x in result if x['id']>cursor and q.casefold() in x['label'].casefold()],key=lambda x:x['id'])
    return dict(items=rows[:limit],cursor=rows[limit-1]['id'] if len(rows)>limit else '',version=version)


class Change(BaseModel,extra='forbid'):
    kind:str=Field(max_length=32)
    name:str=Field(min_length=2,max_length=48)
    key:str=Field(pattern='^[a-zA-Z0-9_-]{8,60}$')
    expected:int=Field(ge=0)
    parent:str=Field(default='',max_length=64)
    action:str='create'


def change(request,project,cmd):
    kind=cmd.kind
    require(kind in kinds and cmd.action in ('create','deactivate'),422)
    scope=kind if cmd.action=='create' and kind in ('sectors','agents','tasks','skills') else 'propose'
    with session(request,project,scope) as (c,org,g,version):
        actor=g['actor']
        key=digest([g['client'],cmd.key])
        signature=digest(cmd.model_dump())
        previous=c.execute("SELECT info FROM admin_log WHERE area=%s AND info->>'request'=%s",(AREA,key)).fetchone()
        if previous:
            require(previous['info']['hash']==signature,409)
            return previous['info']['result']
        require(version==cmd.expected,409,'Revisão desatualizada')
        name=cmd.name.strip()
        require(len(name)>=2,422)
        def manage(area,op,**d):
            return admin.manage(c,project,actor,admin.Operation(area=area,op=op,args=d,expected=version))['id']
        state='Criado'
        if scope=='sectors':
            parent=cmd.parent or str(c.execute("SELECT id FROM nodes WHERE seed='default'").fetchone()['id'])
            key_id=manage('Estrutura','create',kind='Setor',name=name,parent=parent,owner=actor)
        elif scope=='agents':
            key_id=manage(roster.AREA,'create',name=name,function='Analista',human=actor,**roster.home(c,org,project))
            state='Rascunho'
        elif scope=='skills':
            key_id=manage(skills.AREA,'draft',name=name,purpose=name,examples='Exemplo local',instructions='Solicite evidência de aceite',
                variables='demanda',sources='DNA',contracts='Texto',tests='Revisão humana',scope='Organização',target=project)
            state='Rascunho'
        elif scope=='tasks':
            require(re.fullmatch('D[0-9]{2,6}',cmd.parent),422,'Informe código da tarefa em parent')
            event=backlog.execute(c,project,actor,backlog.Command(action='Cadastrar',code=cmd.parent,key=key,
                reason='Cliente de serviço',evidence='Solicitação via API',content=backlog.Ticket(problema=name,
                objetivo=name,perfis='Operador',fluxo='Triagem',regras='',referencias='DNA',prioridade='Média',responsavel=actor)))
            key_id=event['code'];state=event['state']
        else:
            if cmd.action=='deactivate':
                require('read' in g['scopes'])
                access.check(c,project,actor,'Ler')
                require(cmd.parent and page(c,org,project,g,version,kind,target=cmd.parent)['items'],404)
            else:
                require(not cmd.parent,422)
            key_id=secrets.token_hex(12);state='Pendente'
        result=dict(id=key_id,label=name,state=state)
        info=dict(request=key,hash=signature,result=result,client=g['client'])
        if scope=='propose':info['proposal']=dict(name=name,kind=kind,action=cmd.action,target=cmd.parent)
        admin.log(c,org,actor,AREA,'propose' if scope=='propose' else 'create',info)
        return result


@router.get('/{project}/capabilities')
def capabilities(project:str,request:Request):
    with session(request,project,'read') as (_,__,g,version):
        return dict(resources=kinds,scopes=g['scopes'],version=version,limit=50)


@router.get('/{project}/resources/{kind}')
def resources(project:str,kind:str,request:Request,q:str='',cursor:str='',limit:int=20):
    return query(request,project,kind,q,cursor,limit)


@router.post('/{project}/changes')
def submit(project:str,cmd:Change,request:Request):
    return change(request,project,cmd)


class TeamRun(BaseModel,extra='forbid'):
    key:str=Field(pattern='^[a-zA-Z0-9_-]{8,64}$')
    inputs:dict[str,str|int|float|bool|None]=Field(default={},max_length=20)
    deadline:str=Field(default='',max_length=40)
    priority:Literal['Alta','Média','Baixa']='Média'


def _equipe(c,org,project,g):
    import evo,partidas
    return evo.Ctx(c,org,project,g['actor'],partidas.AREA,{},0,admin.log),partidas


def comeca_equipe(c,org,project,g,team,cmd):
    x,partidas=_equipe(c,org,project,g)
    found=[e for e in x.items('equipe','Equipes de agentes').values() if team in (e['id'],e['nome']) and e['estado']!='Encerrada']
    require(len(found)==1,404,'Equipe não encontrada')
    run,new=partidas.inicia(x,found[0],cmd.inputs,dict(de='api',cliente=g['name'],externo=True),'api|'+digest([g['actor'],g['name'],cmd.key]),vez=partidas.vez(x.of(partidas.AREA,dict(prazo=cmd.deadline,prioridade=cmd.priority))))
    if new:admin.log(c,org,g['actor'],AREA,'team-run',dict(client=g['client'],equipe=found[0]['nome'],partida=run['code']))
    return dict(run=run['code'],state=run['estado'],created=new)


@router.post('/{project}/teams/{team}/runs',description='Começa uma equipe ativa. Escopo teams-run. Chave idempotente por cliente. O conteúdo recebido é tratado como dado externo.')
def team_run(project:str,team:str,cmd:TeamRun,request:Request):
    with session(request,project,'teams-run') as (c,org,g,_):
        return comeca_equipe(c,org,project,g,team,cmd)


def ve_partida(c,org,project,g,code):
    x,partidas=_equipe(c,org,project,g)
    run=c.execute('SELECT * FROM team_runs WHERE code=%s AND requested_by=%s',(code[:40],g['actor'])).fetchone();require(run,404,'Partida não encontrada')
    return dict(run=run['code'],state=run['estado'],reason=run['motivo'],tasks=[dict(name=t['spec']['nome'],state=t['estado'],
        output=t['entrega']['conteudo'] if t['entrega'] and t['estado']=='Concluída' else None,simulated=bool(t['entrega'] and t['entrega']['simulado'])) for t in partidas.tarefas(x,run['id'])])


@router.get('/{project}/runs/{code}',description='Situação e entregas de uma partida começada por quem emitiu a credencial. Escopo teams-run.')
def team_state(project:str,code:str,request:Request):
    with session(request,project,'teams-run') as (c,org,g,_):
        return ve_partida(c,org,project,g,code)


class Work(BaseModel,extra='forbid'):
    key:str=Field(pattern='^[a-zA-Z0-9_-]{8,64}$')
    title:str=Field(min_length=3,max_length=200)
    text:str=Field(min_length=3,max_length=20000)


@router.post('/{project}/work',description='Entrega um pedido à triagem dos setores. Escopo teams-run. Chave idempotente por cliente. O conteúdo recebido é tratado como dado externo.')
def work_new(project:str,cmd:Work,request:Request):
    with session(request,project,'teams-run') as (c,org,g,_):
        import evo,percurso
        x=evo.Ctx(c,org,project,g['actor'],percurso.AREA,{},0,admin.log);w,new=percurso.chega(x,'api',cmd.title,cmd.text,digest([g['actor'],g['name'],cmd.key]),cliente=g['name'])
        require(new or (q:=percurso.pedido(x,w))['texto']==cmd.text.strip() and (q.get('assunto') or w['titulo'])==cmd.title.strip()[:200],409,'Esta chave já foi usada com outro pedido')
        if new:admin.log(c,org,g['actor'],AREA,'work',dict(client=g['client'],trabalho=w['code']))
        return dict(work=w['code'],state=w['estado'],created=new)


@router.get('/{project}/work/{code}',description='Situação de um pedido entregue por quem emitiu a credencial. Escopo teams-run.')
def work_state(project:str,code:str,request:Request):
    with session(request,project,'teams-run') as (c,org,g,_):
        import evo,percurso
        x=evo.Ctx(c,org,project,g['actor'],percurso.AREA,{},0,admin.log);w=c.execute('SELECT * FROM sector_works WHERE code=%s AND requested_by=%s',(code[:40],g['actor'])).fetchone();require(w,404,'Trabalho não encontrado');T=percurso.trechos(x,w['id'])
        return dict(work=w['code'],state=w['estado'],reason=w['info'].get('motivo',''),sectors=[dict(name=percurso.nome(x,t['setor']),state=t['estado'],due=t['prazo'].isoformat() if t['prazo'] else None) for t in T],output=T[-1]['entrega']['texto'] if w['estado']=='Concluído' and T and T[-1]['entrega'] else None)


def _fluxos(c,org,project,g):
    import evo,fluxos
    return evo.Ctx(c,org,project,g['actor'],fluxos.AREA,{},0,admin.log),fluxos


def comeca_fluxo(c,org,project,g,flow,cmd):
    x,fluxos=_fluxos(c,org,project,g)
    found=[f for f in fluxos.fluxos(x).values() if flow in (f['id'],f['nome']) and f['estado']!='Encerrado']
    require(len(found)==1,404,'Fluxo não encontrado')
    require('api' in fluxos.inicio(fluxos.corridas.valida(found[0])['spec']).get('gatilhos',[]),409,'Este fluxo não começa pela API')
    run,new=fluxos.corridas.inicia(x,found[0],cmd.inputs,dict(de='api',cliente=g['name'],externo=True),'api|'+digest([g['actor'],g['name'],cmd.key]))
    if new:admin.log(c,org,g['actor'],AREA,'flow-run',dict(client=g['client'],fluxo=found[0]['nome'],corrida=run['code']))
    return dict(run=run['code'],state=run['estado'],created=new)


@router.post('/{project}/flows/{flow}/runs',description='Começa um fluxo em uso que aceita a API. Escopo flows-run. Chave idempotente por cliente. O conteúdo recebido é tratado como dado externo.')
def flow_run(project:str,flow:str,cmd:TeamRun,request:Request):
    with session(request,project,'flows-run') as (c,org,g,_):
        return comeca_fluxo(c,org,project,g,flow,cmd)


def ve_corrida(c,org,project,g,code):
    x,fluxos=_fluxos(c,org,project,g)
    run=c.execute('SELECT * FROM flow_runs WHERE code=%s AND requested_by=%s',(code[:40],g['actor'])).fetchone();require(run,404,'Corrida não encontrada')
    names=fluxos.corridas.nos(run)
    return dict(run=run['code'],state=run['estado'],reason=run['motivo'],data={k:v['valor'] for k,v in run['dados'].items()},steps=[dict(id=s['no'],name=names[s['no']]['nome'],state=s['estado'],route=s['rota']) for s in fluxos.corridas.etapas(x,run['id'])])


@router.get('/{project}/flow-runs/{code}',description='Situação e caminho de uma corrida começada por quem emitiu a credencial. Escopo flows-run.')
def flow_state(project:str,code:str,request:Request):
    with session(request,project,'flows-run') as (c,org,g,_):
        return ve_corrida(c,org,project,g,code)


def pode_comecar(c,org,project,g,tipo,cursor='',limit=20):
    """Equipes em uso e fluxos em uso que aceitam a API, com o que cada um pede para começar."""
    require(1<=limit<=40 and len(cursor)<=80,422)
    if tipo=='equipe':
        x,_=_equipe(c,org,project,g);rows=[dict(id=e['id'],name=e['nome'],inputs=[dict(name=i['nome'],type=i.get('tipo','texto'),description=i.get('descricao','')) for i in e['ativo']['spec'].get('entradas',[])]) for e in x.items('equipe','Equipes de agentes').values() if e['estado']=='Ativa' and e.get('ativo')]
    else:
        x,fluxos=_fluxos(c,org,project,g);rows=[]
        for f in fluxos.fluxos(x).values():
            if f['estado']!='Em uso' or not f.get('ativo'):continue
            spec=fluxos.corridas.valida(f)['spec']
            if 'api' in fluxos.inicio(spec).get('gatilhos',[]):rows.append(dict(id=f['id'],name=f['nome'],inputs=[dict(name=i['nome'],type=i.get('tipo','texto'),description=i.get('descricao','')) for i in spec.get('campos',[]) if i.get('entrada')]))
    rows=sorted((r for r in rows if r['id']>cursor),key=lambda r:r['id'])
    return dict(items=rows[:limit],cursor=rows[limit-1]['id'] if len(rows)>limit else '')


class Event(BaseModel,extra='forbid'):
    name:str=Field(pattern='^[A-Za-zÀ-ÿ0-9 ._-]{1,60}$')
    key:str=Field(pattern='^[a-zA-Z0-9_-]{8,64}$')
    subject:str=Field(default='',max_length=120)
    data:dict[str,str|int|float|bool|None]=Field(default={},max_length=20)


@router.post('/{project}/events',description='Avisa um acontecimento. Solta quem espera por ele e começa os fluxos que nascem dele. Escopo flows-run. Chave idempotente por cliente.')
def flow_event(project:str,cmd:Event,request:Request):
    with session(request,project,'flows-run') as (c,org,g,_):
        x,fluxos=_fluxos(c,org,project,g);key=digest([g['actor'],g['name'],cmd.key]);sign=digest(cmd.model_dump())
        old=c.execute("SELECT info FROM admin_log WHERE area=%s AND action='flow-event' AND info->>'request'=%s",(AREA,key)).fetchone()
        if old:require(old['info']['hash']==sign,409,'Esta chave já foi usada com outros dados');return dict(old['info']['result'],created=False)
        r=fluxos.recebe(x,cmd.name,cmd.subject,cmd.data);result=dict(event=r['evento'],started=r['comecaram'])
        admin.log(c,org,g['actor'],AREA,'flow-event',dict(client=g['client'],request=key,hash=sign,result=result));return dict(result,created=True)


schema=build_schema("""
type Resource { id: ID!, label: String!, state: String! }
type Page { items: [Resource!]!, cursor: String!, version: Int! }
type Query { resources(kind: String!, q: String="", cursor: String="", limit:Int=20): Page! }
input Change { kind: String!, name:String!, key:String!, expected:Int!, parent:String="", action:String="create" }
type KitResult { trace:String!, accepted:Boolean!, event:String!, receipt:Int!, version:String! }
type Mutation { runKit(key:String!,text:String!):KitResult! change(input: Change!):Resource! }
""")
schema.query_type.fields['resources'].resolve=lambda _,info,**args:query(*info.context,**args)
schema.mutation_type.fields['change'].resolve=lambda _,info,input:change(*info.context,Change.model_validate(input))


class Graph(BaseModel,extra='forbid'):
    query:str=Field(max_length=4096)
    variables:dict={}


@router.post('/{project}/graphql')
def graph(project:str,body:Graph,request:Request):
    try:
        doc=parse(body.query,max_tokens=200)
        require(len(doc.definitions)==1 and isinstance(doc.definitions[0],OperationDefinitionNode),422)
        def complexity(selection,depth=1):
            require(depth<=3,422)
            total=0
            for f in selection.selections:
                require(isinstance(f,FieldNode) and not f.name.value.startswith('__'),422)
                total+=1+(complexity(f.selection_set,depth+1) if f.selection_set else 0)
            return total
        root=doc.definitions[0].selection_set
        require(len(root.selections)==1 and complexity(root)<=12 and not validate(schema,doc),422)
        value=execute_sync(schema,doc,context_value=(request,project),variable_values=body.variables)
        if value.errors:
            error=value.errors[0].original_error
            if isinstance(error,HTTPException):raise error
            raise HTTPException(422,'Operação inválida')
        return dict(data=value.data)
    except (GraphQLError,RecursionError):
        raise HTTPException(422,'Consulta inválida')


class KitRun(BaseModel,extra='forbid'):
    key:str=Field(pattern='^[a-zA-Z0-9_-]{8,64}$')
    text:str=Field(min_length=1,max_length=400)


def run_kit(request,project,key,text):
    import interop78,uuid
    with session(request,project,'kit-run') as (c,org,g,_):
        return interop78.execute(c,org,project,g,key,text,uuid.uuid4().hex)


@router.post('/{project}/kit-run',description='Marketing v1.0.0 · escopo kit-run. Chave idempotente por cliente. Depreciação anunciada antes da retirada.')
def kit_run(project:str,cmd:KitRun,request:Request):
    from fastapi.responses import JSONResponse
    value=run_kit(request,project,cmd.key,cmd.text)
    return JSONResponse(value,headers={'X-Request-ID':value['trace']})


schema.mutation_type.fields['runKit'].resolve=lambda _,info,key,text:run_kit(*info.context,key,text)


@router.get('/asyncapi.json')
def events78():
    return dict(asyncapi='3.0.0',info=dict(title='ForgeIA · tarefas de kits',version='1.0.0'),
        channels={'kit':dict(address='lab.forgeia.kit.v1',messages={'result':dict(name='KitResult',
        headers=dict(type='object',required=['webhook-id','webhook-timestamp','webhook-signature']),
        payload=dict(type='object',required=['id','type','correlation','data']))})},
        operations={'result':dict(action='send',channel={'$ref':'#/channels/kit'})})
