"""Teste isolado de funções puras, sem carregar a pilha da API."""
import ast, hmac, json, time
from base64 import b64encode
from pathlib import Path
from threading import Lock
from types import SimpleNamespace

def load(file,*names):
    tree=ast.parse(Path('apps/api/'+file+'.py').read_text())
    tree.body=[n for n in tree.body if
               (isinstance(n,ast.FunctionDef) and n.name in names) or
               (isinstance(n,ast.Assign) and getattr(n.targets[0],'id',None) in names)]
    exec(compile(tree,file,'exec'),globals())

def require(ok,status):
    if not ok:raise ValueError(status)

load('kits57','FIELDS')
kits57=SimpleNamespace(FIELDS=FIELDS)
load('interop78','TYPES','VERSION','validate_objects')
def item(kind):
    return dict(label='Teste',type=TYPES[kind],requires=[],data=dict(
        kind=kind,compatibility=VERSION,fields=dict(name='Teste')))
for case in range(7):
    items={'k':item('kit'),'p':item('persona')}
    items['k']['requires']=['p']
    p=items['p']
    if case==0:
        validate_objects(items,'k')
        continue
    if case==1:items['k']['requires'].append('p')
    if case==2:p['requires']=['k']
    if case==3:p['data']['fields']['status']='Ativo'
    if case==4:p['data']['compatibility']='2.0.0'
    if case==5:items['p']=item('skill')
    if case==6:p['type']='Plugins'
    try:validate_objects(items,'k')
    except ValueError as e:assert e.args==(422,)
    else:raise AssertionError(case)

load('webhooks41','headers','receive')
mutex,seen=Lock(),set()
key=b'sintetico'
raw=json.dumps({'id':'demo'}).encode()
h=headers(key,'demo',raw)
assert receive(key,h,raw,'a')==202
assert receive(key,h,raw,'a')==200
assert receive(key,h,raw+b' ','a')==401
assert receive(b'outra',h,raw,'b')==401
assert receive(key,headers(key,'demo',raw,time.time()-400),raw,'b')==401
print('7 casos de estrutura e 5 de webhook OK')
