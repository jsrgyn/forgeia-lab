import ceo77
def sources():
    with connect() as conn:
        c=conn.cursor(row_factory=dict_row)
        manage(c,'Aurora','Ana',Operation(area=A))
        return c.execute("SELECT seq,area,md5(info::text) hash FROM admin_log WHERE area=ANY(%s) ORDER BY seq",(list(ceo77.PANELS),)).fetchall()
before=sources()
p=soc('Lia','plan',quarter='2027-T1',budget=2500000)
assert len(p['okrs'])==3 and not p['decision']
b=p['snapshot']
assert set(b['indicators'])==set(ceo77.SOURCES)
evidence={(x['seq'],x['area']) for x in before}
for k,v in b['indicators'].items():
    assert v['count']==len(v['evidence'])>0,k
    assert all((x['seq'],x['area']) in evidence for x in v['evidence'])
    assert v['verified']==sum(x['quality'] for x in v['evidence'])
    assert v['pending']==sum(x['pending'] for x in v['evidence'])
assert sum(x['capacity'] for x in b['agents'])==b['capacity']
assert sum(x['cost'] for x in b['jobs'])==b['spent']
assert all(x['reserve']+x['allocation']==p['budget'] for x in p['scenarios'].values())
assert p['scenarios']['Base']['reserve']==500000
args=dict(id=p['id'],scenario='Base',reason='Preservar a reserva para contingências')
refused(lambda:soc('Lia','decide',**args),403)
refused(lambda:soc('Ana','decide',id=p['id'],scenario='Base',reason=''),422)
assert soc('Ana','decide',**args)['decision']['person']=='Ana'
refused(lambda:soc('Ana','decide',**args),409)
assert not call(A,'Bia',project='Boreal')['plans']
assert sources()==before
print('Direção OK',p['id'],len(before),b['capacity'],b['spent'],{k:v['count'] for k,v in b['indicators'].items()})
