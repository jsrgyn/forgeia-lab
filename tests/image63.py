import json, urllib.request, uuid
from http.client import HTTPConnection
from fastapi import HTTPException
from admin import manage, Operation
from catalog import connect, dict_row
import api59, kits57, image63

tag = uuid.uuid4().hex[:6]
A, K = image63.AREA, kits57.AREA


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

import base64, hashlib,io
from PIL import Image
import design49

def create(**kw):
    return api('Lia','create',**dict(dict(brief='Constelação de círculos em tons de mar',person=False,rights='Própria'),**kw))

for args in [dict(person=True),dict(rights='Terceiros'),dict(brief='retrato de pessoa'),dict(brief='nudez')]:
    refused(lambda:create(**args),403)
p=create()
i=p['id']
refused(lambda:api('Lia','export',id=i,format='PNG'),403)
for step in ['variar','usar solar','remover fundo','redimensionar','aplicar marca']:
    v=api('Lia','edit',id=i,instruction=step,size='Post horizontal')
    assert v['hash']!=p['hash']
    p=v
assert len(p['history'])==6 and p['spec']['brand']=='Aurora'
api('Davi','approve',id=i)
for f in image63.FORMATS:
    r=api('Lia','export',id=i,format=f)
    raw=base64.b64decode(r['content'])
    assert hashlib.sha256(raw).hexdigest()==r['hash']
    if f=='PDF':assert raw.startswith(b'%PDF-')
    elif f=='SVG':assert b'<svg' in raw and b'Aurora' in raw and b'script' not in raw
    else:
        im=Image.open(io.BytesIO(raw))
        assert im.format==f and im.size==(1200,630)
        if f=='PNG':assert im.getpixel((0,0))[3]==0
    print(f,len(raw),r['hash'][:10])
for target in ['post','documento']:
    page=api('Lia','apply',id=i,target=target)['html']
    assert 'data:image/png;base64,' in page and p['label'] in page
def design(op,**a):
    return call(design49.AREA,'Lia',op,**a)
d=design('create',title='Ensaio '+tag,goal='Ver a arte',audience='Grupo fictício',constraints='Uso interno')['id']
design('journey',id=d,steps=['Abrir','Conferir','Voltar'])
design('wireframe',id=d,screens=[dict(state=x,title='Teste',message='Aviso') for x in ['principal','vazio','erro']])
assert api('Lia','apply',id=i,target='protótipo',design=d)['id']==d
assert any(item['hash']==p['hash'] for x in design('list')['records'] if x['id']==d for v in x['assets'].values() for item in v)
contract=api('Lia','contracts',id=i)
assert contract['google']['args']['input']==p['spec']['brief']
assert contract['apps']['args']['url'].split(',')[1]==contract['canva'][1]['body']['binary_base64']
assert hashlib.sha256(base64.b64decode(contract['canva'][1]['body']['binary_base64'])).hexdigest()==p['hash']
assert not contract['enabled'] and 'Não verificado' in contract['verification']
assert contract['google']['args']['model']=='gemini-nano-banana-3'
assert contract['apps']['args']['aiDisclosure']=='app_generated'
assert {x['path'] for x in contract['canva']}=={'/rest/v1/'+x for x in ['designs','asset-uploads','exports','autofills']}
refused(lambda:call(A,'Bia','preview',project='Boreal',id=i),404)
api('Lia','edit',id=i,instruction='variar')
refused(lambda:api('Lia','apply',id=i,target='post'),403)
print('Marca, edição, post, documento, protótipo, contratos sem rede e invalidação OK',tag)
