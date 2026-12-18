from ciclo import Client,tag
a=Client('Ana','Pessoas e agentes')
l=Client('Lia',a.area)
l.do('create',403,name='Teste',function='QA',human='Ana')
def create(kind):
    i=a.do('create',name='Chefia '+tag(),function=kind,human='Ana',level='Líder')['id']
    a.do('activate',409,id=i)
    a.do('validate',id=i)
    a.do('activate',id=i)
    return i
i=create('Analista')
j=create('Programador')
k=create('Analista')
a.do('pause',id=i)
a.do('activate',id=i)
a.do('drain',id=i)
a.do('disable',id=i)
assert next(r for r in a.read()['records'] if r['id']==i)['status']=='Inativo'
print('Lideranças, competências, pausa, drenagem, inativação e acesso OK')
