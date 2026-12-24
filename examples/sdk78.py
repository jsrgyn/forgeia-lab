"""SDK de demonstração exclusivo da rede interna de simulação. Concessões efêmeras."""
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

def task(g,key,text,project='Aurora',status=200):
    return post('/api/v1/'+project+'/kit-run',dict(key=key,text=text),headers(g),status)[0]


def graph_task(g,key,text):
    body=dict(query='mutation($k:String!,$t:String!){runKit(key:$k,text:$t){accepted trace event version receipt}}',
              variables={'k':key,'t':text})
    return post('/api/v1/Aurora/graphql',body,headers(g))[0]['data']['runKit']


async def mcp_task(g,key,text):
    async with client(g) as session:
        return await call(session,'executar_marketing',key=key,text=text)


class Receiver:
    """Receptor HTTP do cliente de demonstração. Isolado no loopback da simulação."""
    def __init__(self):
        from http.server import HTTPServer,BaseHTTPRequestHandler
        from threading import Thread
        from webhooks41 import receive
        self.events={}
        self.keys={}
        owner=self
        class Handler(BaseHTTPRequestHandler):
            def log_message(self,*args):pass
            def do_POST(self):
                status=403
                length=int(self.headers.get('Content-Length','0'))
                if self.path=='/kit' and 0<length<=4096:
                    raw=self.rfile.read(length)
                    for client,key in list(owner.keys.items()):
                        status=receive(key,self.headers,raw,client)
                        if status==202:
                            event=json.loads(raw)
                            owner.events[event['id']]=event
                            break
                self.send_response(status)
                self.end_headers()
        self.server=HTTPServer(('127.0.0.1',18778),Handler)
        Thread(target=self.server.serve_forever,daemon=True).start()

    def close(self):
        self.server.shutdown()
        self.server.server_close()
        self.keys.clear()
