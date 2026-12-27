"""Etapa 59: Central de APIs. OpenAPI fictício servido localmente → operações tipadas → ferramentas (57) →
kits distintos (leitura e escrita) → execução por agente. Prova prévia e confirmação, recusa por escopo,
idempotência, limite de taxa, SSRF (metadados, rede privada, redirecionamento), resposta excessiva,
tentativas, PKCE, GraphQL, webhook assinado, segredos fora de logs, revogação imediata e o sentido inverso
(OpenAPI da própria API v1). Roda no contêiner da API (simulação): sh tests/api59.sh"""
import json, urllib.request, uuid
from http.client import HTTPConnection
from fastapi import HTTPException
from admin import manage, Operation
from catalog import connect, dict_row
import api59, kits57, library

tag = uuid.uuid4().hex[:6]
A, K = api59.AREA, kits57.AREA


def call(area, actor, op='list', project='Aurora', **args):
    with connect() as db:
        c = db.cursor(row_factory=dict_row)
        view = manage(c, project, actor, Operation(area=area))
        if op == 'list':
            return view
        return manage(c, project, actor, Operation(area=area, op=op, args=args, expected=view['version']))


api = lambda actor, op='list', **a: call(A, actor, op, **a)
kit = lambda actor, op='list', **a: call(K, actor, op, **a)


def refused(fn, status, text=''):
    try:
        fn()
    except HTTPException as e:
        assert e.status_code == status and text in str(e.detail), (e.status_code, e.detail)
        return e.detail
    raise AssertionError('esperava recusa ' + text)


def org_id():
    with connect() as db:
        c = db.cursor(row_factory=dict_row)
        manage(c, 'Aurora', 'Ana', Operation(area=A))
        return c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id']


# 1. Cofre e conexão com o servidor fictício (rede local autorizada com motivo; só na simulação).
ref = api('Ana', 'vault_add', name='loja-' + tag)
refused(lambda: api('Lia', 'vault_add', name='x-' + tag), 403)
base = dict(name='loja-' + tag, type='REST', auth='oauth2-cliente', vault=ref['id'], base_url='http://mock', mock=True,
            private=True, private_reason='Servidor fictício local da simulação', scopes=['read', 'write'], rate=12,
            retries=2, backoff=0.05, timeout=3, cache=30, pagination=dict(type='cursor', param='cursor', next='next', items='items'))
refused(lambda: api('Ana', 'create', **dict(base, private=False)), 403, 'Rede privada')
refused(lambda: api('Ana', 'create', **dict(base, headers={'Authorization': 'Bearer abc'})), 422, 'cofre')
conn = api('Ana', 'create', **base)
assert conn['status'] == 'Rascunho' and conn['allow'][0].startswith('127.0.0.1:')
print('Cofre por referência; conexão local só com rede autorizada; credencial em cabeçalho fixo recusada')

# 2. Importar o OpenAPI servido pelo fictício → 6 operações tipadas (GET, POST, PUT, PATCH, DELETE).
conn = api('Ana', 'import', id=conn['id'])
ops = conn['operations']
assert {o['method'] for o in ops.values()} == {'GET', 'POST', 'PUT', 'PATCH', 'DELETE'} and len(ops) == 6, ops
assert ops['criarPedido']['input']['properties']['body']['required'] == ['produto', 'quantidade']
assert conn['contract']['title'] == 'Loja fictícia'
refused(lambda: api('Ana', 'activate', id=conn['id']), 403, 'Autoaprovação')
conn = api('Davi', 'activate', id=conn['id'])
assert conn['status'] == 'Ativa'
print('OpenAPI 3.1 importado: 6 operações tipadas; ativação por Davi (Ana recusada)')

# 3. Ferramentas geradas (Lia), aprovadas (Ana) e ativadas (Davi); kits distintos; personas → agentes.
tools = {t['name'].split('-')[-1]: t for t in api('Lia', 'generate', id=conn['id'], operations=['listarProdutos', 'criarPedido', 'obterProduto'])['tools']}
assert tools['listarProdutos']['risk'] == 'leitura' and tools['criarPedido']['risk'] == 'efeito externo'
for t in tools.values():
    kit('Lia', 'submit', type='tool', id=t['id']); kit('Ana', 'approve', type='tool', id=t['id']); kit('Davi', 'activate', type='tool', id=t['id'])
agents = {v['name'].split(' · ')[0]: k for k, v in kit('Ana')['agents'].items() if v['status'] == 'Ativo'}
made = {}
for label, agent, names in (('leitura', 'João', ['listarProdutos', 'obterProduto']), ('escrita', 'Rosa', ['criarPedido'])):
    p = kit('Lia', 'create', type='persona', data=dict(name=f'Compras {label} {tag}', area='Operações', role='comprador',
        tone='objetivo', responsibilities='Consultar e pedir na loja fictícia', limits='Sem pedido real', excellence='Pedido conferido',
        reviewer='Outra persona', human='Carla'))
    kit('Lia', 'submit', type='persona', id=p['id']); kit('Ana', 'approve', type='persona', id=p['id']); kit('Davi', 'activate', type='persona', id=p['id'])
    k = kit('Lia', 'create', type='kit', data=dict(name=f'Kit loja {label} {tag}', area='Operações', tools=[tools[n]['id'] for n in names]))
    kit('Lia', 'submit', type='kit', id=k['id']); kit('Ana', 'approve', type='kit', id=k['id']); kit('Davi', 'activate', type='kit', id=k['id'])
    kit('Ana', 'assign', type='kit', persona=p['id'], kit=k['id'], scope='organização', mode='conceder')
    b = kit('Ana', 'assign', type='agent', agent=agents[agent], persona=p['id'])
    made[label] = dict(persona=p, kit=k, binding=b)
joao, rosa = agents['João'], agents['Rosa']
print('Ferramenta de leitura no kit de João e de escrita no kit de Rosa (aprovação e ativação por pessoas distintas)')

try:
    # 4. Leitura por agente: paginação por cursor (3 páginas) e cache.
    before = len(api59.Mock.hits)
    r = api('Lia', 'call', id=conn['id'], agent=joao, tool=tools['listarProdutos']['id'], input={})
    assert r['status'] == 200 and len(r['data']['items']) == 5 and r['pages'] == 3, r
    hits = len(api59.Mock.hits)
    r2 = api('Lia', 'call', id=conn['id'], agent=joao, tool=tools['listarProdutos']['id'], input={})
    assert r2.get('cached') and len(api59.Mock.hits) == hits
    print('Leitura por João: 5 produtos em 3 páginas; repetição servida do cache sem nova requisição')

    # 5. Escrita: fora do kit recusada; prévia sem efeito; confirmação; repetição idempotente.
    r = api('Lia', 'call', id=conn['id'], agent=joao, tool=tools['criarPedido']['id'], input={'body': {'produto': 'p1', 'quantidade': 2}})
    assert r['status'] == 403 and 'fora do kit' in r['problem']['title'], r
    created = len(api59.Mock.created)
    order = {'body': {'produto': 'p2', 'quantidade': 1}}
    r = api('Lia', 'call', id=conn['id'], agent=rosa, tool=tools['criarPedido']['id'], input={'body': {'produto': 'p2'}})
    assert r['status'] == 422 and 'esquema' in r['problem']['title']
    pv = api('Lia', 'call', id=conn['id'], agent=rosa, tool=tools['criarPedido']['id'], input=order)
    assert pv['effect'] == 'nenhum' and pv['preview']['method'] == 'POST' and pv['preview']['headers']['Authorization'].startswith('[referência do cofre')
    assert len(api59.Mock.created) == created, 'prévia não pode criar pedido'
    r = api('Lia', 'call', id=conn['id'], agent=rosa, tool=tools['criarPedido']['id'], input=order, confirm='errado')
    assert 'confirm' in r and len(api59.Mock.created) == created
    first = api('Lia', 'call', id=conn['id'], agent=rosa, tool=tools['criarPedido']['id'], input=order, confirm=pv['confirm'])
    assert first['status'] == 201 and len(api59.Mock.created) == created + 1, first
    again = api('Lia', 'call', id=conn['id'], agent=rosa, tool=tools['criarPedido']['id'], input=order, confirm=pv['confirm'])
    assert again['status'] == 200 and again['data']['id'] == first['data']['id'] and len(api59.Mock.created) == created + 1
    print('Escrita: fora do kit e fora do esquema recusadas; prévia sem efeito; confirmação cria 1 pedido; repetição idempotente')

    # 6. Recusa por escopo: nova versão só com read (reativada por Davi).
    conn = api('Ana', 'edit', id=conn['id'], data={'scopes': ['read']})
    refused(lambda: api('Ana', 'activate', id=conn['id']), 403)
    conn = api('Davi', 'activate', id=conn['id'])
    r = api('Lia', 'call', id=conn['id'], agent=rosa, tool=tools['criarPedido']['id'], input={'body': {'produto': 'p3', 'quantidade': 1}})
    assert r['status'] == 403 and 'Escopo insuficiente' in r['problem']['title'], r
    print('Escopo: conexão v%d só com read recusa a escrita' % conn['version'])

    # 7. Limite de taxa (12/min): consultas distintas até a recusa 429 em Problem Details.
    statuses = [api('Lia', 'call', id=conn['id'], agent=joao, tool=tools['obterProduto']['id'], input={'id': f'x{i}'})['status']
                for i in range(14)]
    assert 429 in statuses, statuses
    lim = api('Lia', 'call', id=conn['id'], agent=joao, tool=tools['obterProduto']['id'], input={'id': 'p9'})
    assert lim['status'] == 429 and lim['problem']['status'] == 429 and lim['problem']['type'] == 'about:blank'
    print('Limite de taxa: 429 em Problem Details depois de', statuses.index(429), 'chamadas')

    # 8. SSRF, redirecionamento, resposta excessiva e tentativas (conexão separada, sem cache).
    for url, text in (('http://169.254.169.254/latest', 'metadados'), ('http://metadata.google.internal/', 'metadados'),
                      ('http://10.20.30.40/', 'Rede privada'), ('http://192.168.0.1:8080/', 'Rede privada'), ('http://127.0.0.1:9/', 'Rede privada')):
        refused(lambda: api('Ana', 'create', name='ssrf-' + tag, auth='nenhuma', base_url=url), 403, text)
    refused(lambda: api('Ana', 'create', name='meta-' + tag, auth='nenhuma', base_url='http://169.254.169.254/',
                        private=True, private_reason='tentativa'), 403, 'metadados')
    probe = api('Ana', 'create', **dict(base, name='sonda-' + tag, cache=0, rate=50))
    refused(lambda: api('Ana', 'test', id=probe['id'], path='/redirecionar'), 403, 'Redirecionamento fora da lista')
    refused(lambda: api('Ana', 'test', id=probe['id'], path='/grande'), 502, 'Resposta excessiva')
    api59.Mock.flaky['n'] = 0
    t = api('Ana', 'test', id=probe['id'], path='/instavel')
    assert t['status'] == 200 and t['attempts'] == 3, t
    print('SSRF: metadados (mesmo com rede autorizada), rede privada e loopback recusados; redirecionamento para metadados recusado;'
          ' resposta excessiva recusada; 503 → 3 tentativas com espera')

    # 9. OAuth 2.0 com PKCE (S256), GraphQL e webhook assinado.
    pk = api('Ana', 'create', **dict(base, name='pkce-' + tag, auth='oauth2-pkce'))
    refused(lambda: api('Ana', 'test', id=pk['id'], path='/produtos'), 409, 'PKCE')
    st = api('Ana', 'pkce_start', id=pk['id'])
    assert 'code_challenge_method=S256' in st['authorize_url'] and 'code_verifier' not in st['authorize_url']
    code = json.loads(urllib.request.urlopen(st['authorize_url'], timeout=3).read())['code']
    api('Ana', 'pkce_finish', id=pk['id'], state=st['state'], code=code)
    assert api('Ana', 'test', id=pk['id'], path='/produtos')['status'] == 200
    refused(lambda: api('Ana', 'pkce_finish', id=pk['id'], state=st['state'], code=code), 409)
    gq = api('Ana', 'create', **dict(base, name='graphql-' + tag, type='GraphQL', auth='bearer'))
    gq = api('Ana', 'import', id=gq['id'], document={'graphql': [{'name': 'produtos', 'query': 'query P($limite:Int){produtos{id nome}}',
              'variables': {'type': 'object', 'properties': {'limite': {'type': 'integer'}}}}]})
    refused(lambda: api('Ana', 'import', id=gq['id'], document={'graphql': [{'name': 'm', 'query': 'mutation { apagar }'}]}), 422, 'consultas')
    wh = api('Ana', 'create', **dict(base, name='eventos-' + tag, type='Webhook', auth='chave'))
    wh = api('Ana', 'import', id=wh['id'], document={'webhook': [{'name': 'pedidoCriado', 'path': '/eventos', 'event': 'pedido.criado',
              'payload': {'type': 'object', 'properties': {'pedido': {'type': 'string'}}, 'required': ['pedido']}}]})
    for x in (gq, wh):
        api('Davi', 'activate', id=x['id'])
    extra = api('Lia', 'generate', id=gq['id'], operations=['produtos'])['tools'] + api('Lia', 'generate', id=wh['id'], operations=['pedidoCriado'])['tools']
    for t in extra:
        kit('Lia', 'submit', type='tool', id=t['id']); kit('Ana', 'approve', type='tool', id=t['id']); kit('Davi', 'activate', type='tool', id=t['id'])
    kx = kit('Lia', 'create', type='kit', data=dict(name=f'Kit integra {tag}', area='Operações', tools=[t['id'] for t in extra]))
    kit('Lia', 'submit', type='kit', id=kx['id']); kit('Ana', 'approve', type='kit', id=kx['id']); kit('Davi', 'activate', type='kit', id=kx['id'])
    kit('Ana', 'assign', type='kit', persona=made['escrita']['persona']['id'], kit=kx['id'], scope='organização', mode='conceder')
    g = api('Lia', 'call', id=gq['id'], agent=rosa, tool=extra[0]['id'], input={'variables': {'limite': 2}})
    assert g['status'] == 200 and len(g['data']['data']['produtos']) == 2, g
    small = api('Lia', 'call', id=gq['id'], agent=rosa, tool=extra[0]['id'], input={'variables': {'limite': 1}})
    assert len(small['data']['data']['produtos']) == 1 and not small.get('cached')
    evento = {'body': {'pedido': first['data']['id']}}
    w = api('Lia', 'call', id=wh['id'], agent=rosa, tool=extra[1]['id'], input=evento)
    assert 'confirm' in w
    w = api('Lia', 'call', id=wh['id'], agent=rosa, tool=extra[1]['id'], input=evento, confirm=w['confirm'])
    assert w['status'] == 202 and api59.Mock.events[-1]['type'] == 'pedido.criado', w
    print('PKCE S256 concluído e código não reutilizável; GraphQL só consulta; webhook assinado aceito pelo receptor')

    collection = {'info': {'schema': 'https://schema.getpostman.com/json/collection/v2.1.0/collection.json'},
                  'item': [{'name': 'consultar', 'request': {'method': 'GET', 'url': {'path': ['produtos', ':id']}}}]}
    assert api('Ana', 'inspect', document=collection)['operations']['consultar'] == {'method': 'GET', 'path': '/produtos/{id}'}
    api('Ana', 'suspend', id=gq['id'], reason='Pausa de ensaio')
    refused(lambda: api('Ana', 'test', id=gq['id']), 403, 'suspensa')
    api('Ana', 'resume', id=gq['id'], reason='Retomar ensaio')
    assert api('Ana', 'test', id=gq['id'])['status'] == 200
    print('Coleção 2.1, suspensão e retomada OK')

    # 10. Segredos fora do diário (auditoria e snapshots).
    org = org_id()
    raw = library.secret(org, 'Aurora', ref['id']).hex()
    import base64
    forms = [raw, base64.b64encode(('forgeia:' + raw).encode()).decode()] + [x for x in api59.Mock.credentials if len(x) < 60]
    with connect() as db:
        c = db.cursor(row_factory=dict_row)
        manage(c, 'Aurora', 'Ana', Operation(area=A))
        text = ' '.join(r['t'] for r in c.execute("SELECT info::text t FROM admin_log WHERE area IN (%s,%s)", (A, K)))
    assert not any(f in text for f in forms), 'segredo no diário'
    print('Nenhuma credencial (derivada, Basic ou token) aparece no diário:', len(forms), 'formas conferidas')

    # 11. Revogação imediata.
    api('Ana', 'revoke', id=conn['id'], reason='Fim do ensaio')
    r = api('Lia', 'call', id=conn['id'], agent=joao, tool=tools['obterProduto']['id'], input={'id': 'p1'})
    assert r['status'] == 403 and 'revogada' in r['problem']['title'], r
    refused(lambda: api('Ana', 'test', id=conn['id']), 403, 'revogada')
    api('Ana', 'vault_revoke', id=ref['id'])
    revoked = api('Lia', 'call', id=gq['id'], agent=rosa, tool=extra[0]['id'], input={'variables': {'limite': 1}})
    assert revoked['status'] == 403 and 'cofre' in revoked['problem']['title']
    refused(lambda: api('Ana', 'test', id=probe['id'], path='/produtos'), 403, 'cofre')
    print('Revogação imediata: chamada e teste recusados; referência do cofre revogada bloqueia as demais conexões')

    # 12. Sentido inverso: OpenAPI 3.1 da API v1 com recursos enumerados e webhooks assinados; importável.
    h = HTTPConnection('web', 4173, timeout=5)
    h.request('GET', '/api/v1/openapi.json', headers={'Host': '127.0.0.1:4232', 'Origin': 'http://127.0.0.1:4232'})
    spec = json.loads(h.getresponse().read())
    kinds = [p for item in spec['paths'].values() for op in item.values() for p in op.get('parameters', []) if p['name'] == 'kind']
    assert spec['openapi'].startswith('3.1') and 'permissions' in kinds[0]['schema']['enum'] and 'publicar' in spec['webhooks']
    sig = spec['webhooks']['publicar']['post']['parameters']
    assert {'webhook-signature', 'webhook-id', 'webhook-timestamp'} == {p['name'] for p in sig}
    inspected = api('Ana', 'inspect', document=spec)['operations']
    assert any(v['path'].endswith('/resources/{kind}') for v in inspected.values()), inspected
    print('OpenAPI da API v1:', len(inspected), 'operações reimportáveis; webhooks assinados declarados')

    # 13. Outra organização não vê a conexão.
    assert all(x['id'] != conn['id'] for x in call(A, 'Bia', project='Boreal')['connections'])
    print('Boreal não vê as conexões da Aurora')
finally:
    for b in kit('Ana')['bindings']:
        if b['type'] == 'agent' and b['persona'] in {x['persona']['id'] for x in made.values()}:
            kit('Ana', 'unassign', id=b['id'])
print('Central de APIs OK', tag)
