"""QA catalog, evidence and release gate. Vendor calls are request contracts only; nothing is sent."""
import csv,io,json,os,re
import xml.etree.ElementTree as ET
from datetime import datetime,timezone
from uuid import uuid4
from catalog import require,digest
import access,backlog,roster

AREA='QA e evidências'
ENV=os.getenv('FORGEIA_ENV')
STATUSES=('passou','falhou','instável','pulado','indisponível','sem teste')
PIPELINES={'runtimes53':'Runtimes isolados · compilação e formatos','qa50-api':'Runner isolado · API','qa50-perf':'Runner isolado · desempenho','tela50':'Playwright local · funcional','devkit68':'Serviço isolado tools67 · TDD do kit de Programação'}
TOOLS=['Jira','Zephyr','Xray','TestRail','Qase','Cypress','Postman','Insomnia','JMeter','k6','Jenkins']
# Editions are separated because their APIs differ. None was verified against a real account.
MANAGEMENT={
    'Jira Cloud':dict(tool='Jira',level='Contrato local',api='REST v3',source='https://developer.atlassian.com/cloud/jira/platform/rest/v3/',
        request=lambda d:dict(method='POST',path='/rest/api/3/issue',body=dict(fields=dict(project=dict(key='LAB'),issuetype=dict(name='Bug'),
            summary=d['title'],description=dict(type='doc',version=1,content=[dict(type='paragraph',content=[dict(type='text',text=d['detail'])])]))))),
    'Jira Data Center':dict(tool='Jira',level='Contrato local',api='REST v2',source='https://developer.atlassian.com/server/jira/platform/rest/',
        request=lambda d:dict(method='POST',path='/rest/api/2/issue',body=dict(fields=dict(project=dict(key='LAB'),issuetype=dict(name='Bug'),
            summary=d['title'],description=d['detail'])))),
    'Xray Cloud':dict(tool='Xray',level='Contrato local',api='REST v2',source='https://docs.getxray.app/display/XRAYCLOUD/Import+Execution+Results+-+REST+v2',
        request=lambda d:dict(method='POST',path='/api/v2/import/execution/junit?projectKey=LAB',body='<junit>')),
    'Xray Server/DC':dict(tool='Xray',level='Contrato local',api='REST raven 1.0',source='https://docs.getxray.app/display/XRAY/Import+Execution+Results+-+REST',
        request=lambda d:dict(method='POST',path='/rest/raven/1.0/import/execution/junit?projectKey=LAB',body='<junit>')),
    'Zephyr Scale Cloud':dict(tool='Zephyr',level='Contrato local',api='REST v2',source='https://support.smartbear.com/zephyr-scale-cloud/api-docs/',
        request=lambda d:dict(method='POST',path='/v2/automations/executions/junit?projectKey=LAB',body='<junit>')),
    'Zephyr Squad':dict(tool='Zephyr',level='Não suportado',api='API própria não verificada',source='https://support.smartbear.com/zephyr-squad-cloud/',
        request=None),
    'TestRail':dict(tool='TestRail',level='Contrato local',api='API v2',source='https://support.testrail.com/hc/en-us/articles/7077819312404-Results',
        request=lambda d:dict(method='POST',path='/index.php?/api/v2/add_results_for_cases/1',
            body=dict(results=[dict(case_id=i+1,status_id={'passou':1,'falhou':5,'pulado':2}.get(s,4)) for i,s in enumerate(d['statuses'])]))),
    'Qase':dict(tool='Qase',level='Contrato local',api='API v1',source='https://developers.qase.io/reference/create-result-bulk',
        request=lambda d:dict(method='POST',path='/v1/result/LAB/1/bulk',
            body=dict(results=[dict(case_id=i+1,status={'passou':'passed','falhou':'failed','pulado':'skipped'}.get(s,'blocked')) for i,s in enumerate(d['statuses'])])))}
RUNNERS={
    'Cypress':dict(level='Intercâmbio por arquivo',format='JUnit (mocha-junit-reporter)',installed=False,source='https://docs.cypress.io/app/tooling/reporters'),
    'Postman':dict(level='Intercâmbio por arquivo',format='Coleção v2.1 e JUnit do Newman',installed=False,source='https://learning.postman.com/collection-format/'),
    'Insomnia':dict(level='Intercâmbio por arquivo',format='Exportação v4',installed=False,source='https://docs.insomnia.rest/'),
    'JMeter':dict(level='Intercâmbio por arquivo',format='JTL CSV',installed=False,source='https://jmeter.apache.org/usermanual/listeners.html'),
    'k6':dict(level='Intercâmbio por arquivo',format='--summary-export JSON',installed=False,source='https://grafana.com/docs/k6/latest/results-output/end-of-test/'),
    'Jenkins':dict(level='Contrato local',format='testReport JSON',installed=False,source='https://www.jenkins.io/doc/book/using/remote-access-api/',
        request='POST /job/{job}/buildWithParameters com crumb · GET /job/{job}/{build}/testReport/api/json'),
    'Playwright':dict(level='Execução real local',format='JUnit',installed=True,source='https://playwright.dev/docs/test-reporters'),
    'Runner isolado':dict(level='Execução real local',format='JUnit e resumo de desempenho',installed=True,source='qa50runner.py'),
    'Runtimes isolados':dict(level='Execução real local',format='JUnit de lab53',installed=True,source='runtimes53.py')}


def now():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def safe_xml(content):
    require(type(content) is str and len(content)<=200000 and not re.search('<!(DOCTYPE|ENTITY)',content,re.I),422,'XML recusado')
    return ET.fromstring(content)


def junit(content):
    root=safe_xml(content)
    suites=[root] if root.tag=='testsuite' else root.findall('testsuite')
    require(root.tag in ('testsuite','testsuites') and suites,422,'JUnit inválido')
    out=[]
    for s in suites:
        for t in s.findall('testcase'):
            if t.find('skipped') is not None:status='pulado'
            elif t.find('failure') is not None or t.find('error') is not None:status='falhou'
            elif t.find('flakyFailure') is not None or t.find('rerunFailure') is not None:status='instável'
            else:status='passou'
            node=t.find('failure') if t.find('failure') is not None else t.find('error')
            out.append(dict(name=t.get('name','')[:120],status=status,detail=(node.get('message') or node.text or '')[:300] if node is not None else ''))
    return out


def k6(content):
    data=json.loads(content)
    m=data['metrics']
    d=m['http_req_duration']
    failed=m.get('http_req_failed',{}).get('value',0)
    checks=m.get('checks',{})
    summary=dict(requests=m['http_reqs']['count'],p95=d['p(95)'],avg=d['avg'],max=d['max'],failed_rate=failed,
                 check_fails=checks.get('fails',0))
    return [dict(name='k6 p(95) abaixo de 200 ms',status='passou' if d['p(95)']<200 else 'falhou',detail=''),
            dict(name='k6 checks sem falhas',status='passou' if not checks.get('fails') else 'falhou',detail='')],summary


def jtl(content):
    rows=list(csv.DictReader(io.StringIO(content)))
    require(rows and {'elapsed','label','success'}<=rows[0].keys(),422,'JTL inválido')
    out={}
    for r in rows:
        out.setdefault(r['label'],[]).append(r['success']=='true')
    elapsed=sorted(int(r['elapsed']) for r in rows)
    summary=dict(requests=len(rows),p95=elapsed[min(len(elapsed)-1,int(.95*len(elapsed)))],errors=sum(r['success']!='true' for r in rows))
    return [dict(name='JMeter '+k[:100],status='passou' if all(v) else 'instável' if any(v) else 'falhou',detail=f'{v.count(False)} falhas')
            for k,v in out.items()],summary


def jenkins(content):
    data=json.loads(content)
    mapping={'PASSED':'passou','FIXED':'passou','FAILED':'falhou','REGRESSION':'falhou','SKIPPED':'pulado'}
    return [dict(name=(c.get('className','')+' '+c['name'])[:120],status=mapping[c['status']],detail=(c.get('errorDetails') or '')[:300])
            for s in data['suites'] for c in s['cases']]


def collection(content):
    """Postman v2.1 or Insomnia v4 export. Imported as cases to execute; no runner is installed."""
    data=json.loads(content)
    if data.get('info',{}).get('schema')=='https://schema.getpostman.com/json/collection/v2.1.0/collection.json':
        items=[]
        def walk(nodes):
            for n in nodes:
                if 'item' in n:walk(n['item'])
                else:items.append(n['request']['method']+' '+n['name'])
        walk(data['item'])
        return 'Postman',items
    require(data.get('_type')=='export' and data.get('__export_format')==4,422,'Coleção não reconhecida')
    return 'Insomnia',[r['method']+' '+r['name'] for r in data['resources'] if r['_type']=='request']


PARSERS={'junit':junit,'k6':k6,'jtl':jtl,'jenkins':jenkins}


def state(c,project):
    out=dict(case={},execution={},defect={},grant={},signoff={})
    for x in c.execute('SELECT info FROM admin_log WHERE area=%s ORDER BY seq',(AREA,)):
        d=x['info']
        if d.get('env')==ENV and d.get('project')==project:out[d['kind']][d['id']]=d
    return out


def in_scope(case,requirement):
    """Casos de demandas do kit de Programação (DEV-) só entram no portão da própria demanda."""
    if not case['mandatory'] or not case['active']:return False
    if requirement:return case['requirement']==requirement
    return not str(case['requirement']).startswith('DEV-')


def gate(s,sha,requirement=None):
    """Release gate per commit: every mandatory case needs a passing execution for that SHA.
    Etapa 68: requirement limita o portão aos casos de uma demanda (padrão: todos)."""
    reasons=[]
    results={}
    for e in sorted(s['execution'].values(),key=lambda x:x['at']):
        if e['sha']==sha:
            for r in e['results']:results[r['name']]=(r['status'],e['id'])
    for case in s['case'].values():
        if not in_scope(case,requirement):continue
        status=results.get(case['name'],('sem teste',None))[0]
        if status!='passou':reasons.append(f"{case['name']}: {status}")
    open_defects=[d['id'] for d in s['defect'].values() if d['status']!='Fechado']
    if open_defects:reasons.append(f'{len(open_defects)} defeito(s) aberto(s)')
    if not any(in_scope(x,requirement) for x in s['case'].values()):reasons.append('Plano sem caso obrigatório')
    human=next((x for x in s['signoff'].values() if x['sha']==sha),None)
    evidence='Completa' if not reasons else 'Bloqueada'
    return dict(sha=sha,requirement=requirement,evidence=evidence,reasons=reasons,human=human,
                release='Liberável para a janela semanal' if not reasons and human else 'Bloqueada' if reasons else 'Aguardando QA humano')


def manage(c,org,project,actor,cmd,version,log):
    require(ENV in ('simulation','staging'))
    access.check(c,project,actor,'Ler')
    role=access.ROLES[project][actor]
    s=state(c,project)
    if cmd.op=='list':
        agents={k:v['name'] for k,v in roster.roster(c,org,project).items() if v['status']=='Ativo'}
        shas=sorted({e['sha'] for e in s['execution'].values()})
        return dict(version=version,role=role,statuses=STATUSES,pipelines=PIPELINES,tools=TOOLS,
            management={k:{x:y for x,y in v.items() if x!='request'} for k,v in MANAGEMENT.items()},runners=RUNNERS,agents=agents,
            cases=list(s['case'].values()),executions=sorted(s['execution'].values(),key=lambda x:x['at'],reverse=True),
            defects=list(s['defect'].values()),grants=list(s['grant'].values()),gates=[gate(s,x) for x in shas],
            audit=c.execute('SELECT seq,actor,action,created FROM admin_log WHERE area=%s ORDER BY seq DESC LIMIT 30',(AREA,)).fetchall())
    require(cmd.expected==version,409,'Atualize o módulo')
    access.check(c,project,actor,'Editar')
    op,a=cmd.op,cmd.args
    def save(kind,d):
        d.update(kind=kind,env=ENV,project=project)
        log(c,org,actor,AREA,op,d)
        return d
    qa=role=='QA'
    if op=='contract':
        name=a.get('edition')
        require(name in MANAGEMENT,422)
        m=MANAGEMENT[name]
        require(m['request'],409,'Edição não suportada')
        last=max(s['execution'].values(),key=lambda x:x['at'],default=None)
        statuses=[r['status'] for r in last['results']] if last else ['sem teste']
        return dict(edition=name,api=m['api'],status='Integração externa não verificada',
                    request=m['request'](dict(title='Defeito local',detail='Gerado do ForgeIA',statuses=statuses)))
    if op=='case':
        require(qa,403,'Casos mantidos pela Qualidade, independentes da programação')
        requirement=a.get('requirement','')
        import devkit68
        require(requirement in backlog.history(c) or devkit68.demand_exists(c,project,requirement),422,'Requisito inexistente')
        name=str(a.get('name',''))[:120].strip()
        require(name,422)
        existing=next((x for x in s['case'].values() if x['name']==name),None)
        d=dict(existing or dict(id=str(uuid4()),author=actor,history=[]))
        d.update(name=name,requirement=requirement,plan=str(a.get('plan','Regressão'))[:60],mandatory=a.get('mandatory') is True,
                 kind=a.get('type') if a.get('type') in ('Funcional','API','Desempenho') else 'Funcional',active=a.get('active',True) is True)
        d['history']=d['history']+[dict(actor=actor,at=now())]
        return dict(id=save('case',d)['id'])
    if op=='import':
        require(qa,403,'Resultados importados pela Qualidade')
        fmt=a.get('format')
        content=a.get('content','')
        sha=a.get('sha','')
        require(re.fullmatch('[0-9a-f]{40}',sha) and re.fullmatch('sha256:[0-9a-f]{64}',a.get('artifact','')),422,'SHA ou artefato inválido')
        pipeline=a.get('pipeline')
        tool=a.get('tool')
        require(tool in RUNNERS,422)
        if RUNNERS[tool]['level']=='Execução real local':
            require(pipeline in PIPELINES,403,'Pipeline não autorizado')
        performance=a.get('performance')
        if fmt=='collection':
            kind,items=collection(content)
            results=[dict(name=f'{kind} {x}'[:120],status='indisponível',detail='Executor não instalado') for x in items]
        else:
            require(fmt in PARSERS,422)
            parsed=PARSERS[fmt](content)
            results,performance=parsed if type(parsed) is tuple else (parsed,performance)
        require(results,422,'Sem resultados')
        e=dict(id=str(uuid4()),sha=sha,artifact=a['artifact'],environment=str(a.get('environment',''))[:40],
            tests=str(a.get('tests',''))[:64],pipeline=pipeline,tool=tool,format=fmt,fixture=str(a.get('fixture',''))[:8],synthetic=a.get('synthetic') is True,
            results=results,performance=performance,actor=actor,at=now(),hash=digest([content]))
        save('execution',e)
        opened=[]
        for r in results:
            if r['status']=='falhou' and not e['synthetic']:
                d=dict(id=str(uuid4()),title=r['name'],detail=r['detail'],execution=e['id'],sha=sha,status='Aberto',
                       history=[dict(status='Aberto',actor=actor,at=now(),execution=e['id'])])
                save('defect',d);opened.append(d['id'])
        return dict(id=e['id'],defects=opened,counts={x:sum(r['status']==x for r in results) for x in STATUSES})
    if op in ('fix','retest'):
        d=s['defect'].get(a.get('id'))
        require(d,404)
        if op=='fix':
            require(role in ('Autoria','Engenharia') and d['status']=='Aberto',403)
            require(re.fullmatch('[0-9a-f]{40}',a.get('sha','')),422)
            d.update(status='Corrigido',fix=a['sha'])
        else:
            require(qa and d['status']=='Corrigido',403,'Reteste pela Qualidade')
            e=s['execution'].get(a.get('execution'))
            require(e and e['sha']==d['fix'] and not e['synthetic'],409,'Execução do SHA corrigido ausente')
            status=next((r['status'] for r in e['results'] if r['name']==d['title']),'sem teste')
            d['status']='Fechado' if status=='passou' else 'Aberto'
        d['history']=d['history']+[dict(status=d['status'],actor=actor,at=now(),execution=a.get('execution'))]
        save('defect',d)
        return dict(status=d['status'])
    if op=='grant':
        access.check(c,project,actor,'Autorizar ferramenta')
        agents=roster.roster(c,org,project)
        require(a.get('agent') in agents and agents[a['agent']]['status']=='Ativo',422,'Agente fora do projeto')
        tools=a.get('tools')
        require(type(tools) is list and set(tools)<=set(TOOLS),422)
        return dict(id=save('grant',dict(id=a['agent'],agent=a['agent'],name=agents[a['agent']]['name'],tools=sorted(set(tools)),actor=actor,at=now()))['id'])
    if op=='signoff':
        require(qa,403,'Aprovação humana pela Qualidade')
        sha=a.get('sha','')
        g=gate(s,sha,a.get('requirement'))
        require(g['evidence']=='Completa',409,'Evidência obrigatória ausente: '+'; '.join(g['reasons']))
        fixers={h['actor'] for d in s['defect'].values() for h in d['history'] if h['status']=='Corrigido'}
        require(actor not in fixers,403,'Aprovação independente de quem corrigiu')
        save('signoff',dict(id=digest([sha]),sha=sha,actor=actor,at=now(),note=str(a.get('note',''))[:200],requirement=a.get('requirement')))
        return gate(state(c,project),sha,a.get('requirement'))
    require(False,404,'Operação inexistente')


def tool_allowed(c,org,project,agent,tool):
    """Used by agent integrations: permission is per project and per agent."""
    g=state(c,project)['grant'].get(agent)
    return bool(g) and tool in g['tools'] and agent in roster.roster(c,org,project)
