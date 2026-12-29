"""Etapa 103 · um registro por requisição de IA, cascata temporal, custo sem soma dupla, avaliações por ID, objetivos de serviço, alertas e exportação OTLP.
O registro mínimo é obrigatório: sem ele a operação falha. Exportar é opcional e nunca derruba a resposta. Texto de pergunta, prompt e resposta não é gravado."""
import ast,base64,json,re,secrets,time,urllib.error,urllib.request
from collections import Counter
from contextlib import contextmanager
from pathlib import Path
import evo,telemetry,motor103 as motor
from catalog import digest,require
import ambiente

AREA='Observabilidade de IA';SCHEMA='forgeia.trace/1';FEATURES=['ensaio','chat','avaliação','impacto','pipeline','agente'];ORIGIN=['humano','determinístico','modelo']
VERDICT=['correta','incorreta','parcial'];CLASSES=['Pública','Interna','Pessoal','Sensível']
# Capacidades conferidas na documentação oficial em 24/12/2026.
TYPES={'OTLP':dict(path='/v1/traces',auth='Authorization'),'Langfuse':dict(path='/api/public/otel/v1/traces',auth='Authorization',extra={'x-langfuse-ingestion-version':'4'}),'Arize Phoenix':dict(path='/v1/traces',auth='Authorization'),'LangSmith':dict(path='/otel/v1/traces',auth='x-api-key')}
QUEUE=40;TRIES=4
ref=lambda v:'ref-'+digest(str(v))[:16]


# ---------- Trace ----------
class Trace:
    def __init__(t,feature,refs=None,parent='',config=None,policy='padrão/1'):
        m=re.fullmatch('00-([0-9a-f]{32})-([0-9a-f]{16})-[0-9a-f]{2}',str(parent or telemetry.current()));t.trace=m[1] if m and int(m[1],16) else secrets.token_hex(16);t.parent=m[2] if m else '';t.id=evo.new();t.feature=feature;t.refs={k:v for k,v in (refs or {}).items() if v};t.config=config;t.policy=policy;t.spans=[];t.stack=[];t.docs={};t.t0=time.perf_counter();t.at=time.time()
        t.root=secrets.token_hex(8)
    @contextmanager
    def span(t,name,kind,**attrs):
        s=dict(id=secrets.token_hex(8),parent=t.stack[-1] if t.stack else t.root,name=name,type=kind,start=round((time.perf_counter()-t.t0)*1000,3),status='ok',**attrs);t.spans.append(s);t.stack.append(s['id'])
        try:yield s
        except BaseException as e:s['status']='falhou';s['erro']=type(e).__name__;raise
        finally:s['ms']=round((time.perf_counter()-t.t0)*1000-s['start'],3);t.stack.pop()
    def carry(t):return f'00-{t.trace}-{t.root}-01'
def price(x,provider,model,at):
    """Tarifa vigente no momento da chamada. Sem tarifa, o custo é desconhecido, nunca zero."""
    T=[r for r in x.items('tarifa',AREA).values() if (r['provider'],r['model'])==(provider,model) and r['since']<=at];return max(T,key=lambda r:r['since']) if T else None
def money(x,spans,at):
    """Soma só chamadas de modelo, uma vez por identificador do provedor. Totais de etapas superiores não entram."""
    seen=set();out={'entrada':0,'saida':0,'cache':0,'chamadas':0,'custos':{},'sem_tarifa':0,'estimadas':0,'tarifas':[]}
    for s in spans:
        if s['type']!='modelo' or s.get('agregado') or s.get('request') in seen:continue
        if s.get('request'):seen.add(s['request'])
        out['chamadas']+=1;out['estimadas']+=s.get('medida')!='medida'
        if s.get('entrada') is None:out['sem_tarifa']+=1;continue
        for k in ('entrada','saida','cache'):out[k]+=s.get(k) or 0
        p=price(x,s['provedor'],s['modelo'],at)
        if not p:out['sem_tarifa']+=1;continue
        v=((s['entrada']-(s.get('cache') or 0))*p['input']+(s.get('saida') or 0)*p['output']+(s.get('cache') or 0)*p['cached'])/1e6;out['custos'][p['currency']]=round(out['custos'].get(p['currency'],0)+v,8);out['tarifas']=sorted({*out['tarifas'],p['id']})
    return out
def finish(x,t,status,http=200,reason='',cached=False,saved=None):
    """Grava o registro mínimo sempre. Detalhes seguem a amostragem; recusa e falha nunca são descartadas."""
    require(status in ('ok','recusada','falhou','abstenção'),422);m=[s for s in t.spans if s['type']=='modelo'];last=m[-1] if m else {};c=t.config or {};pol=x.items('politica',AREA).get('padrao') or dict(sample=100);keep=status in ('falhou','recusada') or int(t.trace[:8],16)%100<pol['sample']
    r=x.save('requisicao',dict(id=t.id,schema=SCHEMA,trace=t.trace,parent=t.parent,root=t.root,feature=t.feature,actor_ref=ref(x.actor),status=status,http=http,reason=evo.mask(reason)[:200],ts=t.at,ms=round((time.perf_counter()-t.t0)*1000,2),refs=t.refs,provider=last.get('provedor',''),model=last.get('modelo',''),revision=last.get('revisao',''),real=last.get('real'),prompt=c.get('prompt_id',''),prompt_version=c.get('prompt_version'),prompt_hash=c.get('prompt_hash',''),config=motor.config_hash(c) if c else '',policy=t.policy,usage=money(x,t.spans,t.at),attempts=len([s for s in m if not s.get('agregado')]),docs={k:[ref(d) for d in dict.fromkeys(v)] for k,v in t.docs.items()},cached=cached,saved=saved or {},sector=x.job,sampled=keep,steps=len(t.spans)),'registrar requisição',AREA)
    if keep:x.save('passos',dict(id=t.id,trace=t.trace,spans=[{k:v for k,v in s.items() if k!='resultado'} for s in t.spans]),'registrar passos',AREA)
    for d in {i for v in t.docs.values() for i in v}:
        if ref(d) not in x.items('evidencia',AREA):x.save('evidencia',dict(id=ref(d),source=d),'mapear evidência',AREA)
    if keep:
        for k in x.items('destino',AREA).values():
            if k['active'] and t.feature in k['scope']:queue(x,k,r)
    return r


# ---------- Fontes, ensaio e avaliação ----------
def source(x):
    x.check('Editar');return dict(id=x.save('fonte',dict(title=x.text('title',120,3),text=x.text('text',8000,10),klass=x.pick('class',CLASSES,'Interna'),version=1,trusted=True,active=True,valid_until=x.args.get('valid_until') or ''),'registrar fonte')['id'])
def knowledge(x):
    """Fontes vigentes do projeto: as registradas aqui e os artigos aprovados na 101."""
    import glpi101
    today=evo.now()[:10];return [d for d in x.items('fonte',AREA).values() if d['active'] and (not d['valid_until'] or d['valid_until']>=today)]+[dict(id=a['id'],title=a['title'],text=a['text'],klass='Interna',version=1,trusted=True) for a in x.items('artigo',glpi101.AREA).values() if a['state']=='Aprovado']
def clearance(x):return CLASSES[:4 if x.job=='Operações' else 3 if x.job in ('Produto','QA') else 2]
class Halted(Exception):pass
def ask(x,question,cfg=None,feature='ensaio',refs=None,fault='',docs=None,tool=None,parent='',classes=None):
    """Pergunta completa com registro obrigatório, inclusive quando recusa ou falha."""
    import sec97,fin112
    question=sec97.minimize(x.of(sec97.AREA),question)[0];cfg=cfg or motor.config();t=Trace(feature,refs,parent,cfg);res=None;status,http,why='ok',200,'';hit=None;docs=knowledge(x) if docs is None else docs;classes=classes or clearance(x);t.gate=fin112.gate(x,t,feature,refs,cfg)
    try:
        with t.span('autorização','autorização') as s:
            try:x.check('Usar conexão')
            except Exception:s['status']='recusado';raise PermissionError
            # Parada e autonomia valem para chat, A2A, avaliação e comparação: todas as perguntas passam aqui.
            import gov116
            halt=next(filter(None,(gov116.blocked(x.c,x.project,x.actor,agent=k or '',vendor=motor.MODELS[cfg['model']]['provider'],tool=AREA) for k in dict.fromkeys((t.refs.get('agente'),t.refs.get('apelido'))))),'')
            m=motor.MODELS[cfg['model']]
            # Fornecedor externo revogado, vencido ou com termo recusado não recebe pergunta, mesmo com o modelo ainda habilitado.
            if not halt and m['external']:halt=(w:=sec97.standing(x.of(sec97.AREA),m['provider'],'modelo','Pública',False)) and f"Fornecedor {m['provider']}: {w}"
            if halt:s['status']='recusado';raise Halted(halt)
            if t.refs.get('agente'):
                d=gov116.decide(x,'responder pergunta',max((k.get('klass','Interna') for k in docs if k.get('klass','Interna') in classes),key=CLASSES.index,default='Pública'),t.refs.get('apelido') or t.refs['agente'])
                if d['nivel']!=gov116.LEVELS[3]:s['status']='recusado';raise Halted('Política de autonomia ('+d['nivel']+'): '+'; '.join(d['motivos']))
        # O motor local por regras não é um provedor. O simulado faz o papel de um.
        if m['external']:
            import escopos
            p=escopos.value(x.c,x.org,x.project,t.refs.get('agente') or '','provedores')
            if p and p['valor'] is not None and 'Simulador' not in p['valor']:raise Halted('Provedor não permitido em '+escopos.where(p['origem']))
        # O acesso já foi conferido acima; a chave inclui classes e revisão das fontes.
        key,pol=(None,None) if fault or tool else fin112.cache_key(x,question,cfg,docs,classes,feature)
        if key:
            with t.span('cache','cache') as s:hit=fin112.cache_get(x,key);s['acerto']=bool(hit)
        if hit:res=hit['res'];t.docs['citados']=sorted({d for c in res['claims'] for d in c['sources']})
        else:res=motor.answer(t,question,docs,cfg,classes,fault,tool)
        status='abstenção' if res['abstained'] else 'ok'
    except Halted as e:status,http,why='recusada',423,str(e)
    except PermissionError:status,http,why='recusada',403,'Sem permissão para consultar'
    except fin112.Refused as e:status,http,why='recusada',402,str(e)
    except motor.Down as e:status,http,why='falhou',503,str(e)
    r=finish(x,t,status,http,why,bool(hit),hit and hit['cost'])
    if res and not hit and key:fin112.cache_put(x,key,pol,res,r['usage'])
    return r,res,t
def trial(x):
    fault=x.pick('fault',['','timeout','fora do ar','resposta errada'],'') if x.args.get('fault') else '';fault and ambiente.only_trial();refs=dict(demanda=str(x.args.get('demand') or '')[:20],agente=str(x.args.get('agent') or '')[:60],versao=str(x.args.get('version') or '')[:60],execucao=str(x.args.get('run') or '')[:20],chamado=str(x.args.get('ticket') or '')[:20])
    r,a,_=ask(x,evo.mask(x.text('question',500,5)),motor.config(model=x.pick('model',list(motor.MODELS),'local-extrativo-g')),refs=refs,fault=fault);return dict(requisicao=r['id'],trace=r['trace'],situacao=r['status'],http=r['http'],resposta=a['text'] if a else r['reason'],problemas=a['problems'] if a else [])
def evaluate(x):
    """Avaliação assíncrona ligada por ID. O registro original não muda."""
    x.role('QA','Produto','Engenharia');r=x.get('requisicao',x.text('id',20));return dict(id=x.save('avaliacao',dict(request=r['id'],trace=r['trace'],origin='humano',verdict=x.pick('verdict',VERDICT),note=evo.mask(x.text('note',400,3))),'avaliar resposta')['id'])
def judged(x,rid):return next((e for e in reversed(list(x.items('avaliacao',AREA).values())) if e['request']==rid),None)
# O que as contas de custo e de métrica leem de cada requisição. Rastro, documentos e configuração ficam no banco.
CONTA=('id','ts','env','ms','status','feature','provider','model','sector','refs','usage','saved','cached','attempts','actor_ref','prompt','prompt_version')
def contas(x):return x.leves('requisicao',CONTA,AREA)
def detail(x):
    r=x.get('requisicao',x.text('id',20));require(x.job!='Autoria' or r['actor_ref']==ref(x.actor),403,'Requisição de outra pessoa');p=x.alguns('passos',[r['id']]).get(r['id']);days=(x.items('politica').get('padrao') or dict(days=30))['days'];old=time.time()-r['ts']>days*86400;names={ref(d['id']):d['title'] for d in knowledge(x) if d.get('klass','Interna') in clearance(x)}
    return dict(trace=r['trace'],situacao=r['status'],http=r['http'],prompt=f"{r['prompt']} v{r['prompt_version']} · {r['prompt_hash'][:12]}",modelo=f"{r['model']} rev. {r['revision']}"+('' if r['real'] else ' (simulado)'),configuracao=r['config'][:16],tentativas=r['attempts'],uso=r['usage'],fontes={k:[names.get(d,'sem acesso ou retirada') for d in v] for k,v in r['docs'].items()},avaliacao=(judged(x,r['id']) or {}).get('verdict') or 'sem avaliação',passos='Fora do prazo de consulta' if old else [dict(passo=s['name'],inicio_ms=s['start'],duracao_ms=s['ms'],situacao=s['status'],tentativa=s.get('tentativa','')) for s in p['spans']] if p else 'Fora da amostra')
def compare(x):
    """Agrupa por configuração exata. Sem amostra não há número."""
    G={}
    for r in x.items('requisicao').values():G.setdefault((r['model'],r['prompt'],r['prompt_version'],r['config'][:12]),[]).append(r)
    out=[]
    for k,v in G.items():
        J=[e['verdict'] for r in v if (e:=judged(x,r['id']))];ms=sorted(r['ms'] for r in v);out.append(dict(modelo=k[0] or 'nenhum',prompt=f'{k[1]} v{k[2]}',configuracao=k[3],requisicoes=len(v),p95_ms=ms[max(0,-(-95*len(ms)//100)-1)],avaliadas=len(J),corretas=f"{J.count('correta')}/{len(J)}" if J else 'sem amostra'))
    return dict(revisoes=out or 'Sem requisições')
def tariff(x):x.role('Operações','Produto');n=x.pick('model',list(motor.MODELS));return dict(id=x.save('tarifa',dict(provider=motor.MODELS[n]['provider'],model=n,input=x.num('input',0,10000,kind=float),output=x.num('output',0,10000,kind=float),cached=x.num('cached',0,10000,0,float),currency=x.pick('currency',['BRL','USD']),since=time.time(),source=x.text('source',200,3)),'cadastrar tarifa')['id'])
def policy(x):x.role('Operações');x.save('politica',dict(id='padrao',sample=x.num('sample',0,100,100),days=x.num('days',1,365,30)),'definir amostragem')


# ---------- Correlação ponta a ponta ----------
def nodes(x):
    """Cada registro declara as chaves que conhece. Registros com chave em comum pertencem à mesma história."""
    import ci93,qual96,art98,dep100,glpi101,support89
    for r in x.items('requisicao',AREA).values():
        yield 'IA',r['id'],f"{r['model'] or 'sem modelo'} · {r['status']}",{'trace:'+r['trace'],*(f'{k}:{v}' for k,v in r['refs'].items() if k not in ('agente','apelido'))},r['at'],[('RAG',f"{len(r['docs'].get('enviados',[]))} fontes enviadas"),('prompt',f"{r['prompt']} v{r['prompt_version']}")]
    for r in x.items('execucao',ci93.AREA).values():yield 'build e teste',r['id'],f"{r['name']} {r['sha'][:10]} · {r['state']}",{'execucao:'+r['id'],'sha:'+r['sha'],*(['digest:'+r['digest']] if r.get('digest') else []),*(['trace:'+r['trace'].split('-')[1]] if r.get('trace') else [])},r['at'],[('commit',r['sha'][:12])]
    R=x.items('requisito',qual96.AREA)
    for r in R.values():yield 'requisito',r['id'],r['title'],{'demanda:'+r['id'],'requisito:'+r['id']},r['at'],[]
    for d in x.items('defeito',qual96.AREA).values():yield 'defeito',d['id'],f"{d['title']} · {d['state']}",{'requisito:'+d['requirement'],'sha:'+d['sha'],*(['sha:'+d['fix']] if d.get('fix') else [])},d['at'],[]
    for a in x.items('artefato',art98.AREA).values():yield 'versão',a['id'],f"{a['name']} {a['version']}",{'artefato:'+a['id'],'digest:'+a['digest'],'versao:'+a['name']+' '+a['version']},a['at'],[]
    for p in x.items('publicacao',dep100.AREA).values():yield 'publicação',p['id'],f"{p['name']} {p['version']} · {p['state']}",{'artefato:'+str(p['artifact']),*('demanda:'+d for d in p['demands'])},p['at'],[]
    for t in x.items('chamado',support89.AREA).values():yield 'incidente',t['id'],f"{t['number']} · {t['title']} · {t['status']}",{'chamado:'+t['number'],'cid:'+t['id'],*(['trace:'+t['trace']] if t.get('trace') else [])},t['at'],[]
    for p in x.items('problema',glpi101.AREA).values():yield 'problema',p['id'],f"{p['title']} · {p['state']}",{*('cid:'+t for t in p['tickets']),*(['demanda:'+p['demand']] if p['demand'] else []),*(['artefato:'+p['fix']['artifact']] if p.get('fix') else [])},p['at'],[]
def follow(x):
    """Segue um identificador até o incidente, em qualquer direção."""
    x.role('Operações','Engenharia','QA','Produto');k=x.text('key',120,3);N=list(nodes(x));start={p+':'+k for p in ('trace','demanda','execucao','sha','digest','versao','chamado','artefato')};known=set(start);out={};grew=True
    while grew and len(out)<200:
        grew=False
        for kind,i,label,keys,at,extra in N:
            if i not in out and keys&known:out[i]=dict(tipo=kind,registro=label,quando=evo.hora(at),por=', '.join(sorted(q.split(':')[0] for q in keys&known)),_e=extra);known|=keys;grew=True
    require(out,404,'Identificador sem registro neste projeto');rows=[]
    for r in sorted(out.values(),key=lambda r:r['quando']):e=r.pop('_e');rows.append(r);rows+=[dict(tipo=a,registro=b,quando=r['quando'],por='mesmo registro') for a,b in e]
    return dict(registros=rows,tipos=dict(Counter(r['tipo'] for r in rows)))


# ---------- Objetivos, orçamento de erro e alertas ----------
def objective(x):
    x.role('Operações','Engenharia');i=x.pick('indicator',['disponibilidade','latência','correção']);return dict(id=x.save('objetivo',dict(name=x.text('name',80,3),feature=x.pick('feature',FEATURES),indicator=i,limit_ms=x.num('limit_ms',1,600000,1000) if i=='latência' else None,target=x.num('target',50,99.99,99,float),hours=x.num('hours',1,720,24),burn=x.num('burn',1,100,2,float),owner=x.pick('owner',list(evo.access.jobs(x.project))),procedure=x.text('procedure',400,5)),'definir objetivo')['id'])
def good(x,o,r):
    if o['indicator']=='disponibilidade':return r['status']!='falhou'
    if o['indicator']=='latência':return r['ms']<=o['limit_ms'] and r['status']!='falhou'
    e=judged(x,r['id']);return None if not e else e['verdict']=='correta'
def budget(x,o,now,hours=None):
    """Recusa por permissão é funcionamento correto e fica fora da conta."""
    a=now-(hours or o['hours'])*3600;v=[g for r in x.items('requisicao',AREA).values() if r['feature']==o['feature'] and a<=r['ts']<=now and r['status']!='recusada' and (g:=good(x,o,r)) is not None];n=len(v);bad=v.count(False)
    if not n:return dict(amostra=0,atual=None,permitidos=None,erros=0,consumo=None)
    allow=n*(100-o['target'])/100;return dict(amostra=n,atual=round(100*(n-bad)/n,3),permitidos=round(allow,3),erros=bad,consumo=round(100*bad/allow,1))
def watch(x):
    """Duas janelas: a longa evita ruído, a curta confirma que ainda acontece. Um alerta por objetivo até recuperar."""
    x.role('Operações','Engenharia');now=time.time()+(x.num('ahead',0,10**9,0) if ambiente.trial() else 0);out=[]
    for o in x.items('objetivo').values():
        rate=lambda h:(lambda b:None if b['consumo'] is None else b['consumo']/100)(budget(x,o,now,h));long,short=rate(max(o['hours']/24,1)),rate(max(o['hours']/288,1/12));live=next((a for a in x.items('alerta').values() if a['objective']==o['id'] and a['state']=='Aberto'),None);hot=long is not None and short is not None and long>=o['burn'] and short>=o['burn']
        if hot and not live:x.save('alerta',dict(objective=o['id'],name=o['name'],owner=o['owner'],procedure=o['procedure'],state='Aberto',rate=round(long,2),repeats=0,opened=now),'abrir alerta');out.append(o['name']+': aberto')
        elif hot:x.save('alerta',dict(live,repeats=live['repeats']+1),'repetir alerta');out.append(o['name']+': repetido, sem novo aviso')
        elif live and (short is None or short<1) and (long is None or long<o['burn']):x.save('alerta',dict(live,state='Recuperado',closed=now),'recuperar alerta');out.append(o['name']+': recuperado')
    return dict(alertas=out or 'Nada mudou')


# ---------- Exportação opcional ----------
def destination(x):
    x.role('Operações');base=x.text('base',200,5);require(base=='coletor local' and ambiente.trial() or re.fullmatch(r'https://[a-z0-9.-]+(:\d+)?(/[\w./-]*)?',base),422,'Use "coletor local" ou um endereço https');return dict(id=x.save('destino',dict(name=x.text('name',60,3),type=x.pick('type',list(TYPES)),base=base.rstrip('/'),region=x.text('region',60,2),scope=x.many('scope',FEATURES) or ['ensaio'],ref=x.text('ref',70,5),active=False,health='Não testado',dropped=0),'cadastrar destino')['id'])
def otlp(r,spans):
    """Atributos sem conteúdo. IDs de fonte seguem opacos."""
    v=lambda k:{'boolValue':k} if type(k) is bool else {'intValue':str(k)} if type(k) is int else {'doubleValue':k} if type(k) is float else {'stringValue':str(k)[:200]};at=lambda d:[dict(key=k,value=v(i)) for k,i in d.items() if i not in (None,'',[])]
    ns=lambda ms:str(int((r['ts']+ms/1000)*1e9));keep=('tentativa','erro','medida','documentos','negados','retidos','trechos','enviados','abstencao')
    S=[dict(traceId=r['trace'],spanId=r['root'],parentSpanId=r['parent'],name='forgeia.'+r['feature'],kind=2,startTimeUnixNano=ns(0),endTimeUnixNano=ns(r['ms']),status=dict(code=2 if r['status']=='falhou' else 1),attributes=at({'forgeia.schema':r['schema'],'forgeia.request':r['id'],'forgeia.status':r['status'],'http.response.status_code':r['http'],'forgeia.prompt.hash':r['prompt_hash'],'forgeia.prompt.version':r['prompt_version'],'forgeia.config':r['config'],'forgeia.policy':r['policy']}))]
    for s in spans:
        g={'gen_ai.operation.name':'chat','gen_ai.request.model':s.get('modelo'),'gen_ai.response.model':s.get('modelo'),'gen_ai.usage.input_tokens':s.get('entrada'),'gen_ai.usage.output_tokens':s.get('saida')} if s['type']=='modelo' else {'gen_ai.operation.name':'execute_tool','gen_ai.tool.name':s.get('nome')} if s['type']=='ferramenta' else {}
        S.append(dict(traceId=r['trace'],spanId=s['id'],parentSpanId=s['parent'],name=s['name'],kind=1,startTimeUnixNano=ns(s['start']),endTimeUnixNano=ns(s['start']+s['ms']),status=dict(code=2 if s['status']=='falhou' else 1),attributes=at({**g,**{'forgeia.'+k:s.get(k) for k in keep}})))
    return dict(resourceSpans=[dict(resource=dict(attributes=at({'service.name':'forgeia-lab','deployment.environment.name':evo.ENV})),scopeSpans=[dict(scope=dict(name=SCHEMA),spans=S)])])
def queue(x,k,r):
    F=[f for f in x.items('fila',AREA).values() if f['dest']==k['id'] and f['state']=='Pendente']
    if len(F)>=QUEUE:x.save('destino',dict(k,dropped=k['dropped']+1),'descartar por fila cheia',AREA);return
    x.save('fila',dict(dest=k['id'],request=r['id'],state='Pendente',tries=0),'enfileirar exportação',AREA);x.after.append(lambda:flush(x.project,x.actor,k['id']))
def post(k,body):
    if k['base']=='coletor local':
        import coletor103
        base,cred=coletor103.url(),'Bearer ensaio'
    else:
        try:base,cred=k['base'],Path('/run/secrets/traces_'+k['id']).read_text().strip()
        except OSError:return 'Falhou','Credencial ausente no cofre'
    T=TYPES[k['type']];req=urllib.request.Request(base+T['path'],data=json.dumps(body).encode(),method='POST',headers={'Content-Type':'application/json',T['auth']:cred,**T.get('extra',{})})
    try:
        with urllib.request.urlopen(req,timeout=3) as h:p=(json.loads(h.read(100000) or b'{}') or {}).get('partialSuccess') or {};return ('Enviado',f"{p['rejectedSpans']} passos recusados" if int(p.get('rejectedSpans') or 0) else '')
    except urllib.error.HTTPError as e:return ('Pendente' if e.code in (408,429,502,503,504) else 'Falhou'),f'HTTP {e.code}'
    except (OSError,ValueError) as e:return 'Pendente',type(e).__name__
def flush(project,actor,dest):
    """Falha aqui só muda a saúde do destino. A resposta e a auditoria já estão gravadas."""
    try:
        def take(x):
            import sec97
            import gov116
            k=x.get('destino',dest);out=[];host='Coletor local' if k['base']=='coletor local' else k['base'].split('/')[2]
            if gov116.blocked(x.c,x.project,vendor=host,tool=AREA) or gov116.blocked(x.c,x.project,vendor=k['name']) or sec97.standing(x.of(sec97.AREA),host,'observabilidade','Interna',k['base']!='coletor local'):return k,[]
            for f in [f for f in x.items('fila').values() if f['dest']==dest and f['state']=='Pendente'][:20]:
                body=otlp(x.get('requisicao',f['request']),x.alguns('passos',[f['request']]).get(f['request'],{}).get('spans',[]))
                if k['base']!='coletor local':
                    e=sec97.egress(x.of(sec97.AREA),k['base'].split('/')[2],'observabilidade','Interna',body)
                    if not e['ok']:x.save('fila',dict(f,state='Bloqueado',reason=e['motivo']),'bloquear exportação');continue
                    body=json.loads(e['conteudo'])
                else:body=sec97.clean(x.of(sec97.AREA),body)
                out.append((f,body))
            return k,out
        k,todo=evo.within(project,actor,AREA,take);res=[]
        for f,b in todo:
            st,why=post(k,b);res.append((f,st,why))
            if st=='Pendente':break
        def done(x):
            for f,st,why in res:n=f['tries']+1;x.save('fila',dict(f,state='Falhou' if st=='Pendente' and n>=TRIES else st,tries=n,reason=why),'concluir exportação')
            if res:q=x.get('destino',dest);x.save('destino',dict(q,health='Disponível' if res[-1][1]=='Enviado' else 'Indisponível: '+res[-1][2]),'conferir destino')
        evo.within(project,actor,AREA,done);return dict(enviados=sum(r[1]=='Enviado' for r in res),pendentes=sum(r[1]=='Pendente' for r in res))
    except Exception as e:return dict(situacao='Telemetria indisponível: '+type(e).__name__)
def resend(x):x.role('Operações');k=x.get('destino',x.text('id',20));require(k['active'],409,'Destino desativado');out={};x.after.append(lambda:out.update(flush(x.project,x.actor,k['id'])));return dict(resultado=out)
def switch(x):x.role('Operações');k=x.get('destino',x.text('id',20));x.save('destino',dict(k,active=x.args.get('on') is True),'ativar destino' if x.args.get('on') is True else 'desativar destino')
def probe(x):
    """Envia um trace sintético, sem dado do projeto."""
    x.role('Operações');k=x.get('destino',x.text('id',20));t=Trace('ensaio')
    with t.span('modelo','modelo',tentativa=1,provedor='Local',modelo='teste',revisao='1',real=False,entrada=1,saida=1):pass
    r=dict(trace=t.trace,root=t.root,parent='',ts=t.at,ms=1.0,feature='ensaio',status='ok',schema=SCHEMA,id=t.id,http=200,prompt_hash='',prompt_version=None,config='',policy='teste');body=otlp(r,t.spans);out={}
    if k['base']!='coletor local':
        import sec97
        e=sec97.egress(x.of(sec97.AREA),k['base'].split('/')[2],'observabilidade','Interna',body);require(e['ok'],403,'Saída bloqueada: '+e['motivo'])
    def run():st,why=post(k,body);out.update(situacao=st,motivo=why);evo.within(x.project,x.actor,AREA,lambda y:y.save('destino',dict(y.get('destino',k['id']),health='Disponível' if st=='Enviado' else 'Indisponível: '+why),'testar destino'))
    x.after.append(run);return dict(resultado=out)
def collector(x):
    import coletor103
    ambiente.only_trial();x.role('Operações');s=coletor103.server();s.mode=x.pick('mode',['disponível','indisponível','parcial','recusa']);return dict(modo=s.mode,recebidos=len(s.got))


# ---------- Engenharia ----------
def quality(files):
    """Complexidade por função e blocos repetidos de seis linhas. Mede o código, não a pessoa."""
    C=[];blocks=Counter();lines=0
    for n,t in files.items():
        if n.startswith('test'):continue
        try:tree=ast.parse(t)
        except (SyntaxError,ValueError):continue   # código que não compila não tem medida; a compilação já reprovou
        for f in ast.walk(tree):
            if isinstance(f,(ast.FunctionDef,ast.AsyncFunctionDef)):C.append(1+sum(isinstance(k,(ast.If,ast.For,ast.While,ast.ExceptHandler,ast.IfExp,ast.comprehension)) or isinstance(k,ast.BoolOp) and len(k.values)-1 for k in ast.walk(f)))
        L=[l.strip() for l in t.splitlines() if l.strip() and not l.strip().startswith('#')];lines+=len(L);blocks.update('\n'.join(L[i:i+6]) for i in range(len(L)-5))
    rep=sum(v for v in blocks.values() if v>1);tot=sum(blocks.values());return dict(funcoes=len(C),complexidade_media=round(sum(C)/len(C),2) if C else None,complexidade_maxima=max(C) if C else None,duplicacao=round(100*rep/tot,1) if tot else None,linhas=lines)
def engineering(x):
    import ci93,qual96
    G={}
    for r in x.items('execucao',ci93.AREA).values():G.setdefault(r['name'],[]).append(r)
    rows=[]
    for n,v in list(G.items())[-15:]:
        done=[r for r in v if r.get('stages')];q=quality(done[-1]['files']) if done else {};cov=[c['changed'] for r in done for c in r['stages'].values() if c.get('changed') is not None];by={}
        for r in done:by.setdefault(r['sha'],set()).add(next((s['status'] for s in r['stages'].values() if s['tipo']=='testes'),'sem teste'))
        fl=sum({'passou','falhou'}<=s for s in by.values());sec=sorted(r['seconds'] for r in done if r.get('seconds'))
        rows.append([n,len(v),sum(r['state']=='Reprovada' for r in v),sec[len(sec)//2] if sec else None,f'{cov[-1]}%' if cov else None,q.get('complexidade_maxima'),f"{q['duplicacao']}%" if q.get('duplicacao') is not None else None,f'{fl} de {len(by)}'])
    return evo.table(['Projeto','Execuções','Reprovadas','Duração mediana (s)','Cobertura do código alterado','Maior complexidade','Duplicação','Revisões instáveis'],rows)
def agents(x):
    G={}
    for r in x.items('requisicao').values():
        if r['ts']<=time.time():G.setdefault((r['refs'].get('agente') or 'sem agente',r['feature']),[]).append(r)
    out=[]
    for (a,f),v in G.items():
        ms=sorted(r['ms'] for r in v);cost=Counter()
        for r in v:cost.update(r['usage']['custos'])
        n=lambda s:sum(r['status']==s for r in v);unk=sum(r['usage']['sem_tarifa'] for r in v);out.append([a,f,len(v),n('falhou'),n('recusada'),n('abstenção'),sum(r['attempts']-1 for r in v if r['attempts']>1),ms[len(ms)//2],sum(r['usage']['entrada'] for r in v),sum(r['usage']['saida'] for r in v),', '.join(f'{c} {q:.6f}' for c,q in cost.items())+(f' + {unk} sem tarifa' if unk else '') or 'sem chamada'])
    return evo.table(['Agente','Uso','Requisições','Falhas','Recusas','Abstenções','Novas tentativas','Tempo mediano (ms)','Tokens de entrada','Tokens de saída','Custo'],out)


JANELA=5000
def view(x):
    x.ultimos('requisicao',JANELA);F=evo.field;now=time.time();full=x.job!='Autoria';f=x.args;Q=[r for r in x.items('requisicao').values() if r['ts']<=now and (full or r['actor_ref']==ref(x.actor))];Q=[r for r in Q if all(not f.get(k) or r[k]==f[k] for k in ('status','feature','model'))];Q=sorted(Q,key=lambda r:r['ts'],reverse=True)[:200];O=x.items('objetivo').values();ops=x.job=='Operações';passos=x.alguns('passos',[r['id'] for r in Q])
    def req(r):
        e=judged(x,r['id']);u=r['usage'];wrong=e and e['verdict']=='incorreta' and r['http']==200;p=passos.get(r['id'],{}).get('spans',[])
        return evo.card(f"{r['feature']} · {r['id']}",f"HTTP {r['http']} · {r['ms']} ms · {r['attempts']} tentativa(s) · {time.strftime('%d/%m %H:%M',time.localtime(r['ts']))}",(r['model'] or 'sem modelo')+('' if r['real'] or not r['model'] else ' (simulado)')+f" · {u['entrada']} → {u['saida']} tokens estimados"+(' · do cache' if r['cached'] else ''),'Custo: '+(', '.join(f'{c} {v:.6f}' for c,v in u['custos'].items()) or 'sem tarifa cadastrada'),wrong and 'Resposta incorreta apesar do HTTP 200',r['reason'],badge=(e['verdict'] if e else r['status']),key=r['id'],widget=dict(name='Cascata',total=r['ms'],spans=[{k:s.get(k) for k in ('id','name','start','ms','status','tentativa')} for s in p]) if p else None,actions=[evo.action('detail','Ver detalhes',id=r['id'])],forms=[evo.form('evaluate','Avaliar',F('verdict','Resultado','text',VERDICT),F('note','Motivo'),extra=dict(id=r['id']))] if x.job in ('QA','Produto','Engenharia') else [])
    S=[evo.section('Traces','Cada requisição tem um registro, inclusive recusa e falha. O texto não é gravado. A lista traz as 200 mais novas do filtro, e as contas usam as 5.000 mais novas.',cards=[req(r) for r in Q],forms=[evo.form('list','Filtrar',F('status','Situação','text',['ok','abstenção','recusada','falhou'],f.get('status',''),True),F('feature','Uso','text',FEATURES,f.get('feature',''),True),F('model','Modelo','text',list(motor.MODELS),f.get('model',''),True)),evo.form('trial','Fazer pergunta de ensaio' if ambiente.trial() else 'Testar uma pergunta',F('question','Pergunta','textarea'),F('model','Modelo','text',list(motor.MODELS),'local-extrativo-g'),F('demand','Demanda',optional=True),F('agent','Agente',optional=True),F('fault','Falha simulada','text',['timeout','fora do ar','resposta errada'],optional=True)),evo.form('compare','Comparar revisões')])]
    if full:
        B={o['id']:budget(x,o,now) for o in O};S+=[evo.section('Seguir uma história','Informe trace, demanda, commit, versão ou chamado.',open=False,forms=[evo.form('follow','Seguir',F('key','Identificador'))]),
            evo.section('Objetivos e alertas',open=False,cards=[evo.card(o['name'],f"{o['indicator']} de {o['target']}% em {o['hours']} h"+(f" · até {o['limit_ms']} ms" if o['limit_ms'] else ''),f"Agora: {B[o['id']]['atual']}% de {B[o['id']]['amostra']} · orçamento de erro consumido: {B[o['id']]['consumo']}%" if B[o['id']]['amostra'] else 'Sem amostra no período',f"Responsável: {o['owner']}",'Procedimento: '+o['procedure'],badge='Alerta' if any(a['objective']==o['id'] and a['state']=='Aberto' for a in x.items('alerta').values()) else 'Normal',key=o['id']) for o in O],table=evo.table(['Alerta','Situação','Ritmo','Repetições','Responsável'],[[a['name'],a['state'],a['rate'],a['repeats'],a['owner']] for a in list(x.items('alerta').values())[-500:][::-1]]),forms=[evo.form('watch','Conferir alertas'),evo.form('objective','Definir objetivo',F('name','Nome'),F('feature','Uso','text',FEATURES),F('indicator','Indicador','text',['disponibilidade','latência','correção']),F('limit_ms','Limite em ms','number',value=1000),F('target','Meta (%)','number',value=99),F('hours','Período (h)','number',value=24),F('burn','Ritmo que gera alerta','number',value=2),F('owner','Responsável','text',list(evo.access.jobs(x.project))),F('procedure','Procedimento','textarea'))] if x.job in ('Operações','Engenharia') else []),
            evo.section('Por agente',open=False,table=agents(x)),evo.section('Engenharia','Métrica de código não avalia pessoas.',open=False,table=engineering(x))]
    if full:S+=[evo.section('Fontes de conhecimento',open=False,table=evo.table(['Fonte','Classe','Validade'],[[d['title'],d.get('klass','Interna'),d.get('valid_until') or 'sem prazo'] for d in knowledge(x) if d.get('klass','Interna') in clearance(x)]),forms=[evo.form('source','Registrar fonte',F('title','Título'),F('text','Conteúdo','markdown',modelo='procedimento',rascunho='fonte'),F('class','Classe','text',CLASSES,'Interna'),F('valid_until','Válida até','date',optional=True))] if x.can('Editar') else []),
        evo.section('Conectores e política','Exportar é opcional. Se o destino cair, as respostas continuam.',open=False,cards=[evo.card(k['name'],f"{k['type']} · {k['base']} · região {k['region']}",'Envia: '+', '.join(k['scope']),f"Fila: {sum(q['dest']==k['id'] and q['state']=='Pendente' for q in x.items('fila').values())} de {QUEUE} · descartados: {k['dropped']}",k['health'],badge='Ativo' if k['active'] else 'Desativado',key=k['id'],actions=[evo.action('probe','Testar com dado sintético',id=k['id']),evo.action('switch','Desativar' if k['active'] else 'Ativar',not k['active'],id=k['id'],on=not k['active'])]+([evo.action('resend','Reenviar',id=k['id'])] if k['active'] else []) if ops else []) for k in list(x.items('destino').values())[-500:][::-1]],table=evo.table(['Modelo','Entrada por milhão','Saída por milhão','Cache','Moeda','Origem'],[[t['model'],t['input'],t['output'],t['cached'],t['currency'],t['source']] for t in x.items('tarifa').values()],'Tarifas'),forms=[evo.form('destination','Cadastrar destino',F('name','Nome'),F('type','Tipo','text',list(TYPES)),F('base','Endereço',value='coletor local'),F('region','Região',value='local'),F('scope','Usos enviados','multi',FEATURES),F('ref','Referência da credencial',value='cofre:traces')),evo.form('tariff','Cadastrar tarifa',F('model','Modelo','text',list(motor.MODELS)),F('input','Entrada por milhão','number'),F('output','Saída por milhão','number'),F('cached','Cache por milhão','number',value=0),F('currency','Moeda','text',['BRL','USD']),F('source','Origem do preço')),evo.form('policy','Amostragem e retenção',F('sample','Detalhes de (%)','number',value=100),F('days','Consultar por (dias)','number',value=30)),evo.form('collector','Coletor de ensaio',F('mode','Modo','text',['disponível','indisponível','parcial','recusa']))] if ops else [])]
    return dict(title=AREA,intro='Do pedido à resposta, com fontes, tentativas e custo.',sections=S)


OPS={k:globals()[k] for k in ('source','trial','evaluate','detail','compare','tariff','policy','follow','objective','watch','destination','resend','switch','probe','collector')}
READS=('detail','compare','follow','collector')
