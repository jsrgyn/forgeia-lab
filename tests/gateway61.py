import json, urllib.request, uuid
from http.client import HTTPConnection
from fastapi import HTTPException
from admin import manage, Operation
from catalog import connect, dict_row
import api59, kits57, gateway61

tag = uuid.uuid4().hex[:6]
A, K = gateway61.AREA, kits57.AREA


def call(area, actor, op='list', project='Aurora', **args):
    with connect() as db:
        c = db.cursor(row_factory=dict_row)
        view = manage(c, project, actor, Operation(area=area))
        if op == 'list':
            return view
        return manage(c, project, actor, Operation(area=area, op=op, args=args, expected=view['version']))


api = lambda actor, op='list', **a: call(A, actor, op, **a)
kit = lambda actor, op='list', **a: call(K, actor, op, **a)


def refused(fn, status, text=''):
    try:
        fn()
    except HTTPException as e:
        assert e.status_code == status and text in str(e.detail), (e.status_code, e.detail)
        return e.detail
    raise AssertionError('esperava recusa ' + text)

from hashlib import sha256
import base64
ref=call(api59.AREA,'Ana','vault_add',name='ia-'+tag)['id']
def register(label,budget):
    return api('Ana','register',ref=ref,name=label+'-'+tag,budget=budget,quota=5)['id']
first=register('primeiro',1)
other=register('outro',10)
defaults=dict(mode='texto',prompt='Roteiro fictício de Aurora',seed=7,choices=[first],policy='Interna')
def submit(**kw):
    return api('Lia','submit',**dict(defaults,**kw))
refused(lambda:submit(policy='Restrita'),403,'Política')
refused(lambda:submit(prompt='contato@exemplo.test'),403,'pessoais')
refused(lambda:submit(prompt='fraude'),403,'Moderação')
refused(lambda:submit(mode='vídeo'),409,'Orçamento')
api('Ana','toggle',id=first)
refused(lambda:submit(),409,'desativado')
queued=[]
for mode in gateway61.FORMATS:
    job=submit(mode=mode,choices=[first,other])
    assert job['provider']==other and first in job['rejected']
    f=gateway61.schedule('Aurora',job)
    assert api('Lia','cancel',id=job['id'])['status']=='Cancelado'
    resumed=api('Lia','resume',id=job['id'])
    queued.append((resumed,f,gateway61.schedule('Aurora',resumed)))
refused(lambda:submit(choices=[other]),409)
for j,old,new in queued:
    old.result(30); new.result(30)
    ident=j['id']
    refused(lambda:api('Lia','export',id=ident),403)
    refused(lambda:api('Lia','approve',id=ident),403)
    approved=api('Davi','approve',id=ident)
    result=api('Lia','export',id=ident)
    raw=base64.b64decode(result['content'])
    assert raw==gateway61.render(j) and sha256(raw).hexdigest()==approved['hash']
    assert approved['callback']==202 and approved['attempt']==2
    assert all(approved[k] for k in ('author','model','prompt','version','seed','license','policy','label','organization','reviewer','latency_ms','cost'))
    print(j['mode'],j['format'],len(raw),approved['hash'][:12])
p=next(p for p in api('Ana')['providers'] if p['id']==other)
assert (p['reserved'],p['spent'],p['calls'])==(0,10,5)
refused(lambda:call(A,'Bia','export',project='Boreal',id=ident),404)
print('Gateway OK',tag,'5 jobs retomados, callbacks assinados, 10 créditos liquidados, reserva zero')
