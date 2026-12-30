"""Mapa único de dependências entre cadastros. Formulários, roteiro de implantação, prontidão e recusas da API leem daqui.
O andamento é calculado dos registros: não existe marcação manual."""
import time
from contextlib import suppress
from uuid import uuid4
from fastapi import HTTPException,Request
import access,ambiente,ausencias,backlog,catalog,designer,library,matriz,motor,people,roster,skills,structure
from catalog import connect,dict_row,require,router

# item → como se diz, botão que cria, módulo onde se cria, recurso e ação que permitem criar.
ITENS={
    'fabrica':dict(nome='uma fábrica',botao='Criar fábrica',tela='Estrutura',recurso='acesso',acao='Acesso'),
    'escritorio':dict(nome='um escritório',botao='Criar escritório',tela='Estrutura',recurso='estrutura',acao='Estrutura',novo='tipo=Unidade'),
    'setor':dict(nome='um setor',botao='Criar setor',tela='Estrutura',recurso='estrutura',acao='Estrutura',novo='tipo=Setor'),
    'responsavel':dict(nome='uma pessoa com função no processo',botao='Criar usuário',tela='Usuários',recurso='acesso',acao='Acesso'),
    'autor':dict(nome='uma pessoa com a função Produto ou Autoria',botao='Criar usuário',tela='Usuários',recurso='acesso',acao='Acesso'),
    'revisor':dict(nome='outra pessoa com a função Engenharia ou QA',botao='Criar usuário',tela='Usuários',recurso='acesso',acao='Acesso'),
    'orquestrador':dict(nome='um orquestrador ativo',botao='Criar orquestrador',tela='Pessoas e agentes',recurso='agentes',acao='Gerenciar modelo',novo='nivel=Orquestrador'),
    'agente':dict(nome='um agente ativo',botao='Criar agente',tela='Pessoas e agentes',recurso='agentes',acao='Gerenciar modelo'),
    'equipe':dict(nome='uma equipe em uso com setor escolhido',botao='Montar equipe',tela='Equipes de agentes',recurso='agentes',acao='Gerenciar modelo'),
    'processo':dict(nome='um processo ativo',botao='Montar processo',tela='Designer',recurso='demandas',acao='Gerenciar modelo'),
}
# cadastro → (como se diz, recurso, [(item exigido, por que é preciso)]).
MAPA={
    'escritorio':('criar um escritório','estrutura',[('fabrica','A fábrica é onde ficam os escritórios, as pessoas e o trabalho.')]),
    'setor':('criar um setor','estrutura',[('escritorio','O escritório é o lugar onde o setor fica.')]),
    'regras':('escrever as regras da fábrica','conhecimento',[('autor','É quem escreve a primeira versão.'),('revisor','Quem escreve não aprova: outra pessoa precisa conferir.')]),
    'base':('criar uma base de conhecimento','conhecimento',[('responsavel','O responsável responde pelo conteúdo e recebe os avisos.')]),
    'ferramenta':('cadastrar uma ferramenta ou habilidade','conhecimento',[('responsavel','Outra pessoa confere antes de publicar, e alguém precisa responder por ela.')]),
    'orquestrador':('cadastrar um orquestrador','agentes',[('setor','O setor define onde ele trabalha e quem responde por ele.'),('responsavel','O responsável responde pelo que o agente faz e recebe as pendências.')]),
    'agente':('cadastrar um agente','agentes',[('setor','O setor define onde ele trabalha e quem responde por ele.'),('orquestrador','O orquestrador divide o trabalho e recebe o que o agente entrega.'),('responsavel','O responsável responde pelo que o agente faz e recebe as pendências.')]),
    'equipe':('montar uma equipe','agentes',[('agente','A equipe reúne agentes que já estão em uso.')]),
    'trabalho':('levar um trabalho a um setor','demandas',[('setor','O trabalho chega a um setor, que responde por ele.'),('equipe','É a equipe do setor que faz. Um fluxo do setor também serve.')]),
    'processo':('montar um processo','demandas',[('agente','Os agentes preparam o trabalho de cada etapa.'),('responsavel','Cada etapa é decidida por uma pessoa com a função certa.')]),
    'demanda':('abrir uma demanda','demandas',[('processo','O processo diz por quais etapas a demanda passa e quem decide cada uma.')]),
}
INATIVO={'escritorio':'Existe um escritório inativo: reative-o ou crie outro.','setor':'Existe um setor inativo: reative-o ou crie outro.','orquestrador':'Existe um orquestrador que não está ativo: ative-o ou crie outro.',
    'agente':'Existe um agente que não está ativo: ative-o ou crie outro.','equipe':'Existe uma equipe que ainda não está em uso ou não tem setor: teste, ative e escolha o setor dela.','processo':'Existe um processo que ainda não está ativo: publique e ative, ou monte outro.','responsavel':'Existe uma pessoa com função, mas sem acesso agora: reative-a ou cadastre outra.',
    'autor':'Existe uma pessoa com esta função, mas sem acesso agora: reative-a ou cadastre outra.','revisor':'Existe uma pessoa com esta função, mas sem acesso agora: reative-a ou cadastre outra.'}
# Operação que cria → cadastro do mapa. Entradas automáticas (e-mail, chamado, API de serviço) não passam por aqui: um incidente nunca se perde por falta de cadastro.
PORTAS={('Pessoas e agentes','create'):lambda d:'orquestrador' if d.get('level')=='Orquestrador' else 'agente',('Estrutura','create'):lambda d:{'Unidade':'escritorio','Setor':'setor'}.get(d.get('kind')),
    ('Designer','simulate'):lambda d:'processo',('Designer','draft'):lambda d:'processo',('Fábrica de Software','install'):lambda d:'processo',('Nova unidade','import'):lambda d:'processo',
    ('Conhecimento · RAG','wizard'):lambda d:'base',('Biblioteca','draft'):lambda d:'ferramenta',('Skills','draft'):lambda d:'ferramenta',('Skills','import'):lambda d:'ferramenta'}


# ---------- Leitura dos registros ----------
class Retrato:
    """O que existe agora na fábrica, no alcance em vigor na transação. As contas abaixo só leem daqui."""
    def __init__(r,c,org,project):
        r.c,r.project=c,project;f=people.factory(project)
        r.gente=[dict(id=x['person'],nome=x['name'],funcao=x['responsibility'] or '',ativa=bool(x['active'] and not x['blocked'])) for x in f.rows]
        r.lugares=[dict(n,id=str(n['id'])) for n in c.execute('SELECT id,name,kind,parent,owner_name,archived,orchestrator,substitute FROM nodes ORDER BY name,id')]
        r.agentes=list(roster.roster(c,org,project).values());mine={a['id'] for a in r.agentes};r.gerais=[a for k,a in roster.chiefs(c,org,project).items() if k not in mine];r.onde={x['agent']:str(x['node']) for x in c.execute('SELECT agent,node FROM agent_nodes')}
        r.processos=[x for x in designer.rows(c,project).values() if 'done' not in x and x['status']!='Arquivado']
    def ativas(r):return [p for p in r.gente if p['ativa']]
    def funcoes(r):return {p['funcao'] for p in r.ativas() if p['funcao']}
    def ligados(r):return [a for a in r.agentes if a['status']=='Ativo']


ORQ='Orquestrador'
def conta(r,item,actor=''):
    """Quantos existem ativos e quantos existem inativos."""
    def two(rows,on):rows=list(rows);n=sum(map(bool,map(on,rows)));return n,len(rows)-n
    if item=='fabrica':return 1,0
    if item in ('escritorio','setor'):return two((n for n in r.lugares if n['kind']==('Unidade' if item=='escritorio' else 'Setor')),lambda n:not n['archived'])
    if item in ('responsavel','autor','revisor'):
        want=lambda p:p['funcao'] and (item=='responsavel' or people.EDITORIAL.get(p['funcao'])==item)
        return two(filter(want,r.gente),lambda p:p['ativa'])
    if item in ('orquestrador','agente'):return two((a for a in r.agentes+r.gerais if (a['level']==ORQ)==(item=='orquestrador')),lambda a:a['status']=='Ativo')
    if item=='equipe':return two(equipes(r.c,r.project),lambda e:e['pronta'])
    return two(r.processos,lambda p:p['status']=='Ativo')


def equipes(c,project):
    """Equipes e fluxos da fábrica. Pronto é estar em uso e pertencer a um setor."""
    return c.execute("""SELECT tipo,estado IN ('Ativa','Em uso') AND setor<>'' pronta FROM (SELECT DISTINCT ON(tipo,registro) tipo,info->>'estado' estado,coalesce(info->>'setor','') setor FROM admin_log
        WHERE (area,tipo) IN (('Equipes de agentes','equipe'),('Fluxos','fluxo')) AND registro IS NOT NULL AND info->>'project'=%s AND info->>'env'=%s ORDER BY tipo,registro,seq DESC) x WHERE estado NOT IN ('Encerrada','Encerrado')""",(project,ambiente.ENV)).fetchall()
def org_of(c):return c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id']
def frase(cadastro,item,motivo,situacao):
    more={'inativo':' '+INATIVO.get(item,''),'sem-acesso':' Já existe nesta fábrica, mas fora do seu alcance.'}.get(situacao,'')
    return f"Para {MAPA[cadastro][0]} você precisa de {ITENS[item]['nome']}. {motivo}{more}"


def faltas(c,project,cadastro,r=None):
    """O que falta para este cadastro, com a frase que a tela e a API mostram."""
    org=org_of(c);r=r or Retrato(c,org,project);out=[]
    for item,why in MAPA[cadastro][2]:
        on,off=conta(r,item)
        if on:continue
        state='inativo' if off else 'nao-existe'
        if access.confined(c) and item in ('escritorio','setor','orquestrador','agente') and access.aberta(c,lambda:conta(Retrato(c,org,project),item)[0]):state='sem-acesso'
        i=ITENS[item];out.append(dict(item=item,situacao=state,texto=frase(cadastro,item,why,state),botao=i['botao'],tela=i['tela'],novo=i.get('novo','')))
    return out


def exige(c,project,cadastro):
    """Recusa a gravação quando falta algo. A mesma frase que a tela mostra antes de abrir o formulário."""
    if not cadastro:return
    gone=faltas(c,project,cadastro);require(not gone,409,' '.join(x['texto'] for x in gone))
def porta(c,project,area,op,args):
    if (area,op) in PORTAS and isinstance(args,dict):exige(c,project,PORTAS[area,op](args))


# ---------- Quem pode criar ----------
def pode(c,project,person,item):
    i=ITENS[item];r=access.row(c,project,person)
    if i['recurso']=='acesso':return bool(r['admin'])
    return i['acao'] in access.effective(c,r,resource=i['recurso'])
def quem(c,project,item,menos=''):
    """Pessoas ativas que podem criar o item, no máximo cinco."""
    out=[]
    for r in [x for x in people.factory(project).rows if x['active'] and not x['blocked'] and x['person']!=menos][:200]:
        if len(out)==5:break
        with suppress(HTTPException):
            if pode(c,project,r['person'],item):out.append(dict(id=r['person'],nome=r['name']))
    return out


# ---------- Roteiro ----------
def regras(c,project):
    """Documentos de regra: o que falta escrever e o que espera aprovação."""
    from jobs import CONTEXT
    rows=c.execute("SELECT id,kind,data FROM ledger WHERE project=%s AND module=%s AND kind IN ('document','approval','refusal') ORDER BY id",(project,people.module(project))).fetchall()
    ok={x['data']['document'] for x in rows if x['kind']=='approval'};nao={x['data']['document'] for x in rows if x['kind']=='refusal'};docs=[x for x in rows if x['kind']=='document' and x['id'] not in nao]
    done={x['data']['key'] for x in docs if x['id'] in ok};seen={x['data']['key'] for x in docs}
    return [n for k,n in CONTEXT.items() if k not in seen],[n for k,n in CONTEXT.items() if k in seen-done]
def bases(c,org,project):
    import rag81
    return list(rag81.states(c,org,project).values())
def usadas(c,org,project,ident):
    """Bases que chegam a este agente por uma ligação em vigor."""
    import rag81
    pool=rag81.agents(c,org,project);return [s['name'] for s in bases(c,org,project) if s['agent']==ident or rag81.serves(s,ident,pool)]
def documentos(c,org,project):
    """Conteúdo que já pode ser usado: documento em base, no editor ou arquivo publicado."""
    import rag81
    n=sum(bool(rag81.current(s)) for s in bases(c,org,project))
    return n+c.execute("""SELECT count(*) n FROM (SELECT DISTINCT ON(info->'item'->>'id') info->'item'->>'status' s FROM admin_log WHERE (area='Biblioteca editorial' OR (area='Biblioteca' AND info->'item'->>'tab' IN ('Documentos','Regras')))
        AND info ? 'item' ORDER BY info->'item'->>'id',seq DESC) x WHERE s='Publicado'""").fetchone()['n']
def ferramentas(c):
    n=sum(x['status']=='Publicado' and x['tab'] in ('Ferramentas','Integrações') for x in library.items(c).values())
    return n+c.execute("""SELECT count(*) n FROM (SELECT DISTINCT ON(info->'item'->>'id') info->'item'->>'status' s FROM admin_log WHERE area=%s AND info ? 'item' ORDER BY info->'item'->>'id',seq DESC) x WHERE s='Ativa'""",(skills.AREA,)).fetchone()['n']
def parados(r):
    """Funções de agentes ativos que nenhum motor disponível cumpre."""
    out={}
    for a in r.ligados():
        e=motor.atende(r.c,r.project,None,a['function'],a['id'])
        if not e['apt']:out.setdefault(a['function'],[e['reason'],[]])[1].append(a['name'])
    return out
def junta(names,n=4):names=list(names);return ', '.join(names[:n])+(f' e mais {len(names)-n}' if len(names)>n else '')


# chave, título, obrigatório, cadastro do mapa, item que cria, tela, botão, por quê
PASSOS=[
    ('fabrica','Criar a fábrica',True,'','fabrica','Estrutura','Ver a fábrica','É onde tudo acontece: lugares, pessoas, agentes e demandas.'),
    ('estrutura','Criar escritórios e setores',True,'setor','setor','Estrutura','Criar setor','Os setores dizem onde cada trabalho acontece e quem responde por ele.'),
    ('usuarios','Cadastrar usuários e responsáveis',True,'','responsavel','Usuários','Criar usuário','Cada etapa é decidida por uma função. Quem escreve não aprova o próprio trabalho.'),
    ('regras','Escrever as regras da fábrica',True,'regras','','Regras','Escrever regras','Os agentes só trabalham com regras escritas por uma pessoa e aprovadas por outra. Quem tem a função Produto ou Autoria escreve; Engenharia ou QA aprova.'),
    ('motor','Conectar ou escolher o motor de IA',True,'','','IA · Conexões','Ver motores','É o que produz as sugestões dos agentes.'),
    ('documentos','Cadastrar documentos e bases de conhecimento',False,'','','Biblioteca editorial','Escrever documento','Com documentos próprios, o agente cita a fonte do que responde.'),
    ('ferramentas','Cadastrar ferramentas e habilidades',False,'ferramenta','','Biblioteca','Cadastrar ferramenta','Dizem o que o agente pode usar e como deve fazer.'),
    ('orquestrador','Cadastrar o orquestrador do setor',True,'orquestrador','orquestrador','Pessoas e agentes','Criar orquestrador','Divide o trabalho entre os agentes e recebe o que eles entregam.'),
    ('agentes','Cadastrar agentes',True,'agente','agente','Pessoas e agentes','Criar agente','Preparam o trabalho de cada etapa para uma pessoa decidir.'),
    ('equipe','Montar uma equipe ou instalar um kit',True,'equipe','','Equipes de agentes','Montar equipe','É quem faz o trabalho do setor. Um kit já traz agentes e equipe prontos para você conferir. Depois de ativar, escolha o setor da equipe.'),
    ('padrao','Escrever o padrão do setor',False,'','','Trabalho dos setores','Escrever padrão','Diz o que uma entrega precisa ter e qual agente confere antes de uma pessoa decidir.'),
    ('fluxo','Desenhar um fluxo',False,'','','Fluxos','Desenhar fluxo','Serve quando os passos têm ordem certa ou alguém vai auditar.'),
    ('processo','Montar o processo',True,'processo','processo','Designer','Montar processo','Define as etapas, a ordem e quem decide cada uma.'),
    ('demanda','Abrir a primeira demanda',True,'demanda','','Demandas','Abrir demanda','É o pedido de trabalho que percorre o processo. Quem tem a função Autoria abre.'),
    ('entrega','Levar o primeiro trabalho a um setor',True,'trabalho','','Trabalho dos setores','Levar a um setor','A equipe do setor faz, outro agente confere e uma pessoa aceita. O passo termina com a primeira entrega aceita.'),
]
NOVO={'estrutura':'novo?tipo=Setor','usuarios':'novo','regras':'nova','orquestrador':'novo?nivel=Orquestrador','agentes':'novo','processo':'novo','demanda':'novo'}
# Exigência que também é um passo: se ele volta a pendente, o passo que depende dele volta junto.
PASSO={'escritorio':'estrutura','setor':'estrutura','orquestrador':'orquestrador','agente':'agentes','processo':'processo','equipe':'equipe'}


def registros(c,project,area,tipo):return c.execute("SELECT count(DISTINCT registro) n FROM admin_log WHERE area=%s AND tipo=%s AND info->>'project'=%s AND info->>'env'=%s",(area,tipo,project,ambiente.ENV)).fetchone()['n']
def feito(r,org,chave):
    """(cumprido, detalhe) olhando só os registros deste passo."""
    c,p=r.c,r.project
    if chave=='fabrica':return True,people.factory(p).name
    if chave=='estrutura':
        u,s=conta(r,'escritorio')[0],conta(r,'setor')[0]
        return bool(u and s),f'{u} escritório(s) e {s} setor(es) ativos.'
    if chave=='usuarios':
        gone=[f for f in people.FUNCTIONS if f not in r.funcoes()]
        return not gone,'Falta uma pessoa com a função: '+', '.join(gone)+'.' if gone else f'{len(r.ativas())} pessoas ativas. Todas as funções têm alguém.'
    if chave=='regras':
        write,approve=regras(c,p)
        return not write and not approve,' '.join(filter(None,['Falta escrever: '+', '.join(write)+'.' if write else '','Espera aprovação de outra pessoa: '+', '.join(approve)+'.' if approve else ''])) or 'Todas as regras escritas e aprovadas.'
    if chave=='motor':
        # Há quem responda: o passo está cumprido. Função que o motor não atende aparece na prontidão.
        e,stop=motor.geral(c),parados(r)
        return e['apt'],'Em uso: '+e['name']+'.'+(' Ainda não atende a função de: '+junta(n for _,names in stop.values() for n in names)+'. A prontidão mostra o que fica parado.' if stop else ' Ele copia regras aprovadas e cita fontes; para outras tarefas, conecte um modelo.' if e['kind']=='regras' else '')
    if chave=='documentos':n=documentos(c,org,p);return bool(n),f'{n} publicado(s) ou em base.' if n else 'Nenhum documento publicado.'
    if chave=='ferramentas':n=ferramentas(c);return bool(n),f'{n} em uso.' if n else 'Nenhuma ferramenta publicada nem habilidade ativa.'
    if chave=='demanda':n=c.execute('SELECT count(DISTINCT code) n FROM demand_events').fetchone()['n'];return bool(n),f'{n} aberta(s) até hoje.' if n else 'Nenhuma demanda ainda.'
    if chave=='equipe':on,off=conta(r,'equipe');return bool(on),(f'{on} em uso, com setor.' if on else 'Nenhuma em uso com setor escolhido.')+(f' {off} por ativar ou sem setor.' if off else '')
    if chave=='padrao':n=registros(c,p,'Trabalho dos setores','padrao');return bool(n),f'{n} setor(es) com padrão.' if n else 'Nenhum setor tem padrão. Sem ele, tudo vai direto a uma pessoa.'
    if chave=='fluxo':n=sum(e['tipo']=='fluxo' and e['pronta'] for e in equipes(c,p));return bool(n),f'{n} em uso, com setor.' if n else 'Nenhum fluxo em uso.'
    if chave=='entrega':
        q=c.execute("SELECT count(*) n,count(*) FILTER (WHERE estado='Concluído') prontos FROM sector_works").fetchone();return bool(q['prontos']),f"{q['prontos']} entrega(s) aceita(s)." if q['prontos'] else f"{q['n']} trabalho(s) em andamento. Falta a primeira entrega aceita." if q['n'] else 'Nenhum trabalho ainda.'
    on,off=conta(r,{'agentes':'agente'}.get(chave,chave));return bool(on),(f'{on} ativo(s).' if on else 'Nenhum ativo.')+(f' {off} fora de uso.' if off else '')


def passos(r,org):
    out,done=[],{}
    for chave,titulo,must,cadastro,item,tela,botao,why in PASSOS:
        ok,text=feito(r,org,chave);need=MAPA[cadastro][2] if cadastro else []
        wait=list(dict.fromkeys([PASSO[i] for i,_ in need if i in PASSO and PASSO[i]!=chave and not done.get(PASSO[i],True)]))
        gone=[frase(cadastro,i,w,'inativo' if conta(r,i)[1] else 'nao-existe') for i,w in need if not conta(r,i)[0] and PASSO.get(i)!=chave]
        done[chave]=ok and not wait and not gone
        out.append(dict(chave=chave,titulo=titulo,obrigatorio=must,porque=why,detalhe=text,tela=tela,botao=botao,novo=NOVO.get(chave,''),espera=wait,falta=gone,item=item,cadastro=cadastro,
            situacao='feito' if done[chave] else 'aguarda' if gone or wait else 'pendente'))
    return out


def roteiro(c,project,person):
    # O roteiro é da fábrica inteira: quem cuida de um setor só não pode ler como pendente o que já existe fora dele.
    steps=access.aberta(c,lambda:passos(Retrato(c,org_of(c),project),org_of(c)));names={k:t for k,t,*_ in PASSOS}
    for s in steps:s['espera']=[names[k] for k in s['espera']]
    # Fora do alcance se sabe que existe, nunca quem nem quantos.
    if access.confined(c):
        for s in steps:s['detalhe']='Pronto na fábrica.' if s['situacao']=='feito' else 'Quem cuida da fábrica inteira vê o que falta.'
    must=[s for s in steps if s['obrigatorio']];nxt=next((s['chave'] for s in must if s['situacao']=='pendente'),None)
    return dict(passos=steps,proximo=nxt,feitos=sum(s['situacao']=='feito' for s in must),total=len(must),completo=all(s['situacao']=='feito' for s in must))


# ---------- Prontidão ----------
def chefia(r,a):
    """Orquestrador ativo que cuida deste agente: pela chefia, pelo setor ou, sem setor, pela fábrica."""
    by={x['id']:x for x in r.agentes+r.gerais};x=a
    for _ in range(12):
        x=by.get(x.get('superior') or '')
        if not x:break
        if x['level']==ORQ:return x['status']=='Ativo'
    # O setor pode dizer quem é o orquestrador dele; vale para quem trabalha ali.
    place=next((n for n in r.lugares if n['id']==r.onde.get(a['id'])),None)
    if place and place['orchestrator'] in by and by[place['orchestrator']]['status']=='Ativo':return True
    return any(o['level']==ORQ and (r.onde.get(o['id']) in (None,r.onde.get(a['id']))) for o in r.ligados()+r.gerais)


def prontidao(c,project,person):
    """O que impede o trabalho de andar. Só aparece o que está errado agora; cada grupo diz onde resolver."""
    org=org_of(c);r=Retrato(c,org,project);on={p['id'] for p in r.ativas()};row=access.row(c,project,person);out=[]
    def add(chave,titulo,porque,tela,itens,recurso):
        if itens:
            # Quem não lê o assunto sabe que há um problema, sem ver os nomes.
            see='Ler' in access.effective(c,row,resource=recurso) or recurso=='acesso'
            out.append(dict(chave=chave,titulo=titulo,porque=porque,tela=tela,quantos=len(itens),itens=itens[:50] if see else []))
    who=lambda p:people.label(project,p)
    it=lambda nome,registro='',sobre='':dict(nome=nome,registro=registro,sobre=sobre)
    f=people.factory(project)
    if not f.active:add('fabrica-inativa','A fábrica está inativa','Trabalho novo não começa e a fila espera.','Estrutura',[it(f.name,sobre='Um administrador reativa em Fábricas')],'estrutura')
    if f.manager not in on:add('fabrica-sem-responsavel','Fábrica sem responsável ativo','Ninguém responde pela fábrica inteira.','Estrutura',[it(f.name,sobre='Responsável: '+(who(f.manager) if f.manager else 'ninguém'))],'estrutura')
    add('setor-sem-responsavel','Setor sem responsável ativo','Ninguém recebe as pendências do lugar.','Estrutura',[it(structure.shown(n['kind'])+' '+n['name'],n['id'],'Responsável: '+who(n['owner_name'])) for n in r.lugares if not n['archived'] and n['kind']!='Projeto' and n['owner_name'] not in on],'estrutura')
    late=c.execute("SELECT person,substitute,since,until,state FROM absences WHERE state IN ('Programado','Em curso') AND since<=%s ORDER BY since",(ausencias.today(project),)).fetchall()
    add('afastamento-parado','Afastamento que não pode andar','As responsabilidades esperam alguém com acesso.','Estrutura',[it(who(x['person']),sobre='O substituto está sem acesso: '+who(x['substitute']) if x['until']>=ausencias.today(project) else 'O período acabou e a pessoa segue sem acesso') for x in late if (x['substitute'] if x['until']>=ausencias.today(project) else x['person']) not in on],'estrutura')
    if not conta(r,'setor')[0]:add('sem-setor','Nenhum setor ativo','Agentes e demandas precisam de um setor.','Estrutura',[it('Crie ou reative um setor')],'estrutura')
    live=[a for a in r.ligados() if a['level']!=ORQ]
    if not live:add('sem-agente','Nenhum agente ativo','Sem agente, ninguém prepara o trabalho das etapas.','Pessoas e agentes',[it('Cadastre ou ative um agente')],'agentes')
    add('agente-sem-orquestrador','Agente sem orquestrador','Não há quem divida o trabalho nem receba o que ele entrega.','Pessoas e agentes',[it(a['label'],a['id']) for a in live if not chefia(r,a)],'agentes');dito={('superior',a['id']) for a in live if not chefia(r,a)}
    # O que outro aviso já diz não se repete no cadastro incompleto.
    calado=lambda x,a:x['campo']=='responsavel' or (x['campo'],a['id']) in dito or x['campo']=='lugar' and not conta(r,'setor')[0]
    add('agente-sem-responsavel','Agente sem responsável ativo','Ninguém responde pelo que ele faz. Enquanto isso, ele não pode ser ativado de novo.','Pessoas e agentes',[it(a['label'],a['id'],'Responsável: '+who(a['human'])) for a in r.ligados() if a['human'] not in on],'agentes')
    where={k:v for k,v in r.onde.items()};bosses={a['id']:a for a in r.gerais};pool={a['id']:a for a in r.agentes};short=[(a,[x['texto'] for x in roster.lacks(c,project,a,where.get(a['id'],''),pool,bosses) if not calado(x,a)]) for a in r.ligados()]
    add('agente-incompleto','Agente ativo com cadastro incompleto','Ele continua trabalhando, mas não volta a ser ativado sem isto.','Pessoas e agentes',[it(a['label'],a['id'],' '.join(t)) for a,t in short if t],'agentes')
    add('funcao-sem-pessoa','Função sem pessoa','As etapas que essa função decide ficam paradas.','Usuários',[it(f) for f in people.FUNCTIONS if f not in r.funcoes()],'acesso')
    write,approve=regras(c,project)
    add('regras','Regras incompletas','Os agentes não trabalham sem todas as regras aprovadas.','Regras',[*[it(n,sobre='Falta escrever') for n in write],*[it(n,sobre='Espera aprovação') for n in approve]],'conhecimento')
    import rag81
    add('base-sem-documento','Base sem documento publicado','O agente procura nela e não encontra nada.','Conhecimento · RAG',[it(s['name'],s['alias']) for s in bases(c,org,project) if not rag81.current(s)],'conhecimento')
    add('motor','Motor de IA indisponível','O trabalho destes agentes espera até haver um motor que atenda a função.','IA · Conexões',[it(f,sobre='Agentes: '+junta(n)) for f,(_,n) in parados(r).items()],'agentes')
    import responsaveis
    lost={}
    for x in responsaveis.saberes(c,org,project):
        if x['responsavel'] not in on:lost.setdefault(x['tipo'],[]).append(it(x['nome'],x['id'],'Responsável: '+(who(x['responsavel']) if x['responsavel'] else 'ninguém')))
    for kind,items in lost.items():
        tela,nome,recurso=responsaveis.SABERES[kind];add('sem-responsavel-'+responsaveis.SLUG[kind],nome+' sem responsável ativo','Ninguém responde pelo conteúdo nem recebe os avisos.',tela,items,recurso)
    act=[p for p in r.processos if p['status']=='Ativo']
    if not act:add('sem-processo','Nenhum processo ativo','Sem processo não dá para abrir demanda.','Designer',[it('Monte ou ative um processo')],'demandas')
    add('processo-sem-pessoa','Etapa de processo sem pessoa ativa','A etapa não tem quem decida.','Designer',[it(p['name']+' · '+(n.get('queue') or n['kind']),p['id'],who(n['owner']) or 'Sem pessoa') for p in act for n in p['nodes'] if n['owner'] not in on and n.get('substitute') not in on],'demandas')
    return dict(pronta=not out,problemas=out)


# ---------- O que depende de um item ----------
def afetados(c,project,person,tipo,ident):
    """O que muda se o item for inativado, e os passos do roteiro que voltam a pendente. Nada é gravado."""
    require(tipo in ('lugar','agente','processo'),422,'Item desconhecido');org=org_of(c);r=Retrato(c,org,project);groups=[]
    add=lambda nome,itens,exige='':groups.append(dict(nome=nome,quantos=len(itens),itens=itens[:30],exige=exige)) if itens else None
    before={s['chave'] for s in passos(r,org) if s['situacao']=='feito'}
    if tipo=='lugar':
        n=next((x for x in r.lugares if x['id']==ident),None);require(n,404,'Item indisponível nesta organização')
        add('Lugares logo abaixo',[structure.shown(x['kind'])+' '+x['name'] for x in r.lugares if str(x['parent'])==ident and not x['archived']],'Vão para o destino escolhido.')
        add('Demandas abertas',[x['code'] for x in c.execute(f'SELECT code FROM ({structure.OPEN}) x WHERE node::text=%s ORDER BY code',(ident,))],'Escolha o lugar que passa a cuidar delas.')
        add('Vínculos em vigor',[f"{x['duty']} · {people.label(project,x['person']) if x['person'] else 'equipe'}" for x in c.execute('SELECT duty,person FROM affiliations WHERE (node::text=%s OR target::text=%s) AND (until_day IS NULL OR until_day>=current_date) ORDER BY since',(ident,ident))],'Vão para o destino escolhido.')
        add('Agentes que trabalham aqui',[a['label'] for a in r.agentes if r.onde.get(a['id'])==ident],'Passam a trabalhar no destino escolhido.')
        add('Pessoas com acesso limitado a este lugar',[people.label(project,x['person']) for x in c.execute("SELECT person FROM principals WHERE jsonb_path_exists(scopes,'$.*[*] ? (@==$v)',jsonb_build_object('v',%s::text)) ORDER BY person",(ident,))],'O alcance não muda sozinho. Ajuste em Usuários.')
        n['archived']=True
    elif tipo=='agente':
        a=next((x for x in r.agentes if x['id']==ident),None);require(a,404,'Agente indisponível')
        add('Trabalhos em andamento',[f"{j['code']} · {j['state']}" for j in roster.work(c) if roster.owner(j)==ident],'Escolha quem assume.')
        add('Agentes que respondem a ele',[x['label'] for x in r.agentes if x.get('superior')==ident and x['status']!='Inativo'])
        add('Bases de conhecimento que ele usa',usadas(c,org,project,ident))
        a['status']='Inativo'
    else:
        p=next((x for x in r.processos if x['id']==ident),None);require(p,404,'Processo indisponível')
        add('Trabalhos abertos neste processo',[x['delivery'] for x in designer.rows(c,project).values() if x.get('template')==ident and x['status']=='Aberta'],'Conclua ou cancele antes de arquivar.')
        p['status']='Arquivado'
    names={k:t for k,t,*_ in PASSOS};after={s['chave'] for s in passos(r,org) if s['situacao']=='feito'}
    return dict(grupos=groups,passos=[names[k] for k,*_ in PASSOS if k in before-after])


# ---------- Aviso a quem pode criar ----------
EVENTO='Cadastro pendente'
def avisar(c,project,person,item,para,cadastro):
    """Aviso dentro do portal. Um por dia para a mesma pessoa e o mesmo item."""
    import admin,notify45
    require(item in ITENS and cadastro in MAPA and item in [i for i,_ in MAPA[cadastro][2]],422,'Item desconhecido')
    require(any(x['id']==para for x in quem(c,project,item,person)),403,'Esta pessoa não pode criar o que falta')
    org=org_of(c);c.execute('SELECT pg_advisory_xact_lock(hashtext(%s))',(str(org),));ref=item+':'+para
    require(not c.execute("SELECT 1 FROM admin_log WHERE area=%s AND actor=%s AND action='pedido' AND info->>'pref'=%s AND created>now()-interval '1 day'",(notify45.AREA,person,ref)).fetchone(),409,'Você já avisou esta pessoa hoje')
    text=f"{people.label(project,person)} precisa de {ITENS[item]['nome']} para {MAPA[cadastro][0]}."
    admin.log(c,org,person,notify45.AREA,'pedido',dict(id=str(uuid4()),env=notify45.ENV,pref=ref,person=para,code='',event=EVENTO,severity='Média',revision=0,state='Entregue',channel='Interna',reason=text,level=0,due=time.time(),item=item))
    return dict(ok=True,nome=people.label(project,para))
def avisos(c,project,person):
    import notify45
    jobs=notify45.records(c)[1].values()
    return dict(avisos=[dict(id=j['id'],texto=j['reason'],botao=ITENS[j['item']]['botao'],tela=ITENS[j['item']]['tela'],novo=ITENS[j['item']].get('novo','')) for j in jobs if j['person']==person and j['event']==EVENTO and j['state']=='Entregue'][-20:])
def lido(c,project,person,ident):
    import admin,notify45
    j=notify45.records(c)[1].get(ident);require(j and j['person']==person and j['event']==EVENTO and j['state']=='Entregue',404,'Aviso indisponível')
    admin.log(c,org_of(c),person,notify45.AREA,'read',dict(j,state='Lido'));return dict(ok=True)


# ---------- Modelos prontos ----------
MODELOS={
    'software':dict(nome='Fábrica de software',sobre='Do pedido à versão publicada, com revisão e testes por pessoas diferentes.',setores=['Requisitos','Técnico','QA','Implantação','Suporte'],
        agentes=[('Orquestrador da fábrica','Líder técnico',ORQ,'Técnico'),('Analista de requisitos','Analista','Executor','Requisitos'),('Programador da casa','Programador','Executor','Técnico'),('Testador da casa','QA','Executor','QA'),('Documentador da casa','Documentador','Executor','Requisitos')]),
    'agencia':dict(nome='Agência de marketing',sobre='Do briefing à aprovação final de uma peça.',setores=['Atendimento','Criação','Revisão'],
        agentes=[('Orquestrador da agência','Líder técnico',ORQ,'Atendimento'),('Redator da casa','Documentador','Executor','Criação'),('Designer da casa','Designer','Executor','Criação'),('Revisor da casa','QA','Executor','Revisão')]),
}
def etapas(modelo,project):
    """Etapas do processo com a pessoa que responde pela função. Sem pessoa, a etapa fica em branco para escolher."""
    import software,units
    lead=lambda role:next((p['person'] for p in sorted((x for x in people.factory(project).rows if x['active'] and not x['blocked'] and x['responsibility']==role),key=lambda x:not x['lead'])),'')
    if modelo=='software':steps=[dict(kind=x['kind'],role=x['owner'],label=x['queue'],release='Humano') for x in software.graph()]
    else:steps=units.packages()[units.MARKETING]['steps']
    return [dict(id='n'+str(i),kind=s['kind'],owner=lead(s['role']),after=['n'+str(i-1)] if i else [],queue=s['label'],event=s['label'],release=s['release'],risk='Alto' if s['release']=='Humano' else 'Baixo') for i,s in enumerate(steps)],[s['role'] for s in steps]
def modelo(c,project,chave):
    """Prévia: o que seria criado e o que já existe com o mesmo nome."""
    require(chave in MODELOS,404,'Modelo desconhecido');m=MODELOS[chave];r=Retrato(c,org_of(c),project)
    nodes={n['name'].casefold() for n in r.lugares if n['kind']=='Setor' and not n['archived']};pool={a['name'].casefold() for a in r.agentes};steps,roles=etapas(chave,project)
    return dict(chave=chave,nome=m['nome'],sobre=m['sobre'],setores=[dict(nome=s,existe=s.casefold() in nodes) for s in m['setores']],agentes=[dict(nome=n,funcao=f,nivel=l,setor=s,existe=n.casefold() in pool) for n,f,l,s in m['agentes']],
        processo=dict(nome=m['nome'],existe=any(p['name']==m['nome'] for p in r.processos),etapas=[dict(nome=s['queue'],funcao=role,pessoa=people.label(project,s['owner']) if s['owner'] else '') for s,role in zip(steps,roles)]))
def aplicar(c,project,person,chave):
    """Cria só o que falta, como rascunho e em nome de quem aplicou. Nunca cria pessoas nem ativa nada."""
    import admin
    for item in ('setor','agente','processo'):
        i=ITENS[item];require(pode(c,project,person,item),403,f"Para usar um modelo você precisa da permissão {i['acao']} em {matriz.label(i['recurso'])}")
    require(people.job(project,person) in access.SECTOR,409,'Para usar um modelo você precisa ter uma função no processo: os rascunhos ficam sob sua responsabilidade')
    org=org_of(c);c.execute('SELECT pg_advisory_xact_lock(hashtext(%s))',(str(org),));view=modelo(c,project,chave);names=list(people.jobs(project));r=Retrato(c,org,project);made=dict(setores=0,agentes=0,processo=0)
    def node(kind,name,parent=''):
        v=dict(kind=kind,name=name,parent=parent,owner=person);x=structure.change(c,org,person,dict(op='create',**v),names);admin.log(c,org,person,'Estrutura','create',dict(values=v,result=x));return x['id']
    unit=next((n['id'] for n in r.lugares if n['kind']=='Unidade' and not n['archived']),None) or node('Unidade','Escritório')
    for s in view['setores']:
        if not s['existe']:node('Setor',s['nome'],unit);made['setores']+=1
    place={n['name'].casefold():n['id'] for n in Retrato(c,org,project).lugares if n['kind']=='Setor' and not n['archived']}
    boss=next((a['id'] for a in r.agentes if a['level']==ORQ),'')
    for a in view['agentes']:
        if a['existe']:continue
        v=access.version(c);x=roster.manage(c,org,project,person,admin.Operation(area=roster.AREA,op='create',expected=v,args=dict(name=a['nome'],function=a['funcao'],level=a['nivel'],human=person,superior='' if a['nivel']==ORQ else boss,node=place.get(a['setor'].casefold(),''))),v,admin.log)
        made['agentes']+=1;boss=x['id'] if a['nivel']==ORQ else boss
    if not view['processo']['existe']:
        v=access.version(c);designer.manage(c,org,project,person,admin.Operation(area=designer.AREA,op='draft',expected=v,args=dict(name=view['nome'],nodes=etapas(chave,project)[0])),v,admin.log);made['processo']=1
    return dict(criados=made)


# ---------- Rota ----------
FORM=dict(responsavel={'tipo','id'},trocar={'tipo','id','para'},conferir={'cadastro'},afetados={'tipo','id'},avisar={'item','para','cadastro'},lido={'id'},modelo={'id'},aplicar={'id'})
@router.post('/roteiro/{project}')
def guide(project:str,request:Request,body:dict):
    person=catalog.identity(request,project);op=body.pop('op','');require(op in ('ver','prontidao','avisos','modelos',*FORM) and set(body)==FORM.get(op,set()) and all(isinstance(v,str) and len(v)<=120 for v in body.values()),422,'Verifique os campos')
    require(access.extras(project),404,'Recursos desativados')
    with connect() as db:
        c=db.cursor(row_factory=dict_row);access.reading(op not in ('avisar','lido','trocar','aplicar'));access.check(c,project,person,'Ler',request.state.generation)
        if op in ('avisar','avisos','lido'):return dict(avisar=lambda:avisar(c,project,person,body['item'],body['para'],body['cadastro']),avisos=lambda:avisos(c,project,person),lido=lambda:lido(c,project,person,body['id']))[op]()
        if op in ('responsavel','trocar'):
            import gov116,responsaveis
            require(body['tipo'] in responsaveis.SABERES,422,'Item desconhecido');recurso=responsaveis.SABERES[body['tipo']][2];require('Ler' in access.effective(c,access.row(c,project,person),resource=recurso),403,f'Seu perfil não abre {matriz.label(recurso)}')
            if op=='responsavel':return responsaveis.autoria(c,org_of(c),project,person,body['tipo'],body['id'])
            gov116.stop(c,project,person);org=org_of(c);c.execute('SELECT pg_advisory_xact_lock(hashtext(%s))',(str(org),));return responsaveis.trocar(c,org,project,person,body['tipo'],body['id'],body['para'])
        if op=='conferir':
            require(body['cadastro'] in MAPA,404,'Cadastro desconhecido');resource=MAPA[body['cadastro']][1];row=access.row(c,project,person);mine=access.effective(c,row,resource=resource)
            require('Ler' in mine,403,f'Seu perfil não abre {matriz.label(resource)}. Quem pode conceder: {access.givers(c)}')
            access.confine(c,access.reach(c,access.held(c,row),resource,set(mine)&set(matriz.WRITE) or ('Ler',)));gone=faltas(c,project,body['cadastro']);access.confine(c,None)
            for x in gone:x['pode']=pode(c,project,person,x['item']);x['quem']=[] if x['pode'] else quem(c,project,x['item'],person)
            # Atalhos ao lado dos campos: só o que a pessoa pode criar.
            return dict(faltas=gone,pode=[i for i,_ in MAPA[body['cadastro']][2] if pode(c,project,person,i)])
        # Roteiro, prontidão e modelos falam da fábrica inteira: quem cuida da estrutura vê, no alcance dela.
        access.gate(c,project,person,'estrutura',op=='aplicar')
        if op=='ver':out=roteiro(c,project,person);out['pode']={i:pode(c,project,person,i) for i in ITENS};return out
        if op=='prontidao':return prontidao(c,project,person)
        if op=='afetados':return afetados(c,project,person,body['tipo'],body['id'])
        if op=='modelos':return dict(modelos=[dict(id=k,nome=m['nome'],sobre=m['sobre']) for k,m in MODELOS.items()])
        if op=='modelo':return modelo(c,project,body['id'])
        require(not access.confined(c),403,'Só quem cuida da fábrica inteira aplica um modelo')
        import gov116;gov116.stop(c,project,person)
        return aplicar(c,project,person,body['id'])
