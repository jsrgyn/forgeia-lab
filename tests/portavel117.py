"""Etapa 117 · nome repetido não impede a exportação: o segundo item sai numerado, com identificador próprio e estável."""
import json,uuid
import admin,backlog,portable,model_profiles
from catalog import connect,dict_row
with connect() as db,db.transaction(force_rollback=True):
    c=db.cursor(row_factory=dict_row);backlog.context(c,'Aurora','Ana');org=c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id'];before=portable.inventory(c,org,'Aurora')
    item=c.execute("SELECT info->'item' item FROM admin_log WHERE area=%s AND info ? 'item' ORDER BY seq LIMIT 1",(model_profiles.AREA,)).fetchone()['item'];name='Repetido '+uuid.uuid4().hex[:6]
    for _ in range(3):admin.log(c,org,'Ana',model_profiles.AREA,'ensaio',dict(item=dict(item,id=uuid.uuid4().hex,name=name)))
    after=portable.inventory(c,org,'Aurora');new=[v['label'] for k,v in after.items() if k not in before];assert new==[name,name+' (2)',name+' (3)'],new
    assert portable.inventory(c,org,'Aurora')==after and all(after[k]==v for k,v in before.items())
    for p,w in (('Aurora','Ana'),('Boreal','Bia')):
        backlog.context(c,p,w);org=c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id'];o=portable.inventory(c,org,p);assert len(portable.close(o,list(o)))==len(o)   # exportação completa sem dependência solta
print('portavel117 OK')
