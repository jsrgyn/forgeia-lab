"""Etapa 116 · autonomia por política e modo de emergência.
Parada: `blocked` é consultada por portal, API, GraphQL, MCP, A2A, chat, fila do worker e envios pendentes. Autonomia: sem política aplicável, só observa.
Aprovação humana obrigatória fica no código: política e exceção não passam por cima dela."""
import json,time
import access,evo
from psycopg.types.json import Jsonb
from catalog import digest,require

AREA='Governança e emergência';READS=('simulate','impact')
SCOPES=['Global','Setor','Agente','Fornecedor','Ferramenta'];SECTORS=['Produto','Autoria','Engenharia','QA','Operações'];TEAM={'Qualidade':'QA','Suporte':'Operações'}
LEVELS=['observar','sugerir','executar após aprovação','executar automaticamente'];RISKS=['Baixo','Médio','Alto'];ENVS=['simulation','staging','production'];CLASSES=['Pública','Interna','Pessoal','Sensível'];FIELDS=('action','risk','where','klass','agent','sector')
# ação → (área, operação, risco). O risco vem daqui, nunca de quem pede.
ACTIONS={'responder pergunta':('','','Baixo'),'abrir chamado':('Central de atendimento','open','Baixo'),'comentar chamado externo':('Incidentes e problemas','t_comment','Médio'),'delegar a agente externo':('Agentes externos (A2A)','delegate','Médio'),
    'gerar arquivo de relatório':('Relatórios e painéis','export','Médio'),'publicar relatório':('Relatórios e painéis','publish','Alto'),'promover prompt':('Engenharia de prompts','promote','Alto'),'ativar recurso do catálogo':('Catálogo de recursos','activate','Alto'),
    'ler com ferramenta':('','','Baixo'),'gravar com ferramenta':('','','Baixo'),'agir fora com ferramenta':('','','Médio'),
    # Aceitar no lugar de uma pessoa o que outro agente conferiu. Só com exceção por setor, prazo e amostra.
    'aceitar entrega revisada':('','','Baixo')}
ACEITE='aceitar entrega revisada'
LER,AGIR='ler com ferramenta','agir fora com ferramenta'   # ações das ferramentas do agente
BASE=[dict(id='base',name='Resposta com fonte aprovada',action='responder pergunta',risk='Baixo',where='*',klass='*',agent='*',sector='*',level=LEVELS[3],daily=None),
    dict(id='base-ler',name='Leitura por ferramenta liberada',action='ler com ferramenta',risk='Baixo',where='*',klass='*',agent='*',sector='*',level=LEVELS[3],daily=None),
    dict(id='base-gravar',name='Gravação dentro da fábrica por ferramenta liberada',action='gravar com ferramenta',risk='Baixo',where='*',klass='*',agent='*',sector='*',level=LEVELS[3],daily=None),
    dict(id='base-fora',name='Ação para fora por ferramenta liberada',action='agir fora com ferramenta',risk='Médio',where='*',klass='*',agent='*',sector='*',level=LEVELS[2],daily=None),
    dict(id='base-aceite',name='Uma pessoa aceita a entrega que o revisor conferiu',action='aceitar entrega revisada',risk='Baixo',where='*',klass='*',agent='*',sector='*',level=LEVELS[2],daily=None)]
# Conter ou desfazer continua permitido durante a parada.
# Fábrica inativa: nada novo começa. Cadastro da estrutura, das pessoas e consulta continuam, para reabrir ou encerrar em ordem.
CLOSED='Esta fábrica está inativa: o histórico continua disponível, mas trabalho novo não começa. Um administrador pode reativá-la em Fábrica, escritórios e setores'
KEEP=('Estrutura','Pessoas e acesso')
SAFE={('Agentes externos (A2A)','cancel'),('Agentes externos (A2A)','revoke_in'),('Integração e entrega contínuas','cancel'),('Custos e orçamento','release'),('Custos e orçamento','lose'),('Segurança e privacidade','vendor_decide'),('Segurança e privacidade','term')}


# ---------- Consulta da parada ----------
def stops(c,project):
    return [r['info'] for r in c.execute("SELECT DISTINCT ON (info->>'id') info FROM admin_log WHERE area=%s AND info->>'kind'='parada' AND info->>'project'=%s AND info->>'env'=%s ORDER BY info->>'id',seq DESC",(AREA,project,evo.ENV)) if r['info']['state']=='Ativa']
def hits(s,person_job='',team='',agent='',vendor='',tool=''):
    k=s['key'];return s['scope']=='Global' or s['scope']=='Setor' and k in (person_job,TEAM.get(team,team)) or s['scope']=='Agente' and agent and k==agent or s['scope']=='Fornecedor' and vendor and k.casefold()==vendor.casefold() or s['scope']=='Ferramenta' and tool and k==tool
def blocked(c,project,person='',reopen=False,**k):
    """Motivo da suspensão ou vazio. Quem chama já está no contexto do projeto."""
    job=evo.access.jobs(project).get(person,'')
    if not reopen and not evo.access.people.factory(project).active:return CLOSED
    s=next((s for s in stops(c,project) if hits(s,job,**k)),None);return f"Suspenso por emergência ({s['scope']}{': '+s['key'] if s['key'] else ''}): {s['reason']}" if s else ''
def stop(c,project,person='',**k):w=blocked(c,project,person,**k);require(not w,423,w)
def gate(c,project,person,area,op):
    import admin
    if op=='list' or area==AREA or (area,op) in SAFE or admin.reading(area,op):return
    mod=evo.MODULES.get(area)
    if mod and op in getattr(__import__(mod),'READS',()):return
    stop(c,project,person,reopen=area in KEEP,tool=area)
def admit(c,j):
    """Chamada pelo worker logo depois de reservar. Trabalho que voltou à fila durante a drenagem para aqui, sem gastar tentativa."""
    import scheduler
    try:evo.backlog.context(c,j['project'],j['requested_by']);S=[s for s in stops(c,j['project']) if covers(s,j)]
    finally:scheduler.scheduler(c)
    if S:c.execute("UPDATE jobs SET state='pausado',slot=NULL,token=NULL,lease=NULL,attempts=greatest(attempts-1,0),audit=audit||%s WHERE id=%s AND token=%s",(Jsonb([dict(parada=S[0]['id'],antes='fila',utc=evo.now())]),j['id'],j['token']))
    return not S
def covers(s,j):
    agents=[a.get('author') for a in j['audit'] if isinstance(a,dict) and 'agent' in a];return hits(s,evo.access.jobs(j['project']).get(j['requested_by'],''),j['payload'].get('setor',''),agents[-1] if agents else '',tool='Fila de trabalho')


# ---------- Parar, conciliar e retomar ----------
def rows(x,states):return x.c.execute('SELECT id,project,code,specialty,requested_by,payload,state,attempts,audit FROM jobs WHERE project=%s AND state=ANY(%s) ORDER BY id FOR UPDATE',(x.project,states)).fetchall()
def scope_of(x):
    s=x.pick('scope',SCOPES);k=str(x.args.get('key') or '').strip()
    if s=='Global':return s,''
    require(k and len(k)<=120,422,'Informe o alvo da parada');require(s!='Setor' or k in SECTORS,422,'Setor desconhecido');require(s!='Ferramenta' or k in tools(),422,'Ferramenta desconhecida');return s,k
def tools():return ['Fila de trabalho',*evo.MODULES,'IA · Conexões','Webhooks de saída','E-mail','Notificações','Conhecimento · RAG','Biblioteca editorial']
def inflight(x,s):
    """O que já tinha saído ou estava no meio quando a parada começou. O resultado externo é incerto até alguém conferir."""
    import webhooks41
    job=lambda p:evo.access.jobs(x.project).get(p,'');out=[]
    add=lambda t,i,name,why:out.append(dict(key=f'{t}:{i}',type=t,ref=str(i),name=name[:90],why=why,decision=''))
    K=x.items('conexao','Incidentes e problemas')
    for e in x.items('envio','Incidentes e problemas').values():
        if e['state']=='Enviando' and hits(s,job(e['author']),vendor=glpi_name(K[e['conn']]),tool='Incidentes e problemas'):add('envio GLPI',e['id'],e['tool'],'Saiu e não teve resposta registrada')
    P=x.items('parceiro','Agentes externos (A2A)')
    for t in x.items('tarefa','Agentes externos (A2A)').values():
        if t['state'] in ('Na fila','Acompanhando') and (t['tries'] or t['remote_id']) and hits(s,job(t['author']),vendor=P[t['partner']]['name'],agent=P[t['partner']]['name'],tool='Agentes externos (A2A)'):add('agente externo',t['id'],P[t['partner']]['name']+' · '+t['skill'],'O outro agente pode ter recebido ou concluído')
    subs,J=webhooks41.records(x.c)
    for i,j in J.items():
        a=subs.get(j['sub'])
        if j['status']=='Reservada' and a and hits(s,job(a['actor']),vendor=HOOK,tool=webhooks41.AREA):add('webhook',i,a['action'],'Entrega reservada sem resultado')
    return out
HOOK='Webhook local'
def glpi_name(k):return 'GLPI '+k['base'] if k['base']=='contrato local' else k['base'].split('/')[2]
def plan(x,s):J=[j for j in rows(x,['fila','executando']) if covers(s,j)];R=[r for r in x.items('execucao','Integração e entrega contínuas').values() if r['state'] in ('Na fila','Executando') and hits(s,evo.access.jobs(x.project).get(r['author'],''),tool='Integração e entrega contínuas')];return J,R
def impact(x):
    """Prévia: mostra o alcance antes de parar."""
    s=dict(zip(('scope','key'),scope_of(x)));J,R=plan(x,s);return dict(na_fila=sum(j['state']=='fila' for j in J),em_execucao=[f"{j['code']} · {j['specialty']}" for j in J if j['state']=='executando'] or 'nenhum',pipelines=len(R),efeitos_a_conferir=[u['name'] for u in inflight(x,s)] or 'nenhum')
def suspend(x):
    x.role('Operações','Produto');sc,k=scope_of(x);require(not any((s['scope'],s['key'])==(sc,k) for s in stops(x.c,x.project)),409,'Este escopo já está parado');m=x.pick('mode',['drenar','interromper']);why=x.text('reason',300,5);s=dict(id=evo.new(),scope=sc,key=k);J,R=plan(x,s);U=inflight(x,s);held=[]
    for j in J:
        if j['state']=='executando' and m=='drenar':continue
        x.c.execute("UPDATE jobs SET state='pausado',slot=NULL,token=NULL,lease=NULL,audit=audit||%s WHERE id=%s",(Jsonb([dict(parada=s['id'],antes=j['state'],ator=x.actor,utc=evo.now())]),j['id']));held.append(j['id'])
        if j['state']=='executando':U.append(dict(key=f"trabalho:{j['id']}",type='trabalho',ref=str(j['id']),name=f"{j['code']} · {j['specialty']}",why=f"Interrompido na tentativa {j['attempts']}",decision=''))
    for r in R:
        if r['state']=='Executando' and m=='interromper':x.save('execucao',dict(r,state='Cancelada',cancelled='emergência'),'interromper por emergência','Integração e entrega contínuas');U.append(dict(key='pipeline:'+r['id'],type='pipeline',ref=r['id'],name='Pipeline '+r['sha'][:12],why='Interrompido durante a execução',decision=''))
    x.save('parada',dict(s,mode=m,reason=why,seq=x.version,uncertain=U,held=held,state='Ativa'),'parar')
    if m=='interromper':
        import cofre
        def cut(o=x.org):n=cofre.halt(o,sc,k);return dict(_mostrar=dict(envios_encerrados='não confirmado: o serviço de saída não respondeu. Pare-o com quem opera o ambiente' if n is None else n))
        x.after.append(cut)   # depois de confirmar: fecha o que está saindo agora
    return dict(parada=s['id'],retidos=len(held),terminam_sozinhos=sum(j['state']=='executando' for j in J)+sum(r['state']=='Executando' for r in R) if m=='drenar' else 0,efeitos_a_conferir=len(U))
def reconcile(x):
    s=x.get('parada',x.text('id',20));require(s['state']=='Ativa',409,'Parada encerrada');x.role('Operações','Produto','Engenharia');k=x.text('item',120);u=next((u for u in s['uncertain'] if u['key']==k),None);require(u,404,'Efeito fora desta parada');d=x.pick('decision',['repetir','já concluído','descartar']);x.save('parada',dict(s,uncertain=[dict(v,decision=d,evidence=x.text('evidence',400,5),by=x.actor,when=evo.now()) if v['key']==k else v for v in s['uncertain']]),'conciliar efeito');return dict(faltam=sum(not v['decision'] for v in s['uncertain'])-(not u['decision']))
def resume(x):
    """Só depois de conciliar tudo e por outra pessoa. Cada trabalho volta uma vez; o que outra parada ainda cobre continua retido."""
    s=x.get('parada',x.text('id',20));x.role('Operações','Produto');require(s['state']=='Ativa',409,'Parada já encerrada');x.independent(s,'Quem parou não autoriza a retomada');open_=[u['name'] for u in s['uncertain'] if not u['decision']];require(not open_,409,'Concilie antes: '+', '.join(open_[:5]));note=x.text('note',300,5)
    D={u['key']:u['decision'] for u in s['uncertain']};x.save('parada',dict(s,state='Encerrada',resumed=x.actor,note=note,ended=evo.now()),'retomar');others=stops(x.c,x.project);back=kept=dropped=0
    for j in rows(x,['pausado']):
        if not j['audit'] or not isinstance(j['audit'][-1],dict) or j['audit'][-1].get('parada')!=s['id']:continue
        o=next((o for o in others if covers(o,j)),None);d=D.get(f"trabalho:{j['id']}",'repetir');to='cancelado' if d!='repetir' else 'pausado' if o else 'fila';back+=to=='fila';kept+=to=='pausado';dropped+=to=='cancelado'
        x.c.execute('UPDATE jobs SET state=%s,available=clock_timestamp(),audit=audit||%s WHERE id=%s',(to,Jsonb([dict(parada=o['id'],antes='fila',utc=evo.now()) if to=='pausado' else dict(retomada=s['id'],decisao=d,ator=x.actor,utc=evo.now())]),j['id']))
    settle(x,s);restart(x,s);return dict(voltaram_a_fila=back,continuam_retidos=kept,encerrados=dropped)
def settle(x,s):
    import webhooks41
    for u in s['uncertain']:
        if u['decision']=='repetir' or u['type'] in ('trabalho','pipeline'):continue
        why=f"Conciliado na emergência: {u['decision']}"
        if u['type']=='envio GLPI':x.save('envio',dict(x.get('envio',u['ref'],'Incidentes e problemas'),state='Enviado' if u['decision']=='já concluído' else 'Descartado',reason=why),'conciliar','Incidentes e problemas')
        elif u['type']=='agente externo':x.save('tarefa',dict(x.get('tarefa',u['ref'],'Agentes externos (A2A)'),state='Cancelada',problem=why),'conciliar','Agentes externos (A2A)')
        else:j=webhooks41.records(x.c)[1][u['ref']];x.log(x.c,x.org,x.actor,webhooks41.AREA,'conciliar',dict(j,status='Entregue' if u['decision']=='já concluído' else 'Falha'))
def restart(x,s):
    """Pipelines que esperavam e eventos recebidos durante a parada seguem uma única vez, depois do commit."""
    import ci93,inbox42
    for u in s['uncertain']:
        if u['type']=='pipeline' and u['decision']=='repetir':x.save('execucao',dict(x.get('execucao',u['ref'],ci93.AREA),state='Na fila'),'repetir após emergência',ci93.AREA)
    for r in list(x.items('execucao',ci93.AREA).values()):
        if r['state']=='Na fila' and hits(s,evo.access.jobs(x.project).get(r['author'],''),tool=ci93.AREA):x.after.append(lambda r=r:ci93.work(x.project,r['author'],r['id']))
    I={r['i']['id']:(r['i'],r['actor']) for r in x.c.execute("SELECT info i,actor FROM admin_log WHERE area=%s AND seq>%s AND info ? 'fingerprint' ORDER BY seq",(inbox42.AREA,s['seq']))}
    for i,(v,actor) in I.items():
        if v.get('status')=='Recebido':x.after.append(lambda i=i,a=actor:inbox42.process(x.project,a,i))


# ---------- Autonomia ----------
def matches(p,q):return all(p[f] in ('*',q[f]) for f in FIELDS)
def active(x):return [*BASE,*(p for p in x.items('politica',AREA).values() if p['state']=='Ativa')]
def decide(x,action,klass='Interna',agent='',sector='',extra=(),skip='',externo=False,lugar=''):
    """Entre as políticas aplicáveis vale a mais restritiva. Exceção vigente sobe o nível só até o limite humano obrigatório."""
    require(action in ACTIONS and klass in CLASSES,422,'Ação ou classe desconhecida');risk=ACTIONS[action][2];q=dict(action=action,risk=risk,where=evo.ENV,klass=klass,agent=agent,sector=sector or x.job);P=[p for p in [*active(x),*extra] if p['id']!=skip and matches(p,q)];why=[]
    if not P:n=0;why.append('Nenhuma política aplicável: negado por padrão')
    else:n=min(LEVELS.index(p['level']) for p in P);why+=[p['name'] for p in P if LEVELS.index(p['level'])==n]
    # O cadastro do agente só restringe: autonomia mais baixa que a política e ações que ele nunca faz sozinho.
    if agent and action!=LER:
        import roster
        r=roster.roster(x.c,x.org,x.project).get(agent)
        if r:
            top=min(LEVELS.index(r['autonomy']),2 if action in r['approvals'] else 3)
            if top<n:n=top;why=['Limite do cadastro do agente '+r['label']]
    E=next((e for e in x.items('excecao',AREA).values() if e['state']=='Aprovada' and e['until']>time.time() and matches(e,q) and (e.get('lugar') or '') in (('',) if action!=ACEITE else (lugar,)) and LEVELS.index(e['level'])>n),None)
    if E:n=LEVELS.index(E['level']);why=['Exceção temporária: '+E['reason']]
    # A configuração por escopo só restringe, e exceção não passa por cima dela.
    import escopos
    for param,over in () if action==LER else (('autonomia',lambda v:LEVELS.index(v)<n),('classe',lambda v:CLASSES.index(klass)>CLASSES.index(v))):
        s=escopos.value(x.c,x.org,x.project,agent,param)
        if s and over(s['valor']):n=LEVELS.index(s['valor']) if param=='autonomia' else 0;why=[f"{escopos.PARAMS[param]['nome']} definida em {escopos.where(s['origem'])}: {s['valor']}"]
    if n==3:
        L=[p for p in P if p['daily'] is not None and sum(r['auto'] and r['created'][:10]==evo.now()[:10] and matches(p,r['q']) for r in x.items('pedido',AREA).values())>=p['daily']]
        if L:n=2;why=['Limite diário atingido: '+L[0]['name']]
    # Conteúdo de fora no contexto pode ter escrito este pedido: nem política nem exceção dispensam a pessoa.
    if n==3 and externo and (ACTIONS[action][0] or action in (AGIR,ACEITE)):n=2;why=['Há conteúdo externo no contexto do agente: uma pessoa precisa aprovar']
    if n==3 and (risk=='Alto' or klass=='Sensível' and action not in ('responder pergunta',LER)):n=2;why.append('Aprovação humana obrigatória para este risco ou classe')
    return dict(nivel=LEVELS[n],motivos=why,exception=E and E['id'],q=q)
def clean(x):
    v={f:str(x.args.get(f) or '*').strip()[:80] for f in FIELDS};O=dict(action=ACTIONS,risk=RISKS,where=ENVS,klass=CLASSES,sector=SECTORS);[require(v[f]=='*' or v[f] in o,422,'Valor desconhecido em '+f) for f,o in O.items()];return dict(v,level=x.pick('level',LEVELS))
def policy(x):
    x.role('Produto','Operações','Engenharia');d=x.args.get('daily');return dict(id=x.save('politica',dict(clean(x),name=x.text('name',80,3),daily=None if d is None else x.num('daily',0,10000),state='Em revisão'),'propor política')['id'])
def policy_decide(x):
    p=x.get('politica',x.text('id',20));x.role('Produto','Operações');r=x.pick('result',['aprovar','recusar','encerrar'])
    # Encerrar pode afrouxar uma restrição; por isso também exige outra pessoa.
    x.independent(p);require(p['state']==('Ativa' if r=='encerrar' else 'Em revisão'),409,'Situação não permite esta decisão');x.save('politica',dict(p,state=dict(aprovar='Ativa',recusar='Recusada',encerrar='Encerrada')[r],decided=x.actor,note=x.text('note',300,3)),r+' política')
def simulate(x):
    """Compara o que vale hoje com a política proposta, sem gravar."""
    p=dict(clean(x),id='ensaio',name='Política em ensaio',daily=None);who=str(x.args.get('agent') or '');out=[]
    for a in ACTIONS:
        for c in CLASSES:
            for s in SECTORS:
                h=decide(x,a,c,who if who!='*' else '',s);d=decide(x,a,c,who if who!='*' else '',s,[p])
                if h['nivel']!=d['nivel']:out.append(dict(acao=a,classe=c,setor=s,hoje=h['nivel'],depois=d['nivel']))
    past=[r for r in x.items('pedido').values()][-50:];ch=sum(decide(x,r['q']['action'],r['q']['klass'],r['q']['agent'],r['q']['sector'],[p])['nivel']!=r['level'] for r in past);return dict(mudam=out[:60] or 'Nada muda',combinacoes=len(out),pedidos_recentes=f'{ch} de {len(past)} teriam outro tratamento',limite='Risco alto e dado sensível seguem com aprovação humana')
def setores(x):return [dict(id=str(n['id']),name=n['name']) for n in x.c.execute("SELECT id,name FROM nodes WHERE NOT archived AND kind='Setor' ORDER BY name")]
def except_(x):
    x.role('Produto','Operações','Engenharia','QA');v=clean(x);lugar=str(x.args.get('lugar') or '')
    if v['action']==ACEITE:
        require(lugar in [s['id'] for s in setores(x)],422,'Escolha o setor em que a pessoa deixa de conferir tudo');require(x.args.get('amostra') is not None,422,'Diga quantas entregas de cada cem uma pessoa continua conferindo');v.update(lugar=lugar,amostra=x.num('amostra',5,100))
    else:require(not lugar and x.args.get('amostra') is None,422,'Setor e amostra só valem para aceitar entrega revisada')
    require(v['action']!='*' and (v['agent']!='*' or v['sector']!='*' or lugar),422,'A exceção precisa de ação e de agente ou setor');return dict(id=x.save('excecao',dict(v,reason=x.text('reason',300,10),until=time.time()+x.num('hours',1,168)*3600,uses=0,state='Em revisão'),'pedir exceção')['id'])
def except_decide(x):e=x.get('excecao',x.text('id',20));x.role('Produto','Operações');r=x.pick('result',['aprovar','recusar','revogar']);x.independent(e) if r!='revogar' else None;require(e['state']==('Aprovada' if r=='revogar' else 'Em revisão') and (r!='aprovar' or e['until']>time.time()),409,'Exceção vencida ou já decidida');x.save('excecao',dict(e,state=dict(aprovar='Aprovada',recusar='Recusada',revogar='Revogada')[r],decided=x.actor,note=x.text('note',300,3)),r+' exceção')


# ---------- Pedidos de ação ----------
def request(x):
    """Agente ou pessoa pede uma ação da lista. A política decide se só registra, sugere, espera aprovação ou executa."""
    x.check('Executar');a=x.pick('action',[k for k,v in ACTIONS.items() if v[0]]);raw=x.args.get('details') or {}
    if isinstance(raw,str):
        try:raw=json.loads(raw)
        except ValueError:require(False,422,'Detalhes em JSON')
    require(isinstance(raw,dict) and len(evo.encode(raw))<=8000,422,'Detalhes inválidos');k=digest([x.actor,x.text('key',60,4)]);old=next((p for p in x.items('pedido').values() if p['key']==k),None)
    if old:return dict(id=old['id'],situacao=old['state'],repetido=True)
    ag=str(x.args.get('agent') or '')[:80];stop(x.c,x.project,x.actor,agent=ag,tool=ACTIONS[a][0]);d=decide(x,a,x.pick('class',CLASSES,'Interna'),ag,externo=bool(x.args.get('externo')));n=LEVELS.index(d['nivel']);p=x.save('pedido',dict(key=k,q=d['q'],args=raw,level=d['nivel'],why=d['motivos'],auto=n==3,exception=d['exception'],state=['Registrado','Sugerido','Aguardando aprovação','Executando'][n],result=''),'pedir ação')
    if d['exception']:e=x.get('excecao',d['exception']);x.save('excecao',dict(e,uses=e['uses']+1),'usar exceção')
    return dict(id=p['id'],nivel=d['nivel'],motivos=d['motivos'],situacao=p['state'],**(dict(resultado=launch(x,p)) if n==3 else {}))
def de_ferramenta(x,ref,t,args,agente,job,d,canal=None):
    """Pedido de uma chamada só: vale para estes argumentos. Quem retoma o trabalho acha o mesmo pedido pela chave."""
    old=next((p for p in x.items('pedido').values() if p['key']==ref),None)
    if old:return old
    require(len(evo.encode(args))<=20000,422,'O conteúdo é grande demais para uma pessoa conferir. Divida em partes');return x.save('pedido',dict(key=ref,q=d['q'],args=args,level=LEVELS[2],why=d['motivos'],auto=False,exception=None,state='Aguardando aprovação',result='',ferramenta=t.rotulo,rascunho=t.rascunho,trabalho=job['id'],demanda=job['code'],**(dict(canal=canal) if canal else {})),'pedir ação')
def launch(x,p):
    """Executa uma vez, com as permissões de quem pediu. O módulo dono ainda aplica as regras dele."""
    from fastapi import HTTPException
    out={};area,op,_=ACTIONS[p['q']['action']]
    def run():
        try:r=evo.call(x.project,p['author'],area,op,p['args']);st,msg='Executado',', '.join(f'{k}: {v}' for k,v in (r or {}).items() if isinstance(v,(str,int)) and k!='content')[:300]
        except HTTPException as e:st,msg='Falhou',str(e.detail)[:300]
        except Exception as e:st,msg='Resultado incerto','Falha interna: '+type(e).__name__
        evo.within(x.project,p['author'],AREA,lambda y:y.save('pedido',dict(y.get('pedido',p['id']),state=st,result=evo.mask(msg)),'concluir ação'));out.update(situacao=st,detalhe=msg)
    x.after.append(run);return out
def solta(x,p):
    """A decisão devolve à fila o trabalho que esperava por ela."""
    if p.get('ferramenta'):
        import motor
        motor.libera(x.c,x.project,p['trabalho'],p['key'],x.actor)
def approve(x):
    p=x.get('pedido',x.text('id',20));x.role('Produto','Operações','QA');(None if p.get('ferramenta') and evo.access.people.alone(x.c) else x.independent(p));require(p['state']=='Aguardando aprovação',409,'Pedido já decidido');note=x.text('note',300,3)
    if p.get('canal'):
        import canais;canais.decidido(x,p['canal'],x.args.get('result')=='aprovar')
    if x.pick('result',['aprovar','recusar'])=='recusar':x.save('pedido',dict(p,state='Recusado',decided=x.actor,note=note),'recusar ação');solta(x,p);return
    stop(x.c,x.project,p['author'],agent=p['q']['agent'],tool=ACTIONS[p['q']['action']][0]);d=decide(x,p['q']['action'],p['q']['klass'],p['q']['agent'],p['q']['sector']);require(LEVELS.index(d['nivel'])>=(1 if p.get('rascunho') else 2),409,'A política mudou: '+'; '.join(d['motivos']))   # gravar na área da tarefa é sugerir
    if p.get('ferramenta'):x.save('pedido',dict(p,state='Aprovado',decided=x.actor,note=note),'aprovar ação');solta(x,p);return dict(resultado='A chamada foi autorizada. O agente continua.')
    p=x.save('pedido',dict(p,state='Executando',decided=x.actor,note=note),'aprovar ação');return dict(resultado=launch(x,p))


# ---------- Tela ----------
def conteudo(x,p):
    """O que a pessoa lê antes de decidir. Mensagem e formulário vêm do rascunho vivo, que tem prazo; o diário só guarda o número."""
    if not p.get('ferramenta'):return [],{}
    if not p.get('canal'):return [f"Trabalho em {p['demanda']}",*[f'{k}: {v}' for k,v in p['args'].items()]],{}
    if p['state']!='Aguardando aprovação':return [f"Trabalho em {p['demanda']}",f"Mensagem nº {p['canal']} no registro dos canais"],{}
    import canais
    m=canais.mostra(x,p['canal']);return [f"Trabalho em {p['demanda']}",*m.pop('linhas')],m
def view(x):
    import sec97
    F=evo.field;f=evo.form;lead=x.job in ('Operações','Produto');S=x.items('parada');cards=[];U=[]
    for s in reversed(list(S.values())[-500:]):
        live=s['state']=='Ativa';miss=[u for u in s['uncertain'] if not u['decision']];e=dict(id=s['id']);cards.append(evo.card(s['scope']+(': '+s['key'] if s['key'] else ' · todo o projeto'),s['reason'],f"Modo: {s['mode']} · por {s['author']} em {evo.hora(s['created'])}",f"Retomada por {s['resumed']}: {s['note']}" if not live else '',f"{len(miss)} efeito(s) a conferir" if live and miss else '',badge=s['state'],key=s['id'],
            table=evo.table(['Efeito','Por quê','Decisão'],[[u['name'],u['why'],u['decision'] or 'a conferir'] for u in s['uncertain']]) if s['uncertain'] else None,
            forms=([f('reconcile','Conferir efeito',F('item','Efeito','text',[dict(id=u['key'],name=u['name']) for u in miss],miss[0]['key']),F('decision','Decisão','text',['repetir','já concluído','descartar'],'repetir'),F('evidence','O que foi conferido'),extra=e)] if live and miss and x.job in ('Operações','Produto','Engenharia') else [])+([f('resume','Retomar',F('note','Motivo da retomada'),extra=e,confirm=True)] if live and not miss and lead and s['author']!=x.actor else [])))
    names=sorted({v['name'] for v in x.items('fornecedor',sec97.AREA).values()}|{p['name'] for p in x.items('parceiro','Agentes externos (A2A)').values()}|{glpi_name(k) for k in x.items('conexao','Incidentes e problemas').values()}|{HOOK});target=lambda:[F('scope','Escopo','text',SCOPES,'Setor'),F('key','Alvo (vazio no global)',optional=True)]
    who=lambda p:' · '.join(f'{l}: {p[k]}' for k,l in (('action','ação'),('risk','risco'),('where','ambiente'),('klass','classe'),('agent','agente'),('sector','setor')) if p[k]!='*') or 'vale para tudo';sel=lambda:[F('action','Ação','text',['*',*ACTIONS],'*'),F('risk','Risco','text',['*',*RISKS],'*'),F('where','Ambiente','text',['*',*ENVS],'*'),F('klass','Classe','text',['*',*CLASSES],'*'),F('agent','Agente (* para todos)',value='*'),F('sector','Setor','text',['*',*SECTORS],'*')]
    P=x.items('politica');E=x.items('excecao');R=list(x.items('pedido').values())
    act=lambda op,k,title,opts:f(op,title,F('result','Decisão','text',opts,opts[0]),F('note','Motivo'),extra=dict(id=k['id']))
    return dict(title=AREA,intro=next((f"ATENÇÃO: {len(stops(x.c,x.project))} parada(s) ativa(s). Trabalho novo no escopo parado é recusado em todas as entradas." for _ in stops(x.c,x.project)),'Nenhuma parada ativa.'),sections=[
        evo.section('Emergência','Parar vale só para este projeto e ambiente. Drenar deixa terminar o que está rodando. Interromper solta agora e pede conferência.',cards=cards,forms=([f('suspend','Parar tudo neste projeto',F('mode','Modo','text',['interromper','drenar'],'interromper'),F('reason','Motivo'),extra=dict(scope='Global'),confirm=True),f('impact','Ver alcance',*target()),f('suspend','Parar um escopo',*target(),F('mode','Modo','text',['drenar','interromper'],'drenar'),F('reason','Motivo'),confirm=True)] if lead else [])),
        evo.section('Alvos disponíveis',open=False,table=evo.table(['Escopo','Alvos'],[['Setor',', '.join(SECTORS)],['Fornecedor',', '.join(names[-20:])],['Ferramenta',', '.join(tools())]])),
        evo.section('Pedidos de ação',cards=[evo.card('Usar '+p['ferramenta'] if p.get('ferramenta') else p['q']['action'],f"Pedido por {p['author']}"+(f" · agente {p['q']['agent']}" if p['q']['agent'] else ''),f"{p['level']}: {'; '.join(p['why'])}",*C[0],p['result'],**C[1],badge=p['state'],key=p['id'],forms=[act('approve',p,'Decidir',['aprovar','recusar'])] if p['state']=='Aguardando aprovação' and p['author']!=x.actor and x.job in ('Produto','Operações','QA') else []) for p in reversed(R[-500:]) for C in [conteudo(x,p)]],forms=[f('request','Pedir ação',F('action','Ação','text',[k for k,v in ACTIONS.items() if v[0]],'abrir chamado'),F('class','Classe dos dados','text',CLASSES,'Interna'),F('agent','Agente',optional=True),F('details','Detalhes em JSON','textarea',value='{}'),F('key','Chave para não repetir',value=evo.new()))]),
        evo.section('Políticas de autonomia','Entre as aplicáveis vale a mais restritiva. Sem política, o agente só observa.',cards=[evo.card(p['name'],who(p),f"No máximo {p['daily']} por dia" if p['daily'] is not None else '',badge=p['level']+('' if p['id'].startswith('base') else ' · '+p['state']),key=p['id'],forms=[act('policy_decide',p,'Decidir',['encerrar'] if p['state']=='Ativa' else ['aprovar','recusar'])] if not p['id'].startswith('base') and p['state'] in ('Ativa','Em revisão') and lead and p['author']!=x.actor else []) for p in [*BASE,*reversed(list(P.values())[-500:])]],forms=[f('policy','Propor política',F('name','Nome'),*sel(),F('level','Nível','text',LEVELS,LEVELS[2]),F('daily','Limite diário automático','number',optional=True)),f('simulate','Simular política',*sel(),F('level','Nível','text',LEVELS,LEVELS[2]))]),
        evo.section('Exceções temporárias','Duram até sete dias e nunca dispensam a aprovação humana obrigatória.',cards=[evo.card(e['reason'],who(e),f"No setor {next((s['name'] for s in setores(x) if s['id']==e['lugar']),'que saiu de uso')}. Uma pessoa confere {e['amostra']} de cada cem" if e.get('lugar') else '',f"Até {time.strftime('%d/%m/%Y %H:%M',time.localtime(e['until']))} · usada {e['uses']} vez(es) · pedida por {e['author']}"+(f", decidida por {e['decided']}" if e.get('decided') else ''),badge='Vencida' if e['state']=='Aprovada' and e['until']<time.time() else e['state'],key=e['id'],forms=[act('except_decide',e,'Decidir',['revogar'] if e['state']=='Aprovada' else ['aprovar','recusar'])] if lead and (e['state']=='Aprovada' and e['until']>time.time() or e['state']=='Em revisão' and e['author']!=x.actor) else []) for e in reversed(list(E.values())[-500:])],forms=[f('except_','Pedir exceção',*sel(),F('level','Nível','text',LEVELS[1:],LEVELS[2]),F('lugar','Setor da fábrica','text',setores(x),optional=True,help='Só para aceitar entrega revisada.'),F('amostra','De cada cem entregas, quantas uma pessoa confere','number',optional=True,help='Só para aceitar entrega revisada. De 5 a 100.'),F('hours','Duração em horas','number',value=24),F('reason','Motivo'))])])


OPS={k:globals()[k] for k in ('suspend','impact','reconcile','resume','policy','policy_decide','simulate','except_','except_decide','request','approve')}
