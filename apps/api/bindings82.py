"""Agent policy resolution and evidence for calls to the local simulation provider."""
import json,time,uuid
from fastapi import HTTPException
from pydantic import BaseModel,ConfigDict,Field
import access,backlog,providers,rag81,roster,saberes
from catalog import require,digest,connect,dict_row
from retrieval81 import clean

AREA='Conhecimento e RAG'
SCOPES=['Global','Organização','Fábrica','Setor','Área','Equipe','Projeto','Sistema','Módulo',
        'Perfil','Orquestrador','Líder','Agente','Processo','Workflow','Etapa','Atividade','Evento','Sessão']
MODES=['Herdar','Desativado','Automático','Obrigatório','Condicional','Documentos fixos']
KINDS=['Documento','Correção','Regra','DNA','Skill']


class Binding(BaseModel):
    model_config=ConfigDict(extra='forbid')
    alias:str
    agent:str
    scope:str
    target:str=Field(default='',max_length=80)
    mode:str='Automático'
    priority:int=Field(default=10,ge=0,le=100)
    budget:int=Field(default=1800,ge=100,le=6000)
    mandatory:list[str]=Field(default_factory=list,max_length=20)
    optional:list[str]=Field(default_factory=list,max_length=20)
    strategy:str='Híbrida'
    deny:bool=False
    citations:bool=True
    suggest:bool=False
    condition:str=Field(default='',max_length=70)
    # Ligação larga: vale para o agente, o setor ou o processo escolhido, e não só para o agente com que a base nasceu.
    wide:bool=False
    reason:str=Field(default='',max_length=300)


def context(agent,project,activity,extra):
    r=agent
    return {'Global':'*','Organização':project,'Fábrica':project,'Projeto':project,'Sistema':project,
        'Módulo':access.module(project),'Setor':r['area'],'Área':r['area'],'Perfil':r['function'],'Agente':r['id'],
        'Equipe':r.get('superior') or r['area'],'Líder':r['id'] if r['level']=='Líder' else r.get('superior',''),
        'Orquestrador':r['id'] if r['level']=='Orquestrador' else extra.get('orchestrator',''),
        'Atividade':activity,'Processo':extra.get('process',''),'Workflow':extra.get('workflow',''),
        'Lugares':r.get('places',()),'Etapa':extra.get('stage',''),'Evento':extra.get('event',''),'Sessão':extra.get('session','')}


def effective(s,ctx):
    # Agente que não é o da criação só enxerga as ligações feitas para ele, para o setor dele ou para o processo.
    mine=ctx['Agente']==s['agent']
    matching=[b for b in s.get('bindings',[]) if b['approved'] and (
              rag81.linked(b,ctx['Agente'],dict(places=ctx['Lugares']),ctx['Processo']) if b.get('wide') else
              mine and (not b['target'] or ctx.get(b['scope'])==b['target']))]
    if not matching:return None
    matching.sort(key=lambda b:(SCOPES.index(b['scope']),b['priority'],b['id']))
    policy=dict(mode='Desativado',mandatory={},optional=[],deny=False,origins={},conflict=False,
                budget=s['context'],suggest=False,strategy=s['mode'],citations=True,condition='',priority=0)
    for b in matching:
        policy['deny']|=b['deny']
        for k,v in b['fixed'].items():
            if policy['mandatory'].get(k,v)!=v:policy['conflict']=True
            policy['mandatory'][k]=v
        if b['mode']=='Herdar':continue
        for k in ('mode','budget','strategy','citations','suggest','optional','condition','priority'):
            policy[k]=b[k]
            policy['origins'][k]=b['scope']+' · '+str(b['priority'])
    policy['budget']=min(s['context'],policy['budget'])
    policy['versions']=[b['id'] for b in matching]
    return policy


def resolve(c,org,project,actor,agent,question,activity,extra=None,*a,**k):
    """O agente lê só o que é do setor dele, da fábrica inteira ou compartilhado com ele. Quem garante é o banco."""
    import escopos
    pool=rag81.agents(c,org,project)
    if agent in pool:
        # Fonte obrigatória que saiu do alcance do agente bloqueia. Sem esta conferência ela só sumiria da lista.
        ctx=context(pool[agent],project,activity,extra or {})
        for s in rag81.states(c,org,project).values():
            if rag81.serves(s,agent,pool,ctx['Processo']) and (p:=effective(s,ctx)) and (p['mandatory'] or p['mode']=='Obrigatório'):
                require(escopos.seen(c,agent,'base',s['alias']),409,f"Esclarecimento necessário. A base obrigatória {s['name']} é de outro setor e não está compartilhada")
    with escopos.como_agente(c,agent):return _resolve(c,org,project,actor,agent,question,activity,extra,*a,**k)
def _resolve(c,org,project,actor,agent,question,activity,extra=None,mode='fake',papers=(),conta=None):
    from admin import log
    started=time.monotonic()
    pool=rag81.agents(c,org,project)
    require(agent in pool,403,'Agente inativo')
    ctx=context(pool[agent],project,activity,extra or {})
    selected=[]
    for s in rag81.states(c,org,project).values():
        if not rag81.serves(s,agent,pool,ctx['Processo']):continue
        policy=effective(s,ctx)
        if policy:selected.append((s,policy))
    if not selected and not papers:
        old=c.execute("SELECT 1 FROM admin_log WHERE area=%s AND action='context' AND info->>'trace'=%s LIMIT 1",
                      (AREA,digest([project,agent,activity]))).fetchone()
        require(not old,409,'Esclarecimento necessário. Vínculo revogado')
        return None
    # A busca só é contada quando há mesmo fonte ligada.
    if conta:conta('início')
    selected.sort(key=lambda x:(-x[1]['priority'],not x[0]['default'],x[0]['alias']))
    fragments=[]
    optional=[]
    warnings=[]
    versions=[]
    refs={}
    budget=2200
    def block(reason):
        require(False,409,'Esclarecimento necessário. '+reason)
    for s,p in selected:
        versions+=p['versions']
        must=p['mandatory']
        if p['conflict']:block('Conflito obrigatório')
        if p['deny'] or not rag81.allowed(actor,s,agent,pool,ctx['Processo']):
            if must or p['mode']=='Obrigatório':block('Fonte obrigatória negada')
            warnings.append('Acesso negado')
            continue
        if mode!='fake' or s['privacy']!='Somente local':block('Provedor sem autorização')
        docs=rag81.lidos(s,actor,pool,agent)
        if not s['active'] and must:block('Base desativada')
        remaining=p['budget']
        for title,pin in must.items():
            d=docs.get(title)
            if not d or pin!=[d['version'],d['hash']]:block('Regra alterada, expirada ou revogada')
            if title in refs and refs[title]!=d['hash']:block('Versões obrigatórias incompatíveis')
            refs[title]=d['hash']
            entry=dict(alias=s['alias'],source=title,version=d['version'],text=d['text'],required=True)
            size=len(providers.encode(entry))
            if size>min(remaining,budget):block('Contexto obrigatório excede o limite')
            fragments.append(entry)
            remaining-=size
            budget-=size
        if p['mode']=='Desativado':continue
        if p['mode']=='Condicional' and p['condition'].casefold() not in question.casefold():continue
        if not s['active']:
            if p['mode']=='Obrigatório':block('Base desativada')
            warnings.append('Base desativada')
            continue
        if p['mode']=='Documentos fixos':
            hits=[dict(source=k,version=docs[k]['version'],text=docs[k]['text']) for k in p['optional'] if k in docs]
        else:
            try:
                got=rag81.search(c,org,project,actor,s,dict(agent=agent,question=rag81.gateway61.consulta(question),mode=p['strategy'],process=ctx['Processo']));hits=got['hits']
                if got['aviso']:warnings.append(got['aviso'])
            except HTTPException:
                if p['mode']=='Obrigatório':block('Recuperação indisponível')
                warnings.append('Recuperação indisponível')
                continue
        hits=[h for h in hits if not p['optional'] or h['source'] in p['optional'] or h['source'] in must]
        if not hits and p['mode']=='Obrigatório':block('Pergunta sem fonte')
        if not hits:warnings.append('Sem resultado')
        optional.append((s,p,hits,remaining))
    for s,p,hits,remaining in optional:
        included=False
        for h in hits:
            if h['source'] in p['mandatory']:
                included=True
                continue
            item=dict(alias=s['alias'],source=h['source'] if p['citations'] else digest(h['source'])[:12],
                      version=h['version'],text=h['text'],required=False)
            size=len(providers.encode(item))
            if size>min(budget,remaining):continue
            budget-=size
            remaining-=size
            fragments.append(item)
            included=True
        if p['mode']=='Obrigatório' and not included:block('Sem espaço para fonte obrigatória')
    # Documentos escolhidos no cadastro do agente: entram depois das regras e das bases, no espaço que sobrar.
    for x in papers:
        item=dict(alias='cadastro',source=x['title'],version=x['revision'],text=x['markdown'][:700],required=False);size=len(providers.encode(item))
        if size>budget:warnings.append('Documento sem espaço');continue
        budget-=size;fragments.append(item)
    trace=digest([project,agent,activity])
    signature=digest([versions,fragments])
    old=c.execute("SELECT info FROM admin_log WHERE area=%s AND action='context' AND info->>'trace'=%s ORDER BY seq LIMIT 1",(AREA,trace)).fetchone()
    if old and old['info']['signature']!=signature:block('Contexto da atividade mudou')
    receipt=dict(trace=trace,agent=agent,signature=signature,query=digest(question),
        refs=[dict(source=digest(x['source']),version=x['version'],required=x['required']) for x in fragments],
        warnings=warnings,bytes=2200-budget,ms=round((time.monotonic()-started)*1000,2))
    log(c,org,actor,AREA,'context',receipt)
    return dict(parts=fragments,receipt=receipt)


def invoke(c,org,project,actor,agent,question,activity,extra=None):
    from admin import log
    result=resolve(c,org,project,actor,agent,question,activity,extra)
    if result is None:return None
    data=providers.context(project,question,'','')
    require(not data['bloqueado'],403)
    providers.attach(data,result)
    raw=providers.fake(data)
    proof=dict(result['receipt'],input=digest(data['conhecimento']),response=digest(raw.hex()))
    log(c,org,actor,AREA,'call',proof)
    return proof


def process_of(c,project,code):
    """Processo em que a demanda está correndo. Sem um aberto, vale a fila geral."""
    import designer
    return next((x['template'] for x in designer.rows(c,project).values() if x.get('delivery')==code and x.get('status')=='Aberta' and x.get('template')),'Fila')


def worker(job,mode,conta=None):
    import significado
    agent=roster.owner(job)
    if not agent:return None
    with significado.perguntando(job['project'],job['requested_by'],rag81.gateway61.consulta(job['payload']['entrada']['objetivo']),agent):return _worker(job,mode,agent,conta)
def _worker(job,mode,agent,conta):
    project=job['project']
    actor=job['requested_by']
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        backlog.context(c,project,actor)
        org=c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id']
        c.execute('SELECT pg_advisory_xact_lock(hashtext(%s))',(str(org),))
        # A atividade termina com a versão do cadastro que a começou, mesmo que outra tenha entrado em uso.
        r=roster.roster(c,org,project).get(agent);require(r,409,'Esclarecimento necessário. Agente indisponível');r=roster.pinned(c,r,roster.started(job));docs=roster.readable(c)
        job['agente']=roster.card(c,r)
        return resolve(c,org,project,actor,agent,job['payload']['entrada']['objetivo'],'job-'+str(job['id']),
            dict(process=process_of(c,project,job['code']),workflow=job['code'],stage=job['specialty'],event='execução'),mode,[docs[k] for k in r['docs'] if k in docs],conta)


def manage(c,org,project,actor,cmd,version,log,session):
    access.check(c,project,actor,'Ler')
    pool=rag81.agents(c,org,project)
    bases=rag81.states(c,org,project)
    a,op=cmd.args,cmd.op
    if op in saberes.LINKS:return saberes.links(c,org,project,actor,op,a,pool,bases)
    if op=='mostrar':return saberes.show(c,org,project,actor,a,pool)
    if op=='list':
        visible=[]
        for s in bases.values():
            if not s['agent'] or not rag81.allowed(actor,s,s['agent'],pool) and access.jobs(project)[actor]!='Operações':continue
            ctx=context(pool[s['agent']],project,'prévia',dict(session=session)) if s['agent'] in pool else {}
            visible.append(dict(alias=s['alias'],agent=s['agent'],collection=s['collection'],active=s['active'],created=rag81.created(s),
                documents=list(rag81.current(s)),bindings=[{k:v for k,v in b.items() if k not in ('target','fixed')} for b in s.get('bindings',[])],effective=effective(s,ctx),
                proposals=s.get('proposals',[])))
        audit=c.execute("SELECT seq,actor,action,created FROM admin_log WHERE area=%s AND actor=%s ORDER BY seq DESC LIMIT 30",(AREA,actor)).fetchall()
        return dict(version=version,audit=audit,bases=visible,agents={k:v['label'] for k,v in pool.items()},
            modes=MODES,scopes=SCOPES,kinds=KINDS)
    s=bases.get(a.get('alias'));require(s,404,'Base indisponível');a=saberes.seen(cmd,version,s,op=='try' or op=='bind' and a.get('wide') is True)
    if op=='bind' and a.get('wide'):return saberes.link(c,org,project,actor,s,a,log)
    if op in ('approve','revoke') and any(x['id']==a.get('id') and x.get('wide') for x in s.get('bindings',[])):return saberes.decide(c,org,project,actor,s,op,a,log)
    if op in ('try','propose','publish') and a.get('agent'):require(rag81.serves(s,a['agent'],pool),403,'Este agente não usa esta base')
    agent=a.get('agent') if op in ('try','propose') and a.get('agent') else s['agent']
    require(agent in pool or op=='publish' or (op=='propose' and not s['agent']),404)
    ctx=context(pool[agent],project,'prévia',dict(session=session)) if agent in pool else {}
    result={}
    if op=='bind':
        access.check(c,project,actor,'Gerenciar modelo')
        require(actor==s['owner'],403)
        b=Binding.model_validate(a).model_dump()
        require(b['agent']==agent and b['scope'] in SCOPES and b['mode'] in MODES and b['strategy'] in rag81.MODES,422)
        if b['scope']=='Sessão':
            require(session,422)
            b['target']=session
        if b['mode']=='Condicional':require(b['condition'].strip(),422)
        docs=rag81.current(s)
        require(set(b['mandatory']+b['optional'])<=set(docs),422)
        b.update(id=uuid.uuid4().hex,author=actor,approved=False,
                 fixed={k:[docs[k]['version'],docs[k]['hash']] for k in b['mandatory']})
        s.setdefault('bindings',[]).append(b)
        result={'id':b['id']}
    elif op in ('approve','revoke'):
        access.check(c,project,actor,'Aprovar entrega')
        b=next((x for x in s.get('bindings',[]) if x['id']==a['id']),None)
        require(b and actor!=b['author'] and not b.get('revoked'),403)
        if op=='approve':
            require(not b['approved'],409)
            b.update(approved=True,reviewer=actor)
        else:b.update(approved=False,revoked=True)
    elif op=='try':
        require(rag81.allowed(actor,s,agent,pool),403)
        question=rag81.gateway61.safe(a['question'])
        proof=invoke(c,org,project,actor,agent,question,'teste-'+uuid.uuid4().hex,dict(session=session))
        require(proof,409,'Sem vínculo aprovado')
        return proof
    elif op=='propose':
        policy=effective(s,ctx) if ctx else None
        # Base sem agente de origem: quem responde por ela propõe. Pelo agente, só com ligação que aceite sugestões.
        require((not s['agent'] and actor==s['owner']) or (rag81.allowed(actor,s,agent,pool) and policy and policy['suggest'] and not policy['deny']),403,'Só quem responde pela base ou um agente autorizado a sugerir propõe textos')
        require(a['kind'] in KINDS,422)
        proposal=dict(id=uuid.uuid4().hex,author=actor,kind=a['kind'],title=clean(a['title']),text=clean(a['text']),published=False)
        require(len(proposal['title'])<=100 and len(proposal['text'])<=2000,422)
        s.setdefault('proposals',[]).append(proposal)
        result={'id':proposal['id']}
    elif op=='publish':
        require(saberes.decides(c,project,actor),403,'Publicar pede outra pessoa com permissão para aprovar')
        p=next((x for x in s.get('proposals',[]) if x['id']==a['id']),None)
        require(p and not p['published'] and p['author']!=actor,403)
        rag81.put(s,p['title'],p['text'],{'Regra':'Regras','DNA':'DNA'}.get(p['kind'],'Manuais'),'md','Própria',p['author'],'Página '+p['url'] if p.get('url') else 'Proposta aprovada',actor)
        p.update(published=True,reviewer=actor)
        # O texto aprovado já entra no índice, em nome de quem responde pela base.
        s['job']=dict(id=uuid.uuid4().hex,status='Na fila',full=False,wizard=False);result=dict(alias=s['alias'],ticket=s['job']['id'],runner=s['owner'])
    else:require(False,422)
    rag81.store(c,org,project,s)
    log(c,org,actor,AREA,op,dict(agent=agent,alias=s['alias'],id=result.get('id',a.get('id'))))
    return result
