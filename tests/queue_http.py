import json
from http.client import HTTPConnection

def post(path,body,status=200,headers=None):
    c=HTTPConnection('127.0.0.1',4173,timeout=8)
    c.request('POST','/api/'+path,json.dumps(body),{'Origin':'http://127.0.0.1:4173',
        'X-Lab':'1','Content-Type':'application/json',**(headers or {})})
    r=c.getresponse()
    data=r.read()
    assert r.status==status,(path,r.status,status)
    return json.loads(data),r.getheader('Set-Cookie')

def session(person):
    data,cookie=post('session/'+person,{})
    return {'Cookie':cookie.split(';')[0],'X-CSRF':data['csrf']}

ana=session('Ana')
path='backlog/Aurora'
state={'action':'Consultar'}
result=post(path,state,headers=ana)[0]
assert result['role']=='Produto' and all(k in result['items'] for k in ['D01','D02','D03','D04'])
post(path,state,403,{**ana,'X-CSRF':'wrong'})
post(path,state,403,session('Eva'))
post(path,{**state,'role':'Produto'},422,ana)
post(path,dict(action='Aprovar',code='D01',expected=2,reason='teste',evidence='teste',key='agente'),403,session('Agente'))
print('HTTP: sessão, perfis, CSRF, projeto, papel forjado e agente OK')
