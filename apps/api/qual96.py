"""Etapa 96 · requisito → critério → caso → execução → evidência → defeito → reteste → decisão humana, por SHA e digest.
O portão desta área decide se a fila aceita a aprovação de QA."""
import csv,io,json,re,time
import evo,ci93,qa50
from catalog import digest,require

AREA='Central de qualidade'
STATUS=['passou','falhou','instável','pulado','sem teste','indisponível'];KINDS=['positivo','negativo','exceção'];SEV=['Crítica','Alta','Média','Baixa'];PRIO=['Imediata','Alta','Normal','Baixa']
# formato → (ferramentas, o que é lido). Importar um relatório não é executar a ferramenta.
FORMATS={'junit':('Pytest, JUnit, Selenium, Appium, Cypress, Playwright, Newman','casos'),'playwright':('Playwright (JSON)','casos'),'jest':('Jest e Vitest (JSON)','casos'),'cucumber':('Cucumber (JSON)','cenários'),'robot':('Robot Framework (output.xml)','casos'),'allure':('Allure (results JSON)','casos'),'k6':('k6','limiares'),'jtl':('JMeter','requisições'),'locust':('Locust (stats CSV)','requisições'),'gatling':('Gatling (assertions JSON)','asserções'),'jenkins':('Jenkins (testReport)','casos'),'pact':('Pact (verificação JSON)','interações'),'sonarqube':('SonarQube Community Build (quality gate JSON)','condições'),'jacoco':('JaCoCo (XML)','cobertura'),'lcov':('lcov','cobertura')}


def xml(t):return qa50.safe_xml(t)
def parse(fmt,t):
    """Texto do relatório → (casos, cobertura). Estado desconhecido vira indisponível, nunca aprovado."""
    m=lambda s,**k:k.get(str(s).lower(),'indisponível');R=lambda n,s,d='':dict(name=str(n)[:160],status=s,detail=evo.mask(str(d or ''))[:300])
    require(isinstance(t,str) and 0<len(t)<=900000,413,'Relatório até 900 KB')
    try:
        if fmt in ('junit','jenkins'):return [R(**{'n':r['name'],'s':r['status'],'d':r['detail']}) for r in qa50.PARSERS[fmt](t)],None
        if fmt in ('k6','jtl'):return [R(r['name'],r['status'],r['detail']) for r in qa50.PARSERS[fmt](t)[0]],None
        if fmt=='robot':return [R(e.get('name'),m(e.find('status').get('status'),**{'pass':'passou','fail':'falhou','skip':'pulado'}),e.find('status').text) for e in xml(t).iter('test')],None
        if fmt=='jacoco':
            c={k.get('type'):(int(k.get('covered')),int(k.get('missed'))) for k in xml(t).findall('counter')};a,b=c['LINE'];return [],dict(covered=a,total=a+b,unit='linhas')
        if fmt=='lcov':
            h=[int(v) for v in re.findall(r'(?m)^DA:\d+,(\d+)',t)];require(h,422,'lcov sem linhas');return [],dict(covered=sum(v>0 for v in h),total=len(h),unit='linhas')
        if fmt=='locust':
            rows=[r for r in csv.DictReader(io.StringIO(t)) if r['Name']!='Aggregated'];return [R(f"{r['Type']} {r['Name']}",'passou' if int(r['Failure Count'])==0 and int(r['Request Count'])>0 else 'falhou',f"{r['Request Count']} pedidos, {r['Failure Count']} falhas") for r in rows],None
        d=json.loads(t)
        if fmt=='jest':return [R(a['fullName'],m(a['status'],passed='passou',failed='falhou',skipped='pulado',pending='pulado',todo='sem teste'),'; '.join(a.get('failureMessages') or [])) for f in d['testResults'] for a in f['assertionResults']],None
        if fmt=='allure':return [R(a['name'],m(a['status'],passed='passou',failed='falhou',broken='falhou',skipped='pulado'),(a.get('statusDetails') or {}).get('message')) for a in (d if isinstance(d,list) else [d])],None
        if fmt=='pact':return [R(i['interactionDescription'],'passou' if i['success'] is True else 'falhou') for r in d['testResults'] for i in [r]],None
        if fmt=='gatling':return [R(a['path']+' '+a.get('target',''),'passou' if a['result'] is True else 'falhou',a.get('message')) for a in d['assertions']],None
        if fmt=='sonarqube':return [R('Sonar '+c['metricKey'],m(c['status'],ok='passou',error='falhou',none='sem teste'),f"valor {c.get('actualValue')}, limite {c.get('errorThreshold')}") for c in d['projectStatus']['conditions']],None
        if fmt=='cucumber':
            out=[]
            for f in d:
                for e in f['elements']:
                    if e.get('type')=='background':continue
                    s=[m(k['result']['status'],passed='passou',failed='falhou',skipped='pulado',undefined='sem teste',pending='sem teste') for k in e['steps']];out.append(R(e['name'],next((v for v in ('falhou','indisponível','sem teste','pulado') if v in s),'passou' if s else 'sem teste')))
            return out,None
        if fmt=='playwright':
            out=[]
            def walk(s):
                for q in s.get('specs',[]):
                    for k in q['tests']:out.append(R(q['title'],m(k['status'],expected='passou',unexpected='falhou',flaky='instável',skipped='pulado')))
                for q in s.get('suites',[]):walk(q)
            for s in d['suites']:walk(s)
            return out,None
    except (KeyError,TypeError,AttributeError,IndexError,ValueError) as e:
        if type(e).__name__=='HTTPException':raise
        require(False,422,f'Relatório {fmt} fora do formato esperado: {type(e).__name__}')
    require(False,422,'Formato não suportado')


# ---------- Requisito, critérios, casos ----------
def requirement(x):
    x.check('Editar');code=x.text('code',20,2);require(re.fullmatch('[A-Za-z0-9-]+',code),422,'Código com letras, números e hífen');old=x.items('requisito').get(code);crit=[c.strip() for c in x.text('criteria',3000,5).splitlines() if c.strip()][:20];have=(old or {}).get('criteria',[]);ids={c['text']:c['id'] for c in have};n=max([int(c['id'][2:]) for c in have]+[0]);out=[]
    for t in crit:
        if t not in ids:n+=1;ids[t]=f'CA{n}'
        out.append(dict(id=ids[t],text=t))
    x.save('requisito',dict(old or {},id=code,title=x.text('title',160,3),criteria=out,plan=x.args.get('plan') or 'Regressão',version=(old or {}).get('version',0)+1),'registrar requisito');return dict(codigo=code,criterios=[c['id'] for c in out])
def case(x):
    x.role('QA');r=x.get('requisito',x.text('requirement',20));crit=x.pick('criterion',[c['id'] for c in r['criteria']]);name=x.text('name',160,3);old=next((c for c in x.items('caso').values() if c['name']==name and c['requirement']==r['id']),{})
    d=x.save('caso',dict(old,requirement=r['id'],criterion=crit,name=name,scenario=x.pick('scenario',KINDS),steps=x.text('steps',2000,3),expected=x.text('expected',800,3),mandatory=x.args.get('mandatory',True) is True,active=x.args.get('active',True) is True,version=old.get('version',0)+1,owner=x.args.get('owner') or x.actor),'registrar caso');return dict(id=d['id'],versao=d['version'])


# ---------- Execuções ----------
def add(x,results,sha,dig,**k):
    e=x.save('execucao',dict(results=results[:500],sha=sha,digest=dig,ts=time.time(),tests=digest(sorted((c['name'],c['version']) for c in x.items('caso').values())),hash=digest([sha,dig,results]),**k),'registrar execução');opened=[]
    names={c['name']:c for c in x.items('caso').values() if c['active']}
    for r in results:
        if r['status']=='falhou' and r['name'] in names and not any(d['case']==names[r['name']]['id'] and d['state']!='Fechado' for d in x.items('defeito').values()):
            opened.append(x.save('defeito',dict(title=r['name'],detail=r['detail'],case=names[r['name']]['id'],requirement=names[r['name']]['requirement'],severity='Alta',priority='Normal',owner='Engenharia',sha=sha,execution=e['id'],state='Aberto',fix=None,history=[dict(state='Aberto',by=x.actor,at=evo.now(),execution=e['id'])]),'abrir defeito')['id'])
    return dict(execucao=e['id'],sha=sha,digest=dig,resultado={s:sum(r['status']==s for r in results) for s in STATUS if any(r['status']==s for r in results)},defeitos_abertos=opened)
def from_ci(x):
    """Execução real da central de integração: SHA, digest, casos e cobertura vêm do servidor, não do formulário."""
    x.role('QA','Engenharia');r=x.get('execucao',x.text('run',20),ci93.AREA);t=r['stages'].get('testes') or next((v for v in r['stages'].values() if v.get('tipo')=='testes'),{});require(t.get('cases'),409,'A execução não tem casos');cov=next((v for v in r['stages'].values() if v.get('tipo')=='cobertura' and 'lines' in v),None);d,_=ci93.package(r['files'],r['name'],r['sha'][:12])
    return add(x,[dict(name=c['name'],status=c['status'],detail='') for c in t['cases']],r['sha'],d,mode='execução real',tool='testes de componente no Chromium isolado' if r.get('technology') else 'unittest em contêiner isolado',environment='tools67 · '+(r['technology'] if r.get('technology') else 'Python '+t.get('python','')),coverage=dict(covered=cov['lines'][0],total=cov['lines'][1],unit='linhas') if cov else None,run=r['id'],attachments=[dict(name='junit.xml',hash=digest(t.get('junit','')))])
def web(x):
    """Teste real de interface no Chromium isolado, sobre página enviada como texto."""
    x.role('QA');import tech67
    r=x.get('execucao',x.text('run',20),ci93.AREA);html,steps=x.args.get('html'),x.args.get('steps');require(isinstance(html,str) and len(html)<=30000 and isinstance(steps,list) and steps,422,'Informe página e passos');name=x.text('name',160,3);sha,files,project,actor=r['sha'],r['files'],x.project,x.actor;d,_=ci93.package(files,r['name'],sha[:12])
    def work():
        try:o=tech67.sidecar('webtest',json.dumps(dict(html=html,steps=steps)));res=dict(name=name,status='passou' if o['ok'] else 'falhou',detail=str((o['findings'] or [{}])[0].get('message',''))[:300]);tool=o['linter']
        except Exception as e:res=dict(name=name,status='indisponível',detail=type(e).__name__);tool='Playwright'
        evo.within(project,actor,AREA,lambda y:add(y,[res],sha,d,mode='execução real',tool=tool,environment='navegador isolado, sem rede',coverage=None,run=r['id'],attachments=[dict(name='pagina.html',hash=digest(html))]))
    x.after.append(work);return dict(sha=sha,digest=d,aviso='Execução registrada ao terminar')
def load(x):
    """Carga só contra um servidor criado dentro do próprio contêiner descartável, com teto fixo."""
    x.role('QA');import tech67
    r=x.get('execucao',x.text('run',20),ci93.AREA);n=x.num('requests',10,200,100);k=x.num('parallel',1,4,2);limit=x.num('p95',1,2000,200);fn=x.text('call',200,3);m=re.fullmatch(r'([a-z_]\w*)\.([a-z_]\w*)\(([\d., ]*)\)',fn);require(m and m[1]+'.py' in r['files'],422,'Use modulo.funcao(numeros)');src=f'''import json,threading,time,unittest,urllib.request
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import {m[1]}
class H(BaseHTTPRequestHandler):
    def log_message(s,*a):pass
    def do_GET(s):b=json.dumps({m[1]}.{m[2]}({m[3]})).encode();s.send_response(200);s.end_headers();s.wfile.write(b)
class T(unittest.TestCase):
    def test_carga(self):
        v=ThreadingHTTPServer(("127.0.0.1",0),H);threading.Thread(target=v.serve_forever,daemon=True).start();u="http://127.0.0.1:%d/"%v.server_port
        def go(_):
            a=time.perf_counter()
            with urllib.request.urlopen(u,timeout=2) as q:q.read()
            return (time.perf_counter()-a)*1000
        with ThreadPoolExecutor({k}) as p:t=sorted(p.map(go,range({n})))
        print("P95="+str(round(t[int(.95*len(t))],2)));self.assertLess(t[int(.95*len(t))],{limit})
''';sha,files=r['sha'],{a:b for a,b in r['files'].items() if not a.startswith('test')};project,actor=x.project,x.actor;d,_=ci93.package(r['files'],r['name'],sha[:12]);name=f'Carga {fn}'
    def work():
        try:o=tech67.sidecar('tdd',json.dumps(dict(files={**files,'test_carga.py':src},test='test_carga')));p=re.search('P95=([0-9.]+)',o['run']['stdout']);res=dict(name=name,status='passou' if o['ok'] else 'falhou',detail=f"{n} pedidos, {k} simultâneos, p95 {p[1] if p else 'sem medida'} ms, limite {limit} ms")
        except Exception as e:res=dict(name=name,status='indisponível',detail=type(e).__name__)
        evo.within(project,actor,AREA,lambda y:add(y,[res],sha,d,mode='execução real',tool='carga limitada',environment='servidor descartável no contêiner',coverage=None,run=r['id'],attachments=[]))
    x.after.append(work);return dict(alvo='servidor descartável no contêiner',pedidos=n,simultaneos=k)
def report(x):
    x.role('QA');fmt=x.pick('format',list(FORMATS));sha,dig=x.text('sha',64,40),x.text('digest',80,71);require(re.fullmatch('[0-9a-f]{40}|[0-9a-f]{64}',sha) and re.fullmatch('sha256:[0-9a-f]{64}',dig),422,'SHA ou digest inválido');res,cov=parse(fmt,x.args.get('content'));require(res or cov,422,'Relatório sem resultados')
    return add(x,res,sha,dig,mode='relatório importado',tool=FORMATS[fmt][0],environment=x.text('environment',80,2),coverage=cov,run=None,attachments=[dict(name=fmt,hash=digest(x.args['content']))])


# ---------- Defeitos ----------
def triage(x):
    x.role('QA','Produto');d=x.get('defeito',x.text('id',20));x.save('defeito',dict(d,severity=x.pick('severity',SEV,d['severity']),priority=x.pick('priority',PRIO,d['priority']),owner=x.args.get('owner') or d['owner']),'classificar defeito')
def fix(x):
    x.role('Autoria','Engenharia');d=x.get('defeito',x.text('id',20));require(d['state'] in ('Aberto','Reaberto'),409);r=x.get('execucao',x.text('run',20),ci93.AREA);require(r['sha']!=d['sha'],409,'A correção precisa de outra revisão');x.save('defeito',dict(d,state='Corrigido',fix=r['sha'],fixer=x.actor,history=d['history']+[dict(state='Corrigido',by=x.actor,at=evo.now(),sha=r['sha'])]),'informar correção')
def retest(x):
    x.role('QA');d=x.get('defeito',x.text('id',20));require(d['state']=='Corrigido',409,'Defeito sem correção informada');require(x.actor!=d['fixer'],403);c=x.get('caso',d['case']);s,e=status(x,c,d['fix']);require(s!='sem teste',409,'Não há execução deste caso na revisão corrigida')
    n='Fechado' if s=='passou' else 'Reaberto';x.save('defeito',dict(d,state=n,history=d['history']+[dict(state=n,by=x.actor,at=evo.now(),execution=e)]),'retestar: '+n.lower());return dict(estado=n,resultado=s,execucao=e)


# ---------- Portão ----------
def status(x,c,sha,dig=None):
    """Situação do caso naquela revisão. Passou e falhou na mesma revisão é instável, não aprovado."""
    seen=[(r['status'],e['id']) for e in x.items('execucao',AREA).values() if e['sha']==sha and dig in (None,e['digest']) for r in e['results'] if r['name']==c['name']]
    if not seen:return 'sem teste',None
    kinds={s for s,_ in seen};return ('instável' if {'passou','falhou'}<=kinds else seen[-1][0]),seen[-1][1]
def gate(x,code,sha,dig):
    r=x.items('requisito',AREA).get(code);why=[];rows=[]
    if not r:return dict(ok=False,motivos=['Demanda sem requisito registrado na Central de qualidade'],matriz=[],cobertura='0/0')
    cs=[c for c in x.items('caso',AREA).values() if c['requirement']==code and c['active']];covered=0
    for a in r['criteria']:
        mine=[c for c in cs if c['criterion']==a['id'] and c['mandatory']];st=[(c,*status(x,c,sha,dig)) for c in mine]
        if not mine:why.append(f"{a['id']} sem caso obrigatório");rows.append([a['id'],a['text'],'sem caso','—','sem teste','—'])
        for c,s,e in st:
            rows.append([a['id'],a['text'],c['name'],c['scenario'],s,e or '—'])
            if s!='passou':why.append(f"{c['name']}: {s}")
        covered+=bool(mine)
    # Falha de teste que ninguém ligou a um caso também bloqueia: não pode passar despercebida.
    known={c['name'] for c in cs};loose={r['name']:r['status'] for e in x.items('execucao',AREA).values() if e['sha']==sha and e['digest']==dig for r in e['results'] if r['name'] not in known};why+=[f'{n}: falhou, sem caso registrado' for n,s in loose.items() if s=='falhou']
    kinds={c['scenario'] for c in cs};why+=[f'Falta cenário {k}' for k in ('positivo','negativo') if k not in kinds];open_=[d for d in x.items('defeito',AREA).values() if d['requirement']==code and d['state']!='Fechado'];why+=[f"Defeito {d['severity'].lower()} aberto: {d['title']}" for d in open_]
    import react136
    late=react136.motivo(x,code,sha,dig);why+=[late] if late else []
    return dict(ok=not why,motivos=why,matriz=rows,cobertura=f"{covered}/{len(r['criteria'])}")
def check(x):
    g=gate(x,x.text('requirement',20),x.text('sha',64,40),x.text('digest',80,71));return dict(situacao='Completa' if g['ok'] else 'Bloqueada',motivos=g['motivos'] or ['nenhum'],criterios_com_caso=g['cobertura'],matriz=[dict(zip(('criterio','texto','caso','cenario','situacao','execucao'),r)) for r in g['matriz']])
def decide(x):
    x.role('QA');code,sha,dig=x.text('requirement',20),x.text('sha',64,40),x.text('digest',80,71);ok=x.pick('result',['aprovar','recusar'])=='aprovar';g=gate(x,code,sha,dig);require(not ok or g['ok'],409,'Evidência incompleta: '+'; '.join(g['motivos'][:5]));runs=[e for e in x.items('execucao').values() if e['sha']==sha and e['digest']==dig]
    # Quem produziu a revisão não a aprova.
    authors={x.items('execucao',ci93.AREA).get(e['run'],{}).get('author') for e in runs if e.get('run')};require(x.actor not in authors,403,'A decisão exige pessoa diferente de quem enviou a revisão')
    import backlog
    events=backlog.history(x.c).get(code,[]);d=x.save('decisao',dict(requirement=code,sha=sha,digest=dig,result='aprovada' if ok else 'recusada',note=x.text('note',500,3),executions=[e['id'] for e in runs],demand_version=len(events),simulated=not any(e['mode']=='execução real' for e in runs)),'decidir qualidade');return dict(decisao=d['result'],id=d['id'])
def cleared(x,code,sha=None,dig=None,version=None):
    """Consulta única para fila, publicação e relatórios. Reavalia o portão: defeito novo derruba decisão antiga."""
    ds=[d for d in x.items('decisao',AREA).values() if d['requirement']==code and (sha is None or d['sha']==sha) and (dig is None or d['digest']==dig)];d=ds[-1] if ds else None
    if not d:return False,'Sem decisão de qualidade para esta demanda' if sha is None else 'Sem decisão de qualidade para este pacote'
    if d['result']!='aprovada':return False,'Qualidade recusou: '+d['note']
    if version is not None and d['demand_version']!=version:return False,'A decisão de qualidade é de uma versão anterior da demanda'
    g=gate(x,code,d['sha'],d['digest']);return g['ok'],'; '.join(g['motivos'][:5]) or d['id']
def queue(c,project,actor,code,version):
    """Chamada pela fila antes da aprovação de QA."""
    org=c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id'];x=evo.Ctx(c,org,project,actor,AREA,{},0,None);ok,why=cleared(x,code,version=version);require(ok,409,f'Portão de qualidade: {why}. Quem cuida da qualidade registra requisito, casos, resultado e decisão em Qualidade › Qualidade e evidências.')


def view(x):
    F=evo.field;R=list(x.items('requisito').values());cs=list(x.items('caso').values());E=sorted(x.items('execucao').values(),key=lambda e:e['ts'],reverse=True);runs=sorted(x.items('execucao',ci93.AREA).values(),key=lambda r:r['created'],reverse=True)[:20];RO=[dict(id=r['id'],name=f"{r['name']} · {r['sha'][:8]} · {r['state']}") for r in runs];revs=list(dict.fromkeys((e['sha'],e['digest']) for e in E))[:12];cards=[]
    for r in R[-500:][::-1]:
        last=next(((s,d) for s,d in revs if any(c['requirement']==r['id'] and status(x,c,s,d)[1] for c in cs)),None);g=gate(x,r['id'],*last) if last else gate(x,r['id'],'','');dec=[d for d in x.items('decisao').values() if d['requirement']==r['id']]
        cards.append(evo.card(f"{r['id']} · {r['title']}",f"Critérios com caso: {g['cobertura']}"+(f' · revisão {last[0][:12]}' if last else ' · sem execução'),'; '.join(g['motivos'][:6]),dec and f"Última decisão: {dec[-1]['result']} por {dec[-1]['author']} na revisão {dec[-1]['sha'][:12]}",badge='Completa' if g['ok'] else 'Bloqueada',key=r['id'],table=evo.table(['Critério','Texto','Caso','Cenário','Situação','Execução'],g['matriz']),
            forms=[evo.form('case','Incluir caso',F('criterion','Critério','text',[c['id'] for c in r['criteria']]),F('name','Nome igual ao do relatório'),F('scenario','Cenário','text',KINDS),F('steps','Passos','textarea'),F('expected','Resultado esperado'),F('mandatory','Obrigatório','checkbox',value=True),extra=dict(requirement=r['id'])),*([evo.form('decide','Decidir qualidade',F('result','Decisão','text',['aprovar','recusar']),F('note','Motivo'),extra=dict(requirement=r['id'],sha=last[0],digest=last[1]))] if last else [])] if x.job=='QA' else []))
    cov=[e for e in E if e.get('coverage')][:1];total=sum(len(r['criteria']) for r in R);withcase=sum(any(c['requirement']==r['id'] and c['criterion']==a['id'] and c['active'] for c in cs) for r in R for a in r['criteria']);D=[d for d in x.items('defeito').values()]
    return dict(title=AREA,intro='A aprovação vale para uma revisão e um pacote. Pacote novo exige evidência nova.',sections=[
        evo.section('Resumo',table=evo.table(['Medida','Valor','Denominador'],[['Critérios com caso',withcase,f'{total} critérios'],['Requisitos completos',sum(c['badge']=='Completa' for c in cards),f'{len(cards)} requisitos mostrados'],['Cobertura de código',f"{round(100*cov[0]['coverage']['covered']/max(1,cov[0]['coverage']['total']),1)}%" if cov else 'sem dado',f"{cov[0]['coverage']['total']} linhas da última medição" if cov else '—'],['Defeitos abertos',sum(d['state']!='Fechado' for d in D),f'{len(D)} registrados']])),
        evo.section(f'Requisitos · {len(cards)}',cards=cards,forms=[evo.form('requirement','Registrar requisito',F('code','Código da demanda ou requisito'),F('title','Título'),F('criteria','Critérios, um por linha','textarea'),F('plan','Plano',value='Regressão'))]),
        evo.section('Defeitos',open=False,cards=[evo.card(d['title'],d['detail'],f"Severidade {d['severity']} · prioridade {d['priority']} · responsável {d['owner']}",' → '.join(h['state'] for h in d['history']),badge=d['state'],key=d['id'],actions=[evo.action('retest','Retestar',id=d['id'])] if d['state']=='Corrigido' and x.job=='QA' else [],forms=([evo.form('triage','Classificar',F('severity','Severidade','text',SEV,d['severity']),F('priority','Prioridade','text',PRIO,d['priority']),F('owner','Responsável',value=d['owner']),extra=dict(id=d['id']))] if x.job in ('QA','Produto') else [])+([evo.form('fix','Informar correção',F('run','Revisão corrigida','text',RO),extra=dict(id=d['id']))] if x.job in ('Autoria','Engenharia') and d['state'] in ('Aberto','Reaberto') else [])) for d in sorted(D,key=lambda d:d['at'],reverse=True)[:500]]),
        evo.section('Execuções',open=False,forms=[evo.form('from_ci','Usar execução da integração contínua',F('run','Execução','text',RO)),evo.form('load','Carga limitada',F('run','Revisão','text',RO),F('call','Chamada',value='frete.frete(2, 10)'),F('requests','Pedidos (até 200)','number',value=100),F('parallel','Simultâneos (até 4)','number',value=2),F('p95','Limite p95 (ms)','number',value=200)),evo.form('report','Importar relatório',F('format','Formato','text',[dict(id=k,name=v[0]) for k,v in FORMATS.items()]),F('sha','SHA'),F('digest','Digest'),F('environment','Ambiente'),F('content','Relatório','textfile'))] if x.job in ('QA','Engenharia') else [],table=evo.table(['Quando','Tipo','Ferramenta','Revisão','Ambiente','Resultado'],[[evo.hora(e['created']),e['mode'],e['tool'],e['sha'][:12],e['environment'],', '.join(f"{s} {sum(r['status']==s for r in e['results'])}" for s in STATUS if any(r['status']==s for r in e['results'])) or 'cobertura'] for e in E[:500]])),
        evo.section('Ferramentas e formatos','Importar lê um arquivo gerado fora. Execução real acontece neste laboratório.',open=False,table=evo.table(['Ferramenta','Uso aqui','Formato'],[['unittest, Playwright e carga limitada','execução real','—'],*[[v[0],'importação de '+v[1],k] for k,v in FORMATS.items()],['Jira, Zephyr, Xray, TestRail e Qase','contrato local na área QA e evidências','—'],['WireMock','não gera resultado: é dublê de serviço','—']]))])


OPS={k:globals()[k] for k in ('requirement','case','from_ci','web','load','report','triage','fix','retest','check','decide')}
READS=('check',)
