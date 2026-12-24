import uuid
import admin,rag81
from catalog import connect,dict_row
from fastapi import HTTPException
assert rag81.ENV=='simulation'
alias='horta-'+uuid.uuid4().hex[:7]
def call(op='list',actor='Ana',project='Aurora',**args):
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        def apply(cmd):return admin.manage(c,project,actor,cmd)
        view=apply(admin.Operation(area=rag81.AREA))
        if op=='list':return view
        r=apply(admin.Operation(area=rag81.AREA,op=op,args=dict(args,alias=alias),expected=view['version']))
    if 'ticket' in r:rag81.schedule(project,actor,r).result(25)
    return r

def refused(status,op,**args):
    try:call(op,**args)
    except HTTPException as e:assert e.status_code==status,e
    else:raise AssertionError(op)

def state():return next(x for x in call()['configs'] if x['alias']==alias)
pool=call()['agents']
agent=next(k for k,v in pool.items() if v=='Rui agente')
other=next(k for k in pool if k!=agent)
def ask(question,**args):return call('search',agent=agent,question=question,**args)['hits']
call('wizard',name='Horta',agent=agent,dimension=256)
assert state()['active'],state()['job']
for mode in rag81.MODES:
    h=ask('prazo revisão mudas',mode=mode)[0]
    assert 'quarenta dias' in h['text'] and h['source']=='Mudas'
    print(mode,h['score'])
refused(403,'search',agent=other,question='mudas')
refused(403,'search',agent=agent,actor='Bia',project='Boreal',question='mudas')
refused(403,'search',agent=agent,actor='Carla',question='mudas')
def ingest(text):
    call('ingest',title='Canteiro',body=text,category='Manuais',format='md',rights=True,license='Própria')
ingest('# Rega\nRegar lavanda nas manhãs.')
assert ask('lavanda',section='Rega')[0]['version']==1
assert not ask('lavanda',category='SQL')
ingest('# Rega\nRegar tulipas nas manhãs.')
assert not ask('lavanda') and ask('tulipas')[0]['version']==2
call('reindex')
call('rollback')
assert ask('tulipas')
call('provider')
assert not state()['active']
refused(409,'search',question='tulipas',agent=agent)
call('reindex')
assert state()['job']['status']=='Falha' and state()['job']['attempt']==2
call('provider')
call('dimension',dimension=128)
assert state()['dimension']==128 and ask('tulipas')
call('remove',title='Canteiro')
assert not ask('tulipas')
call('reindex')
call('rollback')
assert not ask('tulipas')
refused(403,'ingest',title='Rejeitar',body='senha secreta',category='Regras',format='txt',rights=True,license='Própria')
print(alias,pool[agent],state()['count'],'fonte vigente, dimensão 128, revogação, retorno e isolamento OK')
