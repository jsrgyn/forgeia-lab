from ciclo import Client,tag
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
area='Coordenação'
a,b=Client('Ana',area),Client('Ana',area)
m=Client('Ana','IA · Modelos e perfis').do('create',connection='fake',profile='Análise',model='fake',revision='1',parameters='lab',context=512,output=64,tools=False,embeddings=False,structured=False,unit='crédito',pricing='2026-12-17',policy='Somente local')['id']
p=Client('Ana','IA · Políticas de seleção').do('create',name='Coordenação '+tag(),mode='Fixo',budget=20,quota=20,quality=1,cost=0,latency=0,timeout=20,choices=[m])['id']
registry=Client('Ana','Pessoas e agentes')
def leader():
    key=registry.do('create',name='Chefia '+tag(),function='Analista',human='Ana',level='Líder')['id']
    registry.do('validate',id=key)
    registry.do('activate',id=key)
    return key
one,two=leader(),leader()
def task():
    return a.do('create',code='D04',function='Analista',priority=5,minutes=60,policy=p)['id']
i=task()
gate=Barrier(2)
def race(pair):
    client,key=pair
    v=client.read()['version']
    gate.wait()
    try:
        return client.post('admin/Aurora',dict(area=area,op='claim',expected=v,args=dict(id=i,target=key)))['owner']
    except AssertionError as ex:
        if ex.args[0][1]!=409:raise
with ThreadPoolExecutor(2) as pool:
    owners=list(pool.map(race,[(a,one),(b,two)]))
assert owners.count(None)==1
owner=next(x for x in owners if x)
other=two if one==owner else one
a.do('delegate',id=i,target=other)
assert a.do('delegate',id=i,target=owner)['status']=='Ciclo interrompido'
j=task()
ctx=a.do('claim',id=j,target=one)['context']
maria=next(x['id'] for x in a.read()['agents'] if x['name']=='Maria')
a.do('delegate',id=j,target=maria)
a.do('fail',id=j)
a.do('transfer',id=j,target=two)
assert a.do('resume',id=j)['context']==ctx
assert a.do('doubt',id=j)['status']=='Intervenção humana'
assert a.do('resume',id=j)['context']==ctx
assert a.do('deliver',id=j,evidence='Resposta fictícia com referência')['status']=='Entregue'
print('Disputa 1/2, ciclo interrompido, falha, transferência, dúvida e retomada com mesmo contexto OK')
