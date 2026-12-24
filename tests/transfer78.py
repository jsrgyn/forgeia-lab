import sys,json,base64
from admin import Operation,manage
from catalog import connect,dict_row
from fastapi import HTTPException
import interop78,kits57,marketing70

def call(actor,op='list',area=interop78.AREA,**args):
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        view=manage(c,'Aurora',actor,Operation(area=area))
        if op=='list':return view
        return manage(c,'Aurora',actor,Operation(area=area,op=op,expected=view['version'],args=args))

if interop78.ENV=='simulation':
    x=next(k for k in call('Ana')['packages'] if k['name']==marketing70.KIT)
    p=next(p for p in x['personas'] if p['name']=='Rui')
    pack=call('Ana','export',kit=x['id'],persona=p['id'])
    print(json.dumps(pack))
else:
    assert interop78.ENV=='staging'
    pack=json.load(sys.stdin)
    def kit(actor='Ana',op='list',**args):return call(actor,op,kits57.AREA,**args)
    if not kit()['enabled']:kit(op='flag',enabled=True)
    if not any(x['name']=='Marketing' for x in kit()['items']['area']):
        kit(op='create',type='area',data=dict(name='Marketing'))
    for bad in [dict(archive='YWJj',binding='staging-local'),dict(archive=pack['archive'],binding='simulation-local')]:
        try:call('Lia','import',**bad)
        except HTTPException as e:assert e.status_code in (403,422)
        else:raise AssertionError()
    def load():return call('Lia','import',archive=pack['archive'],binding='staging-local')
    imported=load()
    assert pack['fingerprint']==imported['fingerprint'] and imported['binding']=='staging-local'
    refs=imported['refs']
    assert len(refs['skills'])==6 and len(refs['tools'])==8
    for t,ids in [('skill',refs['skills']),('tool',refs['tools']),('persona',[refs['persona']]),('kit',[refs['kit']])]:
        for i in ids:
            def status():return next(x for x in kit()['items'][t] if x['id']==i)
            if status()['status']=='Rascunho':kit('Lia','submit',type=t,id=i)
            if status()['status']=='Em revisão':
                try:kit('Lia','approve',type=t,id=i)
                except HTTPException as e:assert e.status_code==403
                else:raise AssertionError()
                kit('Ana','approve',type=t,id=i)
            if status()['status']=='Aprovado':kit('Davi','activate',type=t,id=i)
            item=status()
            assert item['status']=='Ativo' and len({item['author'],item['approver'],item['activator']})==3
    if not any(k['id']==refs['kit'] and k['personas'] for k in call('Ana')['packages']):
        kit(op='assign',type='kit',persona=refs['persona'],kit=refs['kit'],scope='organização',mode='conceder')
    again=load()['refs']
    assert set(again['skills'])==set(refs['skills']) and again['kit']==refs['kit']
    print('Homologação OK',pack['fingerprint'],len(refs['skills']),len(refs['tools']))
