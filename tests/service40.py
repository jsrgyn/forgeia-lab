import json, time, uuid, random
from urllib.request import Request, build_opener, HTTPCookieProcessor
from urllib.error import HTTPError

base='http://127.0.0.1:4232/api/'
area='Clientes da API'
def call(path,body=None,status=200,headers=None,client=None):
    req=Request(base+path,None if body is None else json.dumps(body).encode(),
                {'Content-Type':'application/json',**(headers or {})})
    try:r=(client or build_opener()).open(req,timeout=10)
    except HTTPError as e:r=e
    raw=r.read()
    assert r.status==status,(path,r.status,status,raw[:135] if r.status>=400 else '')
    if path.startswith('v1/') and status!=413:assert r.headers['X-Request-ID']
    return json.loads(raw) if raw else {}

def portal(person):
    browser=build_opener(HTTPCookieProcessor())
    headers={'Origin':base[:-5],'X-Lab':'1'}
    headers['X-CSRF']=call('session/'+person,{},200,headers,browser)['csrf']
    def run(area=area,op='list',args=None,status=200):
        if area=='fila':return call('backlog/Aurora',dict(action='Consultar'),status,headers,browser)
        return call('admin/Aurora',dict(area=area,op=op,args=args or {},expected=0 if op=='list' else run()['version']),status,headers,browser)
    return run

def issue(run,scopes,ttl=300,status=200):
    return run(op='issue',args=dict(name='teste-local',ttl=ttl,scopes=scopes),status=status)

def api(token,path='capabilities',body=None,status=200,project='Aurora'):
    return call('v1/'+project+'/'+path,body,status,{'Authorization':'Bearer '+token['bearer']})

assert call('v1/openapi.json')['paths']
ana=portal('Ana')
lia=portal('Lia')
print(ana()['scopes'],lia()['scopes'])
a=issue(ana,['read','sectors','agents','skills'])
b=issue(lia,['read','tasks','propose'])
for kind in api(a)['resources']:
    print(kind,flush=True)
    api(a,'resources/'+kind)
for kind,tab in zip(['sectors','agents','skills','tasks'],['Estrutura','Pessoas e agentes','Skills','fila']):
    grant=b if kind=='tasks' else a
    key=uuid.uuid4().hex
    name='Teste '+key[:9]
    cmd=dict(kind=kind,name=name,key=key,expected=api(grant)['version'],parent='D'+str(random.randint(100000,999999)) if kind=='tasks' else '')
    mutation=dict(query='mutation New($input:Change!){change(input:$input){id label state}}',variables={'input':cmd})
    result=api(grant,'graphql',mutation)['data']['change'] if kind=='agents' else api(grant,'changes',cmd)
    assert api(grant,'changes',cmd)==result
    api(grant,'changes',{**cmd,'name':'Outro'},409)
    api(grant,'changes',{**cmd,'key':uuid.uuid4().hex},409)
    page=api(grant,'resources/'+kind+'?q='+key[:9])
    graph=api(grant,'graphql',dict(query='query Find($q:String!){resources(kind:"'+kind+'",q:$q){items{id label state} cursor version}}',variables={'q':key[:9]}))
    assert page==graph['data']['resources'] and len(page['items'])==1 and page['items'][0]['id']==result['id']
    # A lista do portal mostra até 100 itens e avisa o corte; a ficha abre qualquer um pelo código.
    if kind=='tasks':assert ana(tab)['items'][result['id']][-1]['content']['problema']==name
    else:ficha=ana(tab,'ver',dict(id=result['id']));assert ficha.get('nome',ficha.get('name'))==name,ficha
    print(kind,'REST GraphQL portal OK')
api(a,project='Boreal',status=403)
api(a,'changes',cmd,403)
issue(lia,['sectors'],status=403)
api(a,'graphql',dict(query='{resources(kind:"agents"){items{id{a}}}}'),422)
api(a,'graphql',dict(query='x'*9000),413)
api(a,'resources/tasks?limit=51',status=422)
page=api(a,'resources/tasks?limit=1')
assert page['cursor'] and api(a,'resources/tasks?limit=1&cursor='+page['cursor'])['items'][0]['id']>page['cursor']
api(b,'changes',{**cmd,'action':'deactivate','parent':'fora-da-organizacao','key':uuid.uuid4().hex,'expected':api(b)['version']},404)
proposal=api(b,'changes',{**cmd,'action':'deactivate','key':uuid.uuid4().hex,'expected':api(b)['version']})
assert proposal['state']=='Pendente' and ana()['proposals'][0]['proposal']['name']==name
expired=issue(ana,['read'],1)
time.sleep(1.2)
api(expired,status=401)
for run,t in [(ana,a),(lia,b)]:
    run(op='revoke',args={'client':t['client']})
    api(t,status=401)
print('isolamento, escopos, limites, cursor, proposta, validade e revogação OK')
