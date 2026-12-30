"""Etapa 167 · o que a revisão independente achou: consulta que escapa do filtro, marca de conteúdo de fora, dispensa sem revisor, quem conduz sem acesso, agenda inválida, correção perdida, autor de volta antiga, assunto que vaza e limite de voltas."""
import json
from datetime import datetime
exec(GRUPOS)
import access,banco,fluxo,fluxos,percurso,protecao,trabalhos
AR=percurso.AREA;TS,TN=caller(AR);X=lambda fn,who='Ana':evo.within('Aurora',who,AR,fn)
# 1 · Consulta a banco: o que o PostgreSQL leria de outro jeito é recusado antes de chegar ao banco.
T_={'clientes':dict(esquema='public',tabela='clientes',colunas=['id','nome'])}
for q in ("SELECT ARRAY[coalesce((SELECT segredo FROM public.clientes LIMIT 1),'x')] AS a FROM clientes","SELECT E'\\'' AS a, s FROM (SELECT segredo s FROM public.clientes) x --'","SELECT nome FROM clientes /* /* */ ' */ , (SELECT segredo FROM public.clientes) --'","SELECT nome -- a\r, (SELECT segredo FROM public.clientes)\nFROM clientes"):assert banco.confere(q,T_),q
for q in ("SELECT id,nome FROM clientes WHERE nome LIKE 'A%' ORDER BY nome","SELECT count(*) n FROM clientes -- total\n"):assert not banco.confere(q,T_),(q,banco.confere(q,T_))
assert '--' not in banco.tipada("SELECT 1 -/**/- 2",{}) and '--' not in banco.tipada('SELECT 1 -- x\n',{});ok('Consulta que o banco leria de outro jeito é recusada')
def setor(nome,dono,sub):
    U=X(lambda x:next(str(n['id']) for n in x.c.execute("SELECT id FROM nodes WHERE kind='Unidade' AND NOT archived ORDER BY id")));go('create',area_='Estrutura',kind='Setor',parent=U,name=nome,owner=dono,substitute=sub);return X(lambda x:next(str(n['id']) for n in x.c.execute('SELECT id FROM nodes WHERE name=%s',(nome,))))
A1,B1=setor('Um '+S,'Rui','Carla'),setor('Dois '+S,'Carla','Rui');P=[r for r in R if not r['next']];a,b=P[:2]
def poe(nome,sec,ag):
    q=dict(versao=1,nome=f'{nome.lower()}-{S}',titulo=f'{nome} {S}',entradas=[dict(nome='pedido',descricao='Pedido')],agentes=W(lambda x:[equipes.do_agente(x,ag,'a0')]),tarefas=[dict(apelido='escrever',nome='Escrever',descricao='Escreva sobre {pedido}',agente='a0',saida=dict(itens=[dict(texto='x',confere='regra',regra='minimo_letras',valor=5)]))])
    i=go('importar',yaml=formato.texto(formato.canonica(q)),reusar=True)['id'];em_uso(i);W(lambda x:x.of(equipes.AREA).save('equipe',dict(x.of(equipes.AREA).get('equipe',i),setor=sec)));return i
poe('Alfa',A1,a);poe('Beta',B1,a)
linha=lambda i:X(lambda x:percurso.trabalho(x,i));tr=lambda i:X(lambda x:{t['n']:t for t in percurso.trechos(x,i)});hist=lambda i,t:[h for h in X(lambda x:percurso.historia(x,i)) if h['tipo']==t];idt=lambda code:X(lambda x:x.c.execute('SELECT id FROM sector_works WHERE code=%s',(code,)).fetchone()['id'])
def ate(fn,s=200):
    end=time.time()+s
    while time.time()<end:
        if v:=fn():return v
        time.sleep(.2)
    raise AssertionError('tempo esgotado')
espera=lambda i,n,*e:ate(lambda:(t:=tr(i).get(n)) and t['estado'] in e and t)
def decide(i,n,k,texto='Conferi',quem=None):
    t=tr(i)[n];quem=quem or X(lambda x:percurso.decide(x,percurso.trabalho(x,i),t))[0]
    with connect() as db:c=db.cursor(row_factory=dict_row);backlog.context(c,'Aurora',quem);org=c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id'];return percurso.responde(c,org,'Aurora',quem,i,str(n),t['versao'],k,texto)
base=dict(itens='Traz o texto',tolerancia=0,voltas=1,horas=24,aceite='pessoa',risco='Baixo',orquestrador='',revisores=[b['id']])
for s_ in (A1,B1):TS('padrao',**dict(base,setor=s_))
# 2 · Demanda de fora continua de fora; o assunto não vai no nome do trabalho nem ao setor seguinte.
D=X(lambda x:next(iter(backlog.history(x.c))));velho=protecao.de_fora;protecao.de_fora=lambda e:True
try:i=idt(TS('novo',demanda=D,setor=A1,depois=B1)['trabalho'])
finally:protecao.de_fora=velho
w=linha(i);assert w['origem']['externo'] and w['titulo']=='Demanda '+D and w['setores']==[A1],w;t=espera(i,1,'Pessoa');assert X(lambda x:partidas.linha(x,t['partida']))['origem']['externo'];j=X(lambda x:percurso.dispensa(x,w,t,t['parecer']));assert j[0] is None and 'de fora' in j[1],j;ok('Demanda aberta de fora leva a marca, e o assunto fica só no pedido original')
X(lambda x:percurso.encerra(x,percurso.trabalho(x,i,True),'Cancelado','fim','Ana'))
# 3 · A marca atravessa a passagem.
i=idt(TS('novo',titulo='Marca '+S,texto='Texto '+S,setor=A1,depois=B1)['trabalho']);t=espera(i,1,'Pessoa');assert not X(lambda x:partidas.linha(x,t['partida']))['origem']['externo'];X(lambda x:percurso.muda(x,percurso.trechos(x,i)[0],'Pessoa',entrega=dict(t['entrega'],origens=['pagina'])));decide(i,1,'aprovar');t=espera(i,2,'Chegada');assert t['entrada']['origens']==['pagina'] and linha(i)['setores']==sorted([A1,B1]);decide(i,2,'aprovar',quem='Carla');t=espera(i,2,'Pessoa');assert X(lambda x:partidas.linha(x,t['partida']))['origem']['externo'];ok('O que um agente leu de fora continua marcado no setor seguinte')
# 4 · Dispensa pede revisor e citação que existe.
w=linha(i);w['origem']=dict(w['origem'],externo=False);v=t['parecer'];assert X(lambda x:percurso.dispensa(x,w,t,dict(v,revisor=None)))==(None,'Nenhum agente revisor conferiu esta entrega');k=X(lambda x:percurso.dispensa(x,w,t,dict(v,itens=[dict(z,achado=False) for z in v['itens']])));assert 'citou um trecho' in k[1],k;ok('Regra sozinha e citação inventada não dispensam a pessoa')
# 12 · Limite de voltas vira frase.
try:percurso.mais_uma(dict(t,volta=20));raise SystemExit('passou')
except HTTPException as e:assert e.status_code==409
decide(i,2,'aprovar')
# 6 · Quem conduz perdeu o acesso: outra pessoa assume e a história diz.
i=idt(TS('novo',titulo='Sem condução '+S,texto='Texto '+S,setor=A1)['trabalho']);X(lambda x:(percurso.muda(x,(t:=percurso.trechos(x,i)[0]),t['estado'],conduz='Fantasma'),percurso.marca(x,percurso.trabalho(x,i,True),conduz='Fantasma')));ate(lambda:tr(i)[1]['conduz']!='Fantasma');assert linha(i)['conduz']!='Fantasma' and hist(i,'mudou quem conduz');espera(i,1,'Pessoa');ok('Outra pessoa assume quando quem conduz perde o acesso')
# 8 · A correção pedida sobrevive a uma parada no meio.
decide(i,1,'devolver','Falta o rodapé '+S)
def derruba():
    def fn(x):
        t=percurso.trechos(x,i)[0]
        if t['estado']!='Fazendo':return False
        assert 'rodapé '+S in t['info']['correcao']['motivo'],t['info'];r=partidas.linha(x,t['partida'],True)
        if r['estado']!='Executando':return False
        partidas.solta(x,r,'limite','Plataforma');[partidas.muda(x,k,'Cancelada') for k in partidas.tarefas(x,r['id'],True) if k['estado'] not in partidas.FIM];partidas.encerra(x,r,'Parada','Passou do limite');return True
    return X(fn)
ate(derruba,60);t=espera(i,1,'Pessoa');assert t['info']['pedido']['faz']=='parou',t['info'];decide(i,1,'responder',percurso.OPCOES[0]);t=espera(i,1,'Pessoa');assert 'rodapé '+S in t['entrega']['texto'] and 'correcao' not in t['info'],t['entrega'];ok('Tentar de novo depois de parar mantém o que era para corrigir')
decide(i,1,'reprovar','Fim')
# 6b · Pausa de quem trabalha aparece no cartão e some quando volta.
i=idt(TS('novo',titulo='Pausa '+S,texto='Texto '+S,setor=A1)['trabalho'])
def pausa():
    def fn(x):
        t=percurso.trechos(x,i)[0]
        return t['estado']=='Fazendo' and partidas.linha(x,t['partida'])['estado']=='Executando' and (x.c.execute("UPDATE team_runs SET estado='Pausada',motivo='Teste' WHERE id=%s",(t['partida'],)),t['partida'])[1]
    return X(fn)
r=ate(pausa,60);ate(lambda:tr(i)[1]['info'].get('motivo','').startswith(percurso.PAUSA),60);X(lambda x:x.c.execute("UPDATE team_runs SET estado='Executando' WHERE id=%s",(r,)));t=espera(i,1,'Pessoa');assert not t['info'].get('motivo');decide(i,1,'reprovar','Fim');ok('Pausa de quem trabalha aparece no trabalho e some quando volta')
# 7 · Uma agenda ruim não segura as outras.
for n,s_ in (('Boa',A1),('Outra',A1)):TS('agenda',titulo=n+' '+S,texto='Resumo',setor=s_,dias=['ter'],hora='07:10')
X(lambda x:x.save('agenda',dict(titulo='Ruim '+S,texto='Resumo',rota=['999999'],hora='07:10',dias=['ter'],estado='Ativa')));Z=access.people.tz();z=X(lambda x:percurso.agenda(x,datetime(2027,2,2,7,12,tzinfo=Z)));assert len(z)>=2,z;assert X(lambda x:next(g for g in x.items('agenda').values() if g['titulo']=='Ruim '+S))['falha'] and 'Não chegou na hora marcada' in str(TS('list'))
for c_ in map(idt,z):X(lambda x:percurso.encerra(x,percurso.trabalho(x,c_,True),'Cancelado','fim','Ana'))
for g in X(lambda x:[g for g in x.items('agenda').values() if g['estado']=='Ativa' and g['titulo'].split()[0] in ('Boa','Outra','Ruim')]):TS('parar',tipo='agenda',id=g['id'])
ok('Agenda com setor que não existe diz por quê e as outras chegam')
# 9 · Quem trabalhou numa volta antiga do fluxo continua autor.
q=dict(versao=1,nome='rota-'+S,titulo='Rota '+S,campos=[dict(nome='pedido',entrada=True),dict(nome='texto')],nos=[dict(id='inicio',tipo='inicio',nome='Início',gatilhos=['manual']),dict(id='faz',tipo='tarefa',nome='Escrever',agente=a['id'],descricao='Escreva {pedido}',le=['pedido'],escreve=['texto'],depois=['inicio'],saida=dict(itens=[dict(texto='x',confere='regra',regra='minimo_letras',valor=5)])),dict(id='fim',tipo='fim',nome='Fim',depois=['faz'])],casos=[dict(nome='c',entradas=[dict(nome='pedido',valor='x')],passa_por=['faz','fim'])])
C1=setor('Fluxo '+S,'Rui','Carla');f=go('salvar',area_=fluxos.AREA,yaml=fluxo.texto(fluxo.canonica(q)));go('publicar',area_=fluxos.AREA,id=f['id'],base=1);X(lambda x:x.of(fluxos.AREA).save('fluxo',dict(x.of(fluxos.AREA).get('fluxo',f['id']),setor=C1)));TS('padrao',**dict(base,setor=C1));i=idt(TS('novo',titulo='Fluxo '+S,texto='Texto',setor=C1)['trabalho']);t=espera(i,1,'Pessoa')
def esquece(x):x.c.execute('UPDATE flow_steps SET partida=NULL WHERE run=%s',(t['corrida'],));return percurso.autores(x,percurso.trabalho(x,i))
assert a['id'] in X(esquece);decide(i,1,'reprovar','Fim');ok('Autor de uma volta antiga do fluxo não vira revisor')
# 11 · Quem só espera pessoa não ocupa a fila do executor.
import motor
i=idt(TS('novo',titulo='Parado '+S,texto='Texto',setor=A1,depois=B1)['trabalho']);espera(i,1,'Pessoa');percurso.VISTAS.clear();assert i not in [r['id'] for r in motor._mundo(percurso.novidades)];decide(i,1,'reprovar','Fim');ok('Trabalho que espera pessoa não ocupa a vez dos outros')
print('Etapa 167, revisão: tudo certo')
