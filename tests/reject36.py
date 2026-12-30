from portable import close,safe
from fastapi import HTTPException
for marker in ['SEGREDO_TESTE','https://user:value@invalid.test','Bearer abc','password=example','12345678901','api_key:example','-----BEGIN PRIVATE KEY-----']:
    for f in [lambda:safe(marker),lambda:close({'x':dict(data={'instructions':marker},requires=[],label='doc')},['x'])]:
        try:f()
        except HTTPException as e:assert e.status_code==422
        else:raise AssertionError()
try:close({'x':dict(data={},requires=['unknown'],label='doc')},['x'])
except HTTPException as e:assert e.status_code==409
else:raise AssertionError()
# A unidade de preço passa; qualquer outro uso de “token” continua barrado.
safe('BRL por milhão de tokens');close({'x':dict(data={'unit':'USD por milhão de tokens'},requires=[],label='doc')},['x'])
for marker in ['token abc','tokens: abc','milhão de tokens','por milhão de token=abc','por milhão de tokens_abc','BRL por milhão de tokens senha: x']:
    try:safe(marker)
    except HTTPException as e:assert e.status_code==422
    else:raise AssertionError(marker)
print('Unidade de preço aceita e 6 marcadores com token bloqueados')
print('14 marcadores e uma dependência ausente bloqueados')
from db import connect
from backlog import context,dict_row
from admin import Operation, manage
from portable import AREA,pending
import time
with connect() as db, db.transaction(force_rollback=True):
    c=db.cursor(row_factory=dict_row)
    context(c,'Aurora','Ana')
    def call(op,args,session='synthetic'):
        return manage(c,'Aurora','Ana',Operation(area=AREA,op=op,args=args),session)
    for expiration,session in [(-1,'synthetic'),(5,'wrong')]:
        pending['trial']=(time.monotonic()+expiration,('synthetic','Aurora','Ana'),b'fixture')
        try:call('download',dict(grant='trial'),session)
        except HTTPException as e:assert e.status_code==403
        else:raise AssertionError()
    assert call('download',dict(grant='trial'))['zip']
    try:call('download',dict(grant='trial'))
    except HTTPException as e:assert e.status_code==403
    else:raise AssertionError()
    print('Expiração, vínculo à sessão, uso único e auditoria em rollback OK')
