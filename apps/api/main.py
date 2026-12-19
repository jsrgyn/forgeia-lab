from fastapi import FastAPI
from fastapi.responses import JSONResponse
from db import connect, psycopg

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)


@app.get("/api/health")
def health():
    try:
        with connect() as conn:
            row = conn.execute("SELECT id, beat > now() - interval '30 seconds' FROM heartbeat WHERE singleton").fetchone()
        if row:
            return {"api": "ok", "database": "ok", "worker": "ok" if row[1] else "pending"}
    except psycopg.Error:
        pass
    return JSONResponse({"api": "ok", "database": "error", "worker": "unknown"}, status_code=503)

from catalog import router
import backlog
import jobs
import admin,live,telemetry

@app.middleware("http")
async def instrument(request,call_next):
    with telemetry.span("api"):
        return await call_next(request)

import promotion
app.include_router(router)

from operations33 import control
app.middleware("http")(control)


@app.get("/api/liveness")
def liveness():
    return {"api":"ok"}


@app.get("/api/readiness")
def readiness():
    state = health()
    if isinstance(state, dict) and state["worker"] == "ok":
        return state
    return JSONResponse({"ready": False}, status_code=503)
