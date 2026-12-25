"""Etapa 103 · resposta reconstruída, custo sem soma dupla, HTTP 200 incorreto, objetivo e orçamento, alerta e recuperação, exportação e isolamento."""
import json,time,uuid
import evo,obs103 as M,motor103 as E,coletor103 as K,ci93,telemetry
go,no=caller(M.AREA);tag=uuid.uuid4().hex[:6];W=lambda f,w='Davi',p='Aurora':evo.within(p,w,M.AREA,f);G=lambda k,i:W(lambda x:x.get(k,i))
col=K.server()
# Duas fontes, primeira tentativa perdida, tarifa conhecida.
for t,c in (('Prazo de troca '+tag,'O prazo de troca do lote '+tag+' é de 30 dias corridos.'),('Política de troca '+tag,'A troca do lote '+tag+' exige nota fiscal e embalagem original.')):go('source','Rui',title=t,text=c)
go('source','Davi',title='Restrita '+tag,text='A senha do lote '+tag+' fica no cofre central de troca.',**{'class':'Sensível'})
[go('switch','Davi',id=k,on=False) for k,v in W(lambda x:dict(x.items('destino'))).items() if v['active']];go('tariff','Davi',model='local-extrativo-g',input=2,output=10,currency='BRL',source='Tarifa inventada para ensaio');d=go('destination','Davi',name='Coletor '+tag,type='Langfuse',base='coletor local',region='local',scope=['ensaio'],ref='cofre:traces')['id'];no(403,'','destination','Lia',name='abc',type='OTLP',base='coletor local',region='x',ref='cofre:x');go('collector','Davi',mode='disponível')
q='Qual o prazo e a exigência para troca do lote '+tag+'? Contato ana@exemplo.invalid'
assert go('probe','Davi',id=d)['resultado']['situacao']=='Enviado';go('switch','Davi',id=d,on=True);a=go('trial','Lia',question=q,fault='timeout',demand='D123',agent='Agente '+tag);r=G('requisicao',a['requisicao']);assert a['http']==200 and '30 dias' in a['resposta'] and 'nota fiscal' in a['resposta'],a
assert r['attempts']==2 and len(r['docs']['citados'])==2 and set(r['docs']['citados'])<=set(r['docs']['enviados'])<=set(r['docs']['recuperados']),r
S=G('passos',r['id'])['spans'];m=[s for s in S if s['type']=='modelo'];assert [s['tentativa'] for s in m]==[1,2] and [s['name'] for s in S][:4]==['autorização','contexto','recuperação','reranking']
want=sum(s['entrada']*2+s['saida']*10 for s in m)/1e6;assert abs(r['usage']['custos']['BRL']-want)<1e-7
dup=W(lambda x:M.money(x,m+[m[-1]]+[dict(m[-1],agregado=True,request='outro')],time.time()));assert dup['custos']==r['usage']['custos'] and dup['chamadas']==2
assert W(lambda x:M.money(x,[dict(m[0],modelo='desconhecido',provedor='?')],time.time()))['sem_tarifa']==1
# Conteúdo não é gravado nem exportado.
raw=json.dumps([r,G('passos',r['id'])],ensure_ascii=False);assert tag not in raw.replace('Agente '+tag,'') and 'exemplo.invalid' not in raw
got=[g for g in col.got if any(s['traceId']==r['trace'] for s in g['spans']) and 'langfuse' in g['path']+g['path'].replace('/api/public/otel','langfuse')];assert got and got[0]['path']=='/api/public/otel/v1/traces' and {k.lower():v for k,v in got[0]['headers'].items()}['x-langfuse-ingestion-version']=='4' and tag not in got[0]['body'] and any(k['key']=='gen_ai.usage.input_tokens' for s in got[0]['spans'] for k in s['attributes'])
# Restrita não chega a quem não pode; navegação mostra só fonte autorizada.
z=go('trial','Lia',question='Onde fica a senha do lote '+tag+' no cofre?');assert 'cofre central' not in z['resposta'];no(404,'','detail','Bia','Boreal',id=r['id'])
det=go('detail','Carla',id=r['id']);assert len(det['fontes']['citados'])==2 and tag in str(det['fontes']) and det['avaliacao']=='sem avaliação'
# HTTP 200 com resposta incorreta: a avaliação vem depois e não altera o registro.
b=go('trial','Lia',question=q,fault='resposta errada');assert b['http']==200 and 'afirmação sem fonte' in b['problemas'];before=G('requisicao',b['requisicao']);no(403,'','evaluate','Lia',id=b['requisicao'],verdict='correta',note='eu acho');go('evaluate','Carla',id=b['requisicao'],verdict='incorreta',note='Prazo não existe na fonte');assert G('requisicao',b['requisicao'])==before and 'Resposta incorreta apesar do HTTP 200' in str(go('list','Carla'))
# Falha registrada, abstenção registrada, recusa registrada.
c=go('trial','Lia',question=q,fault='fora do ar');assert c['http']==503 and G('requisicao',c['requisicao'])['attempts']==3 and G('passos',c['requisicao']);v=go('trial','Lia',question='Capital de um planeta distante xyzzy');assert v['situacao']=='abstenção'
def deny(x):
    old=x.check;x.check=lambda a:(_ for _ in ()).throw(RuntimeError()) if a=='Usar conexão' else old(a);return M.ask(x,q)[0]
r0=W(deny,'Lia');assert r0['status']=='recusada' and r0['http']==403 and r0['usage']['chamadas']==0
# Objetivo com amostra conhecida: 100 requisições, 3 falhas, meta 99% → 1 permitida, consumo 300%.
base=time.time()+(40+int(tag,16)%3000)*2e5
def seed(x,n,bad,at):
    for i in range(n):x.save('requisicao',dict(r,id=uuid.uuid4().hex[:12],feature='impacto',ts=at+i*.01,status='falhou' if i<bad else 'ok',docs={},refs={}),'amostra conhecida')
o=go('objective','Davi',name='Impacto '+tag,feature='impacto',indicator='disponibilidade',target=99,hours=24,burn=2,owner='Davi',procedure='Trocar para o modelo local')['id'];W(lambda x:seed(x,100,3,base));B=W(lambda x:M.budget(x,x.get('objetivo',o),base+10));assert B==dict(amostra=100,atual=97.0,permitidos=1.0,erros=3,consumo=300.0),B
assert W(lambda x:M.budget(x,x.get('objetivo',o),base-9e5))['atual'] is None
ah=lambda t:int(t-time.time());A=lambda:[k for k in W(lambda x:list(x.items('alerta').values())) if k['objective']==o]
go('watch','Davi',ahead=ah(base+20));go('watch','Davi',ahead=ah(base+30));assert len(A())==1 and A()[0]['state']=='Aberto' and A()[0]['repeats']==1;W(lambda x:seed(x,200,0,base+4500));go('watch','Davi',ahead=ah(base+4600));assert A()[0]['state']=='Recuperado' and tag not in json.dumps([{k:v for k,v in A()[0].items() if k!='name'}])
# Coletor fora do ar: resposta continua, fila limitada, reenvio recupera; recusa 400 não repete.
go('collector','Davi',mode='indisponível');y=go('trial','Lia',question=q);assert y['http']==200;F=lambda i:next(f for f in W(lambda x:list(x.items('fila').values())) if f['request']==i and f['dest']==d);assert F(y['requisicao'])['state']=='Pendente' and 'Indisponível' in G('destino',d)['health'];go('collector','Davi',mode='disponível');assert go('resend','Davi',id=d)['resultado']['pendentes']==0 and F(y['requisicao'])['state']=='Enviado'
go('collector','Davi',mode='recusa');y=go('trial','Lia',question=q);assert F(y['requisicao'])['state']=='Falhou';go('collector','Davi',mode='parcial');y=go('trial','Lia',question=q);assert F(y['requisicao'])['reason']=='1 passos recusados';go('collector','Davi',mode='disponível')
def full(x):
    k=x.get('destino',d);[x.save('fila',dict(dest=d,request=r['id'],state='Pendente',tries=0)) for _ in range(M.QUEUE)];M.queue(x,k,r);n=x.get('destino',d)['dropped'];[x.save('fila',dict(f,state='Falhou')) for f in list(x.items('fila').values()) if f['dest']==d and f['state']=='Pendente'];x.after.clear();return n
assert W(full)==1;go('switch','Davi',id=d,on=False);n=len(col.got);go('trial','Lia',question=q);assert len(col.got)==n
e=go('destination','Davi',name='Externo '+tag,type='LangSmith',base='https://eu.api.smith.langchain.com',region='UE',scope=['ensaio'],ref='cofre:ls')['id'];no(403,'Saída bloqueada','probe','Davi',id=e)
# Auditoria obrigatória: se o registro mínimo falha, a operação falha.
def broken(x):
    old=x.save
    def bad(k,*a,**w):
        if k=='requisicao':raise RuntimeError('auditoria')
        return old(k,*a,**w)
    x.save=bad;return M.ask(x,q)
try:W(broken,'Lia');raise SystemExit('auditoria opcional')
except RuntimeError as err:assert str(err)=='auditoria'
# Contexto atravessa a fila; história segue até o incidente.
with telemetry.span('teste'):
    tp=telemetry.current();p=go('project','Rui',area_=ci93.AREA,name='Rastro '+tag)['id'];run=go('push','Rui',area_=ci93.AREA,id=p,type='pr',branch='b')['execucao']
R=evo.within('Aurora','Rui',ci93.AREA,lambda x:x.get('execucao',run));assert R['trace'].split('-')[1]==tp.split('-')[1]
import support89,glpi101
S9=support89.AREA;go('trial','Lia',question=q,run=run,demand='D9'+tag);num=go('open','Lia',area_=S9,title='Falha '+tag,text='Troca de lote com erro',impact='Alta',urgency='Alta')['numero'];evo.within('Aurora','Davi',S9,lambda x:(lambda t:x.save('chamado',dict(t,trace=tp.split('-')[1])))(next(t for t in x.items('chamado').values() if t['number']==num)))
f=go('follow','Carla',key='D9'+tag);assert {'IA','RAG','prompt','build e teste','commit','incidente'}<=set(f['tipos']),f['tipos'];assert num in str(go('follow','Carla',key=run));no(404,'','follow','Bia','Boreal',key=run);no(403,'','follow','Lia',key=run)
q2=M.quality({'a.py':'def f(x):\n    if x and x>1:\n        return 1\n    return 2\n'});assert q2['complexidade_maxima']==3 and q2['duplicacao'] is None or q2['duplicacao']==0,q2
assert M.quality({'x.py':'def f(:'})['funcoes']==0;assert tag not in str(go('list','Bia','Boreal'));lia=go('list','Lia');assert all('Restrita' not in str(s) for s in lia['sections']);go('list','Davi',status='falhou');print('obs103 OK')
