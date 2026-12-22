# Prefixed by tests/qa50.sh with RUNS={'v1':...,'v2':...,'perf':...} produced by the isolated runner.
import json
from fastapi import HTTPException
import qa50 as q
from admin import manage,Operation
from catalog import connect,dict_row

def denied(status,fn):
    try:fn()
    except HTTPException as e:assert e.status_code==status,(e.status_code,status,e.detail)
    else:raise AssertionError('esperava '+str(status))

JUNIT='''<testsuites><testsuite name="cypress"><testcase name="login"/><testcase name="busca"><failure message="timeout">x</failure></testcase>
<testcase name="filtro"><skipped/></testcase><testcase name="menu"><flakyFailure message="retry"/></testcase><testcase name="api"><error message="500"/></testcase></testsuite></testsuites>'''
K6=json.dumps({'metrics':{'http_req_duration':{'avg':12.1,'min':2,'med':10,'max':90,'p(90)':30,'p(95)':41.5},
    'http_reqs':{'count':300,'rate':60},'http_req_failed':{'value':0},'checks':{'passes':300,'fails':0,'value':1}}})
JTL='timeStamp,elapsed,label,responseCode,success\n1,10,GET clientes,200,true\n2,12,GET clientes,500,false\n3,9,POST cliente,201,true\n'
JENKINS=json.dumps({'suites':[{'cases':[{'className':'lab.Api','name':'lista','status':'PASSED'},{'className':'lab.Api','name':'cria','status':'REGRESSION','errorDetails':'422'}]}]})
POSTMAN=json.dumps({'info':{'name':'lab','schema':'https://schema.getpostman.com/json/collection/v2.1.0/collection.json'},
    'item':[{'name':'pasta','item':[{'name':'listar','request':{'method':'GET','url':'http://127.0.0.1/clientes'}}]}]})
INSOMNIA=json.dumps({'_type':'export','__export_format':4,'resources':[{'_type':'request','name':'criar','method':'POST'},{'_type':'workspace','name':'w'}]})

assert [r['status'] for r in q.junit(JUNIT)]==['passou','falhou','pulado','instável','falhou']
denied(422,lambda:q.junit('<!DOCTYPE x [<!ENTITY a "b">]><testsuite/>'))
assert q.k6(K6)[1]['p95']==41.5 and all(r['status']=='passou' for r in q.k6(K6)[0])
assert [r['status'] for r in q.jtl(JTL)[0]]==['instável','passou'] and q.jtl(JTL)[1]['errors']==1
assert [r['status'] for r in q.jenkins(JENKINS)]==['passou','falhou']
assert q.collection(POSTMAN)==('Postman',['GET listar']) and q.collection(INSOMNIA)==('Insomnia',['POST criar'])
for name,m in q.MANAGEMENT.items():
    if m['request']:
        r=m['request'](dict(title='t',detail='d',statuses=['passou','falhou']))
        assert r['method']=='POST' and r['path'].startswith('/'),name
assert q.MANAGEMENT['Jira Cloud']['request'](dict(title='t',detail='d',statuses=[]))['body']['fields']['description']['type']=='doc'
assert type(q.MANAGEMENT['Jira Data Center']['request'](dict(title='t',detail='d',statuses=[]))['body']['fields']['description']) is str
print('JUnit com cinco situações, DTD recusado, k6, JTL, Jenkins, Postman, Insomnia e contratos por edição OK')

v1,v2,perf=RUNS['v1'],RUNS['v2'],RUNS['perf']
assert v1['sha']==v2['sha']==perf['sha']
with connect() as db,db.transaction(force_rollback=True):
    c=db.cursor(row_factory=dict_row)
    def send(who,op='list',project='Aurora',**args):
        view=manage(c,project,who,Operation(area=q.AREA))
        if op=='list':return view
        return manage(c,project,who,Operation(area=q.AREA,op=op,args=args,expected=view['version']))
    def run(who,r,**extra):
        return send(who,'import',format='junit',content=r['content'],performance=r['performance'],sha=r['sha'],artifact=r['artifact'],
            environment=r['environment'],tests=r['runner'],pipeline=r['pipeline'],fixture=r['fixture'],tool='Runner isolado',**extra)
    denied(403,lambda:send('Lia','case',name='API-001 listar clientes paginados',requirement='D01',mandatory=True,type='API'))
    denied(422,lambda:send('Carla','case',name='x',requirement='D999999',mandatory=True))
    for n,t in [('API-001 listar clientes paginados','API'),('API-002 criar cliente válido','API'),('API-003 recusar cliente sem nome','API'),
                ('PERF-001 p95 abaixo de 200 ms','Desempenho'),('PERF-002 sem erros sob carga','Desempenho')]:
        send('Carla','case',name=n,requirement='D01',mandatory=True,type=t)
    sha=v1['sha']
    g=q.gate(q.state(c,'Aurora'),sha)
    assert g['evidence']=='Bloqueada' and all('sem teste' in x for x in g['reasons']),g
    denied(403,lambda:run('Lia',v1))
    denied(403,lambda:send('Carla','import',format='junit',content=v1['content'],sha=sha,artifact=v1['artifact'],pipeline='rm-rf',tool='Runner isolado'))
    first=run('Carla',v1)
    assert first['counts']['falhou']==1 and len(first['defects'])==1
    defect=first['defects'][0]
    denied(403,lambda:send('Carla','fix',id=defect,sha=sha))
    send('Lia','fix',id=defect,sha=sha)
    second=run('Carla',v2)
    assert second['counts']['passou']==3 and not second['defects']
    denied(403,lambda:send('Lia','retest',id=defect,execution=second['id']))
    assert send('Carla','retest',id=defect,execution=second['id'])['status']=='Fechado'
    view=send('Carla')
    old=next(e for e in view['executions'] if e['id']==first['id'])
    assert [r['status'] for r in old['results']].count('falhou')==1,'reprovação anterior preservada'
    d=next(x for x in view['defects'] if x['id']==defect)
    assert [h['status'] for h in d['history']]==['Aberto','Corrigido','Fechado']
    g=q.gate(q.state(c,'Aurora'),sha)
    assert g['reasons']==['PERF-001 p95 abaixo de 200 ms: sem teste','PERF-002 sem erros sob carga: sem teste'],g
    denied(409,lambda:send('Carla','signoff',sha=sha))
    p=run('Carla',perf)
    assert p['counts']['passou']==2
    for tool,fmt,content in [('Cypress','junit',JUNIT),('k6','k6',K6),('JMeter','jtl',JTL),('Jenkins','jenkins',JENKINS),('Postman','collection',POSTMAN),('Insomnia','collection',INSOMNIA)]:
        r=send('Carla','import',format=fmt,content=content,sha='a'*40,artifact='sha256:'+'b'*64,environment='sintético',tool=tool,synthetic=True)
        assert not r['defects'],tool
    assert send('Carla','import',format='collection',content=POSTMAN,sha='a'*40,artifact='sha256:'+'b'*64,tool='Postman',synthetic=True)['counts']['indisponível']==1
    g=q.gate(q.state(c,'Aurora'),sha)
    assert g['evidence']=='Completa' and g['release']=='Aguardando QA humano',g
    denied(403,lambda:send('Lia','signoff',sha=sha))
    denied(403,lambda:send('Rui','signoff',sha=sha))
    assert send('Carla','signoff',sha=sha)['release']=='Liberável para a janela semanal'
    assert q.gate(q.state(c,'Aurora'),'a'*40)['evidence']=='Bloqueada'
    assert send('Carla','contract',edition='Xray Cloud')['request']['path'].startswith('/api/v2/import/execution/junit')
    denied(409,lambda:send('Carla','contract',edition='Zephyr Squad'))
    agent=next(k for k,v in send('Ana')['agents'].items() if v=='Maria')
    denied(403,lambda:send('Carla','grant',agent=agent,tools=['Jira']))
    send('Ana','grant',agent=agent,tools=['Jira','k6'])
    org=c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id']
    assert q.tool_allowed(c,org,'Aurora',agent,'k6') and not q.tool_allowed(c,org,'Aurora',agent,'Jenkins')
    assert not send('Eva',project='Boreal')['executions'] and not q.tool_allowed(c,org,'Boreal',agent,'k6')
    print('Reprovação real v1, defeito, correção, reteste v2 com histórico, desempenho',perf['performance']['requests'],'req p95',perf['performance']['p95'],'ms, sem teste, sintéticos, QA humano, ferramentas por agente e isolamento OK')
