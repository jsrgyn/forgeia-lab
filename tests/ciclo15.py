from ciclo import Client,tag
area='Biblioteca'
a,r,b=Client('Ana',area),Client('Rui',area),Client('Bia',area)
name='Ficha '+tag()
def draft(adapter,tab='Ferramentas',**kw):
    return a.do('draft',tab=tab,name=name,adapter=adapter,**kw)['id']
def publish(i):
    a.do('validate',id=i)
    a.do('review',403,id=i)
    r.do('review',id=i)
    a.do('publish',id=i)
def read(i):
    return next(x for x in a.read()['records'] if x['id']==i)
i=draft('Validar formulário')
publish(i)
assert a.do('run',id=i,value='Lua Azul')['válido']
assert not a.do('run',id=i,value='1')['válido']
b.do('run',409,id=i)
j=draft('Consultar catálogo',dependency=i)
publish(j)
assert name in a.do('run',id=j,value=name)['itens']
assert name in a.do('preview',id=i)['dependentes']
a.do('suspend',id=i)
a.do('run',409,id=i)
a.do('run',409,id=j)
a.do('import',422,id=i)
a.do('draft',422,name=name,tab='Integrações',adapter='Conector local',url='https://invalid.invalid')
a.post('library/Aurora',{},405)
extra=draft('Consultar catálogo')
publish(extra)
a.do('suspend',id=extra)
a.do('revoke',id=i)
k=draft('Conector local','Integrações')
a.do('validate',409,id=k)
a.do('rotate',id=k)
publish(k)
before=read(k)
a.do('rotate',id=k)
after=read(k)
assert before['ref']!=after['ref'] and before['digest']==after['digest']
assert a.do('run',id=k,value='Sol Verde')['válido']
assert not read(a.do('clone',id=k)['id'])['ref']
a.do('revoke',id=k)
assert not read(k)['ref']
a.do('run',409,id=k)
m=draft('Condição','Regras',threshold='4')
publish(m)
assert not a.do('run',id=m,value='3')['atende']
a.do('run',422,id=m,value='1+2')
a.do('deprecate',id=m)
print('Ferramentas, dependência, suspensão, URL, importação, isolamento, revisão, rotação, clone, revogação e condição OK')
