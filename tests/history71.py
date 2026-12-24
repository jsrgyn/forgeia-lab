"""Compare current payloads and audit metadata with the event log in simulation."""
from admin import manage,Operation
import video64,social71,audio65
from catalog import connect,dict_row
assert video64.gateway61.ENV=='simulation'
with connect() as db:
    c=db.cursor(row_factory=dict_row)
    for project,actor in [('Aurora','Ana'),('Boreal','Bia')]:
        manage(c,project,actor,Operation(area='Interoperabilidade'))
        for area in [video64.AREA,social71.AREA,audio65.AREA]:
            items,audit=video64.records(c,project,area)
            history=c.execute("""SELECT seq,actor,action,created,info->>'id' AS id
                FROM admin_log WHERE area=%s AND info->>'project'=%s AND info->>'env'='simulation'
                ORDER BY seq""",(area,project)).fetchall()
            latest={r['id']:r['seq'] for r in history}
            assert list(items)==list(latest)
            assert audit==[{k:v for k,v in r.items() if k!='id'} for r in history[-30:][::-1]]
            for key,seq in latest.items():
                assert items[key]==c.execute('SELECT info FROM admin_log WHERE seq=%s',(seq,)).fetchone()['info']
            print(project,area,len(history),len(items),len(audit))
