from live import *
from backlog import context
import admin,telemetry
with connect() as db, db.transaction(force_rollback=True):
    c=db.cursor(row_factory=dict_row)
    context(c,'Aurora','Ana')
    with telemetry.span('api'):
        admin.manage(c,'Aurora','Ana',admin.Operation(area='Biblioteca',args={'ignored':'MARCADOR_SINTETICO_24'}))
    assert len(telemetry.recent)>=2 and 'MARCADOR_SINTETICO_24' not in str(telemetry.recent)
    for p,u in [('Aurora','Ana'),('Boreal','Bia')]:
        context(c,p,u)
        publish(c)
        assert publish(c)==0
        assert not c.execute('(TABLE event_outbox EXCEPT TABLE live_events) UNION ALL (TABLE live_events EXCEPT TABLE event_outbox)').fetchall()
        print(p,c.execute('SELECT count(*) n FROM live_events').fetchone(),'projeção idêntica')
