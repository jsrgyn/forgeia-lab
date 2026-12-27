"""Etapa 100 · publicação autorizada por plano, canário por unidade estável, sombra sem efeito, feature flags e retorno ao digest anterior."""
import datetime as dt,hashlib,math,random,time
import access,evo,art98,ci93,qual96,sec97
from catalog import digest,require
import ambiente

AREA='Publicações'
ENVS=['laboratório','homologação','produção'];MODES=['manual','aprovada','automática de baixo risco'];STEPS=[5,25,50,100];STRATEGY=['canário','blue-green']
LIMITS=dict(erro=.02,p95=1.3,qualidade=.03,custo=1.5)   # erro absoluto a mais; razão de p95 e custo; queda de qualidade
OPEN=('Autorizada','Em andamento','Pausada')
DEFAULT=dict(laboratório=dict(mode='automática de baixo risco',sample=20,window=0),homologação=dict(mode='aprovada',sample=50,window=0),produção=dict(mode='aprovada',sample=200,window=1800))


def policy(x,env):return x.items('politica',AREA).get(env) or dict(DEFAULT[env],id=env,limits=LIMITS,weekday=3)
def set_policy(x):
    x.role('Operações');env=x.pick('env',ENVS);mode=x.pick('mode',MODES);require(env!='produção' or mode!='automática de baixo risco',403,'Produção sempre exige autorização humana');lim=x.args.get('limits') or LIMITS;require(isinstance(lim,dict) and set(lim)==set(LIMITS) and all(type(v) in (int,float) and 0<=v<=10 for v in lim.values()),422,'Limites inválidos')
    x.save('politica',dict(id=env,mode=mode,sample=x.num('sample',1,100000),window=x.num('window',0,604800),weekday=x.num('weekday',0,6,3),limits=lim),'definir política')


# ---------- Plano ----------
def migration(m):
    """Expandir, migrar e contrair são publicações diferentes; retirar estrutura na mesma versão impede o retorno."""
    err=[]
    if not m:return err,'nenhuma'
    require(isinstance(m,list) and len(m)<=30 and all(isinstance(s,dict) and set(s)=={'fase','sql'} and isinstance(s['sql'],str) for s in m),422,'Migração: lista de fase e sql');phases=[s['fase'] for s in m];order=['expandir','migrar','contrair']
    if any(f not in order for f in phases):return ['Fase de migração desconhecida'],'inválida'
    import re
    if phases!=sorted(phases,key=order.index):err.append('Ordem da migração: expandir, migrar, contrair')
    drop=[s for s in m if re.search(r'(?i)\b(drop|truncate|delete|rename)\b|alter\s+column|set\s+not\s+null',s['sql'])]
    if any(s['fase']!='contrair' for s in drop):err.append('Remoção ou restrição só na fase contrair')
    if 'contrair' in phases and len(set(phases))>1:err.append('Contrair exige publicação própria, depois que a versão anterior sair de uso')
    return err,'irreversível' if drop else 'compatível'
def select(x,demands,commit,dig):
    """Seleção semanal: só entra demanda com decisão vigente para este pacote. As demais saem com motivo."""
    ok,out=[],[]
    for d in demands:g,m=qual96.cleared(x,d,commit,dig);(ok if g else out).append(d if g else f'{d}: {m}')
    return ok,out
FIX=('artifact','digest','previous','stage','strategy','steps','demands','migration','risk','recovery','backup','flags')
def plan_hash(r):return digest({k:r[k] for k in FIX})
def prepare(x):
    x.check('Executar');a=x.get('artefato',x.text('artifact',20),art98.AREA);env=x.pick('env',ENVS);need=ENVS.index(env);have=art98.CHANNELS.index(a['channel']);require(have>=min(need,1),409,'O artefato ainda não foi promovido para homologação');ok,out=select(x,x.many('demands'),a['commit'],a['digest']);require(ok,409,'Nenhuma demanda aprovada: '+'; '.join(out));sec,why=sec97.assess(x,a['digest']);require(sec or env=='laboratório',409,'Segurança: '+'; '.join(why[:4]))
    mig=x.args.get('migration') or [];err,risk=migration(mig);require(not err,422,'; '.join(err));backup,rec=x.args.get('backup') or '',x.args.get('recovery') or '';require(not mig or len(backup)>=5,409,'Migração exige cópia recuperável identificada');require(risk!='irreversível' or len(rec)>=30,409,'Mudança irreversível exige plano próprio de recuperação de dados')
    cur=live(x,a['name'],env);steps=x.args.get('steps') or STEPS;require(isinstance(steps,list) and steps==sorted(set(steps)) and all(type(s) is int and 0<s<=100 for s in steps) and steps[-1]==100,422,'Percentuais crescentes até 100');require(not any(r['name']==a['name'] and r['stage']==env and r['state'] in OPEN for r in x.items('publicacao').values()),409,'Já há publicação aberta deste artefato no ambiente')
    r=dict(name=a['name'],version=a['version'],artifact=a['id'],digest=a['digest'],previous=cur and dict(artifact=cur['artifact'],digest=cur['digest'],version=cur['version']),stage=env,strategy=x.pick('strategy',STRATEGY,'canário'),steps=steps if x.args.get('strategy')!='blue-green' else [100],demands=ok,excluded=out,migration=mig,risk=risk,recovery=rec,backup=backup,flags=x.many('flags'),step=-1,percent=0,state='Preparada',metrics={},history=[],authorization=None);d=x.save('publicacao',dict(r,hash=plan_hash(r)),'preparar publicação')
    if policy(x,env)['mode']=='automática de baixo risco' and risk=='nenhuma':d=x.save('publicacao',dict(d,state='Autorizada',authorization=dict(by='política',hash=d['hash'],at=evo.now())),'autorizar por política')
    return dict(id=d['id'],estado=d['state'],demandas=ok,fora=out,plano=d['hash'])
def live(x,name,env):return next((r for r in reversed(list(x.items('publicacao',AREA).values())) if r['name']==name and r['stage']==env and r['state']=='Ativa'),None)
def edit(x):
    """Qualquer mudança no plano gera outro hash e derruba a autorização."""
    x.check('Executar');r=x.get('publicacao',x.text('id',20));require(r['state'] in ('Preparada','Autorizada'),409);n=dict(r,backup=x.args.get('backup',r['backup']),recovery=x.args.get('recovery',r['recovery']),flags=x.many('flags') or r['flags'],steps=x.args.get('steps') or r['steps']);n['hash']=plan_hash(n);same=n['hash']==r['hash'];x.save('publicacao',dict(n,state=r['state'] if same else 'Preparada',authorization=r['authorization'] if same else None),'alterar plano');return dict(autorizacao='mantida' if same else 'invalidada pela alteração')
def authorize(x):
    x.check('Aprovar entrega');r=x.get('publicacao',x.text('id',20));x.independent(r);require(r['state']=='Preparada',409);require(x.text('plan',64)==r['hash']==plan_hash(r),409,'O plano mudou: confira a versão atual')
    if r['stage']=='produção':
        w=policy(x,'produção')['weekday'];now=x.args.get('clock') if ambiente.trial() and x.args.get('clock') else time.time();require(dt.datetime.fromtimestamp(now,access.people.tz()).weekday()==w,409,'Fora da janela semanal de produção')
    x.save('publicacao',dict(r,state='Autorizada',authorization=dict(by=x.actor,hash=r['hash'],at=evo.now())),'autorizar plano')


# ---------- Tráfego e progressão ----------
def variant(r,unit):
    """Mesma unidade, mesma variante. Aumentar o percentual só acrescenta unidades ao candidato."""
    if r['state']=='Ativa':return 'candidato'
    if r['state'] not in ('Em andamento','Pausada'):return 'estável'
    return 'candidato' if int(hashlib.sha256(f"{r['id']}:{unit}".encode()).hexdigest()[:8],16)%10000<r['percent']*100 else 'estável'
def advance(x):
    x.role('Operações');r=x.get('publicacao',x.text('id',20));require(r['state'] in ('Autorizada','Em andamento'),409,'Publicação não está autorizada ou em andamento');require(r['authorization'] and r['authorization']['hash']==plan_hash(r),409,'Autorização não corresponde ao plano')
    if r['step']>=0:
        v,why=verdict(x,r);require(v=='apto',409,why)
    if r['step']+1>=len(r['steps']):return finish_(x,r)
    r=x.save('publicacao',dict(r,state='Em andamento',step=r['step']+1,percent=r['steps'][r['step']+1],since=time.time(),metrics={}),'avançar canário');return dict(percentual=r['percent'])
def finish_(x,r):
    old=live(x,r['name'],r['stage'])
    if old:x.save('publicacao',dict(old,state='Substituída'),'substituir versão')
    x.save('publicacao',dict(r,state='Ativa',percent=100),'concluir publicação')
    if r['stage']=='produção':a=x.get('artefato',r['artifact'],art98.AREA);x.save('artefato',dict(a,channel='produção',protected=True),'publicar em produção',art98.AREA)
    return dict(estado='Ativa',digest=r['digest'])
def record(x,ident,samples):
    """Soma amostras por variante. Chamado pelo coletor; vazamento ou erro crítico interrompe na hora."""
    r=x.get('publicacao',ident,AREA);require(r['state']=='Em andamento',409,'Sem canário em andamento');m={k:dict(v) for k,v in r['metrics'].items()}
    for v,s in samples:
        k=m.setdefault(v,dict(n=0,errors=0,quality=0.0,qn=0,cost=0.0,leaks=0,critical=0,ms=[]));k['n']+=1;k['errors']+=bool(s.get('error'));k['cost']=round(k['cost']+s.get('cost',0),6);k['leaks']+=bool(s.get('leak'));k['critical']+=bool(s.get('critical'));k['ms']=(k['ms']+[round(s.get('ms',0),2)])[-500:]
        if s.get('quality') is not None:k['quality']+=s['quality'];k['qn']+=1
    r=x.save('publicacao',dict(r,metrics=m),'registrar amostra',AREA);c=m.get('candidato',{})
    if c.get('leaks') or c.get('critical'):return stop(x,r,'vazamento de dados' if c['leaks'] else 'regressão crítica')
    v,why=verdict(x,r)
    if v=='degradado':return stop(x,r,why)
    return dict(estado=r['state'],avaliacao=v,motivo=why)
def stop(x,r,why):x.save('publicacao',dict(r,state='Interrompida',percent=0,reason=why,history=r['history']+[dict(at=evo.now(),event='interrompida',reason=why,metrics=summary(r))]),'interromper automaticamente',AREA);return dict(estado='Interrompida',motivo=why,trafego='100% na versão estável')
def p95(v):return sorted(v)[max(0,math.ceil(.95*len(v))-1)] if v else None
def summary(r):return {k:dict(amostra=m['n'],erro=round(m['errors']/m['n'],4) if m['n'] else None,p95_ms=p95(m['ms']),qualidade=round(m['quality']/m['qn'],4) if m['qn'] else None,custo_medio=round(m['cost']/m['n'],6) if m['n'] else None) for k,m in r['metrics'].items()}
def verdict(x,r):
    p=policy(x,r['stage']);L=p['limits'];s=summary(r);c,e=s.get('candidato'),s.get('estável');n=(c or {}).get('amostra',0)
    if n<p['sample']:return 'aguardando',f"Amostra insuficiente do candidato: {n} de {p['sample']}"
    if r['previous'] and r['percent']<100 and (e or {}).get('amostra',0)<p['sample']:return 'aguardando',f"Amostra insuficiente da versão estável: {(e or {}).get('amostra',0)} de {p['sample']}"
    bad=[];ref=e or dict(erro=0,p95_ms=None,qualidade=None,custo_medio=None)
    if c['erro']-(ref['erro'] or 0)>L['erro']:bad.append(f"erro {c['erro']:.1%} contra {ref['erro'] or 0:.1%}")
    if ref['p95_ms'] and c['p95_ms']>ref['p95_ms']*L['p95']:bad.append(f"p95 {c['p95_ms']} ms contra {ref['p95_ms']} ms")
    if None not in (c['qualidade'],ref['qualidade']) and ref['qualidade']-c['qualidade']>L['qualidade']:bad.append(f"qualidade {c['qualidade']} contra {ref['qualidade']}")
    if ref['custo_medio'] and c['custo_medio']>ref['custo_medio']*L['custo']:bad.append(f"custo {c['custo_medio']} contra {ref['custo_medio']}")
    if bad:return 'degradado','; '.join(bad)
    left=p['window']-(time.time()-r.get('since',0));return ('aguardando',f'Janela de observação: faltam {int(left)} s') if left>0 else ('apto','Dentro dos limites')
def pause(x):x.role('Operações');r=x.get('publicacao',x.text('id',20));require(r['state'] in ('Em andamento','Pausada'),409);x.save('publicacao',dict(r,state='Pausada' if r['state']=='Em andamento' else 'Em andamento'),'pausar ou retomar')
def revert(x):
    """Volta ao digest anterior já verificado. Dado alterado por migração segue o plano de recuperação."""
    x.role('Operações');r=x.get('publicacao',x.text('id',20));require(r['state'] in ('Interrompida','Em andamento','Pausada','Ativa'),409);require(r['previous'],409,'Não há versão anterior neste ambiente');a=x.get('artefato',r['previous']['artifact'],art98.AREA);art98.verify(x,a);require(a['digest']==r['previous']['digest'],409,'Digest anterior divergente');x.save('publicacao',dict(r,state='Revertida',percent=0,reverted=x.actor,reason=x.text('note',400,3)),'reverter');old=next((k for k in reversed(list(x.items('publicacao').values())) if k['digest']==a['digest'] and k['stage']==r['stage'] and k['state'] in ('Substituída','Ativa')),None)
    if old:x.save('publicacao',dict(old,state='Ativa'),'reativar versão anterior')
    return dict(ativo=a['digest'],versao=a['version'],dados='Sem migração: nada a recuperar' if not r['migration'] else 'Migração compatível: estrutura nova permanece' if r['risk']=='compatível' else 'Siga o plano: '+r['recovery'])
def compare(x):r=x.get('publicacao',x.text('id',20));v,w=verdict(x,r) if r['metrics'] else ('sem amostra','Nenhuma medição');return dict(variantes=summary(r) or 'sem amostra',avaliacao=v,motivo=w)
def traffic(x):
    """Tráfego sintético da simulação, com falha controlada opcional."""
    ambiente.only_trial();x.role('Operações','QA');r=x.get('publicacao',x.text('id',20));n=x.num('requests',1,2000,200);f=x.pick('fault',['nenhuma','erros','lentidão','qualidade','vazamento'],'nenhuma');g=random.Random(r['id']+str(r['step']));out=[]
    for i in range(n):
        v=variant(r,f'sessao-{i}');s=dict(ms=g.uniform(20,40),cost=.001,quality=.95,error=False)
        if v=='candidato':
            if f=='erros':s['error']=g.random()<.3
            if f=='lentidão':s['ms']*=3
            if f=='qualidade':s['quality']=.7
            if f=='vazamento':s['leak']=i%7==0
        out.append((v,s))
    return record(x,r['id'],out)|dict(candidato=sum(v=='candidato' for v,_ in out),estavel=sum(v=='estável' for v,_ in out))


# ---------- Feature flags ----------
def flag(x):
    x.check('Editar');k=x.text('key',60,3);until=x.text('until',10,10);sec97.day(until);require(until>evo.now()[:10],422,'A flag precisa de validade futura');x.save('flag',dict(id=k,percent=x.num('percent',0,100),until=until,owner=x.text('owner',60,2),default=False,purpose=x.text('purpose',200,3)),'definir flag')
def flag_on(x,key,unit):
    f=x.items('flag',AREA).get(key)
    if not f or f['until']<evo.now()[:10]:return False
    return int(hashlib.sha256(f'{key}:{unit}'.encode()).hexdigest()[:8],16)%100<f['percent']
def flag_test(x):return {u:flag_on(x,x.text('key',60),u) for u in x.many('units')}


# ---------- Mudanças de IA ----------
AI=['candidato','regressão','sombra','canário','ativo','revertido']
class NoEffects:
    """Ferramentas durante a sombra: leitura liberada, efeito externo recusado e contado."""
    def __init__(s):s.blocked=[]
    def call(s,name,*a,**k):
        if name.startswith('ler:'):return None
        s.blocked.append(name);raise PermissionError('Sombra não executa '+name)
def ai_release(x):
    x.role('Operações');c=x.get('candidato',x.text('scope',60),ci93.AREA);d=ci93.ia_decision(x,c['scope']);prev=x.items('ia').get(c['scope']);require(not prev or prev['state'] in ('ativo','revertido'),409,'Já há mudança em andamento');r=x.save('ia',dict(prev or {},id=c['scope'],scope=c['scope'],revision=c['revision'],parts=c['parts'],stable=(prev or {}).get('active_revision') or None,state='regressão' if d['ok'] else 'candidato',fraction=0,percent=0,seen=[],shadow=dict(n=0,cost=0.0,blocked=0,agree=0),metrics={}),'preparar mudança de IA');return dict(estado=r['state'],motivo=d['motivo'])
def ai_next(x):
    x.role('Operações');r=x.get('ia',x.text('scope',60));d=ci93.ia_decision(x,r['scope']);require(d['ok'] and d['revision']==r['revision'],409,'Regressão: '+(d['motivo'] if not d['ok'] else 'o candidato mudou'));s=r['state'];need=policy(x,'homologação')['sample']
    if s in ('candidato','regressão'):n=dict(state='sombra',fraction=x.num('fraction',1,50,10))
    elif s=='sombra':require(r['shadow']['n']>=need,409,f"Amostra de sombra insuficiente: {r['shadow']['n']} de {need}");n=dict(state='canário',percent=x.num('percent',1,50,5),metrics={},approved=None)
    elif s=='canário':
        v,w=ai_verdict(x,r);require(v=='apto',409,w);x.check('Aprovar entrega');n=dict(state='ativo',previous=r['stable'] and dict(revision=r['stable'],parts=r.get('active_parts')),active_revision=r['revision'],active_parts=r['parts'],percent=100)
    else:require(False,409,'Mudança encerrada')
    x.save('ia',dict(r,**n),'IA: '+n['state']);return dict(estado=n['state'])
def ai_verdict(x,r):return verdict(x,dict(stage='homologação',metrics=r['metrics'],previous=r['stable'] or True,percent=r['percent'],since=0))
def ai_variant(r,unit):return 'candidato' if r['state']=='canário' and int(hashlib.sha256(f"{r['id']}:{r['revision']}:{unit}".encode()).hexdigest()[:8],16)%10000<r['percent']*100 else 'estável'
def ai_answer(x,scope,request,unit,text,stable,candidate,cost=.001):
    """Resposta oficial única. Na sombra o candidato recebe cópia minimizada, sem ferramentas de efeito, e seu custo é somado à parte."""
    r=x.get('ia',scope,AREA);key=digest([scope,request]);prior=next((k for k in r['seen'] if k[0]==key),None)
    if prior:return dict(resposta=prior[1],repetida=True)
    v=ai_variant(r,unit);official=(candidate if v=='candidato' else stable)(text,None);h=int(key[:8],16)%100;sh=dict(r['shadow'])
    if r['state']=='sombra' and h<r['fraction']:
        tools=NoEffects();clean,_=sec97.minimize(x,text)
        try:out=candidate(clean,tools)
        except PermissionError:out=None
        sh=dict(n=sh['n']+1,cost=round(sh['cost']+cost,6),blocked=sh['blocked']+len(tools.blocked),agree=sh['agree']+(out==official))
    r=x.save('ia',dict(r,seen=(r['seen']+[[key,evo.mask(sec97.minimize(x,str(official))[0])[:200]]])[-300:],shadow=sh),'responder',AREA);return dict(resposta=official,variante=v,repetida=False)
def ai_record(x,scope,samples):
    r=x.get('ia',scope,AREA);require(r['state']=='canário',409);t=dict(id=r['id'],stage='homologação',state='Em andamento',metrics=r['metrics'],percent=r['percent'],previous=True,since=0,history=[]);m={k:dict(v) for k,v in t['metrics'].items()}
    for v,s in samples:k=m.setdefault(v,dict(n=0,errors=0,quality=0.0,qn=0,cost=0.0,leaks=0,critical=0,ms=[]));k['n']+=1;k['errors']+=bool(s.get('error'));k['cost']+=s.get('cost',0);k['leaks']+=bool(s.get('leak'));k['critical']+=bool(s.get('critical'));k['ms']=(k['ms']+[s.get('ms',0)])[-500:];k['quality']+=s.get('quality',0);k['qn']+='quality' in s
    r=dict(r,metrics=m);c=m.get('candidato',{});v,w=ai_verdict(x,r)
    if c.get('leaks') or c.get('critical') or v=='degradado':w='vazamento ou regressão crítica' if c.get('leaks') or c.get('critical') else w;x.save('ia',dict(r,state='revertido',percent=0,reason=w),'reverter IA automaticamente',AREA);return dict(estado='revertido',motivo=w,ativa=r['stable'])
    x.save('ia',r,'amostra de IA',AREA);return dict(estado='canário',avaliacao=v,motivo=w)
def ai_revert(x):x.role('Operações');r=x.get('ia',x.text('scope',60));p=r.get('previous');require(r['state'] in ('sombra','canário') or p,409,'Sem versão anterior');x.save('ia',dict(r,state='revertido',percent=0,**(dict(active_revision=p['revision'],active_parts=p['parts']) if r['state']=='ativo' else {})),'reverter IA');return dict(ativa=p['revision'] if r['state']=='ativo' else r['stable'])


def view(x):
    F=evo.field;A=[a for a in x.items('artefato',art98.AREA).values() if not a['archived']];R=sorted(x.items('publicacao').values(),key=lambda r:r['created'],reverse=True)[:500];cards=[];ops=x.job=='Operações'
    for r in R:
        e=dict(id=r['id']);s=summary(r);act=[evo.action('compare','Comparar versões',**e)];forms=[]
        if ops:
            if r['state'] in ('Autorizada','Em andamento'):act.append(evo.action('advance','Avançar',True,**e))
            if r['state'] in ('Em andamento','Pausada'):act.append(evo.action('pause','Pausar' if r['state']=='Em andamento' else 'Retomar',**e))
            if r['state']=='Preparada' and r['author']!=x.actor:act.append(evo.action('authorize','Autorizar este plano',True,plan=r['hash'],**e))
            if r['previous'] and r['state'] in ('Interrompida','Em andamento','Pausada','Ativa'):forms.append(evo.form('revert','Voltar à versão anterior',F('note','Motivo'),extra=e,confirm=True))
            if r['state']=='Em andamento' and ambiente.trial():forms.append(evo.form('traffic','Tráfego sintético',F('requests','Pedidos','number',value=400),F('fault','Falha controlada','text',['nenhuma','erros','lentidão','qualidade','vazamento'],'nenhuma'),extra=e))
        cards.append(evo.card(f"{r['name']} {r['version']} → {r.get('stage','')}",f"{r['strategy']} · {r['percent']}% · plano {r['hash'][:12]}",'Demandas: '+', '.join(r['demands']),r['excluded'] and 'Fora da seleção: '+'; '.join(r['excluded']),f"Migração: {r['risk']}",r.get('reason') and 'Motivo: '+r['reason'],r['previous'] and f"Retorno: {r['previous']['version']} · {r['previous']['digest'][:19]}…",badge=r['state'],key=r['id'],actions=act,forms=forms,table=evo.table(['Variante','Amostra','Erro','p95 (ms)','Qualidade','Custo médio'],[[k,v['amostra'],v['erro'],v['p95_ms'],v['qualidade'],v['custo_medio']] for k,v in s.items()]) if s else None))
    return dict(title=AREA,intro='A autorização vale para um plano. Alterar o plano exige nova autorização.',sections=[evo.section('Preparar',forms=[evo.form('prepare','Preparar publicação',F('artifact','Artefato','text',[dict(id=a['id'],name=f"{a['name']} {a['version']} · {a['channel']}") for a in A[-30:]]),F('env','Ambiente','text',ENVS),F('strategy','Estratégia','text',STRATEGY,'canário'),F('demands','Demandas, separadas por vírgula'),F('migration','Migração em JSON','json',optional=True),F('backup','Cópia recuperável',optional=True),F('recovery','Plano de recuperação de dados','textarea',optional=True))]),evo.section(f'Publicações · {len(cards)}',cards=cards),
        evo.section('Mudanças de IA','Candidato → regressão → sombra → canário → ativo. Sem amostra, não avança.',open=False,forms=[evo.form('ai_release','Preparar mudança de IA',F('scope','Escopo','text',[c['id'] for c in x.items('candidato',ci93.AREA).values()]))] if ops else [],cards=[evo.card(r['scope'],f"Revisão {r['revision'][:12]} · ativa {(r.get('active_revision') or 'nenhuma')[:12]}",f"Sombra: {r['shadow']['n']} amostra(s), custo {r['shadow']['cost']}, {r['shadow']['blocked']} efeito(s) recusado(s)",r.get('reason') and 'Motivo: '+r['reason'],badge=r['state'],key=r['id'],actions=([evo.action('ai_next','Próximo estado',True,scope=r['id'])] if r['state'] in ('candidato','regressão','sombra','canário') else [])+([evo.action('ai_revert','Reverter',True,scope=r['id'])] if r['state'] in ('sombra','canário') or r.get('previous') else []) if ops else []) for r in evo.novos(x.items('ia').values())]),
        evo.section('Feature flags',open=False,forms=[evo.form('flag','Definir flag',F('key','Chave'),F('percent','Percentual','number',value=0),F('until','Validade','date'),F('owner','Responsável'),F('purpose','Finalidade')),evo.form('flag_test','Testar flag',F('key','Chave'),F('units','Unidades, separadas por vírgula'))],table=evo.table(['Chave','Percentual','Validade','Responsável'],[[f['id'],f['percent'],f['until']+(' · vencida: desligada' if f['until']<evo.now()[:10] else ''),f['owner']] for f in x.items('flag').values()])),
        evo.section('Políticas por ambiente',open=False,forms=[evo.form('set_policy','Definir política',F('env','Ambiente','text',ENVS),F('mode','Modo','text',MODES),F('sample','Amostra mínima','number',value=50),F('window','Janela em segundos','number',value=0),F('weekday','Dia da janela (0 é segunda)','number',value=3))] if ops else [],table=evo.table(['Ambiente','Modo','Amostra','Janela (s)'],[[k,policy(x,k)['mode'],policy(x,k)['sample'],policy(x,k)['window']] for k in ENVS]))])


OPS={k:globals()[k] for k in ('set_policy','prepare','edit','authorize','advance','pause','revert','compare','traffic','flag','flag_test','ai_release','ai_next','ai_revert')}
READS=('compare','flag_test')
