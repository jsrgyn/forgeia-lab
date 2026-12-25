"""Apoio dos testes das etapas 88+: chamada por área e recusa esperada."""
import evo
from fastapi import HTTPException
def caller(area,project='Aurora'):
    def go(op='list',who='Ana',p=project,area_=area,**k):return evo.call(p,who,area_,op,k)
    def no(code_,text_,op,who='Ana',p=project,area_=area,**k):
        try:go(op,who,p,area_,**k)
        except HTTPException as e:
            assert e.status_code==code_ and text_ in str(e.detail),(e.status_code,e.detail);return str(e.detail)
        raise AssertionError('esperava recusa: '+text_)
    return go,no
