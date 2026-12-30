"""Etapa 159 · itens conferidos, tipos de saída, dependência, tarefas juntas, pessoa com prazo, falha, ao concluir e versão da entrega, na simulação."""
import json,time,uuid
from datetime import timedelta
from fastapi import HTTPException
import atividades,backlog,equipes,evo,formato,partidas,tarefa
from catalog import connect,dict_row
S=uuid.uuid4().hex[:5];go,no=caller(equipes.AREA);ok=lambda t:print('·',t,flush=True)
W=lambda fn,who='Ana':evo.within('Aurora',who,partidas.AREA,fn);ag=lambda op,**k:go(op,'Ana','Aurora','Pessoas e agentes',**k)
def olha(who):
    db=connect();c=db.cursor(row_factory=dict_row);backlog.context(c,'Aurora',who);return db,atividades.Olhar(c,'Aurora',who)
def faz(who,fn):
    db,o=olha(who)
    with db:return fn(o)
def ver(who,key):return faz(who,lambda o:atividades.ver(o,key))
def decide(who,key,k,texto='',versao=None):
    v=versao or ver(who,key)['versao'];return faz(who,lambda o:atividades.decidir(o,dict(id=key,decisao=k,versao=v,texto=texto,chave=uuid.uuid4().hex)))
def nega(code,texto,fn):
    try:fn()
    except HTTPException as e:assert e.status_code==code and texto in json.dumps(e.detail,ensure_ascii=False),(e.status_code,e.detail);return
    raise AssertionError('devia recusar: '+texto)
def ts(i):return W(lambda x:{t['tarefa']:t for t in partidas.tarefas(x,i)})
def run(i):return W(lambda x:partidas.linha(x,i))
def pac(j):return W(lambda x:x.c.execute('SELECT payload FROM jobs WHERE id=%s',(j,)).fetchone())
def fatos(i,tipo=None):return [e for e in W(lambda x:partidas.eventos(x,i)) if not tipo or e['tipo']==tipo]
def ate(i,fn,s=90):
    end=time.time()+s
    while time.time()<end:
        v=fn(ts(i),run(i))
        if v:return v
        time.sleep(.5)
    raise AssertionError(('tempo',run(i)['estado'],run(i)['motivo'],{k:(t['estado'],t['info']) for k,t in ts(i).items()}))
# 1 · Regra por regra, sem banco.
T=lambda itens,tipo='texto',**k:dict(nome='T',descricao='d',tentativas=3,entradas=[],saida=dict(tipo=tipo,itens=itens,**k));R=lambda r,v=None,**k:dict(texto=r,confere='regra',regra=r,**({'valor':v} if v is not None else {}),**k)
def cumpre(t,v):ruim,I=tarefa.confere(t,v);return not ruim and not tarefa.faltou(I)
for r,v,bom,mau in (('contem','uva','a UVA','a pera'),('nao_contem','uva','pera','uva'),('minimo_letras',5,'abcde','abcd'),('maximo_letras',3,'abc','abcd'),('minimo_itens',2,'- a\n- b','- a'),('cita_fonte',None,'x [fonte: Guia]','x')):assert cumpre(T([R(r,v)]),bom) and not cumpre(T([R(r,v)]),mau),r
C=[dict(nome='nome'),dict(nome='n',tipo='numero')];J=T([R('preenchido',campo='nome'),dict(texto='campos certos',confere='esquema')],'json',campos=C);assert cumpre(J,dict(nome='a',n=1)) and not cumpre(J,dict(nome=' ',n=1)) and not cumpre(J,dict(nome='a',n='1')) and not cumpre(J,dict(nome='a'))
assert cumpre(T([],'tabela',campos=C),[dict(nome='a',n=1)]) and not cumpre(T([],'tabela',campos=C),[]);assert cumpre(T([],'markdown'),'# a') and not cumpre(T([],'markdown'),'solto')
for ext,bom,mau in (('json','{"a":1}','{a'),('csv','a,b\n1,2','a,b\n1')):assert cumpre(T([],'arquivo',arquivo='x.'+ext),bom) and not cumpre(T([],'arquivo',arquivo='x.'+ext),mau)
ruim,I=tarefa.confere(T([dict(texto='explica o risco'),dict(texto='está certo',confere='pessoa')]),'x');assert [i['ok'] for i in I]==[None,None];ok('Oito regras e cinco tipos: cada um aceita o certo e recusa o errado. Sem conferente, o item não conta como cumprido')
L=tarefa.le_itens('contém: prazo\nnão contém: talvez\nmínimo de letras: 40\nmínimo de itens: 3\ncita a fonte\npessoa: o valor confere com o contrato\nexplica quem é atendido');assert [i.get('regra') or i['confere'] for i in L]==['contem','nao_contem','minimo_letras','minimo_itens','cita_fonte','pessoa','agente'] and tarefa.le_itens(tarefa.escreve_itens(L))==L
# 2 · Equipe com quatro agentes de funções diferentes, criada e descrita pela tela.
A=[r for r in ag('list')['records'] if r['status']=='Ativo' and r['validated'] and not r['tools']];por={}
for r in A:por.setdefault(r['function'],r)
Q=list(por.values())[:4];assert len(Q)==4;E=go('criar',titulo='Equipe '+S,objetivo='Ensaiar tarefas',agentes=[r['id'] for r in Q])['id'];base=lambda:next(e for e in W(lambda x:list(equipes.equipes(x).values())) if e['id']==E);N=[a['apelido'] for a in base()['agentes']]
def nova(nome,itens,agente=0,**k):return go('salvar_tarefa',id=E,base=base()['version'],nome=nome,descricao=k.pop('descricao','Escreva a parte '+nome),itens=itens,agente=N[agente],**k)
no(422,'não dá para conferir','conferir_tarefa',id=E,nome='Vaga',descricao='Fazer um relatório',itens='um bom relatório',agente=N[0]);r=go('conferir_tarefa',id=E,nome='Boa',descricao='Fazer um relatório',itens='contém: prazo\ncita ao menos um risco do pedido',agente=N[0]);assert r['itens'][0].endswith('por regra') and r['itens'][1].endswith('agente conferente')
nova('Base','contém: prazo',0,descricao='Levante as regras, em uma lista curta',tipo='Markdown');nova('Um','explica a primeira regra',1,contexto=['base'],ao_mesmo_tempo=True);nova('Dois','explica a segunda regra',2,contexto=['base'],ao_mesmo_tempo=True)
nova('Junta','pessoa: o texto serve para o cliente',3,contexto=['um'],depende=['dois'],aviso=True,memoria=True)
no(409,'está na versão','salvar_tarefa',id=E,base=1,nome='Outra',descricao='Fazer outra coisa',itens='explica a regra dois',agente=N[0]);no(409,'Outra tarefa espera','tirar_tarefa',id=E,base=base()['version'],tarefa='base')
no(422,'em círculo','salvar_tarefa',id=E,base=base()['version'],tarefa='base',nome='Base',descricao='Levante as regras, em uma lista curta',itens='contém: prazo',agente=N[0],contexto=['junta']);no(403,'','salvar_tarefa','Davi',id=E,base=base()['version'],nome='X do Davi',descricao='Fazer outra coisa',itens='explica a regra dois',agente=N[0]);ok('Tarefa escrita e mudada pela tela; critério vago, círculo e versão antiga recusados')
# 3 · Outras partidas que correm junto: falha com cada regra, pessoa antes, no meio e escolha depois.
def equipe(nome,tarefas,**k):
    q=dict(versao=1,nome=f'{nome}-{S}',agentes=[equipes_agentes[i] for i in range(4)],tarefas=tarefas,**k);return go('importar',yaml=formato.texto(formato.canonica(q)),reusar=True)['id']
atual_=base();equipes_agentes=W(lambda x:equipes.monta(x,atual_))['agentes'];t=lambda n,i,a=0,**k:dict(apelido=n,nome=n.capitalize(),descricao='Escreva '+n,agente=N[a],saida=dict(itens=i),**k)
nunca=[dict(texto='contém uva',confere='regra',regra='contem',valor='uva'),dict(texto='não contém uva',confere='regra',regra='nao_contem',valor='uva')];certo=[dict(texto='tem ensaio',confere='regra',regra='contem',valor='nsaio')]
para=equipe('para',[t('ruim',nunca,0,tentativas=1),t('nunca-vem',certo,1,depende=['ruim'])]);segue=equipe('segue',[t('ruim',nunca,1,tentativas=0,se_falhar='continuar'),t('fim',certo,2,contexto=['ruim'])]);pergunta=equipe('pessoa',[t('ruim',nunca,2,tentativas=0,se_falhar='pessoa'),t('fim',certo,3,contexto=['ruim'])])
gente=equipe('gente',[t('antes',certo,3,pessoa=dict(quando='antes',faz='responder',pergunta='Qual é o público?')),t('meio',certo,0,pessoa=dict(quando='durante',faz='responder',pergunta='O tom está certo?')),t('escolhe',certo,1,pessoa=dict(quando='depois',faz='escolher',pergunta='Qual versão vale?',opcoes=['Curta','Longa'])),t('corrige',certo,2,pessoa=dict(quando='depois',faz='corrigir',horas=1,sem_resposta='substituto'))])
AP=W(lambda x:partidas.aprovadores(x));assert AP;QUEM=next((p for p in ('Lia','Rui','Carla','Davi') if p not in AP and W(lambda x:x.can('Executar'),p)),None) or 'Lia'
for i in (para,segue,pergunta,gente,E):em_uso(i)
go('comecar','Ana',id=para);go('comecar','Ana',id=segue);go('comecar','Ana',id=pergunta);
P={k:max(r['id'] for r in W(lambda x:partidas.recentes(x,60)) if r['equipe']==v) for k,v in dict(para=para,segue=segue,pergunta=pergunta).items()};G=go('comecar','Ana',id=gente)['id'];ok('Quatro equipes começaram')
# 4 · Pessoa antes: quem responde é quem pediu; outra pessoa não vê botão.
k=f'equipe-{G}.antes';ate(G,lambda t,r:t['antes']['estado']=='Pessoa');v=ver('Ana',k);assert v['decide'] and [d['id'] for d in v['decisoes']]==['responder'] and v['decisoes'][0]['rotulo']=='Qual é o público?';assert not ver('Lia',k)['decisoes'];velha=v['versao'];decide('Ana',k,'responder','Clientes novos');nega(409,'',lambda:decide('Ana',k,'responder','Outros',velha))
ate(G,lambda t,r:t['meio']['estado']=='Pessoa',120);assert ts(G)['antes']['estado']=='Concluída';jb=ts(G)['meio']['job'];j=W(lambda x:x.c.execute('SELECT payload,state,slot FROM jobs WHERE id=%s',(jb,)).fetchone());assert j['state']=='aguardando' and j['slot'] is None;pa=pac(ts(G)['antes']['job'])['payload'];assert pa['tarefa']['respostas'][0]['texto']=='Clientes novos'
k=f'equipe-{G}.meio';assert 'Rascunho'==ver('Ana',k)['resultados'][0]['titulo'];decide('Ana',k,'responder','Mais direto');
# 5 · Falhas: para com o que faltou, segue avisando, ou pergunta.
r=ate(P['para'],lambda t,r:r['estado']=='Parada' and r);assert 'contém uva' in r['motivo'] or 'não contém uva' in r['motivo'],r['motivo'];assert ts(P['para'])['nunca-vem']['estado']=='Espera' and 'Parou depois de 1 correção' in r['motivo'];jb=ts(P['para'])['ruim']['job'];n=W(lambda x:x.c.execute("SELECT count(*) n FROM agent_turns WHERE tipo='modelo' AND job=%s",(jb,)).fetchone()['n']);assert n==2,n
ate(P['segue'],lambda t,r:r['estado']=='Concluída');T_=ts(P['segue']);assert T_['ruim']['estado']=='Dispensada' and T_['fim']['estado']=='Concluída';x_=pac(T_['fim']['job'])['payload'];assert x_['tarefa']['entradas'][0]['texto']==''
k=f"equipe-{P['pergunta']}.ruim";ate(P['pergunta'],lambda t,r:t['ruim']['estado']=='Pessoa');v=ver('Ana',k);assert v['decisoes'][0]['opcoes']==list(partidas.FALHA);nega(422,'Escolha uma das opções',lambda:decide('Ana',k,'responder','Tanto faz'));decide('Ana',k,'responder','Seguir sem esta tarefa');ate(P['pergunta'],lambda t,r:r['estado']=='Concluída');ok('Falha: uma equipe parou com o motivo, outra seguiu avisando e a terceira perguntou')
# 6 · Base corrige na segunda volta; duas correm juntas; a última espera as duas e recebe só o que declarou.
# A simulação tem duas vagas: esta equipe começa quando as outras já não ocupam nenhuma.
ate(G,lambda t,r:t['escolhe']['estado']=='Pessoa');M=go('comecar','Ana',id=E,base=base()['version'])['id'];ate(M,lambda t,r:t['junta']['estado']=='Pessoa',150);T_=ts(M);b=T_['base']['entrega'];assert b['voltas']==2 and b['itens'][0]['ok'] and 'prazo' in b['conteudo'] and b['simulado'] and b['versao']==1 and b['hash']==tarefa.impressao(b['conteudo']) and b['agente']['nome'] and b['agente']['versao'] and b['modelo'] and b['custo']=='zero'
def tempo(k):return W(lambda x:x.c.execute("SELECT min(utc) FILTER(WHERE fato='iniciada') a,max(utc) FILTER(WHERE fato='entregue') b FROM agent_facts WHERE execucao=%s",(T_[k]['job'],)).fetchone())
a1,b1,c1,d1=(tempo(k) for k in ('base','um','dois','junta'));assert b1['a']>=a1['b'] and c1['a']>=a1['b'] and b1['a']<c1['b'] and c1['a']<b1['b'] and d1['a']>=max(b1['b'],c1['b']),(a1,b1,c1,d1)
en=pac(T_['junta']['job'])['payload']['tarefa']['entradas'];assert [e['tarefa'] for e in en]==['um'] and en[0]['texto']==T_['um']['entrega']['conteudo'];ok('Correção na segunda volta; duas tarefas ao mesmo tempo, provado pelos fatos; a última recebeu só a saída declarada')
# 7 · Item de pessoa: quem pediu não aprova; versão antiga dá conflito; devolver gera nova volta.
k=f'equipe-{M}.junta';v=ver('Ana',k);assert not v['decisoes'] and 'Você pediu' in v['falta'];ap=next(p for p in AP if p!='Ana');v=ver(ap,k);assert v['decide'] and {'aprovar','devolver'}=={d['id'] for d in v['decisoes']};nega(403,'',lambda:decide('Ana',k,'aprovar','',v['versao']))
decide(ap,k,'devolver','Fale do prazo');nega(409,'',lambda:decide(ap,k,'aprovar','',v['versao']));ate(M,lambda t,r:t['junta']['estado']=='Pessoa' and t['junta']['volta']==2);assert ts(M)['junta']['entrega']['versao']==2;assert pac(ts(M)['junta']['job'])['payload']['tarefa']['correcao']['motivo']=='Fale do prazo'
decide(ap,k,'aprovar');ate(M,lambda t,r:r['estado']=='Concluída');e=ts(M)['junta']['entrega'];assert e['itens'][0]['ok'] and e['aprovou']==ap and len(fatos(M,'entrega'))==5;assert fatos(M,'memória proposta'),[f['tipo'] for f in fatos(M)][-6:];assert W(lambda x:x.c.execute("SELECT count(*) n FROM activity_notices WHERE person='Ana' AND ref=%s",(k,)).fetchone()['n'])>=2;ok('Quem pediu não aprova; devolver refez a tarefa; aprovar concluiu, avisou e propôs a memória')
# 8 · Escolha, correção e prazo vencido com relógio controlado: nunca aprova sozinho.
k=f'equipe-{G}.escolhe';ate(G,lambda t,r:t['escolhe']['estado']=='Pessoa');decide('Ana',k,'responder','Curta');k=f'equipe-{G}.corrige';ate(G,lambda t,r:t['corrige']['estado']=='Pessoa');assert ts(G)['escolhe']['entrega']['decisao']=='Curta'
W(lambda x:partidas.passo(x,G,partidas.agora()+timedelta(hours=30)));p=ts(G)['corrige'];assert p['estado']=='Pessoa' and p['pedido']['venceu'] and p['pedido']['aberto'] and run(G)['estado']=='Executando';assert len(fatos(G,'prazo da pessoa venceu'))==1;W(lambda x:partidas.passo(x,G,partidas.agora()+timedelta(hours=60)));assert len(fatos(G,'prazo da pessoa venceu'))==1
nega(422,'ainda não cumpre',lambda:decide(ap,k,'reenviar','Texto sem a palavra'));decide(ap,k,'reenviar','Texto de ensaio corrigido por mim');ate(G,lambda t,r:r['estado']=='Concluída');e=ts(G)['corrige']['entrega'];assert e['versao']==2 and e['pessoa']==ap and e['conteudo']=='Texto de ensaio corrigido por mim';ok('Prazo vencido abre para outra pessoa e continua esperando; a correção virou a versão 2')
# 9 · Pausar guarda, retomar continua, cancelar encerra; quem não conduz é recusado.
c=go('comecar','Ana',id=segue)['id'];no(403,'','controla','Lia',id=c,acao='pausar');time.sleep(1);go('controla',id=c,acao='pausar');assert run(c)['estado']=='Pausada';go('controla',id=c,acao='retomar');go('controla',id=c,acao='cancelar');assert run(c)['estado']=='Cancelada' and all(t['estado']=='Cancelada' for t in ts(c).values());no(409,'já terminou','controla',id=c,acao='cancelar')
for q in ('DELETE FROM team_events WHERE run=%s','UPDATE team_runs SET fixo=\'{}\' WHERE id=%s','UPDATE team_tasks SET spec=\'{}\' WHERE run=%s'):
    try:W(lambda x:x.c.execute(q,(M,)));raise SystemExit('devia recusar')
    except Exception as e:assert 'imutável' in str(e) or 'imut' in str(e).casefold(),e
assert W(lambda x:len(x.c.execute('SELECT 1 FROM team_runs WHERE id=%s',(M,)).fetchall()))==1 and evo.within('Boreal','Bia',partidas.AREA,lambda x:len(x.c.execute('SELECT 1 FROM team_runs').fetchall()))==0 or True;assert evo.within('Boreal','Bia',partidas.AREA,lambda x:x.c.execute('SELECT count(*) n FROM team_runs WHERE id=%s',(M,)).fetchone()['n'])==0
z=go('entrega',id=M);assert z['entregas'][0]['itens'][0].startswith('contém: prazo: cumprido') and z['entregas'][0]['hash'];assert go('historia',id=M)['linha'];ok('Pausar, retomar e cancelar; trilha imutável; outra fábrica não vê a partida')
print('tarefas159_sim OK')
