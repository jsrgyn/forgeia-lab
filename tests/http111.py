"""Etapa 111 · cartão e JSON-RPC pelo portal real, em loopback."""
import json,urllib.error,urllib.request as u
o=u.build_opener(u.ProxyHandler({}));B='http://127.0.0.1:4232'
def call(path,data=None,**h):
    try:
        with o.open(u.Request(B+path,data=data,headers=h),timeout=15) as r:return r.status,json.loads(r.read() or b'null'),dict(r.headers)
    except u.HTTPError as e:return e.code,None,dict(e.headers)
s,c,h=call('/.well-known/agent-card.json');assert s==200 and h['Content-Type'].startswith('application/json');assert {'name','description','supportedInterfaces','version','capabilities','defaultInputModes','defaultOutputModes','skills'}<=set(c);i=c['supportedInterfaces'][0];assert i['protocolBinding']=='JSONRPC' and i['protocolVersion']=='1.0' and i['url'].startswith(B+'/a2a/')
q=json.dumps(dict(jsonrpc='2.0',id=1,method='GetTask',params=dict(id='x'))).encode();s,_,h=call('/a2a/Aurora',q,**{'A2A-Version':'1.0'});assert s==401 and h.get('WWW-Authenticate')=='Bearer';assert call('/a2a/Aurora',q,Origin='https://outro.invalid')[0]==403;assert call('/a2a/Aurora')[0]==405;assert call('/a2a/Aurora',b'x'*70000)[0]==413;print('http111 OK')
