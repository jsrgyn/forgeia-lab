import signal
import time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from psycopg.rows import dict_row
from db import connect, psycopg
from scheduler import scheduler, claim, finish, renew, release_error, verify_package
import os
from providers import run

stopping=False

def stop(*_):
    global stopping
    stopping=True

import telemetry
@telemetry.span("worker")
def process(job):
    from durable import recover,checkpoint
    mode=os.environ.get("ANALISTA_PROVIDER","fake")
    knowledge=None
    if os.getenv("FORGEIA_ENV")=="simulation":
        from bindings82 import worker
        from fastapi import HTTPException
        try:
            knowledge=worker(job,mode)
        except HTTPException:
            from agents import Contract
            blocked=Contract.model_validate(job["payload"])
            blocked.saida={"pergunta":"Confirme as regras e as fontes obrigatórias da atividade."}
            blocked.incertezas=[blocked.saida["pergunta"]]
            return blocked.model_dump()
    prior=recover(job)
    if prior is not None:
        return prior
    start=time.monotonic()
    if knowledge and job['specialty']!='Analista':
        import providers
        from catalog import digest
        data=providers.context(job['project'],job['payload']['entrada']['objetivo'],'','')
        providers.attach(data,knowledge)
        if not data['bloqueado']:
            providers.fake(data)
            knowledge['receipt']['input']=digest(data['conhecimento'])
    result=run(job["payload"],mode,knowledge)
    if knowledge:result.saida['recuperacao']=knowledge['receipt']
    # Latência sintética para observar a posse e a recuperação no laboratório.
    for _ in range(24):
        if stopping:
            return None
        time.sleep(.25)
    result.duracao_ms=int((time.monotonic()-start)*1000)
    return checkpoint(job,result.model_dump())

def main():
    signal.signal(signal.SIGTERM,stop)
    signal.signal(signal.SIGINT,stop)
    futures={}
    with ThreadPoolExecutor(max_workers=3) as pool:
        while not stopping:
            try:
                with connect() as db:
                    c=db.cursor(row_factory=dict_row)
                    scheduler(c)
                    if os.getenv("FORGEIA_ENSAIO")=="ciclo" and c.execute("SELECT to_regclass('public.live_events') t").fetchone()['t']:
                        from live import publish
                        publish(c)
                    c.execute('UPDATE heartbeat SET beat=now() WHERE singleton')
                    for future,job in list(futures.items()):
                        if not renew(c,job):
                            futures.pop(future)
                        elif future.done() and not stopping:
                            try:
                                finish(c,job,future.result())
                            except psycopg.Error:
                                raise
                            except Exception as exc:
                                release_error(c,job,type(exc).__name__)
                            futures.pop(future)
                Path('/tmp/heartbeat').touch()
                while len(futures)<3 and not stopping:
                    with connect() as db:
                        c=db.cursor(row_factory=dict_row)
                        job=claim(c)
                        # Etapa 116: trabalho de escopo parado volta retido, sem gastar tentativa.
                        if job and os.getenv("FORGEIA_ENSAIO")=="ciclo":
                            from gov116 import admit
                            if not admit(c,job):
                                job=None
                        if job and not verify_package(c,job):
                            job=None
                    if not job:
                        break
                    futures[pool.submit(process,job)]=job
            except psycopg.Error as exc:
                print('PostgreSQL:',type(exc).__name__)
            time.sleep(1)

if __name__=='__main__':
    main()
