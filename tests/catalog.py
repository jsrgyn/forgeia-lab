import http.client
import json

def request(path,body,headers,status=200):
    c=http.client.HTTPConnection('127.0.0.1',4173,timeout=8)
    c.request('POST','/api/'+path,json.dumps(body),headers)
    r=c.getresponse()
    data=r.read()
    assert r.status==status,(path,r.status,data[:100])
    return json.loads(data),r.getheader('Set-Cookie')

base={'Origin':'http://127.0.0.1:4173','X-Lab':'1','Content-Type':'application/json'}
def login(name):
    session,cookie=request('session/'+name,{},base)
    assert 'httponly' in cookie.lower() and 'samesite=strict' in cookie.lower()
    headers={**base,'Cookie':cookie.split(';')[0],'X-CSRF':session['csrf']}
    def call(op,status=200,project=session['project'],change=None,**args):
        return request('catalog/'+project,dict(op=op,**args),{**headers,**(change or {})},status)[0]
    return call

ana,carla,eva=map(login,['Ana','Carla','Eva'])
ana('state',403,change={'X-CSRF':'invalid'})
ana('open',403,change={'Origin':'http://example.invalid'},text='x')
carla('open',403,text='x')
foreign=eva('open',text='Exemplo Boreal')['id']
for op in ['get','export']:
    ana(op,404,id=foreign)
    ana(op,403,id=foreign,project='Boreal')
ana('search',403,text='Sol Verde',project='Boreal')
assert ana('search',text='Sol Verde')=={'matches':[],'gaps':['sol verde']}
assert ana('search',text='Lua Azul')['matches'][0]['key']=='metamodelo'
assert 'Sol Verde' not in json.dumps(ana('state'))
print('Sessão, CSRF, papéis, ID, exportação e busca OK')
docs=[d for d in ana('state')['documents'] if d['key']=='modulo']
assert all(d['approval'] for d in docs),'Há revisão pendente'
v=docs[-1]['version']
first=ana('open',text=f'Clientes · antes da revisão v{v+1}')['id']
old=ana('get',id=first)['data']
assert old['rules']['formato']['value']=='JSON'
doc=ana('draft',text=str(120+v),critical=True)['id']
ana('approve',403,id=doc,text='Autoaprovação')
carla('approve',id=doc,text='Limite conferido na simulação')
second=ana('open',text=f'Clientes · após revisão v{v+1}')['id']
new=ana('export',id=second)['data']
assert old==ana('get',id=first)['data']
a,b=[x['context']['modulo'] for x in (old,new)]
assert (a['version'],b['version'])==(v,v+1) and a['hash']!=b['hash'] and a['id']!=b['id']
assert any(e['kind']=='alert' and e['data']['activity']==first and e['data']['document']==doc for e in ana('state')['events'])
print(f"Atividade #{first} v{v} preservada, #{second} v{v+1}, alerta OK")
