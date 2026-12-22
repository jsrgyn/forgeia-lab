import json,psycopg
from fastapi import HTTPException
import bi52 as b,bi52job,databases48 as d
from admin import manage,Operation
from catalog import connect,dict_row

REFERENCE={'Técnico':dict(rate=0.6667,hours=12.0,numerator=2,denominator=3,nulls=1),'QA':dict(rate=0.5,hours=15.0,numerator=1,denominator=2,nulls=0)}

def denied(status,fn):
    try:fn()
    except HTTPException as e:assert e.status_code==status,(e.status_code,status,e.detail)
    else:raise AssertionError('esperava '+str(status))

with connect() as db,db.transaction(force_rollback=True):
    c=db.cursor(row_factory=dict_row)
    def send(who,area,op='list',project='Aurora',**args):
        view=manage(c,project,who,Operation(area=area))
        if op=='list':return view
        return manage(c,project,who,Operation(area=area,op=op,args=args,expected=view['version']))
    send('Ana',d.AREA,'register',**dict(d.template('PostgreSQL'),alias='bi',default=False,sector='Requisitos',agents=[]))
    nov=dict(alias='bi',start='2026-11-01',end='2026-12-01')
    r=send('Ana',b.AREA,'compute',sectors=['Técnico','QA'],**nov)
    for s,ref in zip(r['sql'],REFERENCE.values()):
        assert (s['rate'],s['hours'],s['numerator'],s['denominator'],s['nulls'])==(ref['rate'],ref['hours'],ref['numerator'],ref['denominator'],ref['nulls']),s
    assert all(x['match'] for x in r['comparison']) and 'rows' not in r
    assert r['quality']==dict(rows=9,duplicates=1,null_returns=1,null_approved=1),r['quality']
    print('Referência Técnico 2/3=0.6667 e 12 h, QA 1/2=0.5 e 15 h. SQL e Python conferem. 1 duplicada, 1 nulo e 1 sem aprovação OK')
    z=send('Ana',b.AREA,'compute',sectors=['Técnico'],alias='bi',start='2026-12-01',end='2026-12-31')
    assert z['sql'][0]['rate'] is None and z['sql'][0]['hours'] is None and z['comparison'][0]['match']
    denied(403,lambda:send('Ana',b.AREA,'compute',sectors=['Implantação'],**nov))
    denied(409,lambda:send('Carla',b.AREA,'compute',sectors=['QA'],**nov))
    denied(409,lambda:send('Lia',b.AREA,'compute',sectors=['Técnico'],**nov))
    denied(422,lambda:send('Ana',b.AREA,'compute',sectors=['Técnico'],alias='bi',start='2026-01-01',end='2026-12-01'))
    p=b.source(c,None,'Aurora','Ana','bi')
    with d.connection(p) as conn:
        try:conn.execute('SELECT responsible FROM work_items')
        except psycopg.errors.InsufficientPrivilege:pass
        else:raise AssertionError('coluna restrita legível')
    print('Denominador zero indefinido, linha fora do papel, alias de outro setor, período longo e coluna restrita no banco OK')
    denied(403,lambda:send('Ana',b.AREA,'ai',metric='x',aggregates={},rows=[{'demand':'D1'}]))
    denied(403,lambda:send('Ana',b.AREA,'ai',metric='x',aggregates={'Técnico':[1,2]}))
    assert send('Ana',b.AREA,'ai',metric='x',aggregates={'Técnico':0.6667,'QA':None})['sent'] is False
    report=send('Ana',b.AREA,'report',sectors=['Técnico','QA'],**nov)['id']
    stored=next(x for x in send('Ana',b.AREA)['reports'] if x['id']==report)
    assert '| Técnico | 0.6667 | 2 | 3 | 12.0000 | 1 |' in stored['markdown'] and '<svg' in stored['svg']
    assert 'Lia' not in stored['markdown'] and 'Rui' not in stored['markdown']
    denied(403,lambda:send('Ana',b.AREA,'review',id=report,decision='Aprovado'))
    denied(403,lambda:send('Carla',b.AREA,'bi',platform='Power BI',operation='publish',report=report))
    denied(403,lambda:send('Ana',b.AREA,'bi',platform='Power BI',operation='publish',report=report))
    send('Ana',b.AREA,'consent',platform='Power BI',operation='publish',report=report)
    denied(409,lambda:send('Ana',b.AREA,'bi',platform='Power BI',operation='publish',report=report))
    send('Carla',b.AREA,'review',id=report,decision='Aprovado')
    out=send('Ana',b.AREA,'bi',platform='Power BI',operation='publish',report=report)
    assert out['request'].endswith('/imports') and 'nada foi enviado' in out['status']
    denied(403,lambda:send('Carla',b.AREA,'bi',platform='Tableau',operation='refresh'))
    denied(403,lambda:send('Lia',b.AREA,'consent',platform='Tableau',operation='refresh'))
    assert send('Carla',b.AREA,'bi',platform='Qlik',operation='read')['request'].startswith('Engine API')
    assert not send('Bia',b.AREA,project='Boreal')['reports']
    denied(409,lambda:send('Bia',b.AREA,'compute',project='Boreal',sectors=['Técnico'],**nov))
    print('Agregados apenas, relatório reprodutível, revisão independente, consentimento, permissões ler, atualizar e publicar OK')
    job=send('Ana',b.AREA,'export',sectors=['Técnico','QA'],**nov)['job']
    print('JOB='+json.dumps(job,default=str))
