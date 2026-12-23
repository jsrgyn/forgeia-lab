import json, urllib.request, uuid
from http.client import HTTPConnection
from fastapi import HTTPException
from admin import manage, Operation
from catalog import connect, dict_row
import api59, kits57, audio65

tag = uuid.uuid4().hex[:6]
A, K = audio65.AREA, kits57.AREA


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

import video64,sound65,base64,hashlib
def submit(**kw):
    return api('Lia','submit',**dict(dict(text='Corte: A coleção de Aurora está pronta',language='pt-BR',voice='tonal',start=7),**kw))
refused(lambda:submit(clone=True),403,'Clonagem')
refused(lambda:submit(voice='pessoal'),403)
j=submit()
i=j['id']
old=audio65.schedule(j)
api('Lia','cancel',id=i)
old.result(25)
assert next(x for x in api('Lia')['jobs'] if x['id']==i)['status']=='Cancelado'
audio65.schedule(api('Lia','resume',id=i)).result(25)
refused(lambda:api('Lia','download',id=i),403)
r=api('Davi','approve',id=i)
s=r['checks']
print(s)
assert s['transcript']=='A coleção de Aurora está pronta' and s['wer']==0
assert sound65.error_rate('a b c','a c')==1/3
assert s['before']<10000 and abs(s['after']-20000)<=2
assert r['license'] and r['consent'] and r['language']=='pt-BR' and r['label'] and r['voice']
contracts=api('Lia','contracts',id=i)
assert not contracts['enabled'] and not contracts['verified']
assert contracts['tts']['body']['input']['text']==s['transcript']
raw=base64.b64decode(contracts['stt']['body']['audio']['content'])
assert raw.startswith(b'RIFF') and hashlib.sha256(raw).hexdigest()==r['hash']
refused(lambda:call(A,'Bia','download',project='Boreal',id=i),404)
v=api('Lia','video',id=i,profile='16:9')
video64.schedule(v).result(40)
result=call(video64.AREA,'Davi','approve',id=v['id'])
assert result['checks']['voz']==r['hash'] and result['hash']
print('Narração aprovada no vídeo',result['hash'][:12],tag)
