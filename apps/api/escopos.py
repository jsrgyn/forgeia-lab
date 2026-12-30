"""Qual configuração vale aqui, e quem a definiu.
Uma cadeia só: Instância → Fábrica → Escritório → Setor → Equipe → Orquestrador → Agente → Tarefa. Cada parâmetro declara como herda:
`especifico`, em que o nível mais próximo vence, ou `restritivo`, em que todos os níveis contam e nenhum amplia o de cima.
O que os módulos já guardavam entra como origem no nível certo; o valor próprio de cada nível fica em scope_settings.
Aqui também mora o setor de origem de cada item e o compartilhamento entre setores, que o banco aplica quando quem lê é um agente."""
import time,uuid
from contextlib import contextmanager
from datetime import datetime,timedelta,timezone
import psycopg
from psycopg.types.json import Jsonb
import access,listas,matriz,people
from catalog import digest,require

AREA='Configuração por escopo'
DO='Gerenciar modelo'   # a mesma ação que libera os botões da tela
NIL='00000000-0000-0000-0000-000000000000'
AUTONOMY=['observar','sugerir','executar após aprovação','executar automaticamente'];CLASSES=['Pública','Interna','Pessoal','Sensível']
LANGS=['Português (Brasil)','Inglês','Espanhol'];DATAS=['31/12/2026','2026-12-31','31 de dezembro de 2026']
MOTOR='No trabalho do agente com um modelo conectado. '
PROTEGE=['bloquear','pedir pessoa','corrigir uma vez','avisar'];CONFERE=MOTOR+'O que fazer quando a conferência achar o problema. A correção vale uma vez; depois, uma pessoa confere.'
TETO=MOTOR+'Ao chegar ao limite, o trabalho para com o que já produziu e diz o motivo.'
# tipo: escolha, numero, sim ou lista. usa: onde o valor já é aplicado.
PARAMS={
    'modelo':dict(nome='Modelo',modo='especifico',tipo='escolha',padrao='',usa='Na escolha automática de modelo, abaixo das regras de sessão, atividade, evento e etapa.'),
    'modelo_reserva':dict(nome='Modelo reserva',modo='especifico',tipo='escolha',padrao='',usa=MOTOR+'Assume quando o modelo escolhido está sem saldo ou fora do ar, se puder receber os mesmos dados. A troca aparece no resultado.'),
    'temperatura':dict(nome='Temperatura',modo='especifico',tipo='numero',de=0,ate=2,decimal=True,padrao=.2,usa=MOTOR+'Só vai no pedido quando alguém a define aqui e o provedor aceita.'),
    'idioma':dict(nome='Idioma',modo='especifico',tipo='escolha',opcoes=LANGS,padrao=LANGS[0],usa=MOTOR+'É o idioma da entrega.'),
    'formato_data':dict(nome='Formato de data',modo='especifico',tipo='escolha',opcoes=DATAS,padrao=DATAS[0],usa=MOTOR+'É como as datas aparecem na entrega.'),
    'memoria':dict(nome='Usar memória',modo='restritivo',tipo='sim',padrao=True,usa=MOTOR+'Desligado, as memórias aprovadas não entram no pedido.'),
    'memoria_direta':dict(nome='Memória sem conferência',modo='restritivo',tipo='sim',padrao=True,usa=MOTOR+'O agente guarda sozinho só erro com solução e limite descoberto, para ele mesmo, sem conteúdo de fora e por 30 dias. O resto espera uma pessoa. Desligado, tudo espera.'),
    'delega':dict(nome='Pode delegar',modo='restritivo',tipo='sim',padrao=False,usa=MOTOR+'Só com isto ligado o agente pode passar parte do trabalho a um colega. Um nível acima pode proibir.'),
    'persona':dict(nome='Persona',modo='especifico',tipo='escolha',padrao='',usa='No cadastro do agente e no trabalho dele com um modelo conectado.'),
    'verboso':dict(nome='Modo verboso',modo='especifico',tipo='sim',padrao=False,usa=MOTOR+'Guarda por 7 dias o que foi enviado e recebido em cada passo, para quem pode gerenciar modelo. Pode mostrar o conteúdo da demanda.'),
    'cache':dict(nome='Reaproveitar resposta igual',modo='especifico',tipo='sim',padrao=False,usa=MOTOR+'Pedido idêntico da mesma pessoa, com o mesmo modelo e as mesmas fontes, usa por 24 horas a resposta guardada. O resultado avisa.'),
    'teto':dict(nome='Teto de gasto por mês',modo='restritivo',tipo='numero',de=0,ate=10**7,decimal=True,unidade='BRL',padrao=None,usa='Antes de cada chamada de modelo. Cada nível tem o seu saldo, e o menor manda. O teto da instância vale para cada fábrica, separadamente.'),
    'voltas':dict(nome='Limite de voltas',modo='restritivo',tipo='numero',de=1,ate=100,padrao=20,usa=TETO+' Cada volta é uma resposta do modelo.'),
    'chamadas':dict(nome='Limite de ferramentas por trabalho',modo='restritivo',tipo='numero',de=0,ate=500,padrao=40,usa=TETO),
    'tokens':dict(nome='Limite de tokens por trabalho',modo='restritivo',tipo='numero',de=1000,ate=10**7,padrao=200000,usa=TETO+' Soma entrada e saída.'),
    'saida':dict(nome='Teto de saída por resposta',modo='restritivo',tipo='numero',de=100,ate=64000,padrao=4000,usa=MOTOR+'Em tokens. O limite do modelo continua valendo.'),
    'pedidos_minuto':dict(nome='Pedidos por minuto',modo='restritivo',tipo='numero',de=1,ate=600,padrao=None,usa=MOTOR+'Ao chegar ao limite, o trabalho volta à fila por instantes, sem perder o que já fez.'),
    'minutos':dict(nome='Limite de minutos por trabalho',modo='restritivo',tipo='numero',de=1,ate=600,padrao=30,usa=TETO+' Conta o tempo trabalhando, não a espera.'),
    'gasto':dict(nome='Teto de gasto por trabalho',modo='restritivo',tipo='numero',de=0,ate=10**5,decimal=True,padrao=5,usa=TETO+' O valor é na moeda da conexão.'),
    'peca':dict(nome='Peça de mídia que pede confirmação',modo='restritivo',tipo='numero',de=0,ate=10**5,decimal=True,padrao=1,usa='Em Produção de mídia. Acima deste valor estimado, alguém confirma antes de gerar. Vídeo de provedor sempre pede. O valor é na moeda da conexão.'),
    'ferramentas':dict(nome='Ferramentas permitidas',modo='restritivo',tipo='lista',padrao=None,usa='Ao ativar o agente e ao entregar trabalho a ele.'),
    'classe':dict(nome='Classe de dado',modo='restritivo',tipo='ordem',opcoes=CLASSES,padrao=CLASSES[-1],usa='Nas decisões de autonomia do agente.'),
    'autonomia':dict(nome='Autonomia',modo='restritivo',tipo='ordem',opcoes=AUTONOMY,padrao=AUTONOMY[-1],usa='Nas decisões de autonomia do agente, junto das políticas da fábrica.'),
    'protege_ordem':dict(nome='Conteúdo que tenta dar ordem',modo='restritivo',tipo='ordem',opcoes=[a for a in PROTEGE if a!='corrigir uma vez'],padrao='avisar',usa=MOTOR+'Vale para documento, página, e-mail e ferramenta. O conteúdo nunca vira instrução, qualquer que seja a ação. Bloquear pode recusar documento comum que cita comandos.'),
    'protege_pessoal':dict(nome='Dado pessoal na entrega',modo='restritivo',tipo='ordem',opcoes=PROTEGE,padrao='pedir pessoa',usa=CONFERE),
    'protege_endereco':dict(nome='Endereço que não está nas fontes',modo='restritivo',tipo='ordem',opcoes=PROTEGE,padrao='corrigir uma vez',usa=CONFERE),
    'protege_citacao':dict(nome='Fonte citada que não existe',modo='restritivo',tipo='ordem',opcoes=PROTEGE,padrao='corrigir uma vez',usa=CONFERE),
    'protege_pronto':dict(nome='Entrega com parte vazia',modo='restritivo',tipo='ordem',opcoes=PROTEGE,padrao='corrigir uma vez',usa=CONFERE),
    'protege_marca':dict(nome='Termo proibido no guia de estilo',modo='restritivo',tipo='ordem',opcoes=PROTEGE,padrao='corrigir uma vez',usa=CONFERE),
    'provedores':dict(nome='Provedores permitidos',modo='restritivo',tipo='lista',padrao=None,usa='Na escolha automática de modelo do agente.'),
}
EXECUCAO=('saida','pedidos_minuto','memoria','memoria_direta','delega','formato_data','voltas','chamadas','tokens','minutos','gasto','temperatura','idioma','persona','verboso','cache','modelo_reserva','protege_ordem','protege_pessoal','protege_endereco','protege_citacao','protege_pronto','protege_marca')
NAMES={'Unidade':'Escritório'}
KINDS={'memoria':'Memória','base':'Base de conhecimento','conexao':'Conexão','entrega':'Entrega'}
MAXDAYS=365


# ---------- Cadeia ----------
def tree(c):return {str(n['id']):n for n in c.execute('SELECT id,name,kind,parent,archived,owner_name,substitute,orchestrator FROM nodes')}
def above(nodes,node):
    """O lugar e tudo o que está acima dele, do mais próximo ao mais alto."""
    out=[];n=str(node or '')
    while n in nodes and n not in out:out.append(n);n=str(nodes[n]['parent'] or '')
    return out
def step(level,target='',name='',on=True,kind=''):return dict(nivel=level,alvo=target,nome=name or level,ativo=on,tipo=kind or level)
def chain(c,org,project,kind,key='',agent='',pool=None):
    """Níveis de cima para baixo. O lugar inativo continua na cadeia: deixa de definir, mas o que ele proíbe segue proibido."""
    import roster
    out=[step('Instância'),step('Fábrica','',people.factory(project).name)]
    if kind in ('instancia','fabrica'):return out[:1 if kind=='instancia' else 2]
    nodes=tree(c);places=lambda n:[step('Lugar',i,nodes[i]['name'],not nodes[i]['archived'],NAMES.get(nodes[i]['kind'],nodes[i]['kind'])) for i in reversed(above(nodes,n))]
    if kind=='lugar':require(key in nodes,404,'Lugar indisponível nesta fábrica');return out+places(key)
    if kind=='tarefa':
        code=key;require(c.execute('SELECT 1 FROM demand_events WHERE code=%s LIMIT 1',(code,)).fetchone(),404,'Demanda indisponível');key=agent
    if key:
        pool=pool or roster.roster(c,org,project);r=pool.get(key);require(r,404,'Agente indisponível');home=str((c.execute('SELECT node FROM agent_nodes WHERE agent=%s',(key,)).fetchone() or {}).get('node') or '');out+=places(home)
        boss=chief(pool,nodes,r,home)
        if boss:out.append(step('Orquestrador',boss,pool[boss]['label'],pool[boss]['status']=='Ativo'))
        out.append(step('Agente',key,r['label']))
    if kind=='tarefa':
        if not key:
            a=c.execute('SELECT node FROM assignments WHERE code=%s',(code,)).fetchone();out+=places(a and a['node'])
        out.append(step('Tarefa',code,code))
    return out
def chief(pool,nodes,r,home):
    """Quem orquestra este agente: a chefia dele até o primeiro orquestrador; sem chefia, o escolhido no lugar mais próximo."""
    seen=set();k=r['id']
    while k in pool and k not in seen:
        if pool[k]['level']=='Orquestrador':return k
        seen.add(k);k=pool[k]['superior']
    return next((o for n in above(nodes,home) if (o:=nodes[n]['orchestrator']) in pool),'')


# ---------- Valores ----------
def stored(c,steps):
    keys=[(s['nivel'],s['alvo']) for s in steps]
    return {(r['level'],r['target'],r['param']):r for r in c.execute('SELECT level,target,param,value,fixed,changed_by,changed FROM scope_settings WHERE (level,target) IN (SELECT * FROM unnest(%s::text[],%s::text[]))',([k[0] for k in keys],[k[1] for k in keys]))}
CADASTRO=('temperatura','saida','voltas','minutos','pedidos_minuto','gasto','idioma','formato_data','memoria','verboso')   # ajustes do agente que são parâmetros daqui
def native(c,org,project,steps,only=None,registro=None):
    """O que os módulos já guardavam, no nível a que pertence."""
    import fin112,roster
    from evo import ENV
    out={};agent=next((s['alvo'] for s in steps if s['nivel']=='Agente'),'')
    if agent and (only is None or set(only)&{'autonomia','ferramentas','persona','modelo','delega',*CADASTRO}):
        r=registro or roster.roster(c,org,project).get(agent)
        if r:
            out['autonomia',('Agente',agent)]=(r['autonomy'],'Cadastro do agente')
            if r['persona']:out['persona',('Agente',agent)]=(r['persona'],'Cadastro do agente')
            out['ferramentas',('Agente',agent)]=(sorted(r['tools']),'Cadastro do agente')
            out['delega',('Agente',agent)]=(r['delegates'],'Cadastro do agente')
            if r['engine'] in roster.modelos(c):out['modelo',('Agente',agent)]=(r['engine'],'Cadastro do agente')
            for k in CADASTRO:
                if k in r['settings']:out[k,('Agente',agent)]=(r['settings'][k],'Cadastro do agente')
    if only is None or 'teto' in only:
        for row in c.execute("""SELECT DISTINCT ON(registro) info l FROM admin_log WHERE area=%s AND tipo='limite' AND registro IS NOT NULL AND info->>'project'=%s AND info->>'env'=%s ORDER BY registro,seq DESC""",(fin112.AREA,project,ENV)):
            l=row['l'];level={'Organização':'Fábrica','Agente':'Agente','Tarefa':'Tarefa'}.get(l['scope_'])
            if not l['active'] or l['money'] is None or l['currency']!='BRL' or l['period']!='mês' or not level:continue
            for s in steps:
                if s['nivel']==level and l['key'] in ('*',s['alvo'] or project):
                    k='teto',(level,s['alvo']);out[k]=min(out.get(k,(l['money'],'')),(l['money'],'Limite em Custos'))
    return out
def tighter(spec,a,b):
    """O mais restritivo entre dois valores. Sem valor não restringe."""
    if a is None or b is None:return b if a is None else a
    if spec['tipo']=='lista':return sorted(set(a)&set(b))
    if spec['tipo']=='ordem':return min(a,b,key=spec['opcoes'].index)
    return min(a,b)
def resolve(spec,entries):
    """entries: [(nível, valor, fixo, origem, quem)] de cima para baixo. Devolve o valor, de onde veio e quem fixou."""
    # O padrão é só o ponto de partida: o primeiro valor definido o substitui, para mais ou para menos. Daí para baixo só aperta.
    value,origin,lock=None if entries and spec['modo']=='restritivo' else spec['padrao'],None,None
    for s,v,fixed,source,who in entries:
        e=dict(nivel=s['nivel'],alvo=s['alvo'],nome=s['nome'],tipo=s['tipo'],fonte=source,quem=who)
        if spec['modo']=='especifico':
            if lock or not s['ativo']:continue
            value,origin=v,e
        else:
            new=tighter(spec,value,v)
            # A origem é o último nível que apertou; repetir o valor de cima não muda a origem.
            if new!=value or origin is None:value,origin=new,e
        if fixed and s['ativo'] and not lock:lock=e
    return dict(valor=value,origem=origin,fixado=lock)
def effective(c,org,project,steps,only=None,registro=None):
    """Conta única. Lê sem o alcance da pessoa, porque o valor herdado de cima vale para ela, e devolve o alcance em seguida."""
    def go():
        own,old=stored(c,steps),native(c,org,project,steps,only,registro);out={}
        for k,spec in PARAMS.items():
            if only is not None and k not in only:continue
            E=[]
            for s in steps:
                at=(s['nivel'],s['alvo'])
                if (k,at) in old:E.append((s,old[k,at][0],False,old[k,at][1],''))
                if r:=own.get((*at,k)):E.append((s,r['value'],r['fixed'],'Configuração',r['changed_by']))
            out[k]=resolve(spec,E)|dict(niveis=[dict(nivel=s['nivel'],alvo=s['alvo'],nome=s['nome'],tipo=s['tipo'],ativo=s['ativo'],valor=v,fixo=f,fonte=src,quem=w) for s,v,f,src,w in E])
        return out
    return access.aberta(c,go)
def value(c,org,project,agent,param):
    """Atalho dos outros módulos. Sem nada configurado nos níveis, devolve None e quem chamou segue como sempre."""
    import roster
    def go():
        r=roster.roster(c,org,project).get(agent) if agent else None
        return r,c.execute('SELECT 1 FROM scope_settings WHERE param=%s LIMIT 1',(param,)).fetchone()
    r,algum=access.aberta(c,go);agent=agent if r else ''
    # O modelo escolhido no cadastro do agente vale mesmo sem nada configurado nos níveis.
    escolheu=param=='modelo' and r and r['engine']
    if not algum and not escolheu:return None
    steps=access.aberta(c,lambda:chain(c,org,project,'agente' if agent else 'fabrica',agent));r=effective(c,org,project,steps,(param,))[param]
    return r if any(n['fonte']=='Configuração' for n in r['niveis']) or escolheu and r['origem'] else None


# ---------- Uso pelos módulos ----------
def spending(x,scope,est,rows):
    """Teto por nível da cadeia: soma o mês de quem está abaixo dele. Vazio quando cabe."""
    if not access.aberta(x.c,lambda:capped(x.c)):return ''
    import fin112,roster
    pool=access.aberta(x.c,lambda:roster.roster(x.c,x.org,x.project));agent=scope.get('Agente') if scope.get('Agente') in pool else '';code=scope.get('Tarefa') or ''
    known=code and access.aberta(x.c,lambda:x.c.execute('SELECT 1 FROM demand_events WHERE code=%s LIMIT 1',(code,)).fetchone())
    steps=access.aberta(x.c,lambda:chain(x.c,x.org,x.project,'tarefa',code,agent,pool) if known else chain(x.c,x.org,x.project,'agente' if agent else 'fabrica',agent,pool=pool));own=access.aberta(x.c,lambda:stored(x.c,steps))
    L=[(s,own[s['nivel'],s['alvo'],'teto']['value']) for s in steps if (s['nivel'],s['alvo'],'teto') in own]
    if not L:return ''
    rows=fin112.whole(x) if rows is None else rows;since=fin112.month();home=access.aberta(x.c,lambda:roster.places(x.c));nodes=access.aberta(x.c,lambda:tree(x.c));under={}
    def inside(s,r):
        a=r['scope'].get('Agente')
        if s['nivel'] in ('Instância','Fábrica'):return True
        if s['nivel']=='Agente':return a==s['alvo']
        if s['nivel']=='Tarefa':return r['scope'].get('Tarefa')==s['alvo']
        if a not in pool:return False
        if a not in under:under[a]=(set(above(nodes,home.get(a,''))),chief(pool,nodes,pool[a],home.get(a,'')))
        return s['alvo'] in under[a][0] if s['nivel']=='Lugar' else under[a][1]==s['alvo']
    for s,top in L:
        where=s['nome'] if s['nivel'] in ('Agente','Tarefa') else f"{s['tipo']} {s['nome']}" if s['nome']!=s['tipo'] else s['tipo']
        if est['money'] is None or set(est['money'])-{'BRL'}:return f'{where}: custo desconhecido em BRL, com teto definido'
        now=round(sum(r['money'].get('BRL',0) for r in rows if r['ts']>=since and inside(s,r)),8)+est['money'].get('BRL',0)
        if now>top+1e-9:return f'{where}: BRL {now:g} passaria do teto de {top:g} no mês'
    return ''
def allows_tools(c,org,project,agent,tools):
    """Ferramentas do cadastro que os níveis acima não permitem."""
    if not access.aberta(c,lambda:c.execute("SELECT 1 FROM scope_settings WHERE param='ferramentas' LIMIT 1").fetchone()):return []
    steps=[s for s in access.aberta(c,lambda:chain(c,org,project,'agente',agent)) if s['nivel']!='Agente'];own=access.aberta(c,lambda:stored(c,steps));top=None
    for s in steps:
        if r:=own.get((s['nivel'],s['alvo'],'ferramentas')):top=tighter(PARAMS['ferramentas'],top,r['value'])
    own=access.aberta(c,lambda:stored(c,[step('Agente',agent)])).get(('Agente',agent,'ferramentas'));top=tighter(PARAMS['ferramentas'],top,own and own['value'])
    return [] if top is None else [t for t in tools if t not in top]
def routed(c,org,project,agent):
    """Modelo e provedores que a cadeia define para o agente, no formato das regras de escolha."""
    m,p=value(c,org,project,agent,'modelo'),value(c,org,project,agent,'provedores');out={}
    if m and m['valor']:
        o=m['origem']
        if m['fixado']:out['locked']=m['valor']
        out['place']={'Agente' if o['nivel'] in ('Agente','Orquestrador') else 'Fábrica' if o['nivel'] in ('Instância','Fábrica') else 'Setor':m['valor']}
    if p and p['valor'] is not None:
        import connections
        out.update(providers=p['valor'],vendors={'fake':'Simulador','local81':'Modelo local',**{k:v['provider'] for k,v in connections.records(c).items()}})
    return out


# ---------- Isolamento entre setores ----------
def sector(nodes,node):
    """Setor em que o lugar está. Escritório e projeto não ficam em setor: o que é deles vale para a fábrica inteira."""
    return next((n for n in above(nodes,node) if nodes[n]['kind']=='Setor'),'')
def view(c,agent):
    """Lugares do agente e lugares de outros setores. Agente sem setor não entra em nenhum."""
    def go():
        nodes=tree(c);r=c.execute('SELECT node FROM agent_nodes WHERE agent=%s',(agent,)).fetchone();mine=above(nodes,r['node']) if r else []
        return mine,[n for n in nodes if (s:=sector(nodes,n)) and s not in mine]
    return access.aberta(c,go)
KEYS=('lab.sector','lab.sector_nodes','lab.sector_hidden','lab.sector_reader')
def leitor(c,agent,mine):
    """Quem o agente é para a memória: ele, quem o orquestra e os lugares dele. O cadastro só é aberto quando há memória de orquestrador."""
    import roster
    out=['Agente:'+agent,*['Equipe:'+n for n in mine]]
    if c.execute("SELECT 1 FROM memory_reach WHERE nivel='Orquestrador' LIMIT 1").fetchone():
        P=access.aberta(c,lambda:roster.roster(c,org_of(c),people_project(c)))
        if agent in P and (o:=chief(P,access.aberta(c,lambda:tree(c)),P[agent],mine[0] if mine else '')):out.append('Orquestrador:'+o)
    return out
@contextmanager
def como_agente(c,agent):
    """Enquanto durar, o banco só entrega o que é do setor do agente, da fábrica inteira ou compartilhado com ele."""
    old=[c.execute("SELECT coalesce(current_setting(%s,true),'') v",(k,)).fetchone()['v'] for k in KEYS];mine,hidden=view(c,agent)
    put=lambda v:c.execute('SELECT '+','.join(['set_config(%s,%s,true)']*len(KEYS)),tuple(i for p in zip(KEYS,v) for i in p))
    put(('1',','.join(mine),','.join(hidden),','.join(leitor(c,agent,mine))))
    try:yield
    finally:
        # Transação já perdida por erro do banco: o contexto morre com ela.
        if c.connection.info.transaction_status!=psycopg.pq.TransactionStatus.INERROR:put(old)
def seen(c,agent,kind,item):
    with como_agente(c,agent):return c.execute('SELECT lab_seen(%s,%s) ok',(kind,item)).fetchone()['ok']
def execucao(c,org,project,agent,registro=None):
    """O que o motor precisa para um trabalho deste agente: (valores, os que alguém definiu). `registro`: o cadastro na versão com que o trabalho começou."""
    import roster
    def go():
        k=agent if agent in roster.roster(c,org,project) else '';return chain(c,org,project,'agente' if k else 'fabrica',k)
    E=effective(c,org,project,access.aberta(c,go),EXECUCAO,registro);return {k:v['valor'] for k,v in E.items()},{k for k,v in E.items() if v['origem']}
def capped(c):return bool(c.execute("SELECT 1 FROM scope_settings WHERE param='teto' LIMIT 1").fetchone())
def born(c,org,actor,kind,item,agent='',node=''):
    """Registra o setor de origem ao criar. Agente sem setor cria item da fábrica inteira."""
    nodes=access.aberta(c,lambda:tree(c))
    if agent:node=str((access.aberta(c,lambda:c.execute('SELECT node FROM agent_nodes WHERE agent=%s',(agent,)).fetchone()) or {}).get('node') or '')
    s=sector(nodes,node)
    if s:c.execute('INSERT INTO item_homes(org,kind,item,node,changed_by) VALUES(%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING',(org,kind,item,s,actor))
    return s
def catalog(c,org,project):
    """Itens que podem ter setor, com nome, sem conteúdo: (tipo, chave) → nome, setor."""
    from evo import ENV
    import connections,mem107
    nodes=tree(c);home={(r['kind'],r['item']):str(r['node']) for r in c.execute('SELECT kind,item,node FROM item_homes')};out={}
    for r in c.execute("""SELECT DISTINCT ON(registro) info i FROM admin_log WHERE area=%s AND tipo='memoria' AND registro IS NOT NULL AND info->>'project'=%s AND info->>'env'=%s ORDER BY registro,seq DESC""",(mem107.AREA,project,ENV)):
        m=r['i']
        if m['state']=='Aprovada' and m['scope']!='Pessoal':out['memoria',m['id']]=m['subject']
    for r in c.execute('SELECT alias,state->>%s n FROM rag81 WHERE org=%s AND project=%s AND env=%s',('name',org,project,ENV)):out['base',r['alias']]=r['n']
    for k,v in connections.records(c).items():
        if v['status']!='Revogado':out['conexao',k]=f"{v['provider']} · {v['account']}"
    out={k:dict(tipo=k[0],id=k[1],nome=n,setor=home.get(k,'')) for k,n in out.items()}
    for f in c.execute("SELECT DISTINCT ON(grupo) grupo::text g,nome,node::text n FROM files WHERE situacao<>'Substituído' ORDER BY grupo,versao DESC LIMIT 2000"):out['entrega',f['g']]=dict(tipo='entrega',id=f['g'],nome=f['nome'],setor=sector(nodes,f['n']))
    return out,nodes
def able(c,project,people_):
    """Destas pessoas, quem tem a permissão exigida aqui. Sem isso a porta recusaria a decisão que a tela oferece."""
    def go():
        out=[];jobs=people.jobs(project)
        for r in c.execute("SELECT a.person,a.roles,a.scopes,a.blocked,a.generation,(u.owner OR u.admin) AND u.status='Ativo' admin FROM principals a JOIN people u ON u.person=a.person WHERE a.person=ANY(%s)",(list(people_),)).fetchall():
            if r['person'] in jobs and set(access.effective(c,dict(r,unit='Unidade padrão',sector=access.SECTOR.get(jobs[r['person']],'Sem setor'),project=project),access.strict(DO),'agentes'))&{DO}:out.append(r['person'])
        return out
    found=access.aberta(c,go);return [p for p in people_ if p in found]
def answers(nodes,node):
    """Quem responde pelo setor: responsável, substituto e quem responde pelos lugares acima."""
    if node not in nodes:return []
    return list(dict.fromkeys(p for p in [nodes[node]['owner_name'],nodes[node]['substitute'],*(nodes[n]['owner_name'] for n in above(nodes,node)[1:])] if p))
def shares(c,project,actor,node='',items=None,nodes=None):
    if nodes is None:items,nodes=access.aberta(c,lambda:catalog(c,org_of(c),project))
    now=datetime.now(timezone.utc);where,v=('WHERE from_node::text=%s OR to_node::text=%s',(node,node)) if node else ('',());out=[];rows=c.execute(f"SELECT * FROM sector_shares {where} ORDER BY state IN ('Aguardando','Ativo') DESC,asked DESC LIMIT 200",v).fetchall()
    ends={str(r[k]) for r in rows for k in ('from_node','to_node')};on=able(c,project,sorted({actor,*(p for n in ends for p in answers(nodes,n))}))
    for r in rows:
        f,t=str(r['from_node']),str(r['to_node']);judges=[p for p in answers(nodes,f) if p in on];state='Vencido' if r['state'] in ('Ativo','Aguardando') and r['until']<=now else r['state'];item=items.get((r['kind'],r['item']))
        out.append(dict(id=str(r['id']),tipo=r['kind'],tipo_nome=KINDS[r['kind']],item=r['item'],nome=item['nome'] if item else 'Item fora de uso',de=f,de_nome=nodes[f]['name'],para=t,para_nome=nodes[t]['name'],motivo=r['reason'],ate=r['until'],situacao=state,pediu=people.label(project,r['asked_by']),
            decidiu=people.label(project,r['decided_by']) if r['decided_by'] else '',nota=r['note'],encerrou=people.label(project,r['ended_by']) if r['ended_by'] else '',decide=state=='Aguardando' and actor in judges and actor!=r['asked_by'],encerra=state in ('Ativo','Aguardando') and actor in on and actor in {*judges,r['asked_by'],*answers(nodes,t)},
            espera=', '.join(people.label(project,p) for p in judges if p!=r['asked_by']) or 'outra pessoa: escolha um substituto para o setor'))
    return out
def org_of(c):return c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id']


# ---------- Operações ----------
LEVEL={'instancia':'Instância','fabrica':'Fábrica','lugar':'Lugar','agente':'Agente','orquestrador':'Orquestrador','tarefa':'Tarefa'}
def place(c,org,project,a):
    """Onde a tela está. `orquestrador` é o nível do agente que orquestra: o que ele define vale para a equipe dele."""
    kind=a.get('tipo');key=str(a.get('id') or '');require(kind in LEVEL,422,'Escolha onde ver a configuração')
    if kind in ('lugar',):require(c.execute('SELECT 1 FROM nodes WHERE id::text=%s',(key,)).fetchone(),404,'Lugar indisponível')
    if kind in ('agente','orquestrador'):
        import roster
        r=roster.roster(c,org,project).get(key);require(r,404,'Agente indisponível');require(kind=='agente' or r['level']=='Orquestrador',422,'Este agente não é orquestrador')
    if kind=='tarefa':key=key.upper()
    steps=access.aberta(c,lambda:chain(c,org,project,'agente' if kind=='orquestrador' else kind,key,str(a.get('agente') or '') if kind=='tarefa' else ''))
    return (steps[:-1] if kind=='orquestrador' else steps),LEVEL[kind],'' if kind in ('instancia','fabrica') else key
def options(c,param):
    import fichas,library,model_profiles,profiles83
    if param in ('modelo','modelo_reserva'):return [dict(id=k,nome=f"{m['model']} · {m['profile']}") for k,m in model_profiles.records(c).items() if not m['embeddings']]
    if param=='persona':
        return [dict(id=x['id'],nome=x['name']) for x in profiles83.state(c,people_project(c))['profile'].values() if x['type']=='Personalidade' and x['state']=='Ativo']
    if param=='ferramentas':return [dict(id=k,nome=t['name']) for k,t in library.tools(c).items() if t['tab']=='Ferramentas' and t['status']=='Publicado']
    if param=='provedores':return [dict(id=k,nome=k) for k in ('Simulador','Modelo local',*fichas.FICHAS)]
    return [dict(id=k,nome=k) for k in PARAMS[param].get('opcoes',[])]
def people_project(c):return c.execute("SELECT current_setting('lab.project',true) p").fetchone()['p']
def text(param,v,names):
    if v is None:return 'Sem limite'
    s=PARAMS[param]
    if s['tipo']=='sim':return 'Ligado' if v else 'Desligado'
    if s['tipo']=='lista':return ', '.join(names.get(i,'Fora de uso') for i in v) or 'Nenhuma'
    if s['tipo']=='numero':return (f'{v:,.2f}'.replace(',','_').replace('.',',').replace('_','.')+' '+s['unidade'] if s.get('unidade') else f'{v:g}'.replace('.',','))
    return names.get(v,'Fora de uso') if v else 'Definido pela escolha automática' if param=='modelo' else 'Nenhuma'
def where(e):return e['nome'] if e['nivel'] in ('Instância',) or e['nome']==e['tipo'] else f"{e['tipo']} {e['nome']}"
def editable(c,org,project,actor,level,target):
    """Quem muda este nível: na instância, o administrador; na fábrica, quem não tem alcance limitado; nos outros, quem alcança o item."""
    if level=='Instância':return access.row(c,project,actor)['admin']
    return not access.confined(c) or level!='Fábrica' and (level!='Lugar' or bool(c.execute('SELECT %s=ANY(lab_nodes()) ok',(target,)).fetchone()['ok']))
def show(c,org,project,actor,a):
    steps,level,target=place(c,org,project,a);E=effective(c,org,project,steps);opts={k:options(c,k) for k in PARAMS};can=editable(c,org,project,actor,level,target);out=[]
    for k,spec in PARAMS.items():
        names={o['id']:o['nome'] for o in opts[k]};r=E[k];mine=next((n for n in r['niveis'] if (n['nivel'],n['alvo'],n['fonte'])==(level,target,'Configuração')),None);lock=r['fixado'];above_=lock and (lock['nivel'],lock['alvo'])!=(level,target)
        o=r['origem'];who=lambda e:people.label(project,e['quem']) if e and e['quem'] else ''
        out.append(dict(id=k,nome=spec['nome'],modo=spec['modo'],tipo=spec['tipo'],de=spec.get('de'),ate=spec.get('ate'),unidade=spec.get('unidade',''),decimal=spec.get('decimal',False),opcoes=opts[k],usa=spec['usa'],valor=r['valor'],texto=text(k,r['valor'],names),
            origem=where(o) if o else 'Padrão da plataforma',origem_tipo=o['nivel'] if o else '',origem_id=o['alvo'] if o else '',fonte=o['fonte'] if o else '',quem=who(o),fixado=dict(onde=where(lock),quem=who(lock)) if lock else None,
            aqui=dict(valor=mine['valor'],texto=text(k,mine['valor'],names),fixo=mine['fixo']) if mine else None,muda=can and not above_,motivo='' if can and not above_ else f"Fixado em {where(lock)} por {who(lock)}" if above_ else 'Seu acesso não muda este nível',
            niveis=[dict(onde=where(n),texto=text(k,n['valor'],names),fixo=n['fixo'],fonte=n['fonte'],ativo=n['ativo']) for n in r['niveis']]))
    return dict(tipo=a['tipo'],id=target,versao=mark(E,level,target),parametros=out,cadeia=[where(s) for s in steps],admin=access.row(c,project,actor)['admin'])
def mark(E,level,target):return digest([[k,n['valor'],n['fixo']] for k,r in E.items() for n in r['niveis'] if (n['nivel'],n['alvo'],n['fonte'])==(level,target,'Configuração')])[:20]
def checked(c,param,v):
    s=PARAMS[param];wrong=lambda t:listas.wrong(valor=t)
    if s['tipo']=='sim':return v if type(v) is bool else wrong('Escolha ligado ou desligado')
    if s['tipo']=='numero':
        if type(v) not in ((int,float) if s.get('decimal') else (int,)) or not s['de']<=v<=s['ate']:wrong(f"Use um valor de {s['de']} a {s['ate']}")
        return v
    known={o['id'] for o in options(c,param)}
    if s['tipo']=='lista':
        if not isinstance(v,list) or len(v)>100 or not set(map(str,v))<=known:wrong('Marque só opções da lista')
        return sorted(set(v))
    if v not in known:wrong('Escolha uma opção da lista')
    return v
def define(c,org,project,actor,a,log,clear=False):
    # O valor da instância é o mesmo para todas as fábricas: a trava da fábrica não basta para conferir a versão.
    if a.get('tipo')=='instancia':c.execute('SELECT pg_advisory_xact_lock(hashtext(%s))',(NIL,))
    steps,level,target=place(c,org,project,a);param=a.get('param');require(param in PARAMS,422,'Parâmetro desconhecido');spec=PARAMS[param];require(editable(c,org,project,actor,level,target),403,'Seu acesso não muda este nível');E=effective(c,org,project,steps)
    require(a.get('versao')==mark(E,level,target),409,'Outra pessoa mudou esta configuração enquanto você olhava. Atualize e repita');lock=E[param]['fixado']
    require(not lock or (lock['nivel'],lock['alvo'])==(level,target),409,f"Este valor está fixado em {where(lock) if lock else ''}. Peça a quem o fixou")
    org_=NIL if level=='Instância' else org
    if clear:
        n=c.execute('DELETE FROM scope_settings WHERE org=%s AND level=%s AND target=%s AND param=%s',(org_,level,target,param)).rowcount;require(n,404,'Não há valor próprio neste nível');v=None
    else:
        v=checked(c,param,a.get('valor'));require(type(a.get('fixo',False)) is bool,422)
        if spec['modo']=='restritivo':
            top=effective(c,org,project,steps[:-1],(param,))[param]['valor'] if len(steps)>1 else spec['padrao']
            if tighter(spec,top,v)!=v:
                names={o['id']:o['nome'] for o in options(c,param)};listas.wrong(valor=f'O nível acima permite até: {text(param,top,names)}. Aqui só dá para restringir mais')
        c.execute("""INSERT INTO scope_settings(org,level,target,param,value,fixed,changed_by) VALUES(%s,%s,%s,%s,%s,%s,%s)
            ON CONFLICT(org,level,target,param) DO UPDATE SET value=excluded.value,fixed=excluded.fixed,changed_by=excluded.changed_by,changed=now()""",(org_,level,target,param,Jsonb(v),a.get('fixo',False),actor))
    log(c,org,actor,AREA,'limpar' if clear else 'definir',dict(id=target or level,nivel=level,parametro=param,antes=next((n['valor'] for n in E[param]['niveis'] if (n['nivel'],n['alvo'],n['fonte'])==(level,target,'Configuração')),None),valor=v,fixo=bool(a.get('fixo'))));return {}
def sharing(c,org,project,actor,a):
    """O que é do setor, o que ele recebe e o que pode pedir."""
    key=str(a.get('id') or '');n=c.execute('SELECT id,kind FROM nodes WHERE id::text=%s',(key,)).fetchone();require(n and n['kind']=='Setor',404,'Setor indisponível')
    items,nodes=access.aberta(c,lambda:catalog(c,org,project));mine=[i for i in items.values() if i['setor']==key];can=editable(c,org,project,actor,'Lugar',key)
    free=[i for i in items.values() if not i['setor'] and i['tipo']!='entrega'];others=[i for i in items.values() if i['setor'] and i['setor']!=key]
    open_=not access.confined(c);who=actor in answers(nodes,key)
    return dict(id=key,itens=[dict(i,tipo_nome=KINDS[i['tipo']]) for i in sorted(mine,key=lambda i:(i['tipo'],i['nome']))[:300]],livres=[dict(id=i['tipo']+':'+i['id'],nome=f"{KINDS[i['tipo']]} · {i['nome']}") for i in free][:300] if open_ and can else [],
        # O nome do item de outro setor só aparece para quem cuida da fábrica inteira; os demais pedem a quem cuida dele.
        pedir=[dict(id=i['tipo']+':'+i['id'],nome=f"{KINDS[i['tipo']]} · {i['nome']}",sobre='de '+nodes[i['setor']]['name']) for i in others][:500] if open_ and can else [],oferecer=[dict(id=i['tipo']+':'+i['id'],nome=f"{KINDS[i['tipo']]} · {i['nome']}") for i in mine],
        setores=[dict(id=k,nome=v['name']) for k,v in nodes.items() if v['kind']=='Setor' and not v['archived'] and k!=key],partilhas=shares(c,project,actor,key,items,nodes),pode=can or who,solta=can and who or open_ and access.row(c,project,actor)['admin'])
def split(v):
    k,_,i=str(v or '').partition(':');require(k in KINDS and i,422,'Escolha um item da lista');return k,i
def home(c,org,project,actor,a,log):
    """Diz de que setor é o item. Tirar do setor abre o item à fábrica inteira: só quem responde pelo setor faz isso."""
    kind,item=split(a.get('item'));node=str(a.get('setor') or '');items,nodes=access.aberta(c,lambda:catalog(c,org,project));i=items.get((kind,item));require(i and kind!='entrega',404,'Item indisponível');now=i['setor']
    # Quem cuida só do setor pode soltar o que é dele; mudar de um setor para outro é de quem cuida da fábrica inteira.
    require(not access.confined(c) or now and not node and actor in answers(nodes,now),403,'Só quem cuida da fábrica inteira muda o setor de um item')
    require(not node or node in nodes and nodes[node]['kind']=='Setor' and not nodes[node]['archived'],422,'Escolha um setor ativo');require(now!=node,409,'O item já está assim')
    if now:require(actor in answers(nodes,now) or access.row(c,project,actor)['admin'],403,'Só quem responde pelo setor de origem solta o item');[close(c,org,actor,r,log) for r in c.execute("SELECT id FROM sector_shares WHERE kind=%s AND item=%s AND state IN ('Aguardando','Ativo')",(kind,item)).fetchall()]
    c.execute('DELETE FROM item_homes WHERE org=%s AND kind=%s AND item=%s',(org,kind,item))
    if node:c.execute('INSERT INTO item_homes(org,kind,item,node,changed_by) VALUES(%s,%s,%s,%s,%s)',(org,kind,item,node,actor))
    log(c,org,actor,AREA,'origem',dict(id=node or now,item=item,tipo=kind,antes=now,setor=node));return {}
def ask(c,org,project,actor,a,log):
    kind,item=split(a.get('item'));to=str(a.get('para') or '');items,nodes=access.aberta(c,lambda:catalog(c,org,project));i=items.get((kind,item));require(i and i['setor'],404,'Este item não pertence a um setor');src=i['setor'];why=str(a.get('motivo') or '').strip();days=a.get('dias');bad={}
    if to not in nodes or nodes[to]['kind']!='Setor' or nodes[to]['archived'] or to==src:bad['para']='Escolha outro setor ativo'
    if not 5<=len(why)<=300:bad['motivo']='Escreva o motivo, de 5 a 300 caracteres'
    if type(days) is not int or not 1<=days<=MAXDAYS:bad['dias']=f'Use de 1 a {MAXDAYS} dias'
    if bad:listas.wrong(**bad)
    require(not access.confined(c) or any(editable(c,org,project,actor,'Lugar',n) for n in (src,to)),403,'Peça a quem cuida de um dos dois setores')
    for r in c.execute("SELECT id FROM sector_shares WHERE kind=%s AND item=%s AND to_node=%s AND state IN ('Aguardando','Ativo') AND until<=now()",(kind,item,to)).fetchall():close(c,org,actor,r,log,'Prazo vencido')
    require(not c.execute("SELECT 1 FROM sector_shares WHERE kind=%s AND item=%s AND to_node=%s AND state IN ('Aguardando','Ativo')",(kind,item,to)).fetchone(),409,'Já existe um pedido ou compartilhamento em vigor para este setor')
    judges=[p for p in able(c,project,answers(nodes,src)) if p!=actor];require(judges,409,f"Ninguém além de você pode decidir por {nodes[src]['name']}, e quem pede não aprova. Escolha um substituto para o setor ou dê a quem responde por ele a permissão Gerenciar modelo em Agentes")
    k=uuid.uuid4();c.execute("INSERT INTO sector_shares(org,id,kind,item,from_node,to_node,reason,until,state,asked_by) VALUES(%s,%s,%s,%s,%s,%s,%s,%s,'Aguardando',%s)",(org,k,kind,item,src,to,why,datetime.now(timezone.utc)+timedelta(days=days),actor))
    log(c,org,actor,AREA,'compartilhar',dict(id=src,pedido=str(k),tipo=kind,item=item,de=src,para=to,motivo=why,dias=days));return dict(id=str(k),espera=', '.join(people.label(project,p) for p in judges))
def found(c,a):
    r=c.execute('SELECT * FROM sector_shares WHERE id::text=%s FOR UPDATE',(str(a.get('id') or ''),)).fetchone();require(r,404,'Compartilhamento indisponível');return r
def judge(c,org,project,actor,a,log):
    r=found(c,a);nodes=access.aberta(c,lambda:tree(c));require(actor!=r['asked_by'],403,'Quem pediu não aprova');require(actor in answers(nodes,str(r['from_node'])),403,f"A decisão é de quem responde por {nodes[str(r['from_node'])]['name']}")
    require(r['state']=='Aguardando',409,'Este pedido já foi decidido');require(type(a.get('aprovar')) is bool,422);require(r['until']>datetime.now(timezone.utc),409,'O prazo pedido já venceu. Faça outro pedido');note=str(a.get('nota') or '').strip()[:300];require(a['aprovar'] or len(note)>=5,422,'Escreva por que recusou')
    c.execute('UPDATE sector_shares SET state=%s,decided_by=%s,decided=now(),note=%s WHERE id=%s',('Ativo' if a['aprovar'] else 'Recusado',actor,note,r['id']));log(c,org,actor,AREA,'aprovar' if a['aprovar'] else 'recusar',dict(id=str(r['from_node']),pedido=str(r['id']),tipo=r['kind'],item=r['item'],para=str(r['to_node']),nota=note));return {}
def close(c,org,actor,r,log,note=''):
    c.execute("UPDATE sector_shares SET state='Encerrado',ended_by=%s,ended=now() WHERE id=%s",(actor,r['id']));log(c,org,actor,AREA,'encerrar',dict(id=str(r.get('from_node') or ''),pedido=str(r['id']),nota=note))
def end(c,org,project,actor,a,log):
    r=found(c,a);nodes=access.aberta(c,lambda:tree(c));require(actor==r['asked_by'] or actor in {*answers(nodes,str(r['from_node'])),*answers(nodes,str(r['to_node']))},403,'Só quem pediu ou responde por um dos dois setores encerra');require(r['state'] in ('Aguardando','Ativo'),409,'Já encerrado');close(c,org,actor,r,log,str(a.get('nota') or '')[:300]);return {}
def sight(c,org,project,actor,a):
    """O que este agente alcança agora, lido como ele leria. O que é de outro setor aparece só em número."""
    import roster
    key=str(a.get('id') or '');require(key in roster.roster(c,org,project),404,'Agente indisponível');total,nodes=access.aberta(c,lambda:catalog(c,org,project))
    with como_agente(c,key):
        got,_=access.aberta(c,lambda:catalog(c,org,project))
    mine,_=view(c,key);return dict(setor=nodes[s]['name'] if (s:=next((n for n in mine if nodes[n]['kind']=='Setor'),'')) else '',itens=[dict(tipo=i['tipo'],tipo_nome=KINDS[i['tipo']],id=i['id'],nome=i['nome'],de=nodes[i['setor']]['name'] if i['setor'] else 'Fábrica inteira',compartilhado=bool(i['setor']) and i['setor'] not in mine) for i in sorted(got.values(),key=lambda i:(i['tipo'],i['nome']))][:300],
        fora={KINDS[k]:n for k in KINDS if (n:=sum(t[0]==k for t in total)-sum(t[0]==k for t in got))},total=len(got))


def manage(c,org,project,actor,cmd,version,log):
    a,op=dict(cmd.args),cmd.op
    if op=='ver':require(set(a)<={'tipo','id','agente'},422,'Verifique os campos');return show(c,org,project,actor,a)
    if op=='visao':return sight(c,org,project,actor,a)
    if op=='setor':return sharing(c,org,project,actor,a)
    if op in ('list','lista'):return dict(version=version,parametros=[dict(id=k,nome=v['nome'],modo=v['modo'],usa=v['usa']) for k,v in PARAMS.items()],partilhas=shares(c,project,actor))
    access.check(c,project,actor,DO)
    fn=dict(definir=define,origem=home,compartilhar=ask,decidir=judge,encerrar=end).get(op)
    if op=='limpar':return define(c,org,project,actor,a,log,True)
    require(fn,422,'Operação inválida');return fn(c,org,project,actor,a,log)
