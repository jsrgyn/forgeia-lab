"""Etapa 165 · a plataforma como servidor MCP: equipes e fluxos pela mesma porta da API, com cliente oficial e credencial emitida pelo portal."""
import asyncio,json,time,uuid
from contextlib import asynccontextmanager
from http.client import HTTPConnection
import httpx2
from mcp.client import ClientSession
from mcp.client.streamable_http import streamable_http_client
from mcp.shared.exceptions import MCPError
import atividades,corridas,equipes,evo,ferramentas,fluxo,fluxos,formato,partidas,roster
exec(CORRIDAS)
T=formato.texto(formato.canonica(dict(versao=1,nome='dupla-'+S,titulo='Dupla '+S,entradas=[dict(nome='assunto',descricao='Assunto')],agentes=W(lambda x:[equipes.do_agente(x,roster.ahead(equipes.pool(x)[r['id']]),a) for r,a in zip(livre[:2],('um','dois'))]),tarefas=[dict(apelido='texto',nome='Escrever',descricao='Escreva sobre {assunto}',agente='um',saida=dict(itens=[dict(texto='x',confere='regra',regra='minimo_letras',valor=5)])),dict(apelido='final',nome='Rever',descricao='Reveja',agente='dois',contexto=['texto'],saida=dict(itens=[dict(texto='x',confere='regra',regra='minimo_letras',valor=5)]))])))
E=go('importar',area_=equipes.AREA,yaml=T,reusar=True)['id'];em_uso(E);M=go('modelo')['id'];nE=W(lambda x:next(e['nome'] for e in equipes.equipes(x).values() if e['id']==E))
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
    assert not value.is_error,(tool,args,value.content)
    return json.loads(value.content[0].text)['untrusted']

async def denied(session,tool,**args):
    try:r=await session.call_tool(tool,args)
    except MCPError:return
    assert r.is_error


EQ={'listar_equipes','comecar_equipe','acompanhar_equipe'};FL={'listar_fluxos','comecar_fluxo','acompanhar_fluxo'}
async def todos(s,tool):
    r=await call(s,tool);L=list(r['items'])
    while r['cursor']:r=await call(s,tool,cursor=r['cursor']);L+=r['items']
    return {i['id']:i for i in L}
async def ate_fim(s,tool,run):
    for _ in range(40):
        r=await call(s,tool,run=run)
        if r['state'] in ('Concluída','Parada','Cancelada','Recusada'):break
        await asyncio.sleep(3)   # o limite é de 90 chamadas por minuto, e cada pedido conta duas
    assert r['state']=='Concluída',r;return r
async def demo():
    ana=portal();emitidos=[]
    def issue(*extra,run=ana):i=run('issue',name='mcp-165',ttl=400,aud='forgeia-mcp',scopes=['read',*extra]);emitidos.append((run,i));return i
    try:
        async with client(issue()) as s:
            assert not {t.name for t in (await s.list_tools()).tools}&(EQ|FL)
            for t,a in (('comecar_equipe',dict(equipe=nE,key='chave-'+S,inputs=dict(assunto='x'))),('comecar_fluxo',dict(fluxo=M,key='chave-'+S)),('listar_equipes',{})):await denied(s,t,**a)
        async with client(issue('teams-run')) as s:
            assert {t.name for t in (await s.list_tools()).tools}==EQ|{'consultar'};L=await todos(s,'listar_equipes');assert [i['name'] for i in L[E]['inputs']]==['assunto']
            a=dict(equipe=nE,key='chave-'+S,inputs=dict(assunto='Férias'));r=await call(s,'comecar_equipe',**a);assert r['created'];b=await call(s,'comecar_equipe',**a);assert not b['created'] and b['run']==r['run']
            for ruim in (dict(a,inputs=dict(assunto='Outro')),dict(a,key='curta'),dict(a,key='outra-'+S,inputs={}),dict(a,key='outra-'+S,equipe='nao-existe')):await denied(s,'comecar_equipe',**ruim)
            await denied(s,'comecar_fluxo',fluxo=M,key='chave-'+S);g=await ate_fim(s,'acompanhar_equipe',r['run']);assert len(g['tasks'])==2 and all(t['output'] for t in g['tasks'])
            o=W(lambda x:x.c.execute('SELECT origem,requested_by FROM team_runs WHERE code=%s',(r['run'],)).fetchone());assert o['origem']['externo'] and o['requested_by']=='Ana';partida=r['run'];ok('Equipe: listar, começar, repetir sem duplicar, recusar e acompanhar até a entrega')
        async with client(issue('flows-run')) as s:
            assert {t.name for t in (await s.list_tools()).tools}==FL|{'consultar'};assert M not in await todos(s,'listar_fluxos');await denied(s,'comecar_fluxo',fluxo=M,key='chave-'+S,inputs=dict(pedido='x',quantidade=1,preco=80))
            go('publicar',id=M,base=1);L=await todos(s,'listar_fluxos');assert {'pedido','quantidade','preco'}<={i['name'] for i in L[M]['inputs']}
            a=dict(fluxo=M,key='chave-'+S,inputs=dict(pedido='Pelo MCP',quantidade=1,preco=80));r=await call(s,'comecar_fluxo',**a);assert r['created'] and not (await call(s,'comecar_fluxo',**a))['created'];await denied(s,'comecar_fluxo',**dict(a,inputs=dict(a['inputs'],preco=1)))
            g=await ate_fim(s,'acompanhar_fluxo',r['run']);assert g['data']['total']==80 and g['steps'];await denied(s,'acompanhar_equipe',run=partida);corrida=r['run'];ok('Fluxo: só o publicado aparece; começa uma vez, segue o caminho e mostra o resultado')
        # Outra pessoa com o mesmo escopo não vê a partida; quem não executa não emite.
        lia=portal('Lia');pode=lia()['scopes']
        if 'teams-run' in pode:
            async with client(issue('teams-run','flows-run',run=lia)) as s:await denied(s,'acompanhar_equipe',run=partida);await denied(s,'acompanhar_fluxo',run=corrida)
        auditoria=[x['action'] for x in ana()['audit']];assert 'team-run' in auditoria and 'flow-run' in auditoria
        ok('Partida de uma pessoa não aparece para outra; o começo fica na auditoria'+('' if 'teams-run' in pode else ' (Lia não pode emitir o escopo)'))
    finally:
        for run_,i in emitidos:run_('revoke',client=i['client']);post('/mcp/',{},headers(i),401)
asyncio.run(demo());print('mcp165 OK')
