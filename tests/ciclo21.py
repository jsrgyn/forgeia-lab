from ciclo import Client,tag
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
area='IA · Políticas de seleção'
a,b=Client('Ana',area),Client('Ana',area)
m=Client('Ana','IA · Modelos e perfis')
remote=Client('Ana','IA · Conexões').do('create',provider='OpenAI',model='fake',region='local',account='lab',quota=3,expires='2099-01-01')
cfg=dict(profile='Programação',model='fake',revision='1',parameters='lab',context=512,output=64,tools=False,embeddings=False,structured=False,unit='crédito',pricing='2026-12-16',policy='Sintéticos')
cloud=m.do('create',connection=remote['id'],**cfg)['id']
x,y=[m.do('create',connection='fake',variant=v,**cfg)['id'] for v in ('A','B')]
m.do('compare',id=x,other=y)
def policy(**params):
    p=dict(name='Rota '+tag(),mode='Preferência ordenada',budget=10,quota=8,quality=1,cost=0,latency=0,timeout=30,choices=[cloud,x,y],rules={'Padrão':[cloud]})
    return a.do('create',**{**p,**params})['id']
args=dict(activity='D01',data='Restrita')
p=policy(budget=1)
r=a.do('simulate',id=p,session=x,**args)
assert r['selected']==x and cloud in r['rejected']
gate=Barrier(2)
def race(client):
    gate.wait()
    return client.do('reserve',id=p,agent=cloud,**args)
with ThreadPoolExecutor(2) as pool:
    results=list(pool.map(race,[a,b]))
assert sum('hold' in r for r in results)==1
h=next(r['hold'] for r in results if 'hold' in r)
assert a.do('settle',id=p,hold=h,outcome='Sucesso')['spent']==1
a.do('settle',409,id=p,hold=h,outcome='Sucesso')
assert not a.do('reserve',id=p,**args)['selected']
q=policy()
for _ in range(2):
    r=a.do('reserve',id=q,session=x,**args)
    assert r['selected']==x
    a.do('settle',id=q,hold=r['hold'],outcome='Timeout')
r=a.do('reserve',id=q,**args)
assert r['selected']==y and r['previous']==x
a.do('revoke',id=q,model=y)
assert a.do('settle',id=q,hold=r['hold'],outcome='Sucesso')['status']=='Revogado'
assert not a.do('simulate',id=q,agent=cloud,**args)['selected']
assert a.do('simulate',id=policy(rules={'Evento':[x,y]}),**args)['reason']=='Empate obrigatório'
assert a.do('simulate',id=policy(mode='Automático limitado',rules={}),**args)['selected']==x
assert not a.do('simulate',id=policy(mode='Automático limitado',rules={},cost=1),**args)['selected']
assert not a.do('simulate',id=policy(mode='Fixo'),agent=x,**args)['selected']
print('Sessão local, privacidade, disputa 1/2, reconciliação, queda, revogação, conflito, automático e fixo OK')

p=policy()
assert a.do('reserve',id=p,session=y,**args)['selected']==y
assert a.do('simulate',id=p,session=x,activity='D02',data='Sintética')['selected']==y
assert b.do('simulate',id=p,session=x,activity='D02',data='Sintética')['selected']==x
print('Fixação independente de duas sessões OK')
