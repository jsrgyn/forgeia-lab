import json,time
from fastapi import Request,Response
from fastapi.responses import StreamingResponse
from pydantic import BaseModel,Field
from catalog import router,require,identity,connect,dict_row,authorize
import access,telemetry


class Query(BaseModel,extra='forbid'):
    cursor:int=Field(default=0,ge=0,le=2**63-1)
    sector:str=Field(default='',max_length=40)
    stream:bool=False


def publish(c):
    """Copia o que falta de cada fábrica. `live_clock` numera sem saltos e na ordem, então basta olhar os últimos números; a história toda só é lida se a cópia ficou muito para trás."""
    total=0
    for r in c.execute('SELECT project,n FROM live_clock').fetchall():
        fim=r['n'];perto=list(range(max(1,fim-499),fim+1))
        if fim>500 and not c.execute('SELECT 1 FROM live_events WHERE project=%s AND seq=%s',(r['project'],fim-500)).fetchone():return total+atrasados(c)
        total+=copia(c,r['project'],perto)
    return total


def copia(c,project,seqs):
    """Sem junção entre as duas tabelas: logo depois de uma carga grande, o banco escolhia um plano que passava do tempo limite.
    Lista de números, e não faixa: com a regra de alcance ligada, só a igualdade usa o índice."""
    tem={r['seq'] for r in c.execute('SELECT seq FROM live_events WHERE project=%s AND seq=ANY(%s)',(project,seqs)).fetchall()}
    falta=[s for s in seqs if s not in tem]
    return c.execute('INSERT INTO live_events SELECT * FROM event_outbox WHERE project=%s AND seq=ANY(%s) ORDER BY seq ON CONFLICT DO NOTHING',(project,falta)).rowcount if falta else 0


def atrasados(c):
    falta={}
    for r in c.execute('SELECT project,seq FROM event_outbox EXCEPT SELECT project,seq FROM live_events ORDER BY 1,2 LIMIT 500').fetchall():falta.setdefault(r['project'],[]).append(r['seq'])
    return sum(copia(c,p,s) for p,s in falta.items())


def bring(c):
    """Quem só consulta, ou enxerga só parte, não copia eventos: a cópia sai em outra transação, em nome do sistema."""
    if c.execute('SHOW transaction_read_only').fetchone()['transaction_read_only']!='on' and not access.confined(c):return publish(c)
    import people
    with connect() as db:
        other=db.cursor(row_factory=dict_row);people.system(other);return publish(other)


def snapshot(c,q):
    bring(c)
    clause=" FROM live_events WHERE utc>now()-interval '30 days' AND (%s='' OR sector=%s)"
    params=(q.sector,q.sector)
    rows=c.execute('SELECT *'+clause+' AND seq>%s ORDER BY seq LIMIT 150',(*params,q.cursor)).fetchall()
    stats=c.execute("""WITH intervals AS (SELECT *,extract(epoch from utc-lag(utc) OVER(PARTITION BY execution ORDER BY seq)) AS delay"""
        +clause+""") SELECT count(*) total,count(*) FILTER(WHERE kind='falhas') failures,
        count(*) FILTER(WHERE kind='executando') attempts,count(DISTINCT code) FILTER(WHERE kind='Devolver') rework,
        count(*) FILTER(WHERE kind IN ('Aprovar','Rejeitar','Devolver')) human,
        percentile_cont(0.5) WITHIN GROUP(ORDER BY delay) FILTER(WHERE execution IS NOT NULL AND kind='executando') p50,
        percentile_cont(0.95) WITHIN GROUP(ORDER BY delay) FILTER(WHERE execution IS NOT NULL AND kind='executando') p95
        FROM intervals""",params).fetchone()
    stats.update(c.execute("""SELECT count(*) FILTER(WHERE state='fila') queue,
        coalesce(max(extract(epoch from now()-available)) FILTER(WHERE state='fila'),0)::float waiting
        FROM jobs WHERE %s='' OR payload->>'setor'=%s""",params).fetchone())
    stats.update(tokens=None,cost=None)
    alerts=c.execute('SELECT sector,code,max(seq) seq'+clause+""" AND kind='falhas'
        GROUP BY sector,code ORDER BY seq DESC LIMIT 30""",params).fetchall()
    return dict(rows=rows,stats=stats,alerts=alerts,cursor=rows[-1]['seq'] if rows else q.cursor,limited=access.confined(c))


@router.post('/live/{project}')
def live(request:Request,project:str,q:Query):
    require(access.extras(project),404)
    def read():
        actor=identity(request,project)
        with connect() as db:
            c=db.cursor(row_factory=dict_row);access.reading(True)
            authorize(c,request,project,actor,'Ler','paineis')
            return snapshot(c,q)
    first=read()
    if not q.stream:
        return first
    def events():
        result=first
        for i in range(4):
            if i:
                time.sleep(.75)
                result=read()
            q.cursor=result['cursor']
            yield f"id: {q.cursor}\ndata: {json.dumps(result,default=str)}\n\n"
    return StreamingResponse(events(),media_type='text/event-stream',headers={'Cache-Control':'no-store'})


@router.get('/internal/metrics')
def metrics():
    require(access.ACTIVE)
    return Response(''.join(f'forgeia_calls_total{{operation="{k}"}} {n}\n' for k,n in telemetry.counts.copy().items()),media_type='text/plain')
