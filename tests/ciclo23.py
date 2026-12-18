from ciclo import Client,tag
a,l=Client('Ana','Designer'),Client('Lia','Designer')
name='Processo '+tag()
def node(k,kind,who,*deps,**args):
    return dict(id=k,kind=kind,owner=who,after=list(deps),**args)
def simulate(nodes,status=200):
    return a.do('simulate',status,name=name,nodes=nodes)
short=[node('triagem','Triagem','Ana',release='Líder',risk='Baixo'),node('a','Decisão','Ana','triagem'),node('b','Evento','Ana','triagem'),node('fim','Junção','Ana','a','b')]
simulate([node('x','Triagem','Ana','x')],409)
simulate([node('x','Correção','Ana')],409)
simulate([node('x','Triagem','Ana',minimum=3)],409)
full=[node(str(i),kind,person,*([str(i-1)] if i else [])) for i,(kind,person) in enumerate(zip(['Especificação','Viabilidade','Plano','Código','Revisão técnica','QA','Documentação','Implantação'],['Ana','Rui','Rui','Lia','Rui','Carla','Ana','Davi']))]
simulate([*full[:-1],dict(full[-1],release='Orquestrador',risk='Baixo')],403)
simulate([*full[:-1],dict(full[-1],after=['1'])],409)
simulate(full)
flow=simulate(short)
assert flow['waves']==[['triagem'],['a','b'],['fim']]
a.do('activate',409,id=flow['id'])
a.do('publish',id=flow['id'])
a.do('activate',id=flow['id'])
instance=l.do('start',id=flow['id'],delivery='v1')
assert simulate(short)['version']>instance['version']
d=dict(id=instance['id'],fingerprint=instance['fingerprint'])
a.do('approve',403,node='triagem',evidence='teste',**d)
r=a.do('distribute',node='triagem',evidence='baixo risco',**d)
assert r['past'][0]['actor']=='Líder' and len(r['queue'])==2
assert a.do('approve',node='a',evidence='teste',**d)['votes']['a']==['Ana']
r=l.do('change',evidence='v2',**d)
assert not r['votes'] and not r['done'] and r['version']==flow['version']
a.do('approve',409,node='b',evidence='teste',**d)
d['fingerprint']=r['fingerprint']
a.do('return',node='triagem',evidence='corrigir',**d)
a.do('return',409,node='triagem',evidence='corrigir',**d)
a.do('reject',422,node='triagem',evidence=' ',**d)
assert a.do('reject',node='triagem',evidence='pendência',**d)['status']=='Rejeitada'
print('Líder, paralelo, junção, implantação humana, versão, alteração, devolução e rejeição OK')
