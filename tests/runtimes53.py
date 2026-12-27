# Prefixed by tests/runtimes53.sh with REPORT (JSON of lab53) and FILES (fixtures in base64).
import base64,copy
from fastapi import HTTPException
import runtimes53 as r,qa50
from admin import manage,Operation
from catalog import connect,dict_row

def denied(status,fn):
    try:fn()
    except HTTPException as e:assert e.status_code==status,(e.status_code,status,e.detail)
    else:raise AssertionError('esperava '+str(status))

with connect() as db,db.transaction(force_rollback=True):
    c=db.cursor(row_factory=dict_row)
    def send(who,area=r.AREA,op='list',**args):
        view=manage(c,'Aurora',who,Operation(area=area))
        if op=='list':return view
        return manage(c,'Aurora',who,Operation(area=area,op=op,args=args,expected=view['version']))
    for name,kind in (('ok.xml','XML'),('ok.yaml','YAML'),('ok.csv','CSV'),('ok.json','JSON'),('ok.txt','TXT')):
        assert send('Lia',op='validate',format=kind,data=FILES[name])['ok'],name
        assert not send('Lia',op='validate',format=kind,data=FILES[name.replace('ok','bad')])['ok'],name
    denied(403,lambda:send('Lia',op='declare',runtime='Python',version='3.12',commands=['test']))
    denied(422,lambda:send('Rui',op='declare',runtime='Python',version='3.12',commands=['deploy']))
    send('Rui',op='declare',runtime='Python',version='3.12',commands=['lint','test','run'],lock=REPORT_LOCK)
    bad=copy.deepcopy(REPORT);bad['isolation']['sem rede']=False
    denied(409,lambda:send('Rui',op='report',report=bad))
    out=send('Rui',op='report',report=REPORT)
    assert out['counts']==dict(passou=31,falhou=0,bloqueado=10),out
    view=send('Rui')
    assert view['runtimes']['Python']['installed'] and not view['runtimes']['Java']['installed'] and view['runtimes']['Java']['image'] is None
    agent=next(k for k,v in view['agents'].items() if v.split(' · ')[0]=='João')
    send('Rui',op='assign',report=view['reports'][0]['id'],agent=agent)
    assert send('Rui')['assignments'][0]['name'].split(' · ')[0]=='João'
    q=send('Carla',qa50.AREA,'import',format='junit',content=REPORT['content'],sha=REPORT['sha'],artifact=REPORT['artifact'],
           environment='runner isolado',tests=REPORT['runner'],pipeline='runtimes53',tool='Runtimes isolados')
    assert q['counts']['passou']==31 and q['counts']['pulado']==10 and not q['defects'],q
    print('Formatos válidos e inválidos na API, declaração restrita, isolamento exigido, relatório 31/0/10, agente João e QA com 10 pulados OK')
