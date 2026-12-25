"""Etapa 92 · requisito → tarefas → sprint → quadro; ciclo recusado; cronograma recalculado; ida e volta do XML do Project."""
import base64,uuid
import evo,plan92 as M
go,no=caller(M.AREA);tag=uuid.uuid4().hex[:5]
pack('92',11)
plan=go('new_plan','Lia',name='Portal '+tag,start='2027-01-04',holidays='2027-01-07',wip_doing=1,wip_review=2)['id']
E=go('save_item','Lia',plan=plan,type='Épico',title='Atendimento digital',criteria='Pedido acompanhado pela tela')['uid']
R=go('save_item','Lia',plan=plan,type='Requisito',title='Consultar pedido',parent=E,points=5)['uid']
no(409,'critérios','breakdown','Lia',plan=plan,uid=R,tasks='A | 1');go('save_item','Lia',plan=plan,uid=R,criteria='Mostra situação em até dois segundos')
T=go('breakdown','Lia',plan=plan,uid=R,tasks='Criar serviço | 3 | Rui\nCriar tela | 2 | Lia | 1\nEscrever manual | 1 | Lia | 1\nTestar | 2 | Carla | 2,3')['tarefas']
K=go('save_item','Lia',plan=plan,type='Marco',title='Entrega',parent=E,deps=str(T[3]))['uid']
def grid():
    s=go('list','Lia',plan=plan)['sections'];g=next(k for k in s if k['title']=='Cronograma')['widget']['rows'];k=next(k for k in s if k['title']=='Quadro Kanban')['widget']['cards'];return {r['uid']:r for r in g},{int(c['title'].split(' ')[0]):c for c in k}
g,k=grid()
# 04/01 é segunda e 07/01 é feriado: 3 dias (4,5,6), 2 dias (8,11), 1 dia (8), 2 dias (12,13).
assert [(g[t]['start'],g[t]['finish'],g[t]['critical'],g[t]['slack']) for t in T]==[('2027-01-04','2027-01-06',True,0),('2027-01-08','2027-01-11',True,0),('2027-01-08','2027-01-08',False,1),('2027-01-12','2027-01-13',True,0)],[g[t] for t in T]
assert g[K]['finish']=='2027-01-13' and g[E]['summary'] and g[E]['finish']=='2027-01-13'
m=no(422,'Ciclo de dependências','save_item','Lia',plan=plan,uid=T[0],deps=str(T[3]));no(422,'próprio superior','save_item','Lia',plan=plan,uid=T[0],deps=str(R));no(422,'inexistente','save_item','Lia',plan=plan,uid=T[0],deps='999')
no(422,'Ciclo','save_item','Lia',plan=plan,uid=R,deps=str(K))
no(422,'hierarquia','save_item','Lia',plan=plan,uid=E,parent=R)
no(403,'','baseline','Lia',plan=plan,reason='tentativa');go('baseline','Ana',plan=plan,reason='Acordo inicial');go('save_item','Lia',plan=plan,uid=T[1],days=4)
g,k=grid();assert g[T[3]]['finish']=='2027-01-15' and g[T[2]]['slack']==3;d=go('deviation',plan=plan);assert d['linha_de_base']=='2027-01-13' and d['previsto']=='2027-01-15' and next(i for i in d['itens'] if i['item']==T[3])['diferenca_dias']==2,d
S=go('sprint','Ana',plan=plan,name='Sprint 1',goal='Consultar um pedido de ponta a ponta',start='2027-01-04',end='2027-01-15',capacity=8)['id'];no(409,'Inclua itens','sprint_state','Ana',id=S,to='Ativa')
extra=go('save_item','Lia',plan=plan,type='História',title='Filtro avançado',points=6)['uid'];go('sprint_add','Lia',id=S,items=[str(R),str(T[0]),str(T[1])]);no(409,'Capacidade','sprint_add','Lia',id=S,items=[str(extra)]);no(403,'','sprint_state','Lia',id=S,to='Ativa');go('sprint_state','Ana',id=S,to='Ativa')
g,k=grid();mv=lambda who,uid,to:go('move',who,id=k[uid]['id'],rev=k[uid]['rev'],to=to)
mv('Rui',T[0],'Em andamento');no(409,'por outra pessoa','move','Lia',id=k[T[0]]['id'],rev=k[T[0]]['rev'],to='Em revisão');no(409,'Limite de 1','move','Lia',id=k[T[1]]['id'],rev=k[T[1]]['rev'],to='Em andamento')
g,k=grid();no(409,'Há tarefas abertas','move','Ana',id=k[R]['id'],rev=k[R]['rev'],to='Concluído');mv('Rui',T[0],'Concluído');g,k=grid();assert g[T[0]]['actual'][1]
for t in T[1:]:
    g,k=grid();mv('Lia',t,'Em andamento');g,k=grid();mv('Lia',t,'Concluído')
g,k=grid();no(403,'Função exigida','move','Lia',id=k[R]['id'],rev=k[R]['rev'],to='Concluído');mv('Ana',R,'Concluído')
z=go('sprint_state','Ana',id=S,to='Encerrada',review='Consulta demonstrada com dados fictícios',retro='Dividir antes o item maior');assert z['velocidade']==5 and not z['devolvidos'],z
# Ida e volta do arquivo.
go('save_item','Lia',plan=plan,uid=T[2],deps=f'{T[0]}+2');x=go('export','Lia',plan=plan,format='XML');xml=base64.b64decode(x['content']).decode();i=go('load','Lia',file=xml);assert i['itens']==8 and i['perdas_na_leitura']==['nenhuma detectada'],i
c=go('compare','Lia',plan=plan,other=i['id']);print({k:v for k,v in c.items() if k!='diferencas'});assert c['calendario_igual'] and c['iguais_no_cronograma'],c;assert {'critérios de aceite','pontos de estimativa','sprint'}<=set(c['perdas_conhecidas'])
lost=go('load','Lia',file=xml.replace('<Type>1</Type><CrossProject>','<Type>3</Type><CrossProject>',1).replace('PT24H0M0S','PT20H0M0S',1))['perdas_na_leitura'];assert len(lost)==2,lost
no(422,'DTD','load','Lia',file='<!DOCTYPE x [<!ENTITY a "b">]>'+xml);no(422,'não é do Microsoft','load','Lia',file='<a/>');no(422,'inválido','load','Lia',file='<Project')
v=base64.b64decode(go('export','Lia',plan=plan,format='CSV')['content']).decode('utf-8-sig');assert 'Critérios' in v and 'dois segundos' in v
no(404,'','export','Eva','Boreal',plan=plan,format='XML');no(404,'','move','Bruno','Boreal',id=k[R]['id'],rev=1,to='Concluído')
# Fluxograma.
import copy
s='pedido-'+tag;D=copy.deepcopy(M.SAMPLE);go('flow','Lia',slug=s,base=0,diagram=D,state='Publicado');bad=copy.deepcopy(D);bad['edges'][3]['back']=False;no(422,'ciclo sem marca','flow','Lia',slug=s,base=1,diagram=bad,state='Publicado');bad['nodes'][1]['owner']='';assert len(go('flow','Lia',slug=s,base=1,diagram=bad,state='Rascunho')['pendencias'])==2
par=copy.deepcopy(D);par['nodes']+=[dict(id='p',type='Paralelo',label='Dividir',x=1,y=1),dict(id='q',type='Tarefa',label='Avisar',owner='Suporte',x=1,y=1),dict(id='r',type='Tarefa',label='Entregar',owner='Operação',x=1,y=1),dict(id='j',type='Junção',label='Reunir',x=1,y=1)];par['edges'][2]['to']='p';par['edges']+=[{'from':a,'to':b} for a,b in (('p','q'),('p','r'),('q','j'),('r','j'),('j','d'))]
no(409,'v2','flow','Lia',slug=s,base=1,diagram=par);go('flow','Lia',slug=s,base=2,diagram=par,state='Publicado');q=go('flow_diff','Lia',id=s,**{'from':1,'to':3});assert set(q['incluidas'])=={'Dividir','Avisar','Entregar','Reunir'},q
print('plan92 OK')
