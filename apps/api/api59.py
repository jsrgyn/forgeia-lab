"""Central de APIs de terceiros (etapa 59).

N conexões REST, GraphQL e webhook parametrizáveis sem código. Autenticação só por referência ao cofre
(library.secret deriva a credencial por HMAC; nada é gravado em claro). Importa OpenAPI 3.x e coleções
Postman 2.1 e gera operações tipadas, que viram ferramentas da etapa 57 (executor "API (59)").
Proteções: lista de destinos, bloqueio de metadados, rede privada só com autorização registrada (loopback só
na simulação), redirecionamento conferido, resposta limitada, segredos fora de logs, erros em Problem Details
(RFC 9457). Um servidor fictício local (loja) atende a simulação; nenhum serviço externo é chamado.
"""
import base64, hashlib, ipaddress, json, os, re, secrets, socket, threading, time
from collections import deque
from http.client import HTTPConnection, HTTPSConnection
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, urlencode, parse_qs, quote
from uuid import uuid4
from fastapi import HTTPException
from jsonschema import Draft202012Validator
from jsonschema.exceptions import ValidationError
from catalog import require, digest
import access, library, kits57

AREA = 'Central de APIs'
ENV = os.getenv('FORGEIA_ENV')
METHODS = ('get', 'post', 'put', 'patch', 'delete')
KINDS = ('REST', 'GraphQL', 'Webhook')
AUTH = ('nenhuma', 'chave', 'bearer', 'basic', 'oauth2-cliente', 'oauth2-pkce', 'mtls')
STATES = ('Rascunho', 'Ativa', 'Suspensa', 'Revogada')
METADATA = {'169.254.169.254', 'fd00:ec2::254', '100.100.100.200', 'metadata.google.internal', 'metadata'}
MAX_BYTES = 256 * 1024
MAX_OPERATIONS = 50
SENSITIVE = re.compile(r'(?i)^(authorization|cookie|set-cookie|proxy-authorization|x-api-key|api-key)$')
ADAPTERS = {
    'Chave em cabeçalho': 'Implementado com contrato local (servidor fictício)',
    'Bearer': 'Implementado com contrato local (servidor fictício)',
    'Basic': 'Implementado com contrato local (servidor fictício)',
    'OAuth 2.0 credenciais de cliente': 'Implementado com contrato local (servidor fictício)',
    'OAuth 2.0 com PKCE (S256)': 'Implementado com contrato local (servidor fictício)',
    'mTLS': 'Não suportado neste laboratório: exige autoridade certificadora local e certificado de cliente',
    'OpenAPI 3.0 e 3.1': 'Importação implementada (JSON)',
    'Coleção Postman 2.1': 'Importação implementada (JSON)',
    'GraphQL': 'Operação POST com consulta fixa por ferramenta; sem introspecção',
    'Webhook de saída': 'Reaproveita a etapa 41 (assinatura HMAC Standard Webhooks)',
    'Serviço real de terceiros': 'Não verificado: sem conta externa autorizada'}

_rate, _cache, _tokens, _pkce = {}, {}, {}, {}
_lock = threading.Lock()


def problem(status, title, detail='', kind='about:blank'):
    return dict(type=kind, title=title, status=status, detail=str(detail)[:300])


def refuse(status, title, detail=''):
    raise HTTPException(status, title + (': ' + detail if detail else ''))


# ---------- servidor fictício local (somente simulação) ----------

class Mock:
    server = None
    created = {}
    hits = deque(maxlen=500)
    flaky = {'n': 0}
    credentials = set()
    keys = set()
    events = []
    codes = {}

    @classmethod
    def base(cls):
        require(ENV == 'simulation', 403, 'Servidor fictício só existe na simulação')
        with _lock:
            if not cls.server:
                cls.server = ThreadingHTTPServer(('127.0.0.1', 0), Shop)
                threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        return f'http://127.0.0.1:{cls.server.server_port}'


def shop_openapi():
    item = {'type': 'object', 'properties': {'id': {'type': 'string'}, 'nome': {'type': 'string'}, 'preco': {'type': 'number'}}}
    order = {'type': 'object', 'properties': {'produto': {'type': 'string'}, 'quantidade': {'type': 'integer', 'minimum': 1}},
             'required': ['produto', 'quantidade']}
    pid = [{'name': 'id', 'in': 'path', 'required': True, 'schema': {'type': 'string'}}]
    return {'openapi': '3.1.0', 'info': {'title': 'Loja fictícia', 'version': '1.2.0'},
            'components': {'schemas': {'Produto': item, 'Pedido': order},
                           'securitySchemes': {'oauth': {'type': 'oauth2', 'flows': {'clientCredentials': {
                               'tokenUrl': '/token', 'scopes': {'read': 'ler', 'write': 'escrever'}}}}}},
            'paths': {
                '/produtos': {'get': {'operationId': 'listarProdutos', 'parameters': [
                    {'name': 'limite', 'in': 'query', 'schema': {'type': 'integer', 'maximum': 10}}],
                    'responses': {'200': {'description': 'Página', 'content': {'application/json': {'schema': {
                        'type': 'object', 'properties': {'items': {'type': 'array', 'items': {'$ref': '#/components/schemas/Produto'}},
                                                         'next': {'type': ['string', 'null']}}}}}}}}},
                '/produtos/{id}': {'get': {'operationId': 'obterProduto', 'parameters': pid,
                    'responses': {'200': {'description': 'Produto', 'content': {'application/json': {'schema': {'$ref': '#/components/schemas/Produto'}}}}}}},
                '/pedidos': {'post': {'operationId': 'criarPedido', 'requestBody': {'required': True, 'content': {
                    'application/json': {'schema': {'$ref': '#/components/schemas/Pedido'}}}},
                    'responses': {'201': {'description': 'Criado'}}}},
                '/pedidos/{id}': {
                    'put': {'operationId': 'substituirPedido', 'parameters': pid, 'requestBody': {'content': {
                        'application/json': {'schema': {'$ref': '#/components/schemas/Pedido'}}}}, 'responses': {'200': {'description': 'OK'}}},
                    'patch': {'operationId': 'ajustarPedido', 'parameters': pid, 'requestBody': {'content': {
                        'application/json': {'schema': {'type': 'object', 'properties': {'quantidade': {'type': 'integer'}}}}}},
                        'responses': {'200': {'description': 'OK'}}},
                    'delete': {'operationId': 'cancelarPedido', 'parameters': pid, 'responses': {'204': {'description': 'OK'}}}}}}


class Shop(BaseHTTPRequestHandler):
    """Loja fictícia: produtos paginados, pedidos idempotentes, OAuth 2.0 e casos de ataque."""
    def log_message(self, *_):
        pass

    def send(self, status, obj=None, kind='application/json', extra=None):
        data = b'' if obj is None else (obj if isinstance(obj, bytes) else json.dumps(obj).encode())
        self.send_response(status)
        self.send_header('Content-Type', kind)
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def authorized(self):
        h = self.headers.get('Authorization', '')
        key = self.headers.get('X-API-Key', '')
        return (h.startswith('Bearer ') and h[7:] in Mock.credentials) or key in Mock.credentials or \
            (h.startswith('Basic ') and h[6:] in Mock.credentials)

    def body(self):
        n = int(self.headers.get('Content-Length') or 0)
        return self.rfile.read(min(n, 65536))

    def route(self, method):
        url = urlsplit(self.path)
        q = parse_qs(url.query)
        Mock.hits.append((method, url.path))
        if url.path == '/openapi.json':
            return self.send(200, shop_openapi())
        if url.path == '/authorize':
            if q.get('code_challenge_method') != ['S256'] or not q.get('code_challenge'):
                return self.send(400, problem(400, 'PKCE exige S256'), 'application/problem+json')
            code = secrets.token_urlsafe(16)
            Mock.codes[code] = q['code_challenge'][0]
            return self.send(200, {'code': code, 'state': q.get('state', [''])[0]})
        if url.path == '/token' and method == 'POST':
            form = parse_qs(self.body().decode())
            grant = form.get('grant_type', [''])[0]
            if grant == 'client_credentials' and self.headers.get('Authorization', '')[6:] in Mock.credentials:
                token = secrets.token_urlsafe(24)
            elif grant == 'authorization_code':
                challenge = Mock.codes.pop(form.get('code', [''])[0], None)
                verifier = form.get('code_verifier', [''])[0].encode()
                calc = base64.urlsafe_b64encode(hashlib.sha256(verifier).digest()).rstrip(b'=').decode()
                if not challenge or calc != challenge:
                    return self.send(400, problem(400, 'Verificador PKCE inválido'), 'application/problem+json')
                token = secrets.token_urlsafe(24)
            else:
                return self.send(401, problem(401, 'Cliente não autenticado'), 'application/problem+json')
            Mock.credentials.add(token)
            return self.send(200, {'access_token': token, 'token_type': 'Bearer', 'expires_in': 60})
        if url.path == '/graphql' and method == 'POST':
            if not self.authorized():
                return self.send(401, problem(401, 'Credencial inválida'), 'application/problem+json')
            q = json.loads(self.body() or b'{}')
            if not str(q.get('query', '')).lstrip().startswith('query'):
                return self.send(400, {'errors': [{'message': 'Somente consultas'}]})
            limit = int((q.get('variables') or {}).get('limite', 5))
            return self.send(200, {'data': {'produtos': [{'id': f'p{i}', 'nome': f'Produto fictício {i}'} for i in range(1, min(limit, 5) + 1)]}})
        if url.path == '/eventos' and method == 'POST':
            raw = self.body()
            ident, stamp = self.headers.get('webhook-id', ''), self.headers.get('webhook-timestamp', '')
            sig = self.headers.get('webhook-signature', '')
            import hmac as _h
            ok = any(_h.compare_digest(sig, 'v1,' + base64.b64encode(_h.digest(k, (ident + '.' + stamp + '.').encode() + raw, 'sha256')).decode())
                     for k in Mock.keys)
            if not ok or abs(time.time() - int(stamp or 0)) > 300:
                return self.send(401, problem(401, 'Assinatura inválida'), 'application/problem+json')
            Mock.events.append(json.loads(raw))
            return self.send(202, {'recebido': ident})
        if url.path == '/redirecionar':
            return self.send(302, None, extra={'Location': 'http://169.254.169.254/latest/meta-data/'})
        if not self.authorized():
            return self.send(401, problem(401, 'Credencial inválida'), 'application/problem+json')
        if url.path == '/grande':
            return self.send(200, b'x' * (MAX_BYTES + 1024), 'text/plain')
        if url.path == '/instavel':
            Mock.flaky['n'] += 1
            if Mock.flaky['n'] % 3:
                return self.send(503, problem(503, 'Indisponível temporariamente'), 'application/problem+json')
            return self.send(200, {'ok': True, 'tentativas': 3})
        products = [{'id': f'p{i}', 'nome': f'Produto fictício {i}', 'preco': 10.0 * i} for i in range(1, 6)]
        if url.path == '/produtos' and method == 'GET':
            start = int(q.get('cursor', ['0'])[0] or 0)
            size = min(int(q.get('limite', ['2'])[0] or 2), 10)
            nxt = str(start + size) if start + size < len(products) else None
            return self.send(200, {'items': products[start:start + size], 'next': nxt})
        m = re.fullmatch(r'/produtos/(p\d)', url.path)
        if m and method == 'GET':
            found = [p for p in products if p['id'] == m[1]]
            return self.send(200, found[0]) if found else self.send(404, problem(404, 'Produto inexistente'), 'application/problem+json')
        if url.path == '/pedidos' and method == 'POST':
            key = self.headers.get('Idempotency-Key')
            data = json.loads(self.body() or b'{}')
            if key and key in Mock.created:
                return self.send(200, Mock.created[key])
            order = dict(id='o' + secrets.token_hex(4), **data, situacao='criado')
            Mock.created[key or order['id']] = order
            return self.send(201, order)
        m = re.fullmatch(r'/pedidos/(o[0-9a-f]+)', url.path)
        if m and method in ('PUT', 'PATCH', 'DELETE'):
            order = next((o for o in Mock.created.values() if o['id'] == m[1]), None)
            if not order:
                return self.send(404, problem(404, 'Pedido inexistente'), 'application/problem+json')
            if method == 'DELETE':
                order['situacao'] = 'cancelado'
                return self.send(204)
            order.update(json.loads(self.body() or b'{}'))
            return self.send(200, order)
        return self.send(404, problem(404, 'Rota inexistente'), 'application/problem+json')

    def do_GET(self):
        self.route('GET')

    def do_POST(self):
        self.route('POST')

    def do_PUT(self):
        self.route('PUT')

    def do_PATCH(self):
        self.route('PATCH')

    def do_DELETE(self):
        self.route('DELETE')


# ---------- proteção de destino ----------

def guard(conn, url):
    """Valida URL contra a lista da conexão e a política de rede. Retorna (host, porta, ip, https)."""
    u = urlsplit(url)
    require(u.scheme in ('http', 'https'), 403, 'Esquema não permitido')
    require(not u.username and not u.password, 403, 'Credencial na URL não é permitida')
    host = (u.hostname or '').lower()
    port = u.port or (443 if u.scheme == 'https' else 80)
    require(host, 403, 'Destino inválido')
    require(host not in METADATA, 403, 'Endereço de metadados bloqueado')
    require(f'{host}:{port}' in conn['allow'], 403, 'Destino fora da lista permitida')
    try:
        ips = {x[4][0] for x in socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)}
    except OSError:
        refuse(502, 'Destino não resolvido')
    for raw in ips:
        ip = ipaddress.ip_address(raw.split('%')[0])
        ip = getattr(ip, 'ipv4_mapped', None) or ip
        require(str(ip) not in METADATA and not ip.is_link_local, 403, 'Endereço de metadados bloqueado')
        if ip.is_loopback:
            require(conn.get('private') and ENV == 'simulation', 403, 'Rede privada não autorizada')
        elif not ip.is_global or ip.is_reserved or ip.is_multicast:
            require(conn.get('private'), 403, 'Rede privada não autorizada')
    return host, port, sorted(ips)[0], u.scheme == 'https'


def live(conn):
    """Conexão com o servidor fictício: endereço resolvido no processo atual (cada processo tem o seu)."""
    if not conn.get('mock'):
        return conn
    base = Mock.base()
    return dict(conn, base_url=base, allow=allow_list(base, []), token_url=base + '/token')


def allow_list(base, extra):
    hosts = []
    for url in [base] + list(extra or []):
        u = urlsplit(url)
        require(u.scheme in ('http', 'https') and u.hostname, 422, 'URL inválida na lista')
        hosts.append(f'{u.hostname.lower()}:{u.port or (443 if u.scheme == "https" else 80)}')
    return sorted(set(hosts))


# ---------- credenciais pelo cofre ----------

def credential(c, org, project, s, conn):
    """Cabeçalho de autenticação montado na hora a partir do cofre. Nunca é gravado nem devolvido."""
    import gov116
    gov116.stop(c, project, vendor=conn['name'])
    auth = conn['auth']
    if auth == 'nenhuma':
        return {}
    ref = s['vault'].get(conn.get('vault'))
    require(ref and ref['status'] == 'Ativa', 403, 'Referência do cofre revogada ou inexistente')
    raw = library.secret(org, project, ref['id']).hex()
    if ENV == 'simulation' and conn.get('mock'):
        Mock.keys.add(bytes.fromhex(raw))
        Mock.credentials.add(raw)
        Mock.credentials.add(base64.b64encode(('forgeia:' + raw).encode()).decode())
    if conn['type'] == 'Webhook':
        return {'_signing_key': raw}
    if auth == 'chave':
        return {'X-API-Key': raw}
    if auth == 'bearer':
        return {'Authorization': 'Bearer ' + raw}
    if auth == 'basic':
        return {'Authorization': 'Basic ' + base64.b64encode(('forgeia:' + raw).encode()).decode()}
    if auth == 'mtls':
        refuse(501, 'mTLS não suportado neste laboratório')
    key = (conn['id'], conn['version'])
    token = _tokens.get(key)
    if token and token[1] > time.time():
        return {'Authorization': 'Bearer ' + token[0]}
    require(auth == 'oauth2-cliente', 409, 'Conclua a autorização PKCE antes de chamar')
    basic = base64.b64encode(('forgeia:' + raw).encode()).decode()
    r = send(conn, 'POST', conn['token_url'], 'grant_type=client_credentials',
             {'Authorization': 'Basic ' + basic, 'Content-Type': 'application/x-www-form-urlencoded'}, retries=0)
    require(r['status'] == 200 and isinstance(r['data'], dict) and r['data'].get('access_token'), 502, 'Token recusado')
    _tokens[key] = (r['data']['access_token'], time.time() + min(int(r['data'].get('expires_in', 60)), 3600) - 5)
    return {'Authorization': 'Bearer ' + r['data']['access_token']}


# ---------- transporte ----------

def send(conn, method, url, body=None, headers=None, retries=None, depth=0):
    host, port, ip, https = guard(conn, url)
    require(conn.get('mock') and ENV == 'simulation' and
            urlsplit(url).netloc == urlsplit(Mock.base()).netloc and not https,
            403, 'Somente o servidor fictício local está habilitado')
    u = urlsplit(url)
    path = (u.path or '/') + ('?' + u.query if u.query else '')
    h = {'Host': f'{host}:{port}', 'User-Agent': 'ForgeIA-lab/59', 'Accept': 'application/json, application/problem+json'}
    h.update({k: v for k, v in conn.get('headers', {}).items()})
    h.update(headers or {})
    retries = conn['retries'] if retries is None else retries
    idempotent = method in ('GET', 'PUT', 'DELETE', 'HEAD') or 'Idempotency-Key' in h
    attempt = 0
    while True:
        attempt += 1
        start = time.monotonic()
        try:
            # Conecta ao IP já validado (sem nova resolução de DNS).
            klass = HTTPSConnection if https else HTTPConnection
            cx = klass(host if https else ip, port, timeout=conn['timeout'])
            cx.request(method, path, body.encode() if isinstance(body, str) else body, h)
            r = cx.getresponse()
            raw = r.read(MAX_BYTES + 1)
            status, ctype, location = r.status, r.getheader('Content-Type', ''), r.getheader('Location')
            cx.close()
        except (OSError, TimeoutError) as e:
            status, raw, ctype, location = 599, str(type(e).__name__).encode(), 'text/plain', None
        ms = int((time.monotonic() - start) * 1000)
        if len(raw) > MAX_BYTES:
            refuse(502, 'Resposta excessiva', f'acima de {MAX_BYTES // 1024} KiB')
        if 300 <= status < 400 and location:
            target = location if location.startswith('http') else f'{u.scheme}://{host}:{port}{location}'
            try:
                guard(conn, target)
            except HTTPException as e:
                refuse(403, 'Redirecionamento fora da lista', e.detail)
            require(depth < 3, 508, 'Redirecionamentos demais')
            return send(conn, method, target, body, headers, retries, depth + 1)
        if (status >= 500 or status == 599) and idempotent and attempt <= retries:
            time.sleep(min(conn['backoff'] * 2 ** (attempt - 1), 2))
            continue
        try:
            data = json.loads(raw) if raw and 'json' in ctype else (raw.decode('utf-8', 'replace')[:300] if raw else None)
        except ValueError:
            data = raw.decode('utf-8', 'replace')[:300]
        out = dict(status=status, data=data, ms=ms, attempts=attempt)
        if status >= 400:
            out['problem'] = {k: data.get(k) for k in ('type', 'title', 'status', 'detail') if k in data} \
                if isinstance(data, dict) and 'problem' in ctype else problem(status, 'Erro do destino', data if isinstance(data, str) else '')
            out['problem'].setdefault('status', status)
            out['problem'].setdefault('type', 'about:blank')
        return out


def throttle(conn):
    with _lock:
        q = _rate.setdefault(conn['id'], deque())
        now = time.time()
        while q and q[0] <= now - 60:
            q.popleft()
        if len(q) >= conn['rate']:
            refuse(429, 'Limite de taxa da conexão', f'{conn["rate"]} por minuto')
        q.append(now)


# ---------- importação ----------

def resolve(doc, schema, depth=0):
    if not isinstance(schema, dict):
        return {}
    if '$ref' in schema:
        ref = schema['$ref']
        require(ref.startswith('#/components/schemas/') and depth < 8, 422, 'Referência externa não suportada')
        return resolve(doc, doc.get('components', {}).get('schemas', {}).get(ref.split('/')[-1], {}), depth + 1)
    out = {}
    for k, v in schema.items():
        if k in ('properties', 'patternProperties') and isinstance(v, dict):
            out[k] = {p: resolve(doc, s, depth + 1) for p, s in v.items()}
        elif k in ('items', 'additionalProperties') and isinstance(v, dict):
            out[k] = resolve(doc, v, depth + 1)
        elif k in ('allOf', 'anyOf', 'oneOf') and isinstance(v, list):
            out[k] = [resolve(doc, s, depth + 1) for s in v]
        elif k == 'nullable':
            continue
        else:
            out[k] = v
    return out


def objectify(schema):
    schema = schema or {}
    return schema if schema.get('type') == 'object' else {'type': 'object', 'properties': {'dados': schema}}


def openapi(doc):
    version = str(doc.get('openapi', ''))
    require(re.fullmatch(r'3\.[01]\.\d+', version), 422, 'Somente OpenAPI 3.0 ou 3.1')
    require(isinstance(doc.get('paths'), dict), 422, 'OpenAPI sem paths')
    ops = {}
    for path, item in doc['paths'].items():
        require(isinstance(path, str) and path.startswith('/') and len(path) <= 200, 422, 'Caminho inválido')
        common = item.get('parameters', []) if isinstance(item, dict) else []
        for method in METHODS:
            op = item.get(method) if isinstance(item, dict) else None
            if not isinstance(op, dict):
                continue
            name = op.get('operationId') or (method + re.sub(r'[^A-Za-z0-9]+', '_', path)).strip('_')
            require(re.fullmatch(r'[A-Za-z][A-Za-z0-9_.-]{0,63}', name) and name not in ops, 422, 'operationId inválido ou repetido')
            props, required, params = {}, [], []
            for p in common + op.get('parameters', []):
                p = resolve(doc, p) if '$ref' in p else p
                require(p.get('in') in ('path', 'query', 'header') and p.get('name'), 422, 'Parâmetro inválido')
                if p['in'] == 'header' and SENSITIVE.match(p['name']):
                    continue
                props[p['name']] = resolve(doc, p.get('schema') or {'type': 'string'})
                params.append(dict(name=p['name'], where=p['in']))
                if p.get('required') or p['in'] == 'path':
                    required.append(p['name'])
            body = ((op.get('requestBody') or {}).get('content') or {}).get('application/json', {}).get('schema')
            if body:
                props['body'] = resolve(doc, body)
                if (op.get('requestBody') or {}).get('required'):
                    required.append('body')
            ok = next((r for s, r in sorted((op.get('responses') or {}).items()) if str(s).startswith('2')), {})
            out = ((ok or {}).get('content') or {}).get('application/json', {}).get('schema')
            schema_in = {'type': 'object', 'properties': props, 'required': required, 'additionalProperties': False}
            kits57.validate_schema(schema_in)
            kits57.validate_schema(objectify(resolve(doc, out)))
            ops[name] = dict(method=method.upper(), path=path, params=params, input=schema_in,
                             output=objectify(resolve(doc, out)), summary=str(op.get('summary', ''))[:120])
    require(0 < len(ops) <= MAX_OPERATIONS, 422, f'Entre 1 e {MAX_OPERATIONS} operações')
    return ops


def graphql(doc):
    ops = {}
    for x in doc.get('graphql') or []:
        name, query = x.get('name'), x.get('query')
        require(isinstance(name, str) and re.fullmatch(r'[A-Za-z][A-Za-z0-9_]{0,63}', name) and name not in ops, 422, 'Nome inválido')
        require(isinstance(query, str) and query.lstrip().startswith('query') and len(query) <= 2000, 422,
                'Somente consultas GraphQL (query); mutações exigem etapa própria')
        variables = x.get('variables') or {'type': 'object'}
        kits57.validate_schema(variables)
        ops[name] = dict(method='POST', path=x.get('path', '/graphql'), params=[], graphql=query, read=True,
                         input={'type': 'object', 'properties': {'variables': variables}, 'additionalProperties': False},
                         output={'type': 'object'}, summary='GraphQL')
    require(0 < len(ops) <= MAX_OPERATIONS, 422, 'Informe consultas GraphQL')
    return ops


def webhook(doc):
    ops = {}
    for x in doc.get('webhook') or []:
        name, path = x.get('name'), x.get('path')
        require(isinstance(name, str) and re.fullmatch(r'[A-Za-z][A-Za-z0-9_]{0,63}', name) and name not in ops, 422, 'Nome inválido')
        require(isinstance(path, str) and path.startswith('/'), 422, 'Caminho inválido')
        payload = x.get('payload') or {'type': 'object'}
        kits57.validate_schema(payload)
        ops[name] = dict(method='POST', path=path, params=[], webhook=str(x.get('event', name))[:60],
                         input={'type': 'object', 'properties': {'body': payload}, 'required': ['body'], 'additionalProperties': False},
                         output={'type': 'object'}, summary='Webhook assinado')
    require(0 < len(ops) <= MAX_OPERATIONS, 422, 'Informe eventos de webhook')
    return ops


def parse(doc):
    if 'openapi' in doc:
        return openapi(doc)
    if 'graphql' in doc:
        return graphql(doc)
    if 'webhook' in doc:
        return webhook(doc)
    return postman(doc)


def postman(doc):
    require('collection/v2.1' in str((doc.get('info') or {}).get('schema', '')), 422, 'Somente coleção Postman 2.1')
    ops = {}

    def walk(items):
        for it in items or []:
            if 'item' in it:
                walk(it['item'])
                continue
            req = it.get('request') or {}
            method = str(req.get('method', 'GET')).lower()
            require(method in METHODS, 422, 'Método não suportado: ' + method)
            url = req.get('url') or {}
            path = '/' + '/'.join(url.get('path', [])) if isinstance(url, dict) else urlsplit(str(url)).path
            path = re.sub(r':([A-Za-z_]\w*)', r'{\1}', path)
            name = re.sub(r'[^A-Za-z0-9]+', '_', it.get('name', method + path)).strip('_')[:60] or method
            names = re.findall(r'{(\w+)}', path)
            props = {n: {'type': 'string'} for n in names}
            if method in ('post', 'put', 'patch'):
                props['body'] = {'type': 'object'}
            ops[name] = dict(method=method.upper(), path=path, params=[dict(name=n, where='path') for n in names],
                             input={'type': 'object', 'properties': props, 'required': names, 'additionalProperties': False},
                             output={'type': 'object'}, summary='Postman')
    walk(doc.get('item'))
    require(0 < len(ops) <= MAX_OPERATIONS, 422, f'Entre 1 e {MAX_OPERATIONS} operações')
    return ops


# ---------- estado ----------

def state(c, project):
    out = dict(connection={}, vault={}, history={}, enabled=None)
    for x in c.execute('SELECT info FROM admin_log WHERE area=%s ORDER BY seq', (AREA,)):
        d = x['info']
        if d.get('env') != ENV or d.get('project') != project:
            continue
        if d['kind'] == 'flag':
            out['enabled'] = d['enabled']
        elif d['kind'] in ('connection', 'vault'):
            out[d['kind']][d['id']] = d
            if d['kind'] == 'connection':
                out['history'].setdefault(d['id'], []).append({k: v for k, v in d.items() if k != 'operations'})
    if out['enabled'] is None:
        out['enabled'] = ENV == 'simulation'
    return out


def public(conn):
    return {k: v for k, v in conn.items() if k not in ('kind', 'env', 'project')}


def clean(a, s):
    name = a.get('name')
    require(isinstance(name, str) and re.fullmatch(r'[a-z][a-z0-9-]{1,39}', name), 422, 'Nome: minúsculas, números e hífen')
    require(a.get('type', 'REST') in KINDS, 422, 'Tipo inválido')
    require(a.get('auth') in AUTH, 422, 'Autenticação inválida')
    base = a.get('base_url')
    require(isinstance(base, str) and len(base) <= 200, 422, 'URL base obrigatória')
    if a.get('mock'):
        base = Mock.base()
    allow = allow_list(base, a.get('allow'))
    private = bool(a.get('private'))
    if private:
        require(isinstance(a.get('private_reason'), str) and a['private_reason'].strip(), 422,
                'Rede privada exige motivo registrado')
    headers = a.get('headers') or {}
    require(isinstance(headers, dict) and len(headers) <= 10 and all(
        isinstance(k, str) and isinstance(v, str) and re.fullmatch(r'[A-Za-z0-9-]{1,40}', k) and len(v) <= 200
        for k, v in headers.items()), 422, 'Cabeçalhos inválidos')
    require(not any(SENSITIVE.match(k) for k in headers), 422, 'Credencial só por referência ao cofre, nunca em cabeçalho fixo')
    if a['auth'] != 'nenhuma':
        require(a.get('vault') in s['vault'], 422, 'Escolha a referência do cofre')
    nums = dict(timeout=(1, 30, 5), retries=(0, 5, 2), rate=(1, 600, 30), cache=(0, 3600, 0), max_pages=(1, 5, 3))
    out = {}
    for k, (lo, hi, default) in nums.items():
        v = a.get(k, default)
        require(isinstance(v, int) and lo <= v <= hi, 422, f'{k} fora de {lo}–{hi}')
        out[k] = v
    backoff = a.get('backoff', 0.2)
    require(isinstance(backoff, (int, float)) and 0 <= backoff <= 5, 422, 'Espera inválida')
    scopes = a.get('scopes', ['read'])
    require(isinstance(scopes, list) and set(scopes) <= {'read', 'write'} and scopes, 422, 'Escopos: read e/ou write')
    pagination = a.get('pagination') or {'type': 'nenhuma'}
    require(pagination.get('type') in ('nenhuma', 'cursor') and all(
        isinstance(pagination.get(k, 'x'), str) for k in ('param', 'next', 'items')), 422, 'Paginação inválida')
    guard(dict(allow=allow, private=private), base)
    token_url = base.rstrip('/') + '/token'
    return dict(name=name, type=a.get('type', 'REST'), auth=a['auth'], vault=a.get('vault'), base_url=base, allow=allow,
                headers=headers, backoff=float(backoff), scopes=sorted(set(scopes)), pagination=pagination,
                private=private, private_reason=(a.get('private_reason') or '').strip()[:200], mock=bool(a.get('mock')),
                idempotency=a.get('idempotency', True) is not False, token_url=token_url, **out)


# ---------- execução por agente ----------

def build_request(conn, op, data):
    path = op['path']
    query = {}
    headers = {}
    for p in op['params']:
        if p['name'] not in data:
            continue
        v = str(data[p['name']])
        if p['where'] == 'path':
            path = path.replace('{' + p['name'] + '}', quote(v, safe=''))
        elif p['where'] == 'query':
            query[p['name']] = v
        else:
            headers[p['name']] = v
    require('{' not in path, 422, 'Parâmetro de caminho ausente')
    url = conn['base_url'].rstrip('/') + path + ('?' + urlencode(query) if query else '')
    body = json.dumps(data['body'], ensure_ascii=False) if 'body' in data else None
    if op.get('graphql'):
        body = json.dumps({'query': op['graphql'], 'variables': data.get('variables') or {}}, ensure_ascii=False)
    if op.get('webhook'):
        body = json.dumps({'specversion': '1.0', 'type': op['webhook'], 'source': 'forgeia', 'id': digest([conn['id'], op['webhook'], data])[:32],
                           'data': data['body']}, ensure_ascii=False)
    if body:
        headers['Content-Type'] = 'application/json'
    return url, body, headers


def call(c, org, project, s, actor, a):
    r = kits57.authorize(c, org, project, a.get('agent'), a.get('tool'))
    tool = r['tool']
    link = tool.get('api')
    require(link, 409, 'Ferramenta não pertence à Central de APIs')
    conn = s['connection'].get(link['connection'])
    require(conn, 404, 'Conexão inexistente')
    conn = live(conn)
    require(conn['status'] == 'Ativa', 403, f'Conexão {conn["status"].lower()}')
    require(a.get('id') == conn['id'], 403, 'Ferramenta de outra conexão')
    if conn['auth'] != 'nenhuma':
        require(s['vault'].get(conn.get('vault'), {}).get('status') == 'Ativa',
                403, 'Referência do cofre revogada ou inexistente')
    op = conn['operations'].get(link['operation'])
    require(op, 404, 'Operação removida da conexão')
    require(link.get('contract') == digest(op), 409, 'Operação alterada. Gere e aprove outra ferramenta')
    reading = op['method'] == 'GET' or op.get('read')
    need = 'read' if reading else 'write'
    require(need in conn['scopes'], 403, f'Escopo insuficiente: a conexão não concede {need}')
    data = a.get('input') or {}
    try:
        Draft202012Validator(tool['input']).validate(data)
    except ValidationError as e:
        refuse(422, 'Entrada fora do esquema', e.message[:150])
    url, body, headers = build_request(conn, op, data)
    guard(conn, url)
    write = not reading
    key = digest([conn['id'], link['operation'], data])[:32]
    preview = dict(method=op['method'], url=url, body=json.loads(body) if body else None,
                   headers={**{k: v for k, v in headers.items()}, **({'Idempotency-Key': key} if write and conn['idempotency'] else {}),
                            'Authorization': '[referência do cofre: ' + (s['vault'].get(conn.get('vault'), {}).get('name') or 'nenhuma') + ']'},
                   risk=tool['risk'], tool=tool['name'], agent=r['effective']['agent_name'])
    token = digest([preview, actor, conn['id'], conn['version'], tool['id'], a.get('agent')])[:24]
    cache_key = (conn['id'], conn['version'], link['operation'], url, digest(data))
    if write and a.get('confirm') != token:
        return dict(preview=preview, confirm=token, effect='nenhum', message='Confira a prévia e confirme para executar')
    if not write and conn['cache']:
        hit = _cache.get(cache_key)
        if hit and hit[0] > time.time():
            return dict(status=200, data=hit[1], cached=True, preview=preview)
    throttle(conn)
    if write and conn['idempotency']:
        headers['Idempotency-Key'] = key
    auth = credential(c, org, project, s, conn)
    signing = auth.pop('_signing_key', None)
    headers.update(auth)
    if signing:
        import webhooks41
        headers.update(webhooks41.headers(bytes.fromhex(signing), 'msg_' + key[:24], body.encode()))
    result = send(conn, op['method'], url, body, headers)
    pages = 1
    pg = conn['pagination']
    if (op['method'] == 'GET' and pg.get('type') == 'cursor' and result['status'] == 200
            and isinstance(result['data'], dict) and isinstance(result['data'].get(pg.get('items', 'items')), list)):
        items = list(result['data'].get(pg.get('items', 'items')) or [])
        nxt = result['data'].get(pg.get('next', 'next'))
        while nxt and pages < conn['max_pages']:
            sep = '&' if '?' in url else '?'
            throttle(conn)
            more = send(conn, 'GET', url + sep + urlencode({pg.get('param', 'cursor'): nxt}), None, headers)
            if more['status'] != 200:
                break
            items += more['data'].get(pg.get('items', 'items')) or []
            nxt = more['data'].get(pg.get('next', 'next'))
            pages += 1
        result['data'] = {pg.get('items', 'items'): items, 'next': nxt}
    if 200 <= result['status'] < 300 and result['status'] != 204:
        try:
            Draft202012Validator(tool['output']).validate(result['data'])
        except ValidationError:
            refuse(502, 'Resposta fora do esquema aprovado')
    if not write and conn['cache'] and result['status'] == 200:
        _cache[cache_key] = (time.time() + conn['cache'], result['data'])
    result.update(pages=pages, preview=preview, idempotency=key if write else None)
    return result


def manage(c, org, project, actor, cmd, version, log):
    require(ENV in ('simulation', 'staging', 'production'))
    access.check(c, project, actor, 'Ler')
    s = state(c, project)
    op, a = cmd.op, cmd.args
    now = time.time()
    seq = [version]

    def save(kind, d, action=None):
        seq[0] += 1
        d.update(kind=kind, env=ENV, project=project, actor=actor, at=now, seq=seq[0])
        log(c, org, actor, AREA, action or op, d)
        return d

    def audit(entry):
        # Auditoria sanitizada: sem cabeçalhos, sem corpo, sem credencial; consulta só com nomes de parâmetros.
        log(c, org, actor, AREA, op, dict(kind='audit', env=ENV, project=project, **entry))

    if op == 'list':
        tools = [x for x in kits57.state(c, project)['items']['tool'].values() if x.get('api')]
        return dict(version=version, enabled=s['enabled'], kinds=KINDS, auth=AUTH, states=STATES, adapters=ADAPTERS,
                    simulation=ENV == 'simulation', connections=[public(x) for x in s['connection'].values()],
                    vault=[{k: x[k] for k in ('id', 'name', 'status', 'actor')} for x in s['vault'].values()],
                    tools=[{k: x.get(k) for k in ('id', 'name', 'status', 'risk', 'api', 'version')} for x in tools],
                    agents={k: v['name'] for k, v in __import__('roster').roster(c, org, project).items() if v['status'] == 'Ativo'},
                    history=s['history'],
                    audit=c.execute('SELECT seq,actor,action,created FROM admin_log WHERE area=%s ORDER BY seq DESC LIMIT 30',
                                    (AREA,)).fetchall())
    if op == 'inspect':
        # Leitura de contrato (ex.: o OpenAPI da própria API v1) sem gravar nada.
        doc = a.get('document')
        require(isinstance(doc, dict), 422, 'Documento JSON obrigatório')
        ops = parse(doc)
        return dict(operations={k: {x: v[x] for x in ('method', 'path')} for k, v in ops.items()})
    require(cmd.expected == version, 409, 'Atualize a tela')
    if op == 'flag':
        access.check(c, project, actor, 'Acesso')
        require(isinstance(a.get('enabled'), bool), 422)
        log(c, org, actor, AREA, 'flag', dict(kind='flag', env=ENV, project=project, enabled=a['enabled']))
        return dict(enabled=a['enabled'])
    require(s['enabled'], 403, 'Central de APIs desativada neste ambiente')
    if op == 'vault_add':
        access.check(c, project, actor, 'Autorizar ferramenta')
        name = a.get('name')
        require(isinstance(name, str) and re.fullmatch(r'[a-z][a-z0-9-]{1,39}', name), 422, 'Nome da referência inválido')
        require(not any(x['name'] == name and x['status'] == 'Ativa' for x in s['vault'].values()), 409, 'Nome já usado')
        v = save('vault', dict(id=secrets.token_hex(16), name=name, status='Ativa'))
        return {k: v[k] for k in ('id', 'name', 'status')}
    if op == 'vault_revoke':
        access.check(c, project, actor, 'Autorizar ferramenta')
        v = s['vault'].get(a.get('id'))
        require(v and v['status'] == 'Ativa', 404)
        for conn in s['connection'].values():
            _tokens.pop((conn['id'], conn['version']), None)
        v = save('vault', dict(v, status='Revogada'))
        return {k: v[k] for k in ('id', 'name', 'status')}
    if op == 'create':
        access.check(c, project, actor, 'Autorizar ferramenta')
        d = clean(a, s)
        require(not any(x['name'] == d['name'] and x['status'] != 'Revogada' for x in s['connection'].values()), 409, 'Nome já usado')
        return public(save('connection', dict(d, id=str(uuid4()), version=1, status='Rascunho', author=actor, operations={})))
    if op == 'call':
        access.check(c, project, actor, 'Usar conexão')
        try:
            r = call(c, org, project, s, actor, a)
        except HTTPException as e:
            audit(dict(status=e.status_code, result='Chamada recusada'))
            return dict(problem=problem(e.status_code, str(e.detail)), status=e.status_code)
        audit(dict(tool=a.get('tool'), agent=a.get('agent'), method=r['preview']['method'],
                   path=urlsplit(r['preview']['url']).path, status=r.get('status'), ms=r.get('ms'), attempts=r.get('attempts'),
                   cached=r.get('cached', False), confirmed='confirm' not in r and r['preview']['method'] != 'GET',
                   idempotency=r.get('idempotency')))
        return r
    conn = s['connection'].get(a.get('id'))
    if op in ('pkce_finish',):
        conn = next((x for x in s['connection'].values() if x['id'] == (_pkce.get(a.get('state')) or {}).get('conn')), conn)
    require(conn, 404, 'Conexão inexistente')
    stored, conn = conn, live(conn)
    if op == 'edit':
        access.check(c, project, actor, 'Autorizar ferramenta')
        require(conn['status'] in ('Rascunho', 'Ativa', 'Suspensa'), 409)
        merged = {k: stored[k] for k in ('name', 'type', 'auth', 'vault', 'base_url', 'headers', 'timeout', 'retries', 'backoff',
                                         'rate', 'cache', 'max_pages', 'scopes', 'pagination', 'private', 'private_reason', 'mock', 'idempotency')}
        merged['allow'] = [f'http://{h}' for h in stored['allow']]
        merged.update(a.get('data') or {})
        d = clean(merged, s)
        _rate.pop(stored['id'], None)
        return public(save('connection', dict(stored, **d, version=stored['version'] + 1, status='Rascunho', author=actor)))
    if op == 'import':
        access.check(c, project, actor, 'Autorizar ferramenta')
        require(conn['status'] in ('Rascunho', 'Ativa'), 409)
        doc = a.get('document')
        if not doc:
            url = a.get('url') or conn['base_url'].rstrip('/') + '/openapi.json'
            throttle(conn)
            r = send(conn, 'GET', url, None, credential(c, org, project, s, conn) if a.get('authenticated') else {})
            require(r['status'] == 200 and isinstance(r['data'], dict), 502, 'Contrato indisponível')
            doc = r['data']
        require(isinstance(doc, dict), 422, 'Documento inválido')
        ops = parse(doc)
        title = str((doc.get('info') or {}).get('title') or (doc.get('info') or {}).get('name') or '')[:80]
        new = dict(stored, author=actor, operations=ops, contract=dict(title=title, version=str((doc.get('info') or {}).get('version', ''))[:20],
                   hash=digest(doc)), version=conn['version'] + 1, status='Rascunho' if conn['status'] == 'Rascunho' else conn['status'])
        if conn['status'] == 'Ativa':
            new['status'] = 'Rascunho'
        return public(save('connection', new))
    if op in ('activate', 'suspend', 'resume', 'revoke'):
        if op == 'activate':
            require(conn['status'] == 'Rascunho', 409)
            require(actor != conn['author'], 403, 'Autoaprovação recusada: ative com outra pessoa')
            kits57.approver(c, project, actor)
            status = 'Ativa'
        else:
            access.check(c, project, actor, 'Autorizar ferramenta')
            require(isinstance(a.get('reason'), str) and a['reason'].strip(), 422, 'Motivo obrigatório')
            status = {'suspend': 'Suspensa', 'resume': 'Ativa', 'revoke': 'Revogada'}[op]
            require((op, conn['status']) in (('suspend', 'Ativa'), ('resume', 'Suspensa')) or
                    (op == 'revoke' and conn['status'] != 'Revogada'), 409)
        _tokens.pop((conn['id'], conn['version']), None)
        _cache.update({k: (0, None) for k in _cache if k[0] == conn['id']})
        return public(save('connection', dict(stored, status=status, reason=(a.get('reason') or '').strip()[:200],
                                              approver=actor if op == 'activate' else conn.get('approver'))))
    if op == 'generate':
        access.check(c, project, actor, 'Editar')
        names = a.get('operations')
        require(isinstance(names, list) and names and all(n in conn['operations'] for n in names), 422, 'Operações inexistentes')
        ks = kits57.state(c, project)
        ks['project'] = project
        made = []
        for n in names:
            o = conn['operations'][n]
            reading = o['method'] == 'GET' or o.get('read')
            data = dict(name=f'{conn["name"]}-{n}'[:60], risk='leitura' if reading else 'efeito externo',
                        executor='API (59)', input=o['input'], output=o['output'],
                        scopes=['read' if reading else 'write'],
                        limits={'calls_per_minute': min(conn['rate'], 600), 'timeout_s': conn['timeout']},
                        cost='sem custo (servidor fictício)' if conn['mock'] else 'conforme contrato do fornecedor',
                        origin=f'{conn["name"]} v{conn["version"]} · {o["method"]} {o["path"]}',
                        license='contrato do fornecedor' + (' (fictício)' if conn['mock'] else ''))
            d = kits57.clean('tool', data, ks)
            require(not any(x['name'] == d['name'] and x['status'] != 'Revogado' for x in ks['items']['tool'].values()), 409,
                    'Ferramenta já gerada: ' + d['name'])
            seq[0] += 1
            tool = dict(d, id=str(uuid4()), version=1, status='Rascunho', author=actor, api=dict(connection=conn['id'], operation=n, contract=digest(o)),
                        kind='tool', env=ENV, project=project, seq=seq[0], actor=actor)
            log(c, org, actor, kits57.AREA, 'create', tool)
            made.append({k: tool[k] for k in ('id', 'name', 'risk', 'status')})
        return dict(tools=made)
    if op == 'test':
        access.check(c, project, actor, 'Usar conexão')
        require(conn['status'] in ('Rascunho', 'Ativa'), 403, f'Conexão {conn["status"].lower()}')
        path = a.get('path') or '/openapi.json'
        require(isinstance(path, str) and path.startswith('/') and len(path) <= 200, 422)
        throttle(conn)
        try:
            r = send(conn, 'GET', conn['base_url'].rstrip('/') + path, None, credential(c, org, project, s, conn))
        except HTTPException as e:
            audit(dict(connection=conn['id'], path=path.split('?')[0], status=e.status_code, result=str(e.detail)[:120]))
            raise
        audit(dict(connection=conn['id'], path=path.split('?')[0], status=r['status'], ms=r['ms'], attempts=r['attempts']))
        return {k: r[k] for k in ('status', 'ms', 'attempts', 'problem') if k in r}
    if op == 'pkce_start':
        access.check(c, project, actor, 'Autorizar ferramenta')
        require(conn['auth'] == 'oauth2-pkce' and conn['status'] in ('Rascunho', 'Ativa'), 409)
        verifier = secrets.token_urlsafe(48)
        challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b'=').decode()
        st = secrets.token_urlsafe(12)
        _pkce[st] = dict(conn=conn['id'], verifier=verifier, exp=now + 300)
        url = conn['base_url'].rstrip('/') + '/authorize?' + urlencode(dict(response_type='code', client_id='forgeia',
              code_challenge=challenge, code_challenge_method='S256', state=st))
        guard(conn, url)
        return dict(authorize_url=url, state=st)
    if op == 'pkce_finish':
        access.check(c, project, actor, 'Autorizar ferramenta')
        pending = _pkce.pop(a.get('state'), None)
        require(pending and pending['exp'] > now, 409, 'Autorização PKCE expirada ou inexistente')
        r = send(conn, 'POST', conn['token_url'], urlencode(dict(grant_type='authorization_code', code=a.get('code', ''),
                 code_verifier=pending['verifier'], client_id='forgeia')), {'Content-Type': 'application/x-www-form-urlencoded'}, retries=0)
        require(r['status'] == 200 and r['data'].get('access_token'), 502, 'Troca PKCE recusada')
        _tokens[(conn['id'], conn['version'])] = (r['data']['access_token'], now + min(int(r['data'].get('expires_in', 60)), 3600) - 5)
        audit(dict(connection=conn['id'], result='PKCE concluído'))
        return dict(ok=True)
    require(False, 422, 'Operação inválida')
