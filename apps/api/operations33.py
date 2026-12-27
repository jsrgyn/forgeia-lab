"""Process-local controls for the single-worker laboratory."""
from collections import deque
from hashlib import sha256
from time import monotonic
import logging
import os
import uuid
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse

attempts = deque()
traffic = deque()
# Cada sessão tem a sua conta: uma pessoa, ou uma tela com defeito, não pode parar a instância inteira.
POR_SESSAO,TOTAL = 600,12000
sessions = {}
HEAVY = tuple(f'/api/{x}/' for x in ('arquivos','evo','rag','documents','promotion','editor','runtimes'))
env = os.getenv('FORGEIA_ENV')
audit = logging.getLogger('uvicorn.error')


def allowed(q, count):
    now = monotonic()
    while q and q[0] <= now - 60:
        q.popleft()
    if len(q) >= count:
        return False
    q.append(now)
    return True


def excess(request):
    """Verdadeiro quando a sessão, ou a instância toda, passou do limite no último minuto."""
    from catalog import cookie_name
    if not allowed(traffic, TOTAL):
        return True
    if len(sessions) > 2000:
        old = monotonic() - 60
        for k in [k for k,q in sessions.items() if not q or q[-1] <= old]:
            del sessions[k]
    # Só o resumo do identificador fica na memória. Sem cookie, entrada de pessoas e integrações têm contas separadas.
    sid,path = request.cookies.get(cookie_name,''),request.url.path
    who = sha256(sid.encode()).digest() if sid else 'entrada' if path.startswith(('/api/session/','/api/account/')) else 'status' if path.startswith('/api/status/') else 'integração'
    return not allowed(sessions.setdefault(who, deque()), POR_SESSAO)


def entered(request):
    import sessao
    from catalog import cookie_name,connect,dict_row
    with connect() as db:
        return bool(sessao.find(db.cursor(row_factory=dict_row),request.cookies.get(cookie_name),False))


async def heavy(request):
    """Corpo grande é lido só para quem tem sessão, e arquivo não traz estrutura: listas demais custariam muita memória."""
    if not request.url.path.startswith(HEAVY) or int(request.headers.get('content-length') or 1<<30) <= 8192:
        return None
    if not await run_in_threadpool(entered, request):
        return JSONResponse({'detail':'Entre novamente'},status_code=401)
    if request.url.path.startswith('/api/arquivos/'):
        raw = await request.body()
        if raw.count(b',')+raw.count(b'[')+raw.count(b'{') > 20000:
            return JSONResponse({'detail':'O pedido tem partes demais. Nada foi gravado'},status_code=413)
    return None


async def control(request, call_next):
    if not env or request.method != 'POST':
        return await call_next(request)
    trace = uuid.uuid4().hex
    login = request.url.path.startswith(('/api/session/','/api/account/'))
    # Códigos de uso único têm limite por minuto. A senha tem contagem própria, por conta, em tentativas.py.
    codes = request.url.path in ('/api/account/primeiro','/api/account/recuperar')
    if excess(request) or (codes and not allowed(attempts, 30)):
        response = JSONResponse({'detail':'Muitos pedidos em pouco tempo. Espere um minuto e tente de novo.'},status_code=429,
                                headers={'Retry-After':'60'})
    else:
        response = await heavy(request) or await call_next(request)
    response.headers['X-Request-ID'] = trace
    audit.info('env=%s trace=%s login=%s status=%d',env,trace,login,response.status_code)
    return response
