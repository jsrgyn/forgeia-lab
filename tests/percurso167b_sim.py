"""Etapa 167 · portas de entrada (chamado, incidente, conversa, relatório, API, demanda), orquestrador que escolhe, fluxo no lugar da equipe, atividades e recusas."""
import json
exec(GRUPOS)
import access,atividades,fluxos,percurso,trabalhos,support89,chat110,bi113,glpi101
AR=percurso.AREA;TS,TN=caller(AR);X=lambda fn,who='Ana':evo.within('Aurora',who,AR,fn);PA='Pessoas e agentes'
def setor(nome,dono,sub):
    U=X(lambda x:next(str(n['id']) for n in x.c.execute("SELECT id FROM nodes WHERE kind='Unidade' AND NOT archived ORDER BY id")));go('create',area_='Estrutura',kind='Setor',parent=U,name=nome,owner=dono,substitute=sub);return X(lambda x:next(str(n['id']) for n in x.c.execute('SELECT id FROM nodes WHERE name=%s',(nome,))))
A1=setor(f'Conteúdo {S}','Rui','Carla');P=[r for r in R if not r['next']];a,b=P[:2]
def poe(nome,ag):
    q=dict(versao=1,nome=f'{nome.lower()}-{S}',titulo=f'{nome} {S}',entradas=[dict(nome='pedido',descricao='Pedido')],agentes=W(lambda x:[equipes.do_agente(x,ag,'a0')]),tarefas=[dict(apelido='escrever',nome='Escrever',descricao='Escreva sobre {pedido}',agente='a0',saida=dict(itens=[dict(texto='x',confere='regra',regra='minimo_letras',valor=5)]))])
    i=go('importar',yaml=formato.texto(formato.canonica(q)),reusar=True)['id'];em_uso(i);W(lambda x:x.of(equipes.AREA).save('equipe',dict(x.of(equipes.AREA).get('equipe',i),setor=A1)));return i
E1=poe('Alfa',a);E2=poe('Beta',b)
linha=lambda i:X(lambda x:percurso.trabalho(x,i));tr=lambda i:X(lambda x:{t['n']:t for t in percurso.trechos(x,i)});idt=lambda code:X(lambda x:x.c.execute('SELECT id FROM sector_works WHERE code=%s',(code,)).fetchone()['id'])
def espera(i,n,*est,s=240):
    end=time.time()+s
    while time.time()<end:
        T=tr(i)
        if n in T and T[n]['estado'] in est:return T[n]
        time.sleep(.5)
    raise AssertionError((linha(i)['estado'],{k:(t['estado'],t['info']) for k,t in T.items()}))
base=dict(setor=A1,itens='Traz o texto',tolerancia=0,voltas=1,horas=24,aceite='pessoa',risco='Médio',orquestrador='')
# 1 · Orquestrador: só o do próprio setor; escolhe entre duas equipes e o motivo fica escrito.
O=X(lambda x:[r for r in percurso.agentes(x)[0].values() if r['level']=='Orquestrador']);assert O;TN(422,'não fica neste setor','padrao',**dict(base,orquestrador=O[0]['id']))
who=X(lambda x:access.jobs('Aurora'));dep=go('list',area_='Estrutura') if False else None
def nasce(nome,setor):return go('create',area_=PA,name=nome,function=O[0]['function'],level='Orquestrador',node=setor,human='Davi',duties='Divide o trabalho do setor')['id']
try:M=nasce('Maestro '+S,A1);go('activate',area_=PA,id=M,conferir=True)
except Exception as e:print('  cadastro de orquestrador:',getattr(e,'detail',e));raise
TS('padrao',**dict(base,orquestrador=M));i=idt(TS('novo',titulo='Escolha',texto='Texto '+S,setor=A1)['trabalho']);t=espera(i,1,'Pessoa');H=[h for h in X(lambda x:percurso.historia(x,i)) if h['tipo']=='começou'];assert H[0]['info']['por'].startswith('Maestro '+S),H[0];ok('Orquestrador do setor escolhe entre as equipes e o motivo fica na história')
TN(422,'cuida de um setor só','fabrica',orquestrador=M)
# 2 · Minhas atividades: aparece, explica, mostra a entrega, recusa quem pediu e aceita outra pessoa.
from types import SimpleNamespace
def tela(quem,op,args):
    with connect() as db:
        c=db.cursor(row_factory=dict_row);o=atividades.Olhar(c,'Aurora',quem);c.execute("SELECT pg_advisory_xact_lock(hashtext(org_id::text)) FROM lab_orgs");return op(o,args)
k=f'setor-{i}.1';v=tela('Ana',atividades.ver,k);assert v['tipo']=='Trabalho de setor' and v['situacao']=='Aguardando aprovação' and not v['decisoes'] and 'quem pede não aprova' in v['falta'] and v['resultados'][0]['conteudo']==tr(i)[1]['entrega']['texto'] and dict(v['pedido'])['Quem fez'],v
Q=X(lambda x:percurso.decide(x,percurso.trabalho(x,i),percurso.trechos(x,i)[0]))[0];v=tela(Q,atividades.ver,k);assert {d['id'] for d in v['decisoes']}=={'aprovar','devolver','reprovar'},v['decisoes']
try:tela('Ana',atividades.decidir,dict(id=k,decisao='aprovar',versao=v['versao'],texto='x',chave='chave-ana-'+S));raise SystemExit('Ana decidiu')
except HTTPException as e:assert e.status_code==403,e.detail
g=dict(id=k,decisao='aprovar',versao=v['versao'],texto='',chave='chave-ok-'+S);r=tela(Q,atividades.decidir,g);assert r['situacao']=='Finalizada' and tela(Q,atividades.decidir,g)['repetida'] and linha(i)['estado']=='Concluído',r;ok('Minhas atividades mostra a entrega, o parecer e as decisões; quem pediu não decide; repetir o envio não decide de novo')
# 3 · Portas: chamado, incidente, conversa, relatório, demanda. Repetir não duplica; quem não atende não leva.
SUP=support89.AREA;X(lambda x:x.items('fila',SUP)) or go('setup',area_=SUP);n=go('open',area_=SUP,title='Folheto errado '+S,text='O folheto saiu com o preço errado',impact='Média',urgency='Média');T=X(lambda x:next(t for t in x.items('chamado',SUP).values() if t['title']=='Folheto errado '+S));z=go('levar','Davi',area_=SUP,id=T['id']);z2=go('levar','Davi',area_=SUP,id=T['id']);assert z['trabalho']==z2['trabalho'] and 'já existia' in z2['situacao'];w=linha(idt(z['trabalho']));assert w['estado']=='Triagem' and w['origem']['externo'];no(403,'','levar','Lia',area_=SUP,id=T['id'])
GL=glpi101.AREA;ev=dict(versao=1,nome='incidente-'+S,titulo='Incidente '+S,campos=[dict(nome='titulo',entrada=True)],nos=[dict(id='inicio',tipo='inicio',nome='Início',gatilhos=['evento'],evento='incidente'),dict(id='fim',tipo='fim',nome='Fim',depois=['inicio'])],casos=[dict(nome='c',entradas=[dict(nome='titulo',valor='x')],passa_por=['fim'])])
import fluxo
def cria(q):
    r=go('salvar',area_=fluxos.AREA,yaml=fluxo.texto(fluxo.canonica(q)));go('publicar',area_=fluxos.AREA,id=r['id'],base=1);return r
F_=cria(ev);r=go('problem','Davi',area_=GL,title='Preço errado '+S,tickets=[T['id']]);assert len(r['fluxos'])>=1,r;z=go('levar','Davi',area_=GL,id=r['id']);assert linha(idt(z['trabalho']))['origem']['de']=='incidente';go('situacao',area_=fluxos.AREA,id=F_['id'],base=X(lambda x:x.of(fluxos.AREA).get('fluxo',F_['id'])['version']),acao='encerrar');ok('Chamado e incidente viram trabalho; incidente começa o fluxo que espera por ele')
CH=chat110.AREA;sala=go('create',area_=CH,name='Sala '+S,kind='Demanda',demand=X(lambda x:next(iter(backlog.history(x.c)))),people=['Rui'],agenda='Folheto',max_messages=50,max_calls=5,days=5);sid=X(lambda x:next(r['id'] for r in x.items('sala',CH).values() if r['name']=='Sala '+S));go('post',area_=CH,room=sid,text='Precisamos refazer o folheto '+S);m=X(lambda x:next(k['id'] for k in x.items('mensagem',CH).values() if k['room']==sid and k['by']=='Ana'))
z=go('levar',area_=CH,room=sid,mensagem=m,titulo='Da conversa '+S);assert linha(idt(z['trabalho']))['origem']['de']=='conversa';no(404,'Sala','levar','Carla',area_=CH,room=sid,mensagem=m,titulo='Não entra')
BI=bi113.AREA;go('models',area_=BI);rel=X(lambda x:next(r for r in x.items('relatorio',BI).values()))
if not rel['live']:
    v=X(lambda x:x.items('versao',BI)[f"{rel['id']}@{rel['last']}"])
    if v['state']=='Em revisão':go('qa','Carla',area_=BI,id=rel['id'],result='aprovar',note='Conferido')
    go('publish',area_=BI,id=rel['id'])
z=go('levar',area_=BI,id=rel['id']);w=idt(z['trabalho'])
if linha(w)['estado']=='Triagem':TS('confirmar',id=w,versao=linha(w)['versao'],setor=A1);t=espera(w,1,'Pessoa');assert t['entrega']['texto']
assert linha(w)['origem']['de']=='relatorio';ok('Mensagem de conversa e relatório publicado viram trabalho; a leitura do relatório é entrega da equipe')
D=X(lambda x:next(iter(backlog.history(x.c))));antes=X(lambda x:backlog.history(x.c)[D][-1]['version']);z=TS('novo',demanda=D,setor=A1);w=idt(z['trabalho']);assert linha(w)['demanda']==D;espera(w,1,'Pessoa');assert X(lambda x:backlog.history(x.c)[D][-1]['version'])==antes;TN(404,'Demanda','novo',demanda='D999999');ok('Demanda entra no setor e as transições dela não mudam')
# 4 · Fluxo no lugar da equipe.
B1=setor(f'Só fluxo {S}','Rui','Carla');q=dict(versao=1,nome='rota-'+S,titulo='Rota '+S,campos=[dict(nome='pedido',descricao='Pedido',entrada=True),dict(nome='texto',descricao='Texto pronto')],nos=[dict(id='inicio',tipo='inicio',nome='Início',gatilhos=['manual']),dict(id='faz',tipo='tarefa',nome='Escrever',agente=a['id'],descricao='Escreva {pedido}',le=['pedido'],escreve=['texto'],depois=['inicio'],saida=dict(itens=[dict(texto='x',confere='regra',regra='minimo_letras',valor=5)])),dict(id='fim',tipo='fim',nome='Fim',depois=['faz'])],casos=[dict(nome='c',entradas=[dict(nome='pedido',valor='x')],passa_por=['faz','fim'])])
f=cria(q)
X(lambda x:x.of(fluxos.AREA).save('fluxo',dict(x.of(fluxos.AREA).get('fluxo',f['id']),setor=B1)));TS('padrao',**dict(base,setor=B1,revisores=[a['id'],b['id']]));w=idt(TS('novo',titulo='Pelo fluxo',texto='Texto '+S,setor=B1)['trabalho']);t=espera(w,1,'Pessoa');assert t['corrida'] and t['parecer']['revisor']['id']==b['id'] and a['id'] in X(lambda x:percurso.autores(x,percurso.trabalho(x,w))),t['parecer'];ok('Fluxo do setor faz, e o agente de dentro dele conta como autor')
# 5 · API.
from fastapi import FastAPI
from fastapi.testclient import TestClient
import admin,service40
app=FastAPI();app.include_router(service40.router);h=TestClient(app)
def emite(escopos,quem='Ana'):
    with connect() as db:
        c=db.cursor(row_factory=dict_row);backlog.context(c,'Aurora',quem);org=c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id'];v=access.version(c);return service40.clients(c,org,'Aurora',quem,admin.Operation(area=service40.AREA,op='issue',args=dict(name='trab-'+S,scopes=escopos,ttl=300),expected=v),v,admin.log)['bearer']
tk={'Authorization':'Bearer '+emite(['teams-run'])};so={'Authorization':'Bearer '+emite(['read'])};u='/api/v1/Aurora/work';corpo=dict(key='chave-'+S,title='Pela API '+S,text='Preciso de um folheto');z=h.post(u,json=corpo,headers=tk);assert z.status_code==200 and z.json()['created'] and z.json()['state']=='Triagem',z.text;z=z.json();assert h.post(u,json=corpo,headers=tk).json()==dict(z,created=False)
for esp,b_,t_ in ((409,dict(corpo,text='Outro texto'),tk),(401,corpo,{}),(403,corpo,so),(422,dict(corpo,extra=1),tk)):r=h.post(u,json=b_,headers=t_);assert r.status_code==esp,(esp,r.status_code,r.text)
assert h.get(u+'/'+z['work'],headers=tk).json()['state']=='Triagem' and h.get(u+'/TR-999999',headers=tk).status_code==404 and linha(idt(z['work']))['origem']['externo'];ok('API entrega à triagem uma vez, como dado de fora, e recusa sem credencial, sem escopo e chave repetida')
print('Etapa 167, entradas: tudo certo')
