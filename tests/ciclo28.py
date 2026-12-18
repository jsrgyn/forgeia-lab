from ciclo import Client
area='Fábrica de Software'
a=Client('Ana',area)
Client('Bia',area).read(403)
Client('Lia',area).do('install',403)
a.do('corrigir',403)
r=a.read()
assert r['cards'][-1]['code']=='D04' and r['cards'][-1]['state']=='Aguarda resposta'
assert r['cards'][2]['deps']==['D02'] and r['cards'][1]['state']=='Devolvida'
assert r['records'] and all(set(x['manifest']['demandas'])=={'D01'} and x['digest']!=x['rollback'] for x in r['records'])
key=a.do('install')['id']
s=next(x for x in Client('Ana','Designer').read()['records'] if x['id']==key)
assert s['status']=='Simulado' and len(s['waves'])==11
print('11 etapas, isolamento, suporte, D01 selecionada e D02–04 pendentes OK')
