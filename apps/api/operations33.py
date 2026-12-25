"""Process-local controls for the single-worker laboratory."""
from collections import deque
from time import monotonic
import logging
import os
import uuid
from fastapi.responses import JSONResponse

attempts = deque()
traffic = deque()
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


async def control(request, call_next):
    if not env or request.method != 'POST':
        return await call_next(request)
    trace = uuid.uuid4().hex
    login = request.url.path.startswith(('/api/session/','/api/account/'))
    # Códigos de uso único têm limite por minuto. A senha tem contagem própria, por conta, em tentativas.py.
    codes = request.url.path in ('/api/account/primeiro','/api/account/recuperar')
    if not allowed(traffic, 600) or (codes and not allowed(attempts, 30)):
        response = JSONResponse({'detail':'Limite temporário'},status_code=429,
                                headers={'Retry-After':'60'})
    else:
        response = await call_next(request)
    response.headers['X-Request-ID'] = trace
    audit.info('env=%s trace=%s login=%s status=%d',env,trace,login,response.status_code)
    return response
