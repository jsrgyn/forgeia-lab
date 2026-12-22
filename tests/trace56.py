"""Etapa 56: rastreia um pedido de conteúdo fictício na Agência de Marketing até a aprovação humana.
Diagnóstico não destrutivo: tudo em uma transação desfeita ao final."""
import json,time
from admin import manage,Operation
from catalog import connect,dict_row
from fastapi import HTTPException
import units

def call(c,actor,area,op='list',**args):
    view=manage(c,'Boreal',actor,Operation(area=area))
    if op=='list':return view
    return manage(c,'Boreal',actor,Operation(area=area,op=op,args=args,expected=view['version']))

def refused(fn):
    try:fn()
    except HTTPException as e:return e.status_code
    raise AssertionError('esperava recusa')

with connect() as db:
    c=db.cursor(row_factory=dict_row)
    try:
        start=time.perf_counter()
        spec=json.dumps(call(c,'Bia',units.AREA)['templates'][units.MARKETING],ensure_ascii=False)
        unit=call(c,'Bia',units.AREA,'import',json=spec,token=call(c,'Bia',units.AREA,'preview',json=spec)['token'])
        pid=unit['process']
        call(c,'Bia','Designer','publish',id=pid)
        call(c,'Bia','Designer','activate',id=pid)
        r=call(c,'Eva','Designer','start',id=pid,delivery='D01 · Post fictício de lançamento · trace56')
        trail=[]
        while r['status']=='Aberta':
            n=r['queue'][0]
            action='approve' if n['release']=='Humano' and n['kind']!='Distribuir' else 'distribute'
            args=dict(id=r['id'],node=n['id'],fingerprint=r['fingerprint'],evidence='Rastreio 56 · '+n['event'])
            if n['event']=='Aprovação final':
                assert refused(lambda:call(c,'Eva','Designer','approve',**args))==403
            r=call(c,n['owner'],'Designer',action,**args)
            trail.append(f"{n['event']}:{n['owner']}:{action}")
        assert r['status']=='Concluída' and r['past'][-1]['op']=='approve'
        print('Rastreio concluído em',round(time.perf_counter()-start,3),'s:',' → '.join(trail))
        print('Lacunas: etapa Conteúdo é decisão humana sem geração por IA, revisão linguística, imagem, kit ou persona; ferramentas não são verificadas por kit.')
    finally:
        db.rollback()
