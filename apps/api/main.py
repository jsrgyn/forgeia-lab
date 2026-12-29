from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import ValidationError
from db import connect, psycopg

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)


@app.exception_handler(psycopg.errors.QueryCanceled)
def busy(request,error):
    """Banco ocupado além do limite: a transação foi desfeita, nada ficou pela metade."""
    return JSONResponse({"detail":"A plataforma está ocupada agora. Nada foi gravado. Tente de novo em instantes"},status_code=503)


@app.exception_handler(RequestValidationError)
def malformed(request,error):
    """Diz qual campo está errado sem repetir o que foi enviado: poderia ser uma senha ou uma chave."""
    return JSONResponse({"detail":[{k:e[k] for k in ("type","loc","msg") if k in e} for e in error.errors()]},status_code=422)


@app.exception_handler(ValidationError)
def unfit(request,error):
    """Campo recusado dentro de um módulo. Sem este tratamento, o rastro no registro traria o valor recebido."""
    return JSONResponse({"detail":"Verifique: "+", ".join(sorted({".".join(map(str,e["loc"])) or "conteúdo" for e in error.errors()}))[:300]},status_code=422)


def pulse():
    """Banco e worker, para as três leituras de saúde."""
    try:
        with connect() as conn:
            row = conn.execute("SELECT beat > now() - interval '30 seconds' FROM heartbeat WHERE singleton").fetchone()
        return bool(row), bool(row and row[0])
    except psycopg.Error:
        return False, False


@app.get("/api/health")
def health():
    """Aberta sem login: só diz se está no ar. O detalhe por serviço exige sessão e fica em /api/status/ver."""
    database, worker = pulse()
    if not database:
        return JSONResponse({"status": "falha"}, status_code=503)
    return {"status": "ok" if worker else "falha"}

from catalog import router
import backlog,filas,atividades,arquivos,monitor,cena,bancada
import jobs
import admin,live,telemetry

@app.middleware("http")
async def instrument(request,call_next):
    with telemetry.span("api"):
        return await call_next(request)

import conta,perfis,usuarios,fabricas,situacao,promotion,inbox42,dependencias
# Carga na partida: importar dentro da primeira requisição segurava a trava da organização por segundos.
import importlib,evo
for name in ['adapters46','api59','audio65','bi52','bindings82','central60','ceo77','connectors','data73','databases48','design49','design69','devkit68','documents66','editor47','finance74','gateway61','google83','image63','inbox42','interop78','kits57','legal76','library83','mail44','marketing70','notify45','ops75','orch58','portable','profiles83','qa50','rag81','runtimes53','sales72','service40','social71','support51','tech67','text62','video64','webhooks41',*evo.MODULES.values()]:
    importlib.import_module(name)
app.include_router(router)

from operations33 import control
app.middleware("http")(control)


@app.get("/api/liveness")
def liveness():
    return {"api":"ok"}


@app.get("/api/readiness")
def readiness():
    if all(pulse()):
        return {"ready": True}
    return JSONResponse({"ready": False}, status_code=503)

import service40
from fastapi.openapi.utils import get_openapi
from uuid import uuid4
app.include_router(service40.router)
import a2a111
app.include_router(a2a111.router)


@app.get('/api/v1/openapi.json')
def public_schema():
    spec=get_openapi(title='ForgeIA',version='1.0.0',routes=service40.router.routes)
    spec.setdefault('components',{})['securitySchemes']={'service':{'type':'http','scheme':'bearer'}}
    spec['security']=[{'service':[]}]
    # Etapa 59: recursos enumerados (inclui kits e permissões) e webhooks assinados (etapa 41) no próprio contrato.
    for item in spec.get('paths',{}).values():
        for op in item.values():
            for p in op.get('parameters',[]) if isinstance(op,dict) else []:
                if p.get('name')=='kind':p['schema']={'type':'string','enum':service40.kinds,'title':'Kind'}
    import webhooks41
    spec['openapi']='3.1.0'
    spec['info']['description']='API v1 do ForgeIA (laboratório). Escopos por credencial: '+', '.join(sorted(service40.scopes))+'.'
    spec['webhooks']={e.lower():{'post':{'summary':'Evento '+e+' (CloudEvents, assinatura HMAC Standard Webhooks)',
        'parameters':[{'name':h,'in':'header','required':True,'schema':{'type':'string'}} for h in ('webhook-id','webhook-timestamp','webhook-signature')],
        'requestBody':{'content':{'application/cloudevents+json':{'schema':{'type':'object'}}}},
        'responses':{'2XX':{'description':'Recebido'}}}} for e in webhooks41.EVENTS+['lab.forgeia.kit.v1']}
    return spec


@app.middleware('http')
async def trace_service(request,call_next):
    if not request.url.path.startswith('/api/v1/'):
        return await call_next(request)
    trace=uuid4().hex
    try:
        if int(request.headers.get('content-length','0'))>8192:
            response=JSONResponse({'detail':'Corpo muito grande'},status_code=413)
        else:
            response=await call_next(request)
    except (ValueError,TypeError,KeyError,psycopg.Error):
        response=JSONResponse({'detail':'Operação recusada'},status_code=422)
    trace=response.headers.get('X-Request-ID',trace)
    if response.status_code==422:
        response=JSONResponse({'detail':'Verifique os campos e limites da operação'},status_code=422)
    response.headers['X-Request-ID']=trace
    return response

import assistant43
app.mount("/mcp",assistant43.endpoint)
