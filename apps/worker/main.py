import signal
import time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from psycopg.rows import dict_row
from db import connect, psycopg
from scheduler import VAGAS, vagas, scheduler, claim, finish, primeiro, renew, release_error, verify_package
import os
from providers import cite,admit as apt
import ambiente
import ausencias
import atividades
import arquivos
import monitor
import motor
import falhas
import partidas
import fluxos
import canais
import corridas
import percurso
import midia
from chamada import Parada,Cancelado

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
    import fatos
    from bindings82 import worker
    from fastapi import HTTPException
    try:
        knowledge=worker(job,mode,lambda marca,**k:fatos.fase(job,'busca','Pesquisando',marca,'Consultou as fontes ligadas',**k))
    except HTTPException as refused:
        if job['payload'].get('tarefa'):why=str(refused.detail).removeprefix('Esclarecimento necessário. ');raise motor.Falhou('A base obrigatória do agente não tem nada sobre esta tarefa. Use na descrição os termos da base, ou deixe a base como opcional em Conhecimento e RAG.' if why=='Pergunta sem fonte' else why)
        from agents import Contract
        blocked=Contract.model_validate(job["payload"])
        # O motivo real da recusa: sem ele, quem lê não sabe se falta acesso, fonte ou versão.
        why=str(refused.detail).removeprefix("Esclarecimento necessário. ")
        blocked.saida={"pergunta":"Confirme as regras e as fontes obrigatórias da atividade. Motivo: "+why}
        blocked.incertezas=[blocked.saida["pergunta"]]
        return blocked.model_dump()
    if knowledge:fatos.fase(job,'busca','Pesquisando','fim',trechos=len(knowledge['parts']))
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
    fatos.fase(job,'motor','Pensando','início','Chamou o motor de IA')
    try:result=motor.executa(job,knowledge,job.get('parada'),mode)
    except Cancelado:return None
    fatos.fase(job,'motor','Pensando','fim',ms=int((time.monotonic()-start)*1000))
    doing='Revisando' if fatos.correcao(job) else 'Trabalhando'
    fatos.fase(job,'produção',doing,'início','Corrige a entrega devolvida' if doing=='Revisando' else 'Monta o resultado')
    if job.get('agente'):
        result.saida['agente']=job['agente']
    if knowledge:
        result.saida['recuperacao']=knowledge['receipt']
        result.saida['fontes']=cite(knowledge)
    # Latência sintética para observar a posse e a recuperação. Só na simulação.
    for _ in range(24 if ambiente.trial() else 0):
        if stopping:
            return None
        time.sleep(.25)
    result.duracao_ms=int((time.monotonic()-start)*1000)
    fatos.fase(job,'produção',doing,'fim',ms=result.duracao_ms)
    return checkpoint(job,result.model_dump())

def equipes_e_fluxos():
    # Os fluxos vêm depois: o que uma equipe acabou de entregar já anda na mesma volta.
    partidas.tick();fluxos.relogio();corridas.tick();percurso.tick()

def exemplos():
    """As fábricas de exemplo, só na simulação. Nascem aqui porque ler o arquivo de uma equipe pede o serviço de ferramentas."""
    import sementes
    if not sementes.allowed():return
    from sementes import fabricas
    try:
        with connect() as db:
            # Com vários workers, um só monta.
            if not db.execute("SELECT pg_try_advisory_lock(hashtext('fabricas-de-exemplo'))").fetchone()[0]:return
            print('fábricas de exemplo',fabricas.seed(),flush=True)
    except Exception as e:print('fábricas de exemplo: ficou para a próxima partida ·',getattr(e,'detail',None) or type(e).__name__,flush=True)

def main():
    signal.signal(signal.SIGTERM,stop)
    signal.signal(signal.SIGINT,stop)
    futures={};shift=-60;notes=None;desk=None;turn=-5;back=None;look=-10;wipe=-60;limit=2;studio=[];cena=-10;turma=None;roda=-10;correio=None;canal=-20
    with ThreadPoolExecutor(max_workers=VAGAS['comuns'][1]+1) as pool,ThreadPoolExecutor(max_workers=1) as side,ThreadPoolExecutor(max_workers=2,thread_name_prefix='midia') as estudio,ThreadPoolExecutor(max_workers=1,thread_name_prefix='equipe') as campo,ThreadPoolExecutor(max_workers=4,thread_name_prefix='canal') as escutas:
        side.submit(exemplos)
        while not stopping:
            try:
                with connect() as db:
                    c=db.cursor(row_factory=dict_row)
                    scheduler(c)
                    if os.getenv("FORGEIA_ENSAIO")=="ciclo" and c.execute("SELECT to_regclass('public.live_events') t").fetchone()['t']:
                        from live import publish
                        publish(c)
                    c.execute('UPDATE heartbeat SET beat=now() WHERE singleton')
                    limit=vagas(c)['comuns']
                    ready=[future for future in futures if future.done()]
                    for future,job in list(futures.items()):
                        if not renew(c,job):
                            # Pausado, cancelado ou sem posse: encerra também o pedido em curso no provedor.
                            futures.pop(future);side.submit(job['parada'])
                # Uma transação por entrega: concluir em uma fábrica não segura a trava de outra. Fábrica ocupada fica para a próxima volta.
                for future in ready:
                    job=futures.get(future)
                    if not job or stopping:
                        continue
                    with connect() as db:
                        c=db.cursor(row_factory=dict_row)
                        scheduler(c)
                        if not primeiro(c,[job['project']]):
                            continue
                        if renew(c,job):
                            try:
                                # Banco que falhou dentro do trabalho é falha do trabalho, que volta à fila. Só o erro desta gravação para a volta.
                                # Gravação recusada cinco vezes também: sem isso, um trabalho prenderia o executor para sempre.
                                if isinstance(caiu:=job.get('recusou') if job.get('quedas',0)>=5 else future.exception(),psycopg.Error):release_error(c,job,falhas.inesperada(caiu,job['id']))
                                else:finish(c,job,future.result())
                            except psycopg.Error as exc:
                                job['quedas']=job.get('quedas',0)+1;job['recusou']=exc;raise
                            except motor.Espera as exc:
                                motor.espera(c,job,exc)
                            except motor.Pausa as exc:
                                motor.pausa(c,job,exc)
                            except motor.Vez:
                                motor.vez(c,job)
                            except motor.Falhou as exc:
                                release_error(c,job,str(exc),fim=True,saida=exc.parcial)
                            except Exception as exc:
                                release_error(c,job,falhas.inesperada(exc,job['id']))
                    futures.pop(future)
                Path('/tmp/heartbeat').touch()
                while len(futures)<=limit and not stopping:
                    with connect() as db:
                        c=db.cursor(row_factory=dict_row)
                        job=claim(c)
                        # Etapa 116: trabalho de escopo parado volta retido, sem gastar tentativa.
                        if job and os.getenv("FORGEIA_ENSAIO")=="ciclo":
                            from gov116 import admit
                            if not admit(c,job):
                                job=None
                        # Sem provedor apto o trabalho aguarda com o motivo.
                        if job and not apt(c,job):
                            job=None
                        if job and not verify_package(c,job):
                            job=None
                    if not job:
                        break
                    job['parada']=Parada()
                    futures[pool.submit(process,job)]=job
                # Férias e afastamentos: começo e fim conferidos uma vez por minuto.
                if os.getenv("FORGEIA_ENSAIO")=="ciclo" and time.monotonic()-shift>=60:
                    shift=time.monotonic()
                    ausencias.tick(connect)
                    # Conferir avisos lê a fábrica inteira: corre à parte, para não atrasar a renovação dos trabalhos em curso.
                    if notes is None or notes.done():
                        notes=side.submit(atividades.tick,connect);side.submit(monitor.tick,connect)
                # Trabalho à espera de modelo: volta sozinho quando ele responde.
                if not ambiente.trial() and time.monotonic()-look>=10 and (back is None or back.done()):
                    look=time.monotonic();back=side.submit(motor.retoma)
                # Equipes: o que terminou, o que ficou pronto e o que espera uma pessoa.
                if os.getenv("FORGEIA_ENSAIO")=="ciclo" and time.monotonic()-roda>=2 and (turma is None or turma.done()):
                    roda=time.monotonic();turma=campo.submit(equipes_e_fluxos)
                # Canais: e-mail que chegou, escuta do Slack, avisos e prazo do conteúdo. Fila própria: rede lenta não atrasa trabalho.
                if os.getenv("FORGEIA_ENSAIO")=="ciclo" and time.monotonic()-canal>=15 and (correio is None or correio.done()):
                    canal=time.monotonic();correio=escutas.submit(canais.tick,escutas)
                # Peças de mídia: fila própria, duas por vez. Um vídeo demorado não ocupa a vez dos trabalhos.
                if os.getenv("FORGEIA_ENSAIO")=="ciclo" and time.monotonic()-cena>=3:
                    cena=time.monotonic();studio=[f for f in studio if not f.done()]
                    if len(studio)<2:studio.append(estudio.submit(midia.tick))
                # Conteúdo dos passos cujo prazo de guarda venceu.
                if time.monotonic()-wipe>=60:
                    wipe=time.monotonic();side.submit(motor.limpa)
                # Ajuste de arquivo pedido a um agente: fila própria, sem ocupar a vez dos trabalhos.
                if os.getenv("FORGEIA_ENSAIO")=="ciclo" and time.monotonic()-turn>=3 and (desk is None or desk.done()) and not stopping:
                    turn=time.monotonic()
                    desk=side.submit(arquivos.tick,connect)
            except psycopg.Error as exc:
                print('PostgreSQL:',type(exc).__name__)
            time.sleep(1)
        canais.encerra()

if __name__=='__main__':
    main()
