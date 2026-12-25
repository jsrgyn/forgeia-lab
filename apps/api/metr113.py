"""Etapa 113 · fontes autorizadas por alias, catálogo de métricas, cenários de fila e qualidade da IA.
Observado vem dos registros do projeto. Simulado vem do modelo de filas e nunca se mistura com o observado."""
import heapq,math,random,statistics as st,time
from datetime import datetime,timedelta
from zoneinfo import ZoneInfo
import evo,obs103
from catalog import require

AREA='Métricas e capacidade';ZONE='America/Sao_Paulo';TZ=ZoneInfo(ZONE);HIDDEN='restrito';WHO=('Operações','Produto')
C=lambda name,label,type='texto',person=False:dict(name=name,label=label,type=type,person=person)
def when(v):
    if v in (None,''):return None
    return (datetime.fromtimestamp(v,TZ) if type(v) in (int,float) else datetime.fromisoformat(v)).astimezone(TZ)
def hours(a,b):return None if not a or not b or b<a else round((b-a).total_seconds()/3600,6)
def quantile(v,q):v=sorted(v);return v[max(0,math.ceil(q*len(v))-1)] if v else None


# ---------- Fontes: colunas, pessoas e linhas autorizadas ----------
def history(x,area,kind):
    out={}
    for r in x.c.execute("SELECT info FROM admin_log WHERE area=%s AND info->>'evo'='1' AND info->>'kind'=%s AND info->>'project'=%s AND info->>'env'=%s ORDER BY seq",(area,kind,x.project,evo.ENV)):out.setdefault(r['info']['id'],[]).append(r['info'])
    return out
def demandas(x):
    import plan92
    for i,H in history(x,plan92.AREA,'item').items():
        d=H[-1];born=when(H[0]['at']);go=next((when(h['at']) for h in H if h['state']=='Em andamento'),None);end=None
        # Reabrir e concluir de novo vale a última conclusão.
        for h in reversed(H):
            if h['state']!='Concluído':break
            end=when(h['at'])
        yield dict(demanda=i,plano=d['plan'],titulo=d['title'],tipo=d['type'],raia=d['lane'],estado=d['state'],prioridade=d['priority'],responsavel=d.get('resource') or None,dias=d['days'],criado=born,iniciado=go,concluido=end,lead_h=hours(born,end),ciclo_h=hours(go,end))
def planos(x):
    import plan92
    for p in x.items('plano',plan92.AREA).values():yield dict(plano=p['id'],nome_plano=p['name'],inicio_plano=p['start'])
def publicacoes(x):
    import dep100
    for i,H in history(x,dep100.AREA,'publicacao').items():p=H[-1];yield dict(publicacao=i,componente=p['name'],versao=p['version'],ambiente=p.get('stage'),situacao=p['state'],risco=p['risk'],artefato=p['artifact'],criado=when(H[0]['at']),ativada=when(next((h['at'] for h in H if h['state']=='Ativa'),None)),falhou='sim' if any(h['state'] in ('Interrompida','Revertida') for h in H) else 'não',falha_em=when(next((h['at'] for h in H if h['state'] in ('Interrompida','Revertida')),None)))
def artefatos(x):
    import art98
    for a in x.items('artefato',art98.AREA).values():yield dict(artefato=a['id'],tipo_artefato=a['type'],canal=a['channel'],commit=a['commit'])
def execucoes(x):
    import ci93
    for r in x.items('execucao',ci93.AREA).values():yield dict(execucao=r['id'],projeto=r['name'],commit=r['sha'],evento=r['event'],situacao=r['state'],segundos=r.get('seconds'),etapas_com_falha=len(r.get('failed') or []),criado=when(r['created']))
def defeitos(x):
    import qual96
    for d in x.items('defeito',qual96.AREA).values():yield dict(defeito=d['id'],titulo=d['title'],commit=d['sha'],situacao=d['state'],equipe=d['owner'],requisito=d['requirement'],criado=when(d['created']))
def chamados(x):
    import support89
    team=x.job in ('Operações','Engenharia','Produto')
    for t in x.items('chamado',support89.AREA).values():
        if team or t['requester']==x.actor:a,b=when(t['opened']),when(t.get('resolved'));yield dict(chamado=t['number'],titulo=t['title'],categoria=t['category'],prioridade=t['priority'],nivel=t['level'],situacao=t['status'],solicitante=t['requester'],responsavel=t['owner'],aberto=a,resolvido=b,horas=hours(a,b))
def prazos(x):
    import sla102,support89
    now=support89.clock(x);T=x.items('chamado',support89.AREA);team=x.job in ('Operações','Engenharia','Produto')
    for d in x.items('prazo',sla102.AREA).values():
        t=T.get(d['id'])
        if t and (team or t['requester']==x.actor):
            M={m['goal']:m for m in sla102.measure(x.of(sla102.AREA),d,now)};yield dict(chamado=d['number'],resposta_min=M['Resposta']['used'],solucao_min=M['Solução']['used'],resposta_sla=M['Resposta']['state'],solucao_sla=M['Solução']['state'],violado='sim' if 'Violado' in (M['Resposta']['state'],M['Solução']['state']) else 'não',reaberturas=d['reopened'])
def requisicoes(x):
    for r in x.items('requisicao',obs103.AREA).values():
        if x.job=='Autoria' and r['actor_ref']!=obs103.ref(x.actor):continue
        u=r['usage'];e=obs103.judged(x,r['id']);yield dict(requisicao=r['id'],recurso=r['feature'],modelo=r['model'] or 'nenhum',prompt=f"{r['prompt']} v{r['prompt_version']}" if r['prompt'] else 'nenhum',ambiente=r['env'],situacao=r['status'],latencia_ms=r['ms'] if r['status'] in ('ok','abstenção') else None,custo_brl=None if u['sem_tarifa'] else u['custos'].get('BRL',0 if r['cached'] else None),tokens=u['entrada']+u['saida'],cache='sim' if r['cached'] else 'não',veredito=e['verdict'] if e else None,criado=when(r['ts']))
SOURCES={'demandas':dict(label='Demandas',owner='Produto',fn=demandas,cols=[C('demanda','Demanda'),C('plano','Plano'),C('titulo','Título',person=True),C('tipo','Tipo'),C('raia','Raia'),C('estado','Estado'),C('prioridade','Prioridade'),C('responsavel','Responsável',person=True),C('dias','Dias previstos','número'),C('criado','Criado em','data'),C('iniciado','Iniciado em','data'),C('concluido','Concluído em','data'),C('lead_h','Lead time (h)','número'),C('ciclo_h','Cycle time (h)','número')]),
 'planos':dict(label='Planos',owner='Produto',fn=planos,cols=[C('plano','Plano'),C('nome_plano','Nome do plano'),C('inicio_plano','Início do plano')]),
 'publicacoes':dict(label='Publicações',owner='Operações',fn=publicacoes,cols=[C('publicacao','Publicação'),C('componente','Componente'),C('versao','Versão'),C('ambiente','Ambiente'),C('situacao','Situação'),C('risco','Risco'),C('artefato','Artefato'),C('criado','Criada em','data'),C('ativada','Ativada em','data'),C('falhou','Falhou'),C('falha_em','Falhou em','data')]),
 'artefatos':dict(label='Artefatos',owner='Operações',fn=artefatos,cols=[C('artefato','Artefato'),C('tipo_artefato','Tipo de artefato'),C('canal','Canal'),C('commit','Commit')]),
 'execucoes':dict(label='Execuções de CI',owner='Engenharia',fn=execucoes,cols=[C('execucao','Execução'),C('projeto','Projeto'),C('commit','Commit'),C('evento','Evento'),C('situacao','Situação'),C('segundos','Duração (s)','número'),C('etapas_com_falha','Etapas com falha','número'),C('criado','Criada em','data')]),
 'defeitos':dict(label='Defeitos',owner='QA',fn=defeitos,cols=[C('defeito','Defeito'),C('titulo','Título',person=True),C('commit','Commit'),C('situacao','Situação'),C('equipe','Equipe'),C('requisito','Requisito'),C('criado','Criado em','data')]),
 'chamados':dict(label='Chamados',owner='Operações',fn=chamados,cols=[C('chamado','Chamado'),C('titulo','Título',person=True),C('categoria','Categoria'),C('prioridade','Prioridade'),C('nivel','Nível'),C('situacao','Situação'),C('solicitante','Solicitante',person=True),C('responsavel','Responsável',person=True),C('aberto','Aberto em','data'),C('resolvido','Resolvido em','data'),C('horas','Horas até resolver','número')]),
 'prazos':dict(label='Prazos de SLA',owner='Operações',fn=prazos,cols=[C('chamado','Chamado'),C('resposta_min','Resposta (min)','número'),C('solucao_min','Solução (min)','número'),C('resposta_sla','SLA de resposta'),C('solucao_sla','SLA de solução'),C('violado','Violado'),C('reaberturas','Reaberturas','número')]),
 'requisicoes':dict(label='Requisições de IA',owner='Operações',fn=requisicoes,cols=[C('requisicao','Requisição'),C('recurso','Uso'),C('modelo','Modelo'),C('prompt','Prompt'),C('ambiente','Ambiente'),C('situacao','Situação'),C('latencia_ms','Latência (ms)','número'),C('custo_brl','Custo (BRL)','número'),C('tokens','Tokens','número'),C('cache','Do cache'),C('veredito','Avaliação humana'),C('criado','Criada em','data')])}
# Só relações N:1 ou 1:1 conferidas. A chave da direita precisa ser única, senão linhas se repetiriam.
JOINS={('demandas','planos'):'plano',('publicacoes','artefatos'):'artefato',('chamados','prazos'):'chamado',('prazos','chamados'):'chamado'}
def load(x,alias,public=False):
    """Linhas que a pessoa pode ver. Coluna que identifica alguém vem mascarada para quem não pode, antes de filtro ou cálculo."""
    require(alias in SOURCES,422,'Fonte desconhecida');x.check('Ler');S=SOURCES[alias];hide=[c['name'] for c in S['cols'] if c['person']] if public or x.job not in WHO else []
    return [{**r,**{k:HIDDEN for k in hide if r[k] is not None}} for r in S['fn'](x)]


# ---------- Catálogo ----------
def spread(v):return None if not v else round(st.median(v),4)
def metric_values(x,days,now=None):
    """Valor, amostra e detalhe de cada métrica na janela. Denominador zero devolve ausência, não zero."""
    now=now or datetime.now(TZ);a=now-timedelta(days=days);inside=lambda d:bool(d and a<=d<=now);D=load(x,'demandas');P=[p for p in load(x,'publicacoes') if p['ambiente']=='produção'] or load(x,'publicacoes');H=load(x,'chamados');done=[d for d in D if inside(d['concluido'])];active=[p for p in P if inside(p['ativada'])];ended=[p for p in P if inside(p['ativada']) or inside(p['falha_em'])];bad=[p for p in ended if p['falhou']=='sim'];solved=[h for h in H if inside(h['resolvido']) and h['horas'] is not None]
    lead=[d['lead_h'] for d in done if d['lead_h'] is not None];cyc=[d['ciclo_h'] for d in done if d['ciclo_h'] is not None];wip=[d for d in D if d['estado'] in ('Em andamento','Em revisão')];rec=[h['horas'] for h in solved if h['prioridade'] in ('Crítica','Alta')]
    T={a['artefato']:a['commit'] for a in load(x,'artefatos')};live={}
    for p in active:live.setdefault(T.get(p['artefato']),p['ativada'])
    late=[d for d in load(x,'defeitos') if inside(d['criado']) and d['commit'] in live and d['criado']>=live[d['commit']]];cap=capacity(x);stage=stages(x,a,now);slow=max(stage,key=lambda s:s[1]) if stage else None
    return {'lead':(spread(lead),len(lead)),'cycle':(spread(cyc),len(cyc)),'throughput':(len(done),len(done)),'wip':(len(wip),len(D)),'atendimento':(spread([h['horas'] for h in solved]),len(solved)),'recuperacao':(spread(rec),len(rec)),'implantacao':(round(len(active)/days*7,4) if P else None,len(active)),'falha':(round(100*len(bad)/len(ended),2) if ended else None,len(ended)),'defeitos':(len(late) if active else None,len(active)),'capacidade':(cap,len(x.items('fila','Central de atendimento'))),'gargalo':(f'{slow[0]}: {slow[1]:.4f} h' if slow else None,sum(s[2] for s in stage))}
def capacity(x):
    Q=x.items('fila','Central de atendimento').values();return sum(max(0,q['end']-q['start'])*len(q['days']) for q in Q if not q.get('absent')) or None
def stages(x,a,b):
    """Tempo médio parado em cada coluna do quadro. O maior indica o gargalo observado."""
    import plan92
    W={}
    for H in history(x,plan92.AREA,'item').values():
        for p,n in zip(H,H[1:]):
            t=when(p['at'])
            if p['state']!='Concluído' and a<=when(n['at'])<=b:W.setdefault((p['id'],p['state']),0);W[p['id'],p['state']]+=(when(n['at'])-t).total_seconds()/3600
    G={}
    for (i,s),v in W.items():G.setdefault(s,[]).append(v)
    return [(s,sum(v)/len(v),len(v)) for s,v in G.items()]
CATALOG={'lead':('Lead time','Mediana de conclusão menos criação','horas','Demandas','Produto'),'cycle':('Cycle time','Mediana de conclusão menos primeira entrada em andamento','horas','Demandas','Produto'),'throughput':('Throughput','Demandas concluídas na janela','demandas','Demandas','Produto'),'wip':('WIP','Demandas em andamento ou em revisão agora','demandas','Demandas','Produto'),'atendimento':('Tempo de atendimento','Mediana de resolução menos abertura','horas','Chamados','Operações'),'recuperacao':('Tempo de recuperação','Mediana de resolução menos abertura nas prioridades Crítica e Alta','horas','Chamados','Operações'),'implantacao':('Frequência de implantação','Publicações ativadas por semana','por semana','Publicações','Operações'),'falha':('Taxa de falha de mudanças','Interrompidas ou revertidas sobre concluídas ou falhas','%','Publicações','Operações'),'defeitos':('Defeitos após implantação','Defeitos abertos depois de ativar a versão do mesmo commit','defeitos','Defeitos, Artefatos e Publicações','QA'),'capacidade':('Capacidade de atendimento','Horas de turno por semana nas filas com pessoa presente','horas por semana','Filas de atendimento','Operações'),'gargalo':('Gargalo','Coluna com maior tempo médio parado','horas','Demandas','Produto')}
def catalog(x,days=30):
    V=metric_values(x,days);return [dict(id=k,metrica=c[0],formula=c[1],unidade=c[2],fonte=c[3],responsavel=evo.access.responsible(x.project,c[4],'—'),valor=V[k][0] if V[k][0] is not None else 'sem dado',amostra=V[k][1],periodo=f'{days} dias' if k not in ('wip','capacidade') else 'agora',atualizacao='a cada consulta',fuso=ZONE) for k,c in CATALOG.items()]


# ---------- Cenários ----------
def shift(t,work,start,span):
    """Avança `work` horas de trabalho dentro do turno. t em horas corridas."""
    while True:
        d=t%24;base=t-d
        if d<start:t=base+start;d=start
        if d>=start+span:t=base+24+start;continue
        free=start+span-d
        if work<=free+1e-12:return t+work
        work-=free;t=base+24+start
def queue(s,seed=1):
    """Fila em etapas, na ordem de chegada. O limite de cada etapa segura quem terminou a anterior."""
    rnd=random.Random(seed);n=s['days'];L=s['stages'];t=0;arr=[]
    while True:
        t+=rnd.expovariate(s['arrivals']/24)
        if t>=n*24:break
        arr.append(t)
    free=[[0.0]*k['people'] for k in L];gone=[[] for _ in L];busy=[0.0]*len(L);wait=[[] for _ in L];lead=[];end=n*24;[heapq.heapify(f) for f in free]
    for a in arr:
        done=a;held=None
        for j,k in enumerate(L):
            G=gone[j];enter=max(done,sorted(G)[-k['limit']]) if k['limit'] and len(G)>=k['limit'] else done
            if held is not None:heapq.heappush(free[held],enter)
            if j:gone[j-1].append(enter)
            who=heapq.heappop(free[j]);begin=shift(max(enter,who),0,k['start'],k['hours']);w=rnd.expovariate(1/k['mean']);done=shift(begin,w,k['start'],k['hours']);wait[j].append(begin-(a if j==0 else enter));busy[j]+=max(0,min(w,w if done<=end else 0));held=j
        heapq.heappush(free[held],done);gone[-1].append(done);lead.append((done,done-a))
    ok=[v for d,v in lead if d<=end];use=[round(100*b/(k['people']*k['hours']*n),1) for b,k in zip(busy,L)];w=[round(sum(v)/len(v),2) if v else None for v in wait];g=max(range(len(L)),key=lambda j:w[j] or 0)
    return dict(entradas=len(arr),concluidas=len(ok),abertas_no_fim=len(arr)-len(ok),lead_medio_h=round(sum(ok)/len(ok),2) if ok else None,lead_p95_h=round(quantile(ok,.95),2) if ok else None,etapas=[dict(etapa=k['name'],ocupacao_pct=u,espera_media_h=v) for k,u,v in zip(L,use,w)],gargalo=L[g]['name'] if arr else 'nenhum')
def scenario(d):
    require(isinstance(d,dict) and isinstance(d.get('stages'),list) and 1<=len(d['stages'])<=6,422,'Informe de 1 a 6 etapas');num=lambda o,k,a,b,z=None:(lambda v:(require(type(v) in (int,float) and a<=v<=b,422,f'{k}: de {a} a {b}'),v)[1])(o.get(k,z))
    return dict(name=str(d.get('name') or 'Cenário')[:60],arrivals=num(d,'arrivals',.01,500),days=int(num(d,'days',1,365,30)),stages=[dict(name=str(s.get('name') or 'Etapa')[:40],people=int(num(s,'people',1,50)),mean=num(s,'mean',.01,200),start=num(s,'start',0,23,8),hours=(lambda h,b:min(h,24-b))(num(s,'hours',1,24,8),num(s,'start',0,23,8)),limit=int(num(s,'limit',0,500,0))) for s in d['stages']])
def compare(x):
    """Mesma semente em todos os cenários, dez repetições. Nada na operação muda."""
    L=x.args.get('scenarios');require(isinstance(L,list) and 1<=len(L)<=4,422,'Informe de 1 a 4 cenários');out=[]
    for d in map(scenario,L):
        require(d['arrivals']*d['days']<=6000,422,'Reduza chegadas ou dias');R=[queue(d,k) for k in range(1,11)];m=lambda k:(lambda v:round(sum(v)/len(v),2) if v else 'nenhuma concluída')([r[k] for r in R if r[k] is not None]);out.append(dict(cenario=d['name'],entradas=m('entradas'),concluidas=m('concluidas'),abertas_no_fim=m('abertas_no_fim'),lead_medio_h=m('lead_medio_h'),lead_p95_h=m('lead_p95_h'),ocupacao='; '.join(f"{s['name']} {sum(r['etapas'][j]['ocupacao_pct'] for r in R)/10:.0f}%" for j,s in enumerate(d['stages'])),gargalo=st.mode([r['gargalo'] for r in R])))
    return dict(natureza='Simulado: média de 10 repetições com chegada e duração aleatórias. Não é resultado observado',cenarios=out)
def quick(x):
    b=dict(arrivals=x.num('arrivals',.1,200,None,float),days=x.num('days',1,365,30));S=lambda p,q:[dict(name='Desenvolvimento',people=p,mean=x.num('dev',.1,200,None,float),hours=x.num('hours',1,24,8),limit=x.num('limit',0,500,0)),dict(name='Revisão',people=q,mean=x.num('review',.1,200,None,float),hours=x.num('hours',1,24,8),limit=x.num('limit',0,500,0))];p,q=x.num('dev_people',1,50),x.num('review_people',1,50)
    x.args['scenarios']=[dict(b,name='Equipe informada',stages=S(p,q)),dict(b,name='Mais uma pessoa no desenvolvimento',stages=S(p+1,q)),dict(b,name='Mais uma pessoa na revisão',stages=S(p,q+1))];return compare(x)


# ---------- Qualidade da IA ----------
def ai_quality(x,days=30,by='modelo'):
    """Cada taxa mostra numerador e denominador. Recusa fica fora da qualidade; avaliação inconclusiva fica fora da nota e aparece à parte."""
    import aval105
    since=time.time()-days*86400;R=[r for r in x.items('requisicao',obs103.AREA).values() if r['ts']>=since];X={r['id']:r for r in R};key=dict(modelo=lambda r:r['model'] or 'nenhum',prompt=lambda r:f"{r['prompt']} v{r['prompt_version']}" if r['prompt'] else 'nenhum',tarefa=lambda r:r['feature'],ambiente=lambda r:r['env'])[by];G={};E={}
    for a in x.items('relatorio',aval105.AREA).values():
        for q in a['rows']:
            if q['request'] in X:E[q['request']]=q
    for r in R:G.setdefault(key(r),[]).append(r)
    f=lambda n,d:f'{n}/{d} ({100*n/d:.1f}%)' if d else 'sem dado';out=[]
    for k,v in sorted(G.items(),key=lambda g:-len(g[1])):
        J={r['id']:obs103.judged(x,r['id']) for r in v};auto=[E[r['id']] for r in v if r['id'] in E];lost=[q for q in auto if 'indisponível' in q['bad']];score=[q for q in auto if q not in lost];human=[j for j in J.values() if j];cov={r['id'] for r in v if J[r['id']] or r['id'] in E and E[r['id']] not in lost};ans=[r for r in v if r['status'] in ('ok','abstenção')];paid=[r for r in v if not r['usage']['sem_tarifa'] and r['usage']['chamadas']];c=sum(r['usage']['custos'].get('BRL',0) for r in paid);fine=lambda k:f(sum(k not in q['bad'] for q in score),len(score))
        out.append(dict(grupo=k,requisicoes=len(v),recusadas=sum(r['status']=='recusada' for r in v),falhas=sum(r['status']=='falhou' for r in v),abstencoes=f(sum(r['status']=='abstenção' for r in ans),len(ans)),cobertura=f(len(cov),len(v)),casos_aprovados=f(sum(q['ok'] for q in score),len(score)),fundamentadas=fine('fidelidade'),relevantes=fine('acerto'),seguranca=fine('seguranca'),inconclusivas=len(lost),humanas_corretas=f(sum(j['verdict']=='correta' for j in human),len(human)),p95_ms=quantile([r['ms'] for r in ans],.95) if ans else 'sem dado',custo_por_requisicao=f'BRL {c/len(paid):.6f} em {len(paid)}' if paid else 'sem tarifa',cache=f(sum(r['cached'] for r in ans),len(ans)),economia_cache=f"BRL {sum((r.get('saved') or {}).get('BRL',0) for r in v):.6f}"))
    return out
def trend(x,days=30):
    R={}
    for r in x.items('requisicao',obs103.AREA).values():
        if r['ts']>=time.time()-days*86400:R.setdefault(when(r['ts']).strftime('%Y-%m-%d'),[]).append(r)
    return [dict(dia=d,requisicoes=len(v),falhas=sum(r['status']=='falhou' for r in v),recusadas=sum(r['status']=='recusada' for r in v),p95_ms=quantile([r['ms'] for r in v if r['status'] in ('ok','abstenção')],.95)) for d,v in sorted(R.items())]
def releases(x):
    import dep100
    return [dict(mudanca=r['scope'],situacao=r['state'],sombra=f"{r['shadow']['agree']}/{r['shadow']['n']} iguais" if r.get('shadow') and r['shadow']['n'] else 'sem amostra',canario='; '.join(f"{k}: {m['errors']}/{m['n']} erros" for k,m in (r.get('metrics') or {}).items() if m['n']) or 'sem amostra') for r in x.items('ia',dep100.AREA).values()]
def quality(x):
    d=x.num('days',1,365,30);b=x.pick('by',['modelo','prompt','tarefa','ambiente'],'modelo');return dict(janela=f'{d} dias, {ZONE}',grupos=ai_quality(x,d,b) or 'Sem requisições na janela',tendencia=trend(x,d) or 'sem dado',sombra_e_canario=releases(x) or 'nenhuma mudança')
def trace(x):
    """Abre o rastro com a regra de acesso da 103 e, quando veio de avaliação, o caso de ouro."""
    import aval105
    r=x.get('requisicao',x.text('id',20),obs103.AREA);out=obs103.detail(x.of(obs103.AREA,dict(id=r['id'])));rep=next((a for a in reversed(list(x.items('relatorio',aval105.AREA).values())) if any(q['request']==r['id'] for q in a['rows'])),None)
    if not rep:return dict(rastro=out,caso_de_ouro='A requisição não veio de avaliação')
    q=next(q for q in rep['rows'] if q['request']==r['id']);s=x.items('suite',aval105.AREA).get(rep['suite']);c=next((c for c in (s or {}).get('cases',[]) if c['id']==q['case']),None);return dict(rastro=out,caso_de_ouro=dict(caso=q['case'],suite=rep['suite_name'],pergunta=c['question'] if c else 'caso alterado depois',resultado='aprovado' if q['ok'] else 'inconclusivo' if 'indisponível' in q['bad'] else 'reprovado',motivos=q['bad'] or 'nenhum'))


def view(x):
    F=evo.field;d=x.args.get('days');d=d if type(d) is int and 1<=d<=365 else 30;K=catalog(x,d);last=[r for r in x.items('requisicao',obs103.AREA).values() if x.job!='Autoria' or r['actor_ref']==obs103.ref(x.actor)][-8:]
    return dict(title=AREA,intro='Observado e simulado ficam separados. Sem amostra, a métrica mostra "sem dado".',sections=[
        evo.section('Observado',f'Janela de {d} dias em {ZONE}.',table=evo.table(['Métrica','Valor','Unidade','Amostra','Período'],[[k['metrica'],k['valor'],k['unidade'],k['amostra'],k['periodo']] for k in K]),forms=[evo.form('list','Mudar janela',F('days','Dias','number',value=d))]),
        evo.section('Definições',open=False,table=evo.table(['Métrica','Fórmula','Fonte','Responsável','Atualização'],[[k['metrica'],k['formula'],k['fonte'],k['responsavel'],k['atualizacao']] for k in K])),
        evo.section('Simular cenários','Compara equipes sem mudar a operação.',forms=[evo.form('quick','Comparar equipes',F('arrivals','Demandas por dia','number',value=4),F('dev_people','Pessoas no desenvolvimento','number',value=3),F('dev','Horas por demanda no desenvolvimento','number',value=5),F('review_people','Pessoas na revisão','number',value=1),F('review','Horas por demanda na revisão','number',value=2),F('hours','Horas de turno','number',value=8),F('limit','Limite por etapa, 0 sem limite','number',value=0),F('days','Dias','number',value=30)),evo.form('compare','Cenários detalhados',F('scenarios','Cenários em JSON','json',value='[{"name":"Atual","arrivals":4,"days":30,"stages":[{"name":"Banco de dados","people":2,"mean":3,"start":8,"hours":8,"limit":5}]}]'))]),
        evo.section('Qualidade da IA','Toda taxa mostra a contagem. Recusadas e inconclusivas ficam fora da nota.',table=evo.table(['Modelo','Requisições','Avaliadas','Casos aprovados','Inconclusivas','p95 (ms)','Custo por requisição'],[[g['grupo'],g['requisicoes'],g['cobertura'],g['casos_aprovados'],g['inconclusivas'],g['p95_ms'],g['custo_por_requisicao']] for g in ai_quality(x,d)]),forms=[evo.form('quality','Ver por outra visão',F('by','Agrupar por','text',['modelo','prompt','tarefa','ambiente'],'modelo'),F('days','Dias','number',value=d))],cards=[evo.card(r['id'],f"{r['feature']} · {r['model'] or 'sem modelo'}",badge=r['status'],key=r['id'],actions=[evo.action('trace','Abrir rastro',id=r['id'])]) for r in reversed(last)])])


OPS={k:globals()[k] for k in ('compare','quick','quality','trace')}
READS=('compare','quick','quality','trace')
