from ciclo import Client,tag
import json,time
AREA='Nova unidade'
SOFT='Fábrica de Software'
MARK='Agência de Marketing'
def wizard(admin,name):
    spec=admin.read()['templates'][name]
    text=json.dumps(spec,ensure_ascii=False)
    assert all(x not in text for x in ('Ana','Bia','João','credential','"id"','token','@'))
    admin.do('preview',422,json=json.dumps(dict(spec,schema=999)))
    admin.do('preview',422,json=json.dumps(dict(spec,token='falso')))
    preview=admin.do('preview',json=text)
    admin.do('import',409,json=text,token='obsoleto')
    return admin.do('import',json=text,token=preview['token'])
def run(admin,author,unit,other):
    manager=Client(admin,'Designer')
    owner=Client(author,'Designer')
    pid=unit['process']
    other.do('publish',404,id=pid)
    manager.do('publish',id=pid)
    manager.do('activate',id=pid)
    r=owner.do('start',id=pid,delivery='D01 · '+unit['name']+' · '+tag())
    Client(admin,AREA).do('undo',409,id=unit['id'])
    t=time.perf_counter()
    while r['status']=='Aberta':
        n=r['queue'][0]
        action='approve' if n['release']=='Humano' and n['kind']!='Distribuir' else 'distribute'
        args=dict(id=r['id'],node=n['id'],fingerprint=r['fingerprint'],evidence='Ensaio independente · '+n['event'])
        if n['event']=='Aprovação final':
            owner.do('approve',403,**args)
        r=Client(n['owner'],'Designer').do(action,**args)
    assert r['status']=='Concluída'
    assert r['past'][-1]['op']=='approve'
    print(unit['name'],len(r['done']),'etapas',r['id'],round(time.perf_counter()-t,3),'s de HTTP simulado')
    return r
a,b=Client('Ana',AREA),Client('Bia',AREA)
Client('Lia',AREA).read(403)
for client,name in [(a,SOFT),(b,MARK)]:
    for item in client.read()['records']:
        if item['enabled'] and item['name']==name:
            raise SystemExit('Unidade já ativa. Usar pilha nova para repetir.')
test=wizard(b,MARK)
b.do('undo',id=test['id'])
units=[wizard(a,SOFT),wizard(b,MARK)]
assert len({test['id'],*[u['id'] for u in units]})==3
for client,unit in zip(('Ana','Bia'),units):
    view=Client(client).read()
    links=[x for x in view['links'] if x['node']==unit['sector']]
    assert sum(x['duty']=='Líder' for x in links)==sum(x['duty']=='Orquestrador' for x in links)==2
    assert not any(x['id']==units[client=='Ana']['id'] for x in view['nodes'])
first=run('Ana','Lia',units[0],Client('Bia','Designer'))
second=run('Bia','Eva',units[1],Client('Ana','Designer'))
assert len(first['done'])==11 and len(second['done'])==5
assert not set(first['done'])&set(second['done'])
assert second['past'][-1]['actor']=='Bia'
assert not any('Git' in str(n) or 'Implantação' in str(n) for n in second['nodes'])
print('Referências locais, versão, reversão, isolamento e assinatura final OK')
