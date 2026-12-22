"""Etapa 54: agência de marketing ainda configurável e isolada. Transação desfeita ao final."""
import json
from admin import manage,Operation
from catalog import connect,dict_row
import units
from fastapi import HTTPException

def call(c,project,actor,op='list',**args):
    view=manage(c,project,actor,Operation(area=units.AREA))
    if op=='list':return view
    return manage(c,project,actor,Operation(area=units.AREA,op=op,args=args,expected=view['version']))

def status(fn):
    try:fn()
    except HTTPException as e:return e.status_code
    raise AssertionError('esperava recusa')

with connect() as db:
    c=db.cursor(row_factory=dict_row)
    try:
        view=call(c,'Boreal','Bia')
        spec=view['templates'][units.MARKETING]
        assert [s['label'] for s in spec['steps']]==['Briefing','Conteúdo','Design','Revisão','Aprovação final']
        text=json.dumps(spec,ensure_ascii=False)
        assert not any(x in text for x in ('Git','Implantação','token','@'))
        assert status(lambda:call(c,'Boreal','Bia','preview',json=json.dumps(dict(spec,schema=999))))==422
        assert status(lambda:call(c,'Boreal','Eva','preview',json=text))==403
        preview=call(c,'Boreal','Bia','preview',json=text)
        unit=call(c,'Boreal','Bia','import',json=text,token=preview['token'])
        assert unit['enabled'] and len(unit['mapping'])>=4
        assert status(lambda:call(c,'Aurora','Bia'))==403
        undone=call(c,'Boreal','Bia','undo',id=unit['id'])
        print('Agência de Marketing: modelo de 5 etapas, prévia, importação, isolamento e reversão OK')
    finally:
        db.rollback()
