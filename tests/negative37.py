import io,zipfile
from fastapi import HTTPException
import promotion
from admin import log
from backlog import context,dict_row
from db import connect

def refused(fn,code):
    try:fn()
    except HTTPException as exc:assert exc.status_code==code
    else:raise AssertionError()
for path in ('../escape','/absolute','config/test.exe','assets/indice.txt'):
    b=io.BytesIO()
    with zipfile.ZipFile(b,'w') as z:
        entry=zipfile.ZipInfo(path)
        entry.external_attr=0o120777<<16
        z.writestr(entry,b'test')
    refused(lambda:promotion.archive(b.getvalue()),422)
a,b='obj-'+'a'*24,'obj-'+'b'*24
def item(k,dep):return dict(id=k,label='A',requires=[dep],data={},type='Documentos')
items={a:item(a,b),b:item(b,a)}
result,_,_=promotion.plan(items,{}, {},{})
assert result==items
refused(lambda:promotion.plan(items,items,{a:dict(action='criar')},{}),409)
refused(lambda:promotion.plan(items,{},{a:dict(action='ignorar')},{}),409)
with connect() as db:
    c=db.cursor(row_factory=dict_row)
    context(c,'Aurora','Ana')
    org=c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id']
    initial=promotion.state(c)
    try:
        with db.transaction():
            promotion.apply(c,org,'Ana','apply',items,{},log)
            assert promotion.state(c)!=initial
            raise RuntimeError('falha intermediária')
    except RuntimeError:pass
    assert promotion.state(c)==initial
print('Caminhos, link, conflito, dependência ausente, ciclo e rollback OK')
