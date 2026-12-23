import json, urllib.request, uuid
from http.client import HTTPConnection
from fastapi import HTTPException
from admin import manage, Operation
from catalog import connect, dict_row
import api59, kits57, video64

tag = uuid.uuid4().hex[:6]
A, K = video64.AREA, kits57.AREA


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

import base64,hashlib
def make(**kw):
    defaults=dict(scenes=['Boas-vindas a Aurora','Confira a nova coleção'],profile='9:16',seconds=3,budget=10,adapter='contrato')
    return api('Lia','submit',**dict(defaults,**kw))

refused(lambda:make(scenes=['Cena']*4,seconds=8),422,'30 segundos')
refused(lambda:make(budget=1),409)
refused(lambda:make(adapter='real'),403)
job=make()
old=video64.schedule(job)
assert api('Lia','cancel',id=job['id'])['status']=='Cancelado'
old.result(30)
assert next(j for j in api('Lia')['jobs'] if j['id']==job['id'])['status']=='Cancelado'
job=api('Lia','resume',id=job['id'])
assert job['request']['args']['model']==video64.MODEL
for j in [job,make(profile='16:9',adapter='local'),make(profile='1:1',adapter='local')]:
    video64.schedule(j).result(40)
    i=j['id']
    refused(lambda:api('Lia','download',id=i),403)
    r=api('Davi','approve',id=i)
    assert not r['published'] and r['checks']['faixa de áudio']
    file=api('Lia','download',id=i)
    raw=base64.b64decode(file['content'])
    assert raw[4:8]==b'ftyp' and hashlib.sha256(raw).hexdigest()==r['hash']
    assert (file['width'],file['height'])==video64.PROFILES[j['profile']]
    assert file['srt'].count('-->')==2 and '00:00:03,000 --> 00:00:06,000' in file['srt']
    assert file['vtt'].startswith('WEBVTT') and '00:00:03.000 --> 00:00:06.000' in file['vtt']
    assert base64.b64decode(file['thumbnail']).startswith(b'\x89PNG')
    refused(lambda:call(A,'Bia','download',project='Boreal',id=i),404)
    print(j['profile'],r['duration'],len(raw),r['hash'])
print('Vídeo OK',tag)
