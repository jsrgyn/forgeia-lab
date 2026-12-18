from catalog import connect,dict_row
from fastapi import HTTPException
from datetime import datetime,timezone,timedelta
from unittest.mock import patch
import admin,designer
with connect() as db,db.transaction(force_rollback=True):
 c=db.cursor(row_factory=dict_row)
 def call(op,actor='Ana',**args):
    v=admin.manage(c,'Aurora',actor,admin.Operation(area='Designer'))['version']
    return admin.manage(c,'Aurora',actor,admin.Operation(area='Designer',expected=v,op=op,args=args))
 flow=call('simulate',name='Espera',nodes=[dict(id='x',kind='Decisão',owner='Ana',substitute='Rui',quorum=2,deadline=1)])
 call('publish',id=flow['id'])
 call('activate',id=flow['id'])
 r=call('start','Lia',id=flow['id'],delivery='versão inicial')
 d=dict(id=r['id'],fingerprint=r['fingerprint'],node='x',evidence='teste')
 call('approve',**d)
 def denied(actor):
    try:
        call('approve',actor,**d)
    except HTTPException as e:
        assert e.status_code==409
    else:
        raise AssertionError('Aprovação indevida')
 denied('Ana')
 with patch('designer.datetime',wraps=datetime) as clock:
    clock.now.return_value=datetime.now(timezone.utc)+timedelta(hours=2)
    denied('Rui')
 assert call('approve','Rui',**d)['status']=='Concluída'
 print('Quórum, repetição e expiração por relógio controlado OK')
