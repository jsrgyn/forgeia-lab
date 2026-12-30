"""A committed, immutable effect is the recovery point for local workers."""
from psycopg.types.json import Jsonb
from psycopg.rows import dict_row
from catalog import require,connect
from scheduler import scheduler,verify_package
import access

AREA='Execução durável'


def config(c):
    row=c.execute('SELECT info FROM admin_log WHERE area=%s AND action=%s ORDER BY seq DESC LIMIT 1',(AREA,'switch')).fetchone()
    return row['info']['engine'] if row else 'fila'


def manage(c,org,project,actor,cmd,version,log):
    access.check(c,project,actor,'Aprovar entrega')
    if cmd.op=='list':
        return dict(engine=config(c),version=version,
            groups=c.execute("""SELECT engine,state,count(*) n FROM jobs GROUP BY engine,state ORDER BY engine,state""").fetchall(),
            audit=c.execute('SELECT seq,actor,action,created FROM admin_log WHERE area=%s ORDER BY seq DESC LIMIT 30',(AREA,)).fetchall())
    require(cmd.expected==version,409)
    require(cmd.op=='switch' and cmd.args['engine'] in ('fila','durável') and cmd.args['reason'].strip(),422)
    log(c,org,actor,AREA,'switch',dict(engine=cmd.args['engine'],reason=cmd.args['reason']))
    return {'engine':cmd.args['engine']}


def saved(c,job):
    row=c.execute('SELECT result FROM effects WHERE job=%s AND project=%s',(job['id'],job['project'])).fetchone()
    return row and row['result']


def checkpoint(job,result):
    if job.get('engine')!='durável' or result is None:
        return result
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        scheduler(c)
        if not verify_package(c,job):
            return None
        row=c.execute("""SELECT id FROM jobs WHERE id=%s AND token=%s AND lease>clock_timestamp() FOR UPDATE""",
                      (job['id'],job['token'])).fetchone()
        if not row:
            return None
        c.execute('INSERT INTO effects(job,project,result) VALUES(%s,%s,%s) ON CONFLICT DO NOTHING',
                  (job['id'],job['project'],Jsonb(result)))
        return saved(c,job)


def ponto(c,project,run,no,volta,resultado):
    """Ponto de retomada de um fluxo: um por nó e por volta, imutável. Quem chega de novo recebe o que já estava gravado."""
    c.execute('INSERT INTO flow_points(run,no,volta,project,n,resultado) SELECT %s,%s,%s,%s,coalesce(max(n)+1,0),%s FROM flow_points WHERE run=%s ON CONFLICT(run,no,volta) DO NOTHING',(run,no,volta,project,Jsonb(resultado),run))
    return c.execute('SELECT resultado FROM flow_points WHERE run=%s AND no=%s AND volta=%s',(run,no,volta)).fetchone()['resultado']


def recover(job):
    if job.get('engine')=='durável':
        with connect() as db:
            c=db.cursor(row_factory=dict_row)
            scheduler(c)
            return saved(c,job)
