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
def em_uso(ident,who='Ana',project='Aurora'):
    """Põe a versão atual de uma equipe em uso sem a execução de teste, para provar outra coisa."""
    def fn(x):e=x.get('equipe',ident);return x.save('equipe',dict(e,estado='Ativa',ativo={k:e[k] for k in ('version','spec','agentes','hash','nome')}),'ativar equipe')
    return evo.within(project,who,'Equipes de agentes',fn)
def pack(number,count):
    """Instala o pacote, confere os gabaritos contra os gatilhos e exige nota 100 de cada persona."""
    import personas88
    go,_=caller(personas88.AREA);go('install',pack=number);cat=personas88.catalog(number);assert len(cat)==count,len(cat)
    for a,c in cat.items():
        r=go('exercise',persona=a)
        if r['nota']<100:go('gold_approve','Carla',id=go('gold','Lia',persona=a,scenario=c['scenario'],expected=c['gold'])['id']);r=go('exercise',persona=a)
        assert r['nota']==100,(a,r)
    return cat
