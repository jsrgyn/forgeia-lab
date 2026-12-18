from library import *
from backlog import connect,dict_row,context
import json,base64
with connect() as db:
    c=db.cursor(row_factory=dict_row)
    for project,person in [('Aurora','Ana'),('Boreal','Bia')]:
        context(c,project,person)
        org=c.execute("SELECT org_id FROM lab_orgs").fetchone()['org_id']
        entries=c.execute("SELECT info FROM admin_log WHERE area=%s",(AREA,)).fetchall()
        encoded=json.dumps([entries,items(c)]).encode()
        keys=[Path('/run/secrets/library_'+project).read_bytes()]
        for r in entries:
            if ref:=r['info'].get('item',{}).get('ref'):
                keys.append(secret(org,project,ref))
        assert all(k not in encoded and k.hex().encode() not in encoded and base64.b64encode(k) not in encoded for k in keys)
        print(project,'auditoria e projeção sem material do cofre',len(entries))
    context(c,'Aurora','Ana')
    org=c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id']
    current=items(c)
    suspended=next(r for r in current.values() if r['status']=='Suspenso' and not r['dependency'])
    available(current,suspended['id'],existing=True)
    from fastapi import HTTPException
    for state in ('Revogado','Suspenso'):
        key=next(r['id'] for r in current.values() if r['status']==state)
        try:
            execute(c,org,'Aurora','Ana',key,'Lua')
        except HTTPException as e:
            assert e.status_code==409
        else:
            raise AssertionError('Chamada direta indevida')
    print('Chamada direta recusada')
