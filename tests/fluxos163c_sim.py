"""Etapa 163 · de onde um fluxo pode nascer e quem pode mexer: processo do Designer, equipe pronta, ajuda para escolher e recusas."""
import json,time,uuid
from datetime import timedelta
import atividades,backlog,corridas,designer,equipes,evo,ferramentas,fluxo,fluxos,formato,partidas,roster
exec(CORRIDAS)
T=formato.texto(formato.canonica(dict(versao=1,nome='dupla-'+S,titulo='Dupla '+S,entradas=[dict(nome='assunto',descricao='Assunto')],agentes=W(lambda x:[equipes.do_agente(x,roster.ahead(equipes.pool(x)[r['id']]),a) for r,a in zip(livre[:2],('um','dois'))]),tarefas=[dict(apelido='texto',nome='Escrever',descricao='Escreva sobre {assunto}',agente='um',saida=dict(itens=[dict(texto='x',confere='regra',regra='minimo_letras',valor=5)])),dict(apelido='final',nome='Rever',descricao='Reveja',agente='dois',contexto=['texto'],saida=dict(itens=[dict(texto='x',confere='regra',regra='minimo_letras',valor=5)]))])))
E=go('importar',area_=equipes.AREA,yaml=T,reusar=True)['id'];em_uso(E)
M=go('modelo')['id'];q=W(lambda x:fluxos.fluxos(x)[M])['spec'];go('publicar',id=M,base=1)
# 9 · Processo existente, equipe levada para dentro, ajuda e recusas.
P=W(lambda x:next(k for k,p in designer.rows(x.c,x.project).items() if 'done' not in p and p['status']=='Ativo'));d=go('do_processo',processo=P)['id'];f=W(lambda x:fluxos.fluxos(x)[d]);go('publicar',id=d,base=1);no(409,'Só você pode decidir','comecar',id=d,e_entrega='x');i=W(lambda x:corridas.inicia(x,fluxos.fluxos(x)[d],dict(entrega='Tela de clientes'))[0]['id'],'Lia');passos=0
while run(i)['estado']=='Executando' and passos<20:
    r=ate(i,lambda r,T:r['estado']!='Executando' or any(t['estado']=='Pessoa' for t in T.values()));k=next((k for k,t in st(i).items() if t['estado']=='Pessoa'),None)
    if not k:continue
    who=W(lambda x:corridas.quem(x,r_:=corridas.linha(x,i),corridas.nos(r_)[k],next(s for s in corridas.etapas(x,i) if s['no']==k)['pedido']));assert who,(k,f['spec']);decide(i,k,quem=who[0]);passos+=1
assert run(i)['estado']=='Concluída' and passos>=8;V=go('da_equipe',equipe=E)['id'];go('publicar',id=V,base=1);i=go('comecar',id=V,e_assunto='Férias')['id'];espera(i,'conferir');decide(i,'conferir');fim(i);ok('Processo de aprovações do Designer abre e termina neste motor; equipe pronta vira fluxo sem refazer')
r=go('escolher',respostas={});assert r['passo']==1 and go('escolher',respostas=dict(ordem='sim',auditar='sim',especialidades='sim'))['sugestao']=='Fluxo com equipe' and go('escolher',respostas=dict(ordem='não',auditar='não',especialidades='sim',debate='não'))['sugestao']=='Equipe' and go('escolher',respostas=dict(ordem='não',auditar='não',especialidades='não',debate='sim'))['sugestao']=='Conversa';no(403,'','salvar','Davi',desenho=q);no(403,'','comecar','Ana','Farol',id=M);i=go('comecar',id=M,e_pedido='z',e_quantidade=99,e_preco=99)['id'];no(403,'Quem conduz','controla','Carla',id=i,acao='cancelar');go('controla','Davi',id=i,acao='pausar');assert run(i)['estado']=='Pausada';go('controla','Davi',id=i,acao='cancelar');ok('Ajuda para escolher, outra fábrica, pessoa sem permissão e pausa')
# 10 · API e agenda.
from datetime import datetime
from fastapi import FastAPI
from fastapi.testclient import TestClient
import access,admin,service40
from catalog import connect
from psycopg.rows import dict_row
app=FastAPI();app.include_router(service40.router);h=TestClient(app)
def emite(escopos,quem='Ana'):
    with connect() as db:
        c=db.cursor(row_factory=dict_row);backlog.context(c,'Aurora',quem);org=c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id'];v=access.version(c);return service40.clients(c,org,'Aurora',quem,admin.Operation(area=service40.AREA,op='issue',args=dict(name='fluxo-'+S,scopes=escopos,ttl=300),expected=v),v,admin.log)['bearer']
tk={'Authorization':'Bearer '+emite(['flows-run'])};so={'Authorization':'Bearer '+emite(['read'])};nome=W(lambda x:fluxos.fluxos(x)[M])['nome'];url=f'/api/v1/Aurora/flows/{nome}/runs';corpo=dict(key='chave-'+S,inputs=dict(pedido='Pela API',quantidade=1,preco=80))
z=h.post(url,json=corpo,headers=tk);assert z.status_code==200 and z.json()['created'],z.text;z=z.json();z2=h.post(url,json=corpo,headers=tk).json();assert not z2['created'] and z2['run']==z['run']
for esperado,b,t_ in ((409,dict(corpo,inputs=dict(pedido='Outra',quantidade=1,preco=1)),tk),(401,corpo,{}),(403,corpo,so),(422,dict(key='chave2-'+S,inputs=dict(x='y')),tk)):r=h.post(url,json=b,headers=t_);assert r.status_code==esperado,(esperado,r.status_code,r.text)
assert h.post('/api/v1/Farol/flows/x/runs',json=corpo,headers=tk).status_code in (401,403,404) and h.post(f'/api/v1/Aurora/flows/nao-existe/runs',json=corpo,headers=tk).status_code==404
i=W(lambda x:x.c.execute('SELECT id FROM flow_runs WHERE code=%s',(z['run'],)).fetchone())['id'];fim(i);g=h.get('/api/v1/Aurora/flow-runs/'+z['run'],headers=tk).json();assert g['state']=='Concluída' and g['data']['total']==80 and run(i)['origem']['externo'],g
ev=cria(dict(versao=1,nome='evento-'+S,campos=[dict(nome='valor',tipo='numero',entrada=True)],nos=[dict(id='inicio',tipo='inicio',nome='Início',gatilhos=['evento'],evento='nota '+S),end('inicio')],casos=[dict(nome='c',entradas=[A('valor',1)],passa_por=['fim'])]))
E1=dict(name='nota '+S,key='evento-'+S,subject='N1',data=dict(valor=7,sobra='x'));a=h.post('/api/v1/Aurora/events',json=E1,headers=tk);assert a.status_code==200 and len(a.json()['started'])==1,a.text;b=h.post('/api/v1/Aurora/events',json=E1,headers=tk).json();assert not b['created'] and b['started']==a.json()['started'] and h.post('/api/v1/Aurora/events',json=dict(E1,subject='N2'),headers=tk).status_code==409;c_=h.post('/api/v1/Aurora/events',json=dict(E1,key='evento2-'+S),headers=tk).json();assert not c_['started'] and h.post('/api/v1/Aurora/events',json=E1,headers=so).status_code==403;ok('API começa, consulta e avisa evento sem duplicar; recusa sem credencial, sem escopo, de outra fábrica e entrada errada')
ag_=cria(dict(versao=1,nome='agenda-'+S,campos=[dict(nome='n',tipo='numero',inicial=1)],nos=[dict(id='inicio',tipo='inicio',nome='Início',gatilhos=['agenda'],hora='08:30',dias_semana=['seg','qua']),end('inicio')],casos=[dict(nome='c',passa_por=['fim'])]))
Z=access.people.tz();def_=lambda d,hh,mm:W(lambda x:[k for k in fluxos.agenda(x,datetime(2027,1,d,hh,mm,tzinfo=Z)) if corridas.linha(x,x.c.execute('SELECT id FROM flow_runs WHERE code=%s',(k,)).fetchone()['id'])['fluxo']==ag_['id']])
assert not def_(4,8,29) and len(def_(4,8,31))==1 and not def_(4,9,0) and not def_(5,8,31) and len(def_(6,10,0))==1 and not def_(11,12,0);ok('Agenda começa uma vez por dia marcado, aceita religar com atraso de até três horas e não começa fora do dia')
print('Etapa 163, origem e recusas: tudo certo')
