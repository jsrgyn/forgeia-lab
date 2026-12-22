import sqlite3,psycopg
from unittest.mock import patch
from fastapi import HTTPException
import databases48 as d
from admin import manage,Operation
from catalog import connect,dict_row

def denied(status,fn):
    try:fn()
    except HTTPException as e:assert e.status_code==status,(e.status_code,status)
    else:raise AssertionError

def profile(engine):
    return dict(**d.template(engine),alias='dados',default=True,sector='Requisitos',agents=[])

for name in d.DRIVERS:
    p=d.Profile.model_validate(profile(name))
    result=d.execute(p,'test',{})
    print(d.ENV,name,result)
    if name not in d.REAL:
        assert 'isolado.invalid' in result['address'] and result['probe'].startswith('SELECT 1')
        denied(403,lambda:d.execute(p,'query',{}))
        continue
    assert d.execute(p,'metadata',{})['columns']==['id','label']
    assert d.execute(p,'query',dict(after=0,limit=1))['rows']==[dict(id=1,label='A***')]
    with d.connection(p) as db:
        try:db.execute('UPDATE sample SET label=label WHERE 1=0')
        except (sqlite3.OperationalError,psycopg.errors.InsufficientPrivilege,psycopg.errors.ReadOnlySqlTransaction):pass
        else:raise AssertionError
    denied(403,lambda:d.execute(p,'write',{}))
    denied(422,lambda:d.execute(p,'query',dict(after=0,limit=21)))
    if name=='PostgreSQL':
        original=psycopg.connect
        def wrong(**kw):
            kw.update(host='localhost',hostaddr=__import__('socket').gethostbyname('data48'))
            return original(**kw)
        with patch.object(psycopg,'connect',wrong):denied(502,lambda:d.execute(p,'test',{}))
        with patch.object(psycopg,'connect',lambda **kw:original(**dict(kw,user='revoked48'))):denied(502,lambda:d.execute(p,'test',{}))
print('Leitura, privilégios, escrita negada, limite, host TLS e conta inválida OK')
rows=[dict(**profile('PostgreSQL'),env=e,active=True) for e in ('staging','production')]
for row in rows:row['reference']=row['env']+'/reader'
assert d.resolve(rows,'dados','Requisitos','staging')['reference']!=d.resolve(rows,'dados','Requisitos','production')['reference']
denied(409,lambda:d.resolve(rows*2,'dados','Requisitos','production'))
if d.ENV=='simulation':
    with connect() as db,db.transaction(force_rollback=True):
        c=db.cursor(row_factory=dict_row)
        def send(op='list',who='Ana',**args):
            view=manage(c,'Aurora',who,Operation(area=d.AREA))
            if op=='list':return view
            return manage(c,'Aurora',who,Operation(area=d.AREA,op=op,args=args,expected=view['version']))
        agent=next(iter(send()['agents']))
        values=profile('PostgreSQL')
        values['agents']=[agent]
        send('register',**values)
        denied(409,lambda:send('register',**values))
        denied(409,lambda:send('test','Lia',alias='dados'))
        assert send('metadata',alias='',agent=agent)['table']=='sample'
        denied(403,lambda:send('test',alias='dados',agent='externo'))
        denied(403,lambda:send('write',alias='dados'))
        send('revoke',id=next(x['id'] for x in send()['records'] if x['alias']=='dados'))
        denied(409,lambda:send('query',alias='dados'))
        print('Setor, herança, revogação e alias ambíguo OK')
