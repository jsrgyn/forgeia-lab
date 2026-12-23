import databases48 as db,data73
alias='dados73'
view=call(db.AREA,'Ana')
if not any(x['active'] and x['alias']==alias for x in view['records']):
    call(db.AREA,'Ana','register',**dict(db.template('PostgreSQL'),alias=alias,default=False,sector=view['sector'],agents=[]))
refused(lambda:soc('Ana','analyze',alias='inexistente73',seed=42),409)
refused(lambda:data73.profile(dict(rows=[dict(id=1,grupo='A',valor=2,nome='Fictício')]),{}),422)
for dist in ('Normal','Uniforme'):
    def run(seed):return soc('Ana','analyze',alias=alias,seed=seed,distribution=dist)
    result=run(42)
    assert result==run(42)
    assert result['dataset']!=run(43)['dataset']
    assert result['quality']==dict(total=121,duplicates=1,nulls=1)
    assert result['anomalies']==[17,82],result
    assert result['metrics']['Linhas limpas']==119
    assert set(result['trace'].values())=={result['origin']['query']}
    assert set(result['metrics'])<=result['trace'].keys()
    print(dist,result['dataset'],result['metrics'])
assert not call(A,'Bia',project='Boreal')['reports']
