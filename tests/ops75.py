d=soc('Lia','open')
key=d['id']
assert d['stage']=='Triagem humana' and d['analysis']['evidence']==[key] and not d['analysis']['executed']
refused(lambda:soc('Lia','fix',id=key),403)
refused(lambda:soc('Ana','approve',id=key),403)
r=soc('Lia','communicate',id=key)
assert 'chamado' in r['notice'] and r['changes']>=1,r
refused(lambda:soc('Lia','execute',id=key),403)
x=soc('Carla','execute',id=key)
assert x['restored'] and x['executor']=='Ivo' and len(x['popDone'])==3
assert [q['state'] for q in x['checks']]==['isolada','isolada','normal','normal']
p=soc('Lia','report',id=key)
assert p['file']['checks']['cached']==p['metrics']['total']*2
refused(lambda:soc('Lia','approve',id=key),403)
ok=soc('Ana','approve',id=key)
assert len(ok['timeline'])==5 and ok['stage']=='Aprovado'
assert not call(A,'Bia',project='Boreal')['cases']
print(key,r['notice'],ok['metrics'],ok['stage'])
