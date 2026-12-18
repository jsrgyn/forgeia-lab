"""Run on the isolated restored copy before selecting D01."""
from copy import deepcopy
from psycopg.errors import InsufficientPrivilege
from backlog import connect,context,history,dict_row
from selection import valid,eligible,read

with connect() as db, db.transaction(force_rollback=True):
    c=db.cursor(row_factory=dict_row)
    assert c.execute("""SELECT count(*) AS total FROM pg_class WHERE relrowsecurity
           AND relforcerowsecurity AND relname IN ('org_events','lab_orgs','selection_flags')""").fetchone()['total']==3
    context(c,'Boreal','Teo')
    boreal=read(c,history(c))
    context(c,'Aurora','Lia')
    items=history(c)
    view=read(c,items)
    assert view['org']!=boreal['org'] and view['enabled'] and not boreal['enabled']
    assert len(c.execute("SELECT * FROM lab_orgs").fetchall())==1
    assert {r['project'] for r in c.execute("SELECT project FROM org_events")}=={'Aurora'}
    for project,actor,org in [('Aurora','Lia',view['org']),('Boreal','Teo',boreal['org'])]:
        try:
            with db.transaction():
                c.execute("""INSERT INTO selection_flags(project,org_id,revision,enabled,actor,reason,request_id)
                    VALUES(%s,%s,99,true,%s,'negativo','negativo')""",(project,org,actor))
        except InsufficientPrivilege:
            pass
        else:
            raise AssertionError('Alteração indevida aceita')
    for code in ('D01','D02','D03','D04'):
        assert eligible(items[code],items)==(code=='D01')
    broken=deepcopy(items['D01'])
    broken[0]['reason']='divergência'
    assert not valid(broken)
    broken[-1]['decisions'].pop('QA')
    assert not eligible(broken,items)
    print("RLS de organização, papéis, SHA divergente e QA ausente OK")
