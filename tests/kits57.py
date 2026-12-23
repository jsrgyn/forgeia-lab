"""Etapa 57: persona, skill, ferramenta e kit fictícios; aprovação distinta; recusas no servidor;
mesmas permissões efetivas na tela (manage), na API v1 e no MCP. Roda no contêiner da API (simulação)."""
import asyncio, json, uuid
from http.client import HTTPConnection
from contextlib import asynccontextmanager
from fastapi import HTTPException
import httpx2
from mcp.client import ClientSession
from mcp.client.streamable_http import streamable_http_client
from admin import manage, Operation
from catalog import connect, dict_row
import kits57 as k, roster

tag = uuid.uuid4().hex[:6]
A = k.AREA


def send(actor, op='list', project='Aurora', **args):
    with connect() as db:
        c = db.cursor(row_factory=dict_row)
        view = manage(c, project, actor, Operation(area=A))
        if op == 'list':
            return view
        return manage(c, project, actor, Operation(area=A, op=op, args=args, expected=view['version']))


def refused(fn, status=403, text=''):
    try:
        fn()
    except HTTPException as e:
        assert e.status_code == status and text in str(e.detail), (e.status_code, e.detail)
        return e.detail
    raise AssertionError('esperava recusa ' + text)


def authorize(project, agent, tool):
    with connect() as db:
        c = db.cursor(row_factory=dict_row)
        manage(c, project, 'Ana' if project == 'Aurora' else 'Bia', Operation(area=A))
        org = c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id']
        return k.authorize(c, org, project, agent, tool)


view = send('Ana')
assert view['enabled'], 'Módulo deve vir ativado na simulação'
if not view['migration'] or view['migration']['state'] != 'aplicada':
    send('Ana', 'migrate')
view = send('Ana')
areas = {x['name'] for x in view['items']['area'] if x['status'] == 'Ativo'}
assert {'Programação', 'Design', 'Marketing', 'Social & Conteúdo', 'Vendas', 'Dados', 'Finanças', 'Operações',
        'Jurídico', 'Direção'} <= areas
# A migração cria as 10 personas do catálogo em rascunho; a partir da 68 os kits por área as ativam pelo fluxo normal.
catalog = [x for x in view['items']['persona'] if x.get('origin') == 'c4-57']
assert len(catalog) >= 10 and all(x['status'] != 'Revogado' for x in catalog), [(x['name'], x['status']) for x in catalog]
print('Migração: 10 áreas e personas do catálogo (criadas em rascunho; ativas conforme os kits por área)')

# Persona, skill e ferramentas por Lia (autora); aprovação por Ana; ativação por Davi.
persona = send('Lia', 'create', type='persona', data=dict(name='Rui ' + tag, area='Marketing', role='estrategista de marketing',
    tone='cordial', responsibilities='Planejar campanhas fictícias', limits='Sem publicação externa',
    excellence='Peça revisada e aprovada', reviewer='Persona Bia de Social & Conteúdo', human='Ana'))
skill = send('Lia', 'create', type='skill', data=dict(name='titulos-' + tag, area='Marketing',
    instructions='Gerar três títulos curtos para o briefing informado.', inputs=['briefing'], outputs=['titulos'],
    examples=[dict(input='lançamento', output='Título 1: lançamento fictício')], tests=[dict(input='lançamento', expect='Título 1')]))
schema_in = {'type': 'object', 'properties': {'texto': {'type': 'string'}}, 'required': ['texto']}
schema_out = {'type': 'object', 'properties': {'resultado': {'type': 'string'}}}
tool_r = send('Lia', 'create', type='tool', data=dict(name='ler-briefing-' + tag, risk='leitura', executor='interno',
    input=schema_in, output=schema_out, scopes=['read'], limits=dict(calls_per_minute=30, timeout_s=10),
    cost='sem custo', origin='ForgeIA (etapa 57)', license='interna'))
tool_w = send('Lia', 'create', type='tool', data=dict(name='salvar-rascunho-' + tag, risk='escrita local', executor='interno',
    input=schema_in, output=schema_out, scopes=['write'], limits=dict(calls_per_minute=10, timeout_s=10),
    cost='sem custo', origin='ForgeIA (etapa 57)', license='interna'))
refused(lambda: send('Lia', 'create', type='tool', data=dict(name='x' + tag, risk='perigoso', executor='interno',
    input=schema_in, output=schema_out, limits=dict(calls_per_minute=1, timeout_s=1), cost='0', origin='x', license='x')), 422)
refused(lambda: send('Lia', 'create', type='skill', data=dict(name='sem-teste-' + tag, area='Marketing',
    instructions='Instrução sem teste declarado.', tests=[])), 422, 'teste')
for t, x in [('persona', persona), ('skill', skill), ('tool', tool_r), ('tool', tool_w)]:
    send('Lia', 'submit', type=t, id=x['id'])
    refused(lambda: send('Lia', 'approve', type=t, id=x['id']), 403, 'Autoaprovação')
    send('Ana', 'approve', type=t, id=x['id'])
    refused(lambda: send('Lia', 'activate', type=t, id=x['id']), 403)
    send('Davi', 'activate', type=t, id=x['id'])
kit = send('Lia', 'create', type='kit', data=dict(name='Kit Marketing ' + tag, area='Marketing', skills=[skill['id']], tools=[tool_r['id']]))
kit2 = send('Lia', 'create', type='kit', data=dict(name='Kit escrita ' + tag, area='Marketing', tools=[tool_w['id']]))
for x in (kit, kit2):
    send('Lia', 'submit', type='kit', id=x['id'])
    send('Ana', 'approve', type='kit', id=x['id'])
    send('Davi', 'activate', type='kit', id=x['id'])
# Autoaprovação também recusada para quem tem a permissão.
own = send('Ana', 'create', type='kit', data=dict(name='Kit próprio ' + tag, area='Marketing', tools=[tool_r['id']]))
send('Ana', 'submit', type='kit', id=own['id'])
refused(lambda: send('Ana', 'approve', type='kit', id=own['id']), 403, 'Autoaprovação')
print('Ciclo de vida com autora Lia, aprovadora Ana e ativador Davi; autoaprovação recusada')

agents = {v['name']: key for key, v in send('Ana')['agents'].items()}
maria = agents['Maria']
refused(lambda: send('Lia', 'assign', type='agent', agent=maria, persona=persona['id']), 403)
send('Ana', 'assign', type='agent', agent=maria, persona=persona['id'])
send('Ana', 'assign', type='kit', persona=persona['id'], kit=kit['id'], scope='organização', mode='conceder')
eff = send('Ana')['effective'][maria]
assert eff['persona'] == persona['id'] and eff['tools'] == [tool_r['id']] and skill['id'] in eff['skills'], eff
assert authorize('Aurora', maria, tool_r['id'])['tool']['id'] == tool_r['id']
refused(lambda: authorize('Aurora', maria, tool_w['id']), 403, 'fora do kit')
sim = send('Ana', 'simulate', agent=maria, tool=tool_r['id'], input={'texto': 'briefing'})
assert sim['permitted'] and sim['effect'] == 'nenhum' and sim['output'] == {'resultado': 'exemplo'}
refused(lambda: send('Ana', 'simulate', agent=maria, tool=tool_r['id'], input={'outro': 1}), 422, 'esquema')
refused(lambda: send('Ana', 'simulate', agent=maria, tool=tool_w['id'], input={'texto': 'x'}), 403, 'fora do kit')
print('Permissões efetivas, simulação sem efeito e recusa de ferramenta fora do kit')

# Sobreposição determinística: negação no setor do agente vence a concessão da organização.
deny = send('Ana', 'assign', type='kit', persona=persona['id'], kit=kit['id'], scope='setor', sector='Produto', mode='negar')
assert send('Ana')['effective'][maria]['tools'] == []
send('Ana', 'unassign', id=deny['id'])
assert send('Ana')['effective'][maria]['tools'] == [tool_r['id']]

send('Ana', 'suspend', type='kit', id=kit['id'], reason='Ensaio de suspensão')
refused(lambda: authorize('Aurora', maria, tool_r['id']), 403, 'Kit suspenso')
send('Ana', 'resume', type='kit', id=kit['id'])
assert authorize('Aurora', maria, tool_r['id'])

boreal = next(key for key, v in send('Bia', project='Boreal')['agents'].items() if v['name'] == 'Maria')
assert boreal != maria
refused(lambda: authorize('Aurora', boreal, tool_r['id']), 403, 'fora desta organização')
refused(lambda: send('Bia', 'simulate', project='Boreal', agent=boreal, tool=tool_r['id'], input={'texto': 'x'}), 403, 'fora desta organização')
refused(lambda: send('Bia', 'assign', project='Boreal', type='kit', persona=persona['id'], kit=kit['id'], scope='organização', mode='conceder'), 409)
print('Sobreposição por setor, kit suspenso e outra organização recusados')

send('Lia', 'edit', type='skill', id=skill['id'], data=dict(instructions='Gerar cinco títulos curtos para o briefing informado.'))
cmp = send('Ana', 'compare', id=skill['id'], a=1, b=2)
assert [x['field'] for x in cmp['changes']] == ['instructions', 'version'], cmp
eff = send('Ana')['effective'][maria]
assert skill['id'] not in eff['skills'], 'Nova versão volta a rascunho e sai das permissões até nova aprovação'
print('Nova versão em rascunho e comparação de versões')

# Mesmas permissões efetivas na API v1 e no MCP.
origin = 'http://127.0.0.1:4232'
base = {'Host': '127.0.0.1:4232', 'Origin': origin, 'Content-Type': 'application/json', 'X-Lab': '1'}


def http(method, path, data=None, h=base):
    conn = HTTPConnection('web', 4173, timeout=12)
    try:
        conn.request(method, path, None if data is None else json.dumps(data).encode(), h)
        r = conn.getresponse()
        raw = r.read()
        return r.status, (json.loads(raw) if raw else {}), r.getheader('set-cookie', '').split(';')[0]
    finally:
        conn.close()


_, auth, cookie = http('POST', '/api/session/Ana', {})
H = {**base, 'Cookie': cookie, 'X-CSRF': auth['csrf']}


def clients(op='list', **args):
    v = http('POST', '/api/admin/Aurora', dict(area='Clientes da API', op='list', args={}, expected=0), H)[1]['version']
    return http('POST', '/api/admin/Aurora', dict(area='Clientes da API', op=op, args=args, expected=v), H)[1]


screen = sorted(eff['tool_names'])
api_grant = clients('issue', name='kits57-api', ttl=120, aud='forgeia-v1', scopes=['read'])
mcp_grant = clients('issue', name='kits57-mcp', ttl=120, aud='forgeia-mcp', scopes=['read'])
try:
    status, body, _ = http('GET', '/api/v1/Aurora/resources/permissions?q=Maria&limit=50',
                           h={'Host': base['Host'], 'Origin': origin, 'Authorization': 'Bearer ' + api_grant['bearer']})
    assert status == 200, (status, body)
    api = sorted(x['label'].split(' · ', 1)[1] for x in body['items'])

    @asynccontextmanager
    async def mcp_client():
        h = {'Host': base['Host'], 'Authorization': 'Bearer ' + mcp_grant['bearer'], 'Origin': origin}
        async with httpx2.AsyncClient(headers=h, trust_env=False) as hc:
            async with streamable_http_client('http://web:4173/mcp/', http_client=hc) as streams:
                async with ClientSession(*streams) as s:
                    await s.initialize()
                    yield s

    async def via_mcp():
        async with mcp_client() as s:
            items, cursor = [], ''
            while True:
                r = await s.call_tool('consultar', {'view': 'permissoes', 'cursor': cursor, 'limit': 40})
                data = json.loads(r.content[0].text)['untrusted']
                items += data['items']
                cursor = data['cursor']
                if not cursor:
                    return sorted(x['label'].split(' · ', 1)[1] for x in items if x['label'].startswith('Maria · '))
    mcp = asyncio.run(via_mcp())
    assert screen == api == mcp == ['ler-briefing-' + tag], (screen, api, mcp)
    print('Mesmas permissões efetivas na tela, API v1 e MCP:', screen)
finally:
    for g in (api_grant, mcp_grant):
        clients('revoke', client=g['client'])
# Limpeza lógica: remove só a atribuição agente→persona; o kit da persona fica para tests/tela57.mjs.
for b in send('Ana')['bindings']:
    if b['type'] == 'agent' and b.get('persona') == persona['id']:
        send('Ana', 'unassign', id=b['id'])
print('Personas, skills, ferramentas e kits OK', tag)
