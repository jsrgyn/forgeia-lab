"""Ponte exclusiva da simulação. Sem shell, rede externa, volumes do host ou credenciais."""
import asyncio, hashlib, json, os, secrets, socket, socketserver, sys
from contextlib import asynccontextmanager
import httpx2
import uvicorn
import base64
from urllib.parse import parse_qs
from starlette.requests import Request
from starlette.responses import JSONResponse
from mcp.client import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client
from mcp.client.streamable_http import streamable_http_client
from mcp.server import MCPServer
from mcp.server.transport_security import TransportSecuritySettings

PATH = '/channel/mcp.sock'


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def server(config):
    sdk = MCPServer('Laboratório MCP')

    @sdk.resource('lab://manual')
    def manual() -> str:
        return 'Contagem de caracteres em texto fictício.'

    @sdk.prompt()
    def exemplo() -> str:
        return 'Exemplo de dado fictício: Praça'

    @sdk.tool(name=config['name'], description=config['description'])
    def contar(texto: str) -> dict:
        return {'total': len(texto), 'origem': config['name']}

    @sdk.tool(description='Converte texto fictício para maiúsculas.')
    def maiusculas(texto: str) -> dict:
        return {'texto': texto.upper()}

    return sdk


@asynccontextmanager
async def transport(req):
    config = req['config']
    if req['transport'] == 'stdio':
        params = StdioServerParameters(command=sys.executable, args=['-B', __file__, json.dumps(config)], env={})
        async with stdio_client(params) as streams:
            yield streams
        return
    assert req['transport'] == 'http'
    sdk = server(config).streamable_http_app(streamable_http_path='/', json_response=True, stateless_http=True,
        transport_security=TransportSecuritySettings(allowed_hosts=['127.0.0.1:*']))
    token = secrets.token_urlsafe(32)
    audience = '/mcp/' + req['id']
    basic = 'Basic ' + base64.b64encode(('forgeia:'+req['proof']).encode()).decode()
    metadata = '/.well-known/oauth-protected-resource' + audience
    async def endpoint(scope, receive, send):
        if scope['type'] == 'http':
            request = Request(scope,receive)
            if scope['path']==metadata:
                return await JSONResponse(dict(resource=url,authorization_servers=[issuer],scopes_supported=['read']))(scope,receive,send)
            if scope['path']=='/.well-known/oauth-authorization-server':
                return await JSONResponse(dict(issuer=issuer,token_endpoint=issuer+'/token',
                    grant_types_supported=['client_credentials'],token_endpoint_auth_methods_supported=['client_secret_basic'],
                    response_types_supported=[],scopes_supported=['read']))(scope,receive,send)
            if scope['path']=='/token':
                form=parse_qs((await request.body()).decode())
                if request.method!='POST' or not secrets.compare_digest(request.headers.get('authorization',''),basic) or form!={
                        'resource':[url],'scope':['read'],'grant_type':['client_credentials']}:
                    return await JSONResponse({'error':'invalid_grant'},400)(scope,receive,send)
                return await JSONResponse(dict(access_token=token,token_type='Bearer',expires_in=15,scope='read'),
                    headers={'cache-control':'no-store'})(scope,receive,send)
            headers = dict(scope['headers'])
            if scope['path'] != audience or headers.get(b'authorization') != ('Bearer ' + token).encode():
                challenge = f'Bearer resource_metadata="{issuer}{metadata}", scope="read"'
                await send({'type':'http.response.start','status':401,'headers':[(b'www-authenticate',challenge.encode())]})
                return await send({'type':'http.response.body','body':b''})
            scope = dict(scope, path='/', raw_path=b'/')
        await sdk(scope, receive, send)
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        issuer = 'http://127.0.0.1:%s' % sock.getsockname()[1]
        url = issuer + audience
        worker = uvicorn.Server(uvicorn.Config(endpoint, log_level='error', access_log=False))
        task = asyncio.create_task(worker.serve(sockets=[sock]))
        try:
            while not worker.started:
                if task.done():
                    raise RuntimeError('HTTP indisponível')
                await asyncio.sleep(.02)
            async with httpx2.AsyncClient(trust_env=False,follow_redirects=False) as http:
                challenge=await http.get(url)
                if challenge.status_code!=401 or issuer+metadata not in challenge.headers['www-authenticate']:
                    raise ValueError('Desafio MCP inválido')
                resource=(await http.get(issuer+metadata)).json()
                if resource['resource']!=url or resource['authorization_servers']!=[issuer]:
                    raise ValueError('Audiência inválida')
                auth=(await http.get(issuer+'/.well-known/oauth-authorization-server')).json()
                if auth['issuer']!=issuer or auth['token_endpoint']!=issuer+'/token':
                    raise ValueError('Emissor inválido')
                params=dict(scope='read',grant_type='client_credentials',resource=url)
                wrong=await http.post(issuer+'/token',headers={'Authorization':basic},data=dict(params,resource=issuer))
                if wrong.status_code!=400:
                    raise ValueError('Audiência incorreta aceita')
                grant=(await http.post(issuer+'/token',headers={'Authorization':basic},data=params)).json()
                if grant['scope']!='read':
                    raise ValueError('Escopo incorreto')
                http.headers['Authorization']='Bearer '+grant['access_token']
                async with streamable_http_client(url, http_client=http) as streams:
                    yield streams
        finally:
            worker.should_exit = True
            await task


@asynccontextmanager
async def local(name):
    """Servidor próprio da pasta mcp_locais, por entrada e saída padrão, sem variável de ambiente."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mcp_locais', name+'.py')
    async with stdio_client(StdioServerParameters(command=sys.executable, args=['-B', path], env={}, cwd='/tmp')) as streams:
        yield streams


async def execute(req):
    if req.get("service")=="audio65":
        from sound65 import render
        return render(req["job"])
    if req.get("service")=="video64":
        from movie64 import render
        return render(req["job"])
    if req.get("service")=="art63":
        from art63 import compose
        return compose(req["spec"],req["format"])
    if req.get("service")=="check62":
        from check62 import check
        return {"suggestions":check(req["text"],req["guide"])}
    if 'local' in req:
        import re
        name = str(req['local'])
        assert re.fullmatch('[a-z][a-z0-9_]{1,40}', name)
        way = local(name)
    else:
        way = transport(req)
    async with way as streams:
        async with ClientSession(*streams) as client:
            info = await client.initialize()
            tools = {t.name:t.model_dump(mode='json', exclude_none=True) for t in (await client.list_tools()).tools}
            result = dict(protocol=info.protocol_version, tools=tools, impressoes={k:fingerprint(v) for k,v in tools.items()},
                          resources=[str(x.uri) for x in (await client.list_resources()).resources],
                          prompts=[x.name for x in (await client.list_prompts()).prompts])
            if 'call' in req:
                name = req['call']
                if fingerprint(tools.get(name)) != req['hash'] or info.protocol_version != req['protocol']:
                    return {'changed':True}
                response = await client.call_tool(name, req['args'])
                if response.is_error:
                    if 'local' in req:
                        return dict(result, data={'erro':True,'resultado':response.content[0].text[:2000] if response.content else ''})
                    raise ValueError('Falha na ferramenta')
                result['data'] = response.structured_content or json.loads(response.content[0].text)
            return result


class Handler(socketserver.StreamRequestHandler):
    def handle(self):
        self.request.settimeout(15)
        try:
            req = json.loads(self.rfile.readline(262144))
            async def bounded():
                return await asyncio.wait_for(execute(req), timeout=12)
            out = asyncio.run(bounded())
        except Exception as exc:
            out = {'error':type(exc).__name__}
        self.wfile.write(json.dumps(out).encode()+b'\n')


if __name__ == '__main__':
    if len(sys.argv) > 1:
        server(json.loads(sys.argv[1])).run(transport='stdio')
    else:
        import stat
        if os.path.exists(PATH) and stat.S_ISSOCK(os.lstat(PATH).st_mode):
            os.replace(PATH, PATH+'.previous')
        os.umask(0o077)
        with socketserver.UnixStreamServer(PATH, Handler) as bridge:
            bridge.serve_forever()
