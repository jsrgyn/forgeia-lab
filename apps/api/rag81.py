"""Local retrieval for a single organization, environment, project and assigned agent."""
import json, time, uuid
from datetime import date
from typing import Literal
from psycopg.types.json import Jsonb
from pydantic import BaseModel,Field,ConfigDict
from fastapi import HTTPException
import access,backlog,gateway61,listas,model_profiles,roster
from catalog import connect,dict_row,digest,require
from retrieval81 import FORMATS,CATEGORIES,LocalTerms,clean,extract,index,terms
import ambiente

AREA='Conhecimento · RAG'
ENV=gateway61.ENV
SCOPES=['Global','Organização','Fábrica','Setor','Projeto','Módulo','Agente']
SAMPLE='O prazo de revisão das mudas é de quarenta dias.'
MODES=['Textual','Vetorial','Híbrida']


class Settings(BaseModel):
    model_config=ConfigDict(extra='forbid')
    alias:str=Field(pattern='^[a-z][a-z0-9-]{2,39}$')
    name:str=Field(min_length=2,max_length=75)
    description:str=Field(default='',max_length=200)
    agent:str=''
    # Restrita: só o responsável pela base e quem responde pelo agente consultam. É assim que as bases antigas valem.
    sensitivity:Literal['Interna','Restrita']='Restrita'
    owner:str=''
    scope:str='Agente'
    collection:str=Field(default='Manuais',min_length=1,max_length=64)
    dimension:Literal[128,256,512]=256
    size:int=Field(default=450,ge=120,le=2000)
    overlap:int=Field(default=40,ge=0,le=200)
    limit:int=Field(default=5,ge=1,le=12)
    minimum:float=Field(default=.18,ge=0,le=1)
    context:int=Field(default=2000,ge=200,le=8000)
    retention:int=Field(default=30,ge=1,le=365)
    rerank:bool=True
    default:bool=False
    mode:Literal['Textual','Vetorial','Híbrida']='Híbrida'


def agents(c,org,project):
    pool={k:r for k,r in roster.roster(c,org,project).items() if r['status']=='Ativo' and r['validated']}
    # Setor do agente e tudo o que fica acima dele: a base ligada ao setor vale para quem trabalha ali dentro.
    where={x['agent']:str(x['node']) for x in c.execute('SELECT agent,node FROM agent_nodes')};up={str(n['id']):str(n['parent'] or '') for n in c.execute('SELECT id,parent FROM nodes')}
    for k,r in pool.items():
        chain=[];n=where.get(k,'')
        while n and n not in chain:chain.append(n);n=up.get(n,'')
        pool[k]=dict(r,places=chain)
    return pool


def states(c,org,project):
    return {r['alias']:r['state'] for r in c.execute(
        'SELECT alias,state FROM rag81 WHERE org=%s AND project=%s AND env=%s',(org,project,ENV))}


def created(s):
    """Quando a base nasceu. Nas antigas, que não guardavam a data, vale a do índice atual."""
    return s.get('created') or s.get('generation',{}).get('at') or 1.0


def lidos(s,actor,pool,agent=''):
    """Documentos vigentes que o agente, ou a pessoa, pode ler. `acesso` é a permissão do documento: lista de agentes por título, que continua nas próximas versões. Sem ela, vale a da base."""
    A=s.get('acesso') or {};ok=lambda t:t not in A or (agent in A[t] if agent else actor==s['owner'] or any(pool.get(k,{}).get('human')==actor for k in A[t]))
    return {k:d for k,d in current(s).items() if ok(k)}


def store(c,org,project,s):
    c.execute("""INSERT INTO rag81(org,project,env,alias,state) VALUES(%s,%s,%s,%s,%s)
        ON CONFLICT(org,project,env,alias) DO UPDATE SET state=excluded.state""",
        (org,project,ENV,s['alias'],Jsonb(s)))
    import mem107,significado
    significado.alinha(c,org,project,s);mem107.origem_mudou(c,org,project,s)


def secrecy(s):return s.get('sensitivity') or 'Restrita'
def linked(b,agent,r,process=''):
    """Ligação que vale para qualquer agente que se encaixe: por agente, setor ou processo."""
    return bool(b.get('wide') and b['approved'] and b['target'] in {'Agente':(agent,),'Setor':r.get('places',()),'Processo':(process or '*',)}.get(b['scope'],()))
def serves(s,agent,pool,process=''):
    """A base atende este agente: é a dele desde a criação ou há uma ligação aprovada em vigor."""
    return agent in pool and (agent==s['agent'] or any(linked(b,agent,pool[agent],process) for b in s.get('bindings',[])))


def allowed(actor,s,agent,pool,process=''):
    return serves(s,agent,pool,process) and (actor in (s['owner'],pool[agent]['human']) or secrecy(s)!='Restrita')


def profile(c,org,project,actor,dim,log):
    for p in model_profiles.records(c).values():
        if p['connection']=='local81' and p['output']==dim and p['revision']=='1' and p['embeddings']:
            return p['id']
    from admin import Operation
    n=access.version(c)
    cmd=Operation(area=model_profiles.AREA,op='create',expected=n,args=dict(profile='Embeddings',
        connection='local81',model='termos-pt',revision='1',parameters='TF normalizado L2',context=8192,
        output=dim,tools=False,structured=False,embeddings=True,unit='termos',pricing=str(date.today()),policy='Somente local'))
    return model_profiles.manage(c,org,project,actor,cmd,n,log)['id']


def engine(c,s):
    p=model_profiles.records(c).get(s['profile'])
    require(s['online'] and p and p['connection']=='local81' and p['embeddings'] and
        p['revision']=='1' and p['model']=='termos-pt' and p['output']==s['dimension'],409,'Provedor indisponível ou incompatível')
    return LocalTerms(s['dimension'])


def current(s):
    return {k:d for k,d in s['docs'].items() if d['expires']>time.time()}


def visible(doc):
    return {k:doc[k] for k in ('title','version','format','category','license','hash','expires','language')}


def search(c,org,project,actor,s,a):
    access.check(c,project,actor,'Usar conexão')
    agent=a.get('agent')
    # Sem agente, é a conferência de quem cuida do conteúdo.
    require((not agent and (actor==s['owner'] or secrecy(s)!='Restrita')) or allowed(actor,s,agent,agents(c,org,project),a.get('process','')),403,'Agente fora do vínculo')
    import escopos
    require(not agent or escopos.seen(c,agent,'base',s['alias']),403,'Esta base é de outro setor. Falta um compartilhamento aprovado')
    require(s['active'] and s['generation']['dimension']==s['dimension'],409,'Índice indisponível')
    require(a.get('collection',s['collection'])==s['collection'],403)
    mode=a.get('mode',s['mode'])
    require(mode in MODES,422)
    q=gateway61.safe(a['question'])
    start=time.monotonic()
    model=engine(c,s)
    qv=model.encode(q)
    qt=set(terms(q))
    hits=[]
    import significado
    # Sinônimo não tem palavra em comum: a semelhança do modelo soma aos termos, nunca os substitui.
    perto,piso,aviso=significado.notas(c,org,project,s) if mode!='Textual' else ({},0,'')
    for name,d in lidos(s,actor,agents(c,org,project) if agent or s.get('acesso') else {},agent or '').items():
        if a.get('category') and d['category']!=a['category']:continue
        stored=s['generation']['items'].get(name)
        if not stored or stored['hash']!=d['hash'] or stored['version']!=d['version']:continue
        for n,part in enumerate(stored['parts']):
            if a.get('section') and a['section'].casefold() not in part['section'].casefold():continue
            text=part['section']+' '+part['text']
            lexical=len(qt.intersection(terms(text)))/max(1,len(qt))
            vector=model.score(qv,part['vector'])
            score={'Textual':lexical,'Vetorial':vector,'Híbrida':(lexical+vector)/2}[mode]
            if s['rerank'] and q.casefold() in text.casefold():score=min(1,score+.1)
            sense=perto.get((name,n),0);sense=sense if sense>=piso else 0
            if (score<=0 or score<s['minimum']) and not sense:continue
            score=max(score,sense)
            snippet=part['text']
            if a.get('related'):
                snippet='\n'.join(x['text'] for x in stored['parts'][max(n-1,0):n+2] if x['section']==part['section'])
            hits.append(dict(source=name,version=d['version'],hash=d['hash'],section=part['section'],
                             text=snippet,score=round(score,5),part=n))
    rank=sorted(hits,key=lambda x:(-x['score'],x['source'],x['part']))
    result=[]
    remaining=s['context']
    for hit in rank:
        if len(result)>=s['limit']:break
        if len(hit['text'])>remaining:continue
        remaining-=len(hit['text'])
        result.append(hit)
    return dict(hits=result,ms=round((time.monotonic()-start)*1000,2),characters=s['context']-remaining,
                gap='' if result else 'Nenhum trecho autorizado acima do limite',mode=mode,query=digest(q),aviso=aviso)


def build(s,model):
    cfg=s
    prev=s.get('generation') or {}
    items={}
    for name,d in current(s).items():
        old=prev.get('items',{}).get(name)
        if old and prev['dimension']==cfg['dimension'] and old['hash']==d['hash'] and old['version']==d['version'] and not s['job']['full']:
            items[name]=old
        else:items[name]=dict(hash=d['hash'],version=d['version'],parts=index(d,cfg,model))
    require(items,409,'Nenhum documento vigente')
    return dict(id=uuid.uuid4().hex,items=items,dimension=cfg['dimension'],at=time.time())


def load_job(c,project,actor,alias,ticket,lock=False):
    backlog.context(c,project,actor)
    org=c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id']
    if lock:c.execute('SELECT pg_advisory_xact_lock(hashtext(%s))',(str(org),))
    s=states(c,org,project).get(alias)
    if not s or s['job']['id']!=ticket or s['job']['status']!='Na fila':return org,None
    return org,s


def finish(project,actor,alias,ticket):
    from admin import log
    for attempt in (1,2):
        error=None
        try:
            with connect() as db:
                c=db.cursor(row_factory=dict_row)
                org,s=load_job(c,project,actor,alias,ticket)
                if not s:return
                access.check(c,project,actor,'Gerenciar modelo')
                require(s['owner']==actor,403)
                model=engine(c,s)
            # Work on a snapshot. Searches can still use the last published generation.
            new=build(s,model)
        except HTTPException as e:
            error=e
        with connect() as db:
            c=db.cursor(row_factory=dict_row)
            org,s=load_job(c,project,actor,alias,ticket,True)
            if not s:return
            job=s['job']
            job['attempt']=attempt
            try:
                if error:raise error
                access.check(c,project,actor,'Gerenciar modelo')
                engine(c,s)
                proposed=dict(s,generation=new,active=True)
                if job['wizard']:
                    test=search(c,org,project,actor,proposed,dict(agent=s['agent'],question='prazo revisão mudas'))
                    require(test['hits'] and SAMPLE in test['hits'][0]['text'],409,'Prova de recuperação falhou')
                s.update(previous=s['generation'] if s.get('generation',{}).get('dimension')==s['dimension'] else {},
                         generation=new,active=True)
                job.update(status='Concluído',error='')
            except HTTPException as e:
                job.update(status='Falha' if attempt==2 else 'Na fila',error=str(e.detail)[:100])
            store(c,org,project,s)
            log(c,org,actor,AREA,'index',dict(alias=alias,id=ticket,status=job['status'],attempt=attempt))
            import significado
            sentidos=[i['id'] for i in significado.indices(s)] if job['status']=='Concluído' else []
        # Documento novo entra também no índice de significado, já fora da transação.
        for i in sentidos:significado.construir(project,actor,alias,i)
        if job['status']!='Na fila':return
        time.sleep(.3)


def schedule(project,actor,result):
    return gateway61.POOL.submit(finish,project,actor,result['alias'],result['ticket'])


def put(s,title,text,category,fmt,license,by='',origin='Arquivo ou texto enviado',reviewer=''):
    require(category in CATEGORIES and license in ('Própria','CC0'),422,'Confira a categoria e os direitos')
    require(len(s['docs'])<40 or title in s['docs'],409,'Limite local de fontes')
    h=digest(text)
    require(not any(d['hash']==h for d in current(s).values()),409,'Documento duplicado')
    s['versions'][title]=s['versions'].get(title,0)+1
    s['docs'][title]=dict(title=title,text=text,version=s['versions'][title],hash=h,format=fmt,category=category,
        language='pt' if any(w in text.lower().split() for w in ('de','para','o','a','da','do')) else 'indeterminado',
        license=license,expires=time.time()+86400*s['retention'],at=time.time(),by=by,origin=origin,reviewer=reviewer)


def manager_permission(c,project,actor):
    return access.row(c,project,actor)['admin']


def manage(c,org,project,actor,cmd,version,log):
    access.check(c,project,actor,'Ler')
    a,op=cmd.args,cmd.op
    pool=agents(c,org,project)
    all_states=states(c,org,project)
    import saberes
    if op in saberes.OPS:return saberes.manage(c,org,project,actor,op,cmd,version,log,pool,all_states)
    if op=='list':
        rows=[]
        manager=manager_permission(c,project,actor)
        for s in all_states.values():
            if not saberes.reads(actor,s,pool):continue
            gen=s['generation']
            docs=current(s)
            indexed=[x for k,x in gen.get('items',{}).items() if k in docs and docs[k]['hash']==x['hash'] and docs[k]['version']==x['version']]
            rows.append(dict({k:v for k,v in s.items() if k not in ('docs','generation','previous','versions','bindings','proposals')},
                created=created(s),active=bool(s['active'] and s['online'] and indexed and (not s['agent'] or s['agent'] in pool)),count=len(indexed),
                docs=[visible(d) for d in docs.values()],fragments=sum(len(x['parts']) for x in indexed),
                bytes=len(json.dumps(s).encode()),updated=gen.get('at'),cost=None,rollback=bool(s['previous'])))
        audit=c.execute('SELECT seq,actor,created,action FROM admin_log WHERE area=%s AND actor=%s ORDER BY seq DESC LIMIT 30',(AREA,actor)).fetchall()
        return dict(version=version,audit=audit,configs=rows,agents={k:v['label'] for k,v in pool.items() if v['human']==actor or manager},scopes=SCOPES,categories=CATEGORIES,formats=FORMATS,modes=MODES,env=ENV)
    alias=cmd.args.get('alias')
    s=all_states.get(alias)
    import significado
    if op in significado.OPS:
        access.check(c,project,actor,'Gerenciar modelo');require(s and s['owner']==actor,403,'Só quem responde pela base muda a busca dela');return significado.opera(c,org,project,actor,op,s,saberes.seen(cmd,version,s),log)
    a=saberes.seen(cmd,version,s,op in ('search','rate') or op=='wizard' and bool(cmd.args.get('chave')))
    if op=='wizard':
        chave=str(a.pop('chave','') or '');done=listas.repetido(c,AREA,actor,chave)
        if done:return done
        if not a.get('alias'):alias=a['alias']=saberes.alias(a.get('name'),all_states)
        s=all_states.get(alias)
    if op in ('search','rate'):
        require(s and (allowed(actor,s,a['agent'],pool,a.get('process','')) if a.get('agent') else saberes.reads(actor,s,pool)),403,'Você não pode consultar esta base')
        if op=='rate':
            require(type(a.get('useful')) is bool,422)
            log(c,org,actor,AREA,'rate',dict(alias=alias,agent=s['agent'],useful=a['useful']))
            return {}
        value=search(c,org,project,actor,s,a)
        log(c,org,actor,AREA,'search',dict(alias=alias,agent=s['agent'],query=value['query'],ms=value['ms'],
            characters=value['characters'],sources=[(digest(x['source']),x['version']) for x in value['hits']]))
        return value
    access.check(c,project,actor,'Gerenciar modelo')
    if op=='wizard':
        cfg=Settings.model_validate(a).model_dump();owner=cfg.pop('owner') or actor
        # Quem cria em nome próprio usa a permissão de conhecimento; dar a base a outra pessoa também, desde que ela tenha acesso.
        import responsaveis
        if owner!=actor and not any(p['id']==owner for p in responsaveis.able(c,project,'Bases')):listas.wrong(owner='Escolha uma pessoa ativa que possa indexar documentos')
        require(cfg['agent'] or cfg['scope']=='Agente',422)
        require(not s,409,'Já existe uma base com este endereço')
        require((cfg['agent'] in pool or not cfg['agent']) and cfg['scope'] in SCOPES and cfg['overlap']<cfg['size']<=cfg['context'],422)
        for f in ('name','description','collection'):
            if cfg[f]:clean(cfg[f])
        if cfg['default'] and cfg['agent']:require(not any(x['default'] and x['agent']==cfg['agent'] for x in all_states.values()),409,'Padrão já definido')
        s=dict(**cfg,created=time.time(),id=uuid.uuid4().hex,author=actor,owner=owner,env=ENV,project=project,sector=pool[cfg['agent']]['area'] if cfg['agent'] else '',
            profile=profile(c,org,project,actor,cfg['dimension'],log),online=True,active=False,docs={},versions={},
            generation={},previous={},model='termos-pt',revision='1',normalization='L2',provider='local81',
            backend='PostgreSQL JSONB',strategy='Seção e parágrafo',privacy='Somente local',frequency='Por alteração')
        if ambiente.trial() and cfg['agent']:put(s,'Mudas',SAMPLE,'Manuais','txt','Própria')
        else:s['job']=dict(id='',status='Aguardando documento',full=False,wizard=False)
    else:
        require(s and s['owner']==actor,403)
        if op in ('disable','remove','dimension','provider','rollback'):
            s['job']['status']='Cancelado' if s['job']['status']=='Na fila' else s['job']['status']
        if op=='ingest':
            title=clean(a['title'])
            require(len(title)<=100 and a.get('rights') is True,422)
            try:text=extract(a['format'],a['body'])
            except HTTPException:raise
            except Exception:require(False,422,'Arquivo recusado')
            put(s,title,text,a['category'],a['format'],a['license'],actor)
        elif op=='remove':
            title=a['title']
            require(title in s['docs'],404)
            s['docs'].pop(title);(s.get('acesso') or {}).pop(title,None)
            for gen in (s['generation'],s['previous']):gen.get('items',{}).pop(title,None)
            s['active']=bool(s['active'] and current(s))
        elif op=='permitir':
            require(a.get('title') in s['docs'],404);L=a.get('agentes') or [];require(isinstance(L,list) and len(L)<=50 and all(k in pool and serves(s,k,pool) for k in L),422,'Escolha agentes que usam esta base')
            s['acesso']={**(s.get('acesso') or {}),a['title']:L}
            if not L:s['acesso'].pop(a['title'])
        elif op=='pagina':
            from urllib.parse import urlsplit
            u=urlsplit(str(a.get('url') or '').strip());require(u.scheme=='https' and u.hostname and not u.username and len(u.geturl())<=300,422,'Informe o endereço da página, com https');title=clean(a['title']);require(len(title)<=100 and a.get('rights') is True,422,'Confira o título e a autorização')
            # A página é conteúdo de fora: fica à espera, com o endereço, até outra pessoa aprovar.
            s.setdefault('proposals',[]).append(dict(id=uuid.uuid4().hex,author=actor,kind='Página',title=title,text=extract('html',a['body']),url=u.geturl(),published=False))
        elif op=='rollback':
            require(s['previous'] and s['previous']['dimension']==s['dimension'],409)
            require(all(k in current(s) and s['docs'][k]['version']==v['version'] for k,v in s['previous']['items'].items()),409,'Fontes mudaram')
            s['generation'],s['previous']=s['previous'],s['generation']
        elif op=='provider':
            s['online']=not s['online']
        elif op=='dimension':
            require(a['dimension'] in (128,256,512) and a['dimension']!=s['dimension'],422)
            s.update(dimension=a['dimension'],active=False,profile=profile(c,org,project,actor,a['dimension'],log))
        elif op=='disable':s['active']=False
        else:require(op=='reindex',422)
    if op=='wizard' and s['agent']:
        import escopos
        escopos.born(c,org,actor,'base',alias,s['agent'])
    result=dict(alias=alias)
    if op in ('wizard','ingest','reindex','dimension') and s['docs']:
        ticket=uuid.uuid4().hex
        s['job']=dict(id=ticket,status='Na fila',full=op!='ingest',wizard=ambiente.trial() and bool(s['agent']) and (op=='wizard' or not s['generation']))
        result['ticket']=ticket
    elif s['job']['status']=='Na fila':s['job']['status']='Cancelado'
    store(c,org,project,s)
    log(c,org,actor,AREA,op,dict(alias=alias,id=s['id'],dimension=s['dimension'],**(dict(values=dict(chave=chave),result=result) if op=='wizard' and chave else {})))
    return result
