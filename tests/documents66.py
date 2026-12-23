import json, urllib.request, uuid
from http.client import HTTPConnection
from fastapi import HTTPException
from admin import manage, Operation
from catalog import connect, dict_row
import api59, kits57, documents66

tag = uuid.uuid4().hex[:6]
A, K = documents66.AREA, kits57.AREA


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

import base64,hashlib,zipfile,io
params=dict(old='Prazo anterior',text='Prazo ajustado',values=[10,20])
refused(lambda:api('Lia','template',title='Teste'),403)
guide=api('Ana','template',title='Relatório de atividades')
refused(lambda:api('Lia','generate',**dict(params,text='https://example.invalid'),format='HTML'),422)
for fmt in documents66.FORMATS:
    r=api('Lia','generate',format=fmt,**params)
    assert r['template']==guide['version']
    i=r['id']
    refused(lambda:api('Lia','download',id=i),403)
    api('Davi','approve',id=i)
    file=api('Lia','download',id=i)
    raw=base64.b64decode(file['content'])
    assert hashlib.sha256(raw).hexdigest()==r['hash']
    checks=file['checks']
    if fmt=='DOCX':
        assert checks['redlines']==2 and checks['accepted'] and checks['original_preserved']
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            xml=z.read('word/document.xml')
            for marker in [b'w:ins ',b'w:del ',b'w:author="Lia"',b'w:date=',b'TOC',b'w:commentReference']:
                assert marker in xml
            assert 'word/comments.xml' in z.namelist()
        assert api('Lia','inspect',content=file['content'])['hash']==r['hash']
        modified=io.BytesIO(raw)
        with zipfile.ZipFile(modified,'a') as z:z.writestr('word/vbaProject.bin',b'sintetico')
        refused(lambda:api('Lia','inspect',content=base64.b64encode(modified.getvalue()).decode()),422,'Macro')
        refused(lambda:api('Lia','inspect',content=base64.b64encode(raw[:100]).decode()),422,'malformado')
        assert api('Lia','download',id=i)['content']==file['content']
    if fmt=='XLSX':
        assert checks['total']==checks['cached']==sum(n+n for n in params['values']) and checks['changed']==62
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            assert b'<f' in z.read('xl/worksheets/sheet1.xml')
    if fmt=='PDF':
        assert checks['field']=='Aurora' and checks['rotation']==90 and len(checks['text'])==2
        assert checks['table'][1]==['Item 1','10']
        assert base64.b64decode(checks['split']).startswith(b'%PDF')
    refused(lambda:call(A,'Bia','download',project='Boreal',id=i),404)
    print(fmt,len(raw),r['hash'][:10])
print('Motor de documentos OK',tag)
