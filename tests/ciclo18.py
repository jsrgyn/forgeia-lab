from ciclo import Client
a=Client('Ana','IA · Conexões')
data=a.read()
assert len(data['providers'])==5 and len(data['personal'])==3
for p in data['providers']+data['personal']:
    cfg=dict(provider=p,model='modelo-lab',region='local',account='ficticia',quota=5,expires='2099-01-01')
    r=a.do('create',**cfg)
    k=r['id']
    assert not r['enabled'] and r['real']=='Não verificado'
    a.do('create',422,**cfg,cookie='recusar')
    a.do('run',403,id=k)
    if p in data['personal']:
        a.do('test',403,id=k)
        assert not r['ref']
        print(p,'automação recusada')
    else:
        for code in ('200','401','403','429','timeout'):
            x=a.do('test',id=k,case=code)
            assert x['last']==code and not x['enabled'] and x['real']=='Não verificado',x['last']
        assert a.do('test',id=k)['last']=='Cota esgotada'
        assert a.do('rotate',id=k)['ref']!=r['ref']
        ex=a.do('create',**dict(cfg,expires='2000-01-01'))
        assert a.do('test',id=ex['id'])['last']=='Expirado'
        print(p,'200 401 403 429 timeout cota rotação expiração OK')
    assert a.do('revoke',id=k)['ref'] is None
    a.do('test',409,id=k)
