"""Official client on the private simulation network. No exported credentials."""
import asyncio,json,uuid
from contextlib import asynccontextmanager
import httpx2
from mcp.client import ClientSession
from mcp.client.streamable_http import streamable_http_client
from mcp.shared.exceptions import MCPError
from http.client import HTTPConnection

origin='http://127.0.0.1:4232'
base={'Host':'127.0.0.1:4232','Origin':origin,'Content-Type':'application/json','X-Lab':'1'}
def post(path,data,h=base,status=200):
    connection=HTTPConnection('web',4173,timeout=12)
    try:
        connection.request('POST',path,json.dumps(data).encode(),h)
        response=connection.getresponse()
        raw=response.read()
        assert response.status==status,(response.status,path)
        return (json.loads(raw) if raw else {},response.getheader('set-cookie','').split(';')[0])
    finally:connection.close()

def portal(actor='Ana'):
    auth,cookie=post('/api/session/'+actor,{})
    def run(op='list',**args):
        return post('/api/admin/'+auth['project'],dict(area='Clientes da API',op=op,args=args,
                   expected=run()['version'] if op!='list' else 0),{**base,'Cookie':cookie,'X-CSRF':auth['csrf']})[0]
    return run

def headers(grant):
    return {'Host':base['Host'],'Authorization':'Bearer '+grant['bearer'],'Origin':origin}

@asynccontextmanager
async def client(grant):
    async with httpx2.AsyncClient(headers=headers(grant),trust_env=False) as http:
        async with streamable_http_client('http://web:4173/mcp/',http_client=http) as streams:
            async with ClientSession(*streams) as session:
                await session.initialize()
                yield session

async def call(session,tool,**args):
    value=await session.call_tool(tool,args)
    assert not value.is_error,tool
    return json.loads(value.content[0].text)['untrusted']

async def denied(session,tool,**args):
    try:r=await session.call_tool(tool,args)
    except MCPError:return
    assert r.is_error

async def demo():
    issued=[]
    ana=portal()
    def issue(*extra,run=ana,aud='forgeia-mcp',ttl=240):
        item=run('issue',name='demo-mcp',ttl=ttl,aud=aud,scopes=['read',*extra])
        issued.append((run,item))
        return item
    try:
        read=issue()
        writer=issue('propose','logs')
        post('/mcp/',{},{**headers(read),'Origin':'https://invalid.test'},403)
        post('/mcp/',{},headers(issue(aud='forgeia-v1')),401)
        async with client(read) as s:
            assert [x.name for x in (await s.list_tools()).tools]==['consultar']
            assert (await s.list_resources()).resources
            docs=json.loads((await s.read_resource('forgeia://documentos')).contents[0].text)['untrusted']
            assert docs['items']
            doc=docs['items'][0]['id']
            assert (await s.read_resource('forgeia://documentos/'+doc)).contents
            for category in ("personas","kits"):
                approved=await call(s,"consultar",view=category)
                assert all(x["state"]=="Ativo" for x in approved["items"])
            for view in 'agentes setores ocupacao volumetria entregas qualidade criticos favoraveis filas falhas sugestoes'.split():
                result=await call(s,'consultar',view=view)
                if view=='ocupacao':
                    items,page=list(result['items']),result['cursor']
                    while page:
                        more=await call(s,'consultar',view=view,cursor=page)
                        items+=more['items'];page=more['cursor']
                    assert any(x['name']=='Maria' and x['active'] for x in items)
            await denied(s,'registros')
            await denied(s,'confirmar',ticket='sem-acesso')
            print('Descoberta de leitura, documentos, 11 consultas, escrita e logs negados OK')
        async with client(writer) as s:
            assert len((await s.list_tools()).tools)==6
            args=dict(agent='Maria',question='Qual sua função?',key=uuid.uuid4().hex)
            msg=await call(s,'perguntar',**args)
            assert await call(s,'perguntar',**args)==msg
            for _ in range(10):
                reply=await call(s,'acompanhar',**msg)
                if reply!='Pendente':break
                await asyncio.sleep(.1)
            assert 'Maria' in reply and 'Analista' in reply
            name='Analista '+uuid.uuid4().hex[:8]
            ticket=(await call(s,'previa',action='propor_agente',name=name))['ticket']
            proposal=await call(s,'confirmar',ticket=ticket)
            assert proposal['state']=='Pendente' and await call(s,'confirmar',ticket=ticket)==proposal
            assert sum(x['proposal']['name']==name for x in ana()['proposals'])==1
            assert all(set(x)=={'id','area','action'} for x in (await call(s,'registros'))['items'])
            print('Descoberta de escrita, Maria, proposta, repetição e portal OK')
        async with client(issue('propose',run=portal('Eva'))) as s:
            await denied(s,'acompanhar',**msg)
            await denied(s,'confirmar',ticket=ticket)
        short=issue(ttl=1)
        await asyncio.sleep(1.1)
        post('/mcp/',{},headers(short),401)
        issued.pop()
        print('Isolamento, expiração, origem e audiência OK')
    finally:
        for run,item in issued:
            run('revoke',client=item['client'])
            post('/mcp/',{},headers(item),401)

asyncio.run(demo())
