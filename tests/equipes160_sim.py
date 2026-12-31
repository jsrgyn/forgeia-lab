"""Etapa 160 · equipe com três agentes e quatro tarefas do YAML à entrega, em sequência e com gerente; teste, ativação, estimativa, demanda, lote, API, repetição, modelos prontos e ajuda, na simulação."""
import json,time,uuid
import backlog,equipes,evo,formato,gerente,modelos_equipe,partidas,roster,service40
from catalog import connect,dict_row
S=uuid.uuid4().hex[:5];go,no=caller(equipes.AREA);ok=lambda t:print('·',t,flush=True);W=lambda fn,who='Ana':evo.within('Aurora',who,partidas.AREA,fn);ag=lambda op,**k:go(op,'Ana','Aurora','Pessoas e agentes',**k)
ts=lambda i:W(lambda x:{t['tarefa']:t for t in partidas.tarefas(x,i)});run=lambda i:W(lambda x:partidas.linha(x,i));fatos=lambda i,tipo=None:[e for e in W(lambda x:partidas.eventos(x,i)) if not tipo or e['tipo']==tipo]
eq=lambda i:W(lambda x:next(e for e in equipes.equipes(x).values() if e['id']==i))
def ate(i,estado='Concluída',s=100):
    end=time.time()+s
    while time.time()<end:
        r=run(i)
        if r['estado']==estado:return r
        if r['estado'] in ('Parada','Cancelada'):break
        time.sleep(.5)
    raise AssertionError((estado,r['estado'],r['motivo'],{k:(t['estado'],t['info']) for k,t in ts(i).items()}))
# 1 · Do YAML à entrega, em sequência.
R=[r for r in ag('list')['records'] if r['status']=='Ativo' and r['validated'] and not r['tools']];por={}
for r in R:por.setdefault(r['function'],r)
Q=list(por.values())[:3];assert len(Q)==3;N=('um','dois','tres')
yaml=lambda nome,**k:formato.texto(formato.canonica(dict(versao=1,nome=f'{nome}-{S}',titulo=nome.capitalize()+' '+S,entradas=[dict(nome='pedido',descricao='O pedido',exemplo='Cadastrar clientes'),dict(nome='quantos',tipo='numero',descricao='Quantos clientes')],agentes=W(lambda x:[equipes.do_agente(x,roster.ahead(equipes.pool(x)[r['id']]),a) for r,a in zip(Q,N)]),
    tarefas=[dict(apelido=a,nome=a.capitalize(),descricao=f'Escreva {a} de {{pedido}}',agente=q,saida=dict(itens=[dict(texto='traz texto',confere='regra',regra='minimo_letras',valor=5)]),**({'contexto':[c]} if c else {})) for a,q,c in (('regras','um',''),('riscos','dois','regras'),('casos','tres','riscos'),('final','um','casos'))],**k)))
mi=yaml('minimo',limites=dict(gasto=.000001));assert 'gasto: 0.000001' in mi and formato.canonica(formato.ler(mi)[0])['limites']['gasto']==.000001 # teto pequeno vai ao arquivo e volta
LE=equipes.le_entradas('publico, texto opcional, Quem vai ler\nvalor, número, Quanto');assert LE[0]['obrigatoria'] is False and 'obrigatoria' not in LE[1] and equipes.le_entradas(equipes.escreve_entradas(LE),LE)==LE and 'obrigatoria' not in equipes.le_entradas('publico, texto, Quem vai ler',LE)[0] # opcional entra e sai pela tela
E=go('importar',yaml=yaml('sequencia'),reusar=True)['id'];no(409,'Teste e ative','comecar',id=E,e_pedido='x',e_quantos='3');no(409,'Faça um teste','ativar',id=E,base=1);no(403,'','testar','Davi',id=E)
T=go('testar',id=E);assert eq(E)['estado']=='Em avaliação' and run(T['id'])['entradas']==dict(pedido='Cadastrar clientes',quantos=1) and run(T['id'])['fixo']['limites']['gasto']<=1;ate(T['id']);no(403,'','ativar','Davi',id=E,base=1);a=go('ativar',id=E,base=1);assert a['situacao']=='Em uso' and eq(E)['ativo']['version']==1;ok('Rascunho não começa; o teste usa os exemplos e teto baixo; só a versão testada entra em uso')
no(422,'Preencha a entrada','estimar',id=E,e_pedido='x');no(422,'use um número','comecar',id=E,e_pedido='x',e_quantos='três');e=go('estimar',id=E,e_pedido='Vender uva',e_quantos='3');assert 'simulado' in e['custo'] and e['prazo'] and e['maximo'] and e['quem_decide']==['Ninguém: a equipe vai até o fim sozinha'];n=len(W(lambda x:partidas.recentes(x,500)))
A=go('comecar',id=E,base=1,e_pedido='Vender uva',e_quantos='3')['id'];go('pausar' if False else 'controla',id=A,acao='pausar')
q=eq(E);txt=go('exportar',id=E)['info']['texto'].replace('Escreva final','Escreva outra coisa, final');v=go('importar',id=E,base=1,yaml=txt)['versao'];assert v==2 and eq(E)['estado']=='Ativa' and eq(E)['ativo']['version']==1 and run(A)['fixo']['versao']==1 and 'outra coisa' not in json.dumps(run(A)['fixo'],ensure_ascii=False);go('controla',id=A,acao='retomar');r=ate(A);t=ts(A)
assert len(t)==4 and [x['entrega']['simulado'] for x in t.values()]==[True]*4
for a,b in (('regras','riscos'),('riscos','casos'),('casos','final')):
    j=W(lambda x:x.c.execute('SELECT payload FROM jobs WHERE id=%s',(t[b]['job'],)).fetchone())['payload']['tarefa'];assert [i['tarefa'] for i in j['entradas']]==[a] and j['entradas'][0]['texto'].strip()==str(t[a]['entrega']['conteudo']).strip()
j=W(lambda x:x.c.execute('SELECT payload FROM jobs WHERE id=%s',(t['regras']['job'],)).fetchone())['payload']['tarefa'];assert 'Vender uva' in j['descricao'] and not j['teste'];ok('Três agentes e quatro tarefas, do YAML à entrega, cada saída na seguinte; mudar a equipe não mexe na partida em curso; pausar e retomar')
H=go('importar',yaml=yaml('gerida',processo='hierarquico',gerente='tres').replace('    agente: tres','    agente: gerente'),reusar=True)['id'];no(409,'teto de gasto do gerente','testar',id=H);e=eq(H);e=go('ajustar',id=H,base=1,titulo='Gerida '+S,entradas='pedido, texto, O pedido',gerente='tres',gasto_gerente=2);HI=go('testar',id=H)['id']
# 2 · Repetir a partir de uma tarefa.
no(403,'','repetir','Lia',id=A,tarefa='casos');B=go('repetir',id=A,tarefa='casos');assert B['aproveitadas']==2;ate(B['id']);b=ts(B['id']);assert b['regras']['job'] is None and b['riscos']['job'] is None and b['regras']['entrega']['hash']==t['regras']['entrega']['hash'] and b['casos']['job']!=t['casos']['job'] and b['final']['estado']=='Concluída';ok('Repetir a partir da terceira tarefa aproveita as duas primeiras, sem trabalho novo')
C=go('comecar',id=E,e_pedido='x y z',e_quantos='1')['id'];no(409,'Espere a partida','repetir',id=C,tarefa='regras');go('controla',id=C,acao='cancelar');assert run(C)['estado']=='Cancelada' and all(x['estado']=='Cancelada' for x in ts(C).values() if x['estado']!='Concluída');no(409,'não foi concluída','repetir',id=C,tarefa='final');ok('Cancelar para tudo; repetir recusa pular o que não foi feito')
# 3 · Demanda, lote e API.
D='D'+str(700000+int(S,16)%200000)[-6:]
def demanda(c):backlog.execute(c,'Aurora','Lia',backlog.Command(action='Cadastrar',code=D,key=uuid.uuid4().hex,reason='Teste',evidence='Teste',content=backlog.Ticket(problema='Cadastro perde o telefone',objetivo='Guardar o telefone',perfis='Operador',fluxo='Cadastro',regras='',referencias='DNA',prioridade='Média',responsavel='Lia')))
W(lambda x:demanda(x.c),'Lia');no(422,'Preencha a entrada','da_demanda',id=E,demanda=D)
go('ajustar',id=E,base=2,titulo='Sequencia '+S,objetivo='Levantar o pedido',entradas='pedido, texto, O pedido\nquantos, número, Quantos clientes',responsavel='Davi',gasto=3);e=eq(E);assert e['version']==3 and e['responsavel']=='Davi' and e['spec']['limites']['gasto']==3 and e['spec']['entradas'][0]['exemplo']=='Cadastrar clientes'
p=go('ajustar',id=E,base=3,titulo='Sequencia '+S,objetivo='Levantar o pedido',entradas='pedido, texto, O pedido',responsavel='Davi',gasto=3);em_uso(E);x1=go('da_demanda',id=E,demanda=D);x2=go('da_demanda',id=E,demanda=D);assert x1['id']==x2['id'] and 'já tinha' in x2['situacao'];assert 'Cadastro perde o telefone' in run(x1['id'])['entradas']['pedido'] and run(x1['id'])['origem']['demanda']==D;go('controla','Davi',id=x1['id'],acao='cancelar')
no(422,'Linha 3','lote',id=E,linhas='pedido\num\n""\n');no(422,'cabeçalho','lote',id=E,linhas='outro\num\n');antes=W(lambda x:x.c.execute('SELECT count(*) n FROM team_runs').fetchone()['n']);L=go('lote',id=E,linhas='pedido\num caso\n"dois, com vírgula"\n');assert L['comecaram']==2 and go('lote',id=E,linhas='pedido\num caso\n"dois, com vírgula"\n')['ja_existiam']==2 and W(lambda x:x.c.execute('SELECT count(*) n FROM team_runs').fetchone()['n'])==antes+2
for n_ in L['partidas']:go('controla',id=W(lambda x:x.c.execute('SELECT id FROM team_runs WHERE code=%s',(n_,)).fetchone())['id'],acao='cancelar')
from fastapi.testclient import TestClient
from fastapi import FastAPI
app=FastAPI();app.include_router(service40.router);h=TestClient(app)
def emite(escopos,quem='Ana'):
    import admin
    with connect() as db:
        c=db.cursor(row_factory=dict_row);backlog.context(c,'Aurora',quem);org=c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id'];import access;v=access.version(c);return service40.clients(c,org,'Aurora',quem,admin.Operation(area=service40.AREA,op='issue',args=dict(name='robo-'+S,scopes=escopos,ttl=300),expected=v),v,admin.log)['bearer']
tk={'Authorization':'Bearer '+emite(['teams-run'])};url='/api/v1/Aurora/teams/sequencia-'+S+'/runs';corpo=dict(key='chave-'+S,inputs=dict(pedido='Pela API'))
z=h.post(url,json=corpo,headers=tk);assert z.status_code==200 and z.json()['created'],z.text;z2=h.post(url,json=corpo,headers=tk).json();assert not z2['created'] and z2['run']==z.json()['run'];assert h.post(url,json=dict(corpo,inputs=dict(pedido='Outra')),headers=tk).status_code==409 and h.post(url,json=corpo).status_code==401 and h.post(url,json=corpo,headers={'Authorization':'Bearer '+emite(['read'])}).status_code==403 and h.post(url,json=dict(key='chave2-'+S,inputs=dict(x='y')),headers=tk).status_code==422
g=h.get('/api/v1/Aurora/runs/'+z.json()['run'],headers=tk).json();assert g['state'] in ('Executando','Concluída') and len(g['tasks'])==4;ident=W(lambda x:x.c.execute('SELECT id FROM team_runs WHERE code=%s',(g['run'],)).fetchone())['id'];assert run(ident)['origem']['externo'];ate(ident);assert h.get('/api/v1/Aurora/runs/'+z.json()['run'],headers=tk).json()['tasks'][3]['output'];ok('Demanda, lote e API começam pela mesma porta: conferidos antes, sem duplicar, e a API entra como conteúdo externo')
# 4 · A mesma equipe com gerente.
i=HI;ate(i);t=ts(i);D=fatos(i,'decisão do gerente');assert [d['info']['acao'] for d in D][-1]=='concluir' and len(D)==5 and not fatos(i,'decisão recusada') and t[gerente.NOME]['entrega']['simulado'] and len(D)==5 and all(d['quem'] and d['info']['motivo'] and d['info']['modelo'] for d in D),[(d['info']['acao'],d['info']['texto']) for d in D]
assert 'custo e o caminho variam' in go('estimar',id=H,teste=True)['aviso'];tres=next(a['id'] for a in eq(H)['agentes'] if a['apelido']=='tres');assert t['casos']['agente'] and t['casos']['agente']!=tres;ok(f'Com gerente: {len(D)} decisões gravadas, tarefa sem dono distribuída a colega e resultado juntado')
# 5 · Regra do gerente, sem banco.
fx=dict(gerente='g',agentes=[dict(apelido=a,id=a,nome=a,papel=a) for a in 'gab'],tarefas=[dict(apelido='t1',agente='gerente'),dict(apelido='t2',agente='a',contexto=['t1'])],limites=dict(profundidade=2));tk_=lambda n,estado='Espera',**k:dict(dict(tarefa=n,estado=estado,mae=None,volta=0,agente='',info={},entrega=None,spec=next((dict(t,nome=t['apelido'],saida={}) for t in fx['tarefas'] if t['apelido']==n),dict(nome=n))),**k)
r_=dict(fixo=fx);T0=[tk_('t1'),tk_('t2'),tk_(gerente.NOME)];d=lambda acao,*L,texto='':dict(acao=acao,tarefas=[dict(tarefa=a,agente=b,instrucoes=c) for a,b,c in L],texto=texto,motivo='m')
for x,quer in ((d('distribuir',('t1','z','')),'não faz parte'),(d('distribuir',('t1','','')),'Diga quem faz'),(d('distribuir',('t1','g','')),'O gerente não faz'),(d('distribuir',('t2','a','')),'não está pronta'),(d('distribuir',('t9','a','')),'não existe'),(d('concluir',texto='x'*30),'falta'),(d('corrigir',('t1','','melhore')),'ainda não foi entregue'),(d('distribuir'),'quais tarefas'),(d('distribuir',('t1','a',''),('t1','b','')),'duas vezes')):assert quer in gerente.recusa(r_,T0,x),(x,gerente.recusa(r_,T0,x))
assert not gerente.recusa(r_,T0,d('distribuir',('t1','a','')));T1=[tk_('t1','Concluída'),tk_('t2',info=dict(distribuida=True))];assert 'já foi usada' in gerente.recusa(r_,T1,d('corrigir',('t1','','melhore')));cad=[tk_('t1',agente='a'),tk_('t1.1',agente='b',mae='t1'),tk_('t1.1.1',agente='a',mae='t1.1')];assert [c['apelido'] for c in gerente.colegas(r_,cad,cad[0])]==['b'] and gerente.colegas(r_,cad,cad[1])==[] and gerente.colegas(r_,cad,cad[2])==[];ok('Gerente recusado em nove casos; colega nunca volta a quem já está na corrente')
# 6 · Montagem rápida e ajuda.
p=go('precisa',especialidades='Não',juntas='Não',grande='Não',conferir='Não');assert p['sugestao']=='Um agente só' and go('precisa',especialidades='Sim',juntas='Não',grande='Não',conferir='Não')['sugestao'].startswith('Uma equipe');no(403,'','modelo','Davi',modelo=next(iter(modelos_equipe.MODELOS)))
for k in modelos_equipe.MODELOS:
    M=go('modelo',modelo=k,titulo=k[:20]+' '+S);e=eq(M['id']);assert e['estado']=='Rascunho' and not e.get('ativo');AG=W(lambda x:{a['id']:equipes.pool(x)[a['id']] for a in e['agentes']});assert all(a['status']!='Ativo' and not a['tools'] and not a['bases'] for a in AG.values() if a['name'] in M['agentes_novos'])
    if k.startswith('Escrever'):
        pr=go('preparar',id=M['id']);assert pr['falta']=='Nada. A equipe pode ser testada',pr;i=go('testar',id=M['id'])['id'];end=time.time()+90
        while time.time()<end and not any(t['estado']=='Pessoa' for t in ts(i).values()) and run(i)['estado']=='Executando':time.sleep(.5)
        assert ts(i)['final']['pedido']['faz']=='aprovar',(run(i)['motivo'],{a:(t['estado'],t['info']) for a,t in ts(i).items()});go('controla',id=i,acao='cancelar')
s=go('sugerir',descricao='Quero responder chamados de clientes com clareza e rapidez',titulo='Sugerida '+S);assert 'Simulado' in s['aviso'] and 'chamado' in s['aviso'] and eq(s['id'])['estado']=='Rascunho';ok('Quatro modelos prontos e a descrição viram rascunho, sem ferramenta nem base; um deles vai até a aprovação de uma pessoa')
Y=modelos_equipe.aproveita(dict(titulo='T',objetivo='o',entradas=[dict(nome='Nome do Cliente',descricao='c')],agentes=[dict(apelido='A B',nome='Zé @!',profissao='inventada',papel='p',objetivo='o')],tarefas=[dict(nome='Um',descricao='Ver {{Nome do Cliente}} e {outra}',agente='A B',itens=['bom','diz o prazo do cliente'],recebe=['Depois'])]),'d');formato.canonica(dict(versao=1,nome='xx',agentes=[dict(apelido=k,nome=a['nome'],profissao='analista-requisitos') for k,a in Y[0].items()],entradas=Y[1],tarefas=Y[2]));ok('Sugestão de modelo só aproveita o que cabe no formato')
# 7 · Estados.
b=lambda:eq(E)['version'];go('situacao',id=E,base=b(),acao='pausar');no(409,'pausada','comecar',id=E,e_pedido='x');go('situacao',id=E,base=b(),acao='voltar');go('situacao',id=E,base=b(),acao='encerrar');no(409,'encerrada','testar',id=E);no(404,'','testar','Bia','Boreal',id=E);V=go('list');assert any('Preciso' in s['title'] for s in V['sections']);ok('Pausar, voltar, encerrar e isolar entre fábricas')
print('equipes160_sim OK')
