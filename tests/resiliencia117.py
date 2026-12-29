"""Etapa 117 · falhas provocadas no ambiente de simulação: worker morto no meio do trabalho, fila saturada, serviço auxiliar fora,
tempo esgotado, rajada de leituras e banco parado. Uso: sh tests/suite.sh host:resiliencia117"""
import json,os,subprocess,sys,time
from pathlib import Path
root=Path('/Volumes/Dados/johnathansilvaresende/projetos/my/forgeia-lab');B='forgeia33-simulation'
if Path.cwd()!=root or os.getenv('DOCKER_CONTEXT')!='colima-forgeia-lab' or os.getenv('DOCKER_HOST'):raise SystemExit('Use . ./engine.sh na raiz exclusiva')
def docker(*a,data=None):return subprocess.run(['docker',*a],input=data,capture_output=True,text=True,check=True,timeout=170).stdout
for s in ('api','db','worker','tools67'):assert docker('inspect',f'{B}-{s}-1','--format','{{index .Config.Labels "com.docker.compose.project"}}').strip()==B
lib=(root/'tests/lib88.py').read_text()
def inside(code):
    r=subprocess.run(['docker','exec','-i',B+'-api-1','python','-Bu','-'],input=lib+code,capture_output=True,text=True,timeout=170);assert r.returncode==0,r.stderr[-1500:];return json.loads(r.stdout.strip().splitlines()[-1])
def healthy(name,limit=60):
    for _ in range(limit*2):
        if docker('inspect',name,'--format','{{.State.Health.Status}}').strip()=='healthy':return
        time.sleep(.5)
    raise AssertionError(name+' não voltou')
JOBS='''
import json,random,backlog as b,jobs as J
from catalog import connect,dict_row
from fixtures import ticket
def cur(db):return db.cursor(row_factory=dict_row)
def new():
    code='D'+str(random.randint(100000,699999))
    with connect() as db:c=cur(db);b.context(c,'Aurora','Lia');b.execute(c,'Aurora','Lia',b.Command(action='Cadastrar',code=code,key=code,reason='Ensaio 117',evidence='Exemplo',content=ticket('Help','Filtrar clientes','Exigir ativo',None)))
    with connect() as db:J.manage(cur(db),'Aurora','Lia',J.Order(code=code,version=1,action='solicitar',specialty='Analista'))
    return code
def look(L):
    out={}
    for code in L:
        with connect() as db:j=J.manage(cur(db),'Aurora','Lia',J.Order(code=code,version=1,action='listar',specialty='Analista'))['jobs'];out[code]=dict(state=j[0]['state'],attempts=j[0]['attempts'],n=len(j),expired=sum(a.get('erro')=='Prazo de posse expirado' for a in j[0]['audit']),result=bool(j[0]['result']))
    return out
'''
def look(L):return inside(JOBS+f'print(json.dumps(look({L!r})))')
report={};worker,tools,db=(f'{B}-{s}-1' for s in ('worker','tools67','db'))
try:
    # 1. Worker morto (SIGKILL) durante o trabalho: a posse vence e o trabalho termina uma vez.
    code=inside(JOBS+'print(json.dumps(new()))')
    for _ in range(120):
        if look([code])[code]['state']=='executando':break
        time.sleep(.25)
    else:raise AssertionError('não começou')
    docker('kill','-s','KILL',worker);t=time.time();assert look([code])[code]['state']=='executando';docker('start',worker)
    for _ in range(240):
        j=look([code])[code]
        if j['state']=='concluído':break
        time.sleep(.25)
    assert j==dict(state='concluído',attempts=2,n=1,expired=1,result=True),j;report['worker_morto']=dict(tentativas=2,entregas=1,recuperacao_s=round(time.time()-t,1))
    # 2. Fila saturada: seis pedidos da mesma especialidade; um por vez, sem perda, repetição ou falha.
    t=time.time();L=inside(JOBS+'print(json.dumps([new() for _ in range(6)]))');peak=0
    while time.time()-t<150:
        s=look(L);peak=max(peak,sum(v['state']=='executando' for v in s.values()))
        if all(v['state']=='concluído' for v in s.values()):break
        assert not any(v['state']=='falhas' for v in s.values()),s;time.sleep(.5)
    assert all(v==dict(state='concluído',attempts=1,n=1,expired=0,result=True) for v in s.values()) and peak==1,(peak,s);report['fila_saturada']=dict(pedidos=6,simultaneos=peak,total_s=round(time.time()-t,1))
    # 3. Executor de código fora do ar: a revisão fica Indisponível, nunca aprovada. Depois volta sozinha.
    CI='''
import json,uuid,time,ci93 as M
go,no=caller(M.AREA);p=go('project','Rui',name='Resiliência '+uuid.uuid4().hex[:5],branches='main')['id']
def run(files=None):t=time.time();s=go('sign','Rui',id=p,type='commit',branch='main',**({'files':files} if files else {}));r=go('detail','Rui',id=go('receive','Rui',**s)['execucao']);return dict(state=r['state'],tests=r['stages']['testes']['status'],log=r['stages']['testes']['log'][:120],digest=bool(r['digest']),s=round(time.time()-t,1))
'''
    docker('stop','-t','2',tools);r=inside(CI+'print(json.dumps(run()))');assert r['state']=='Indisponível' and r['tests']=='indisponível' and not r['digest'],r;docker('start',tools);healthy(tools);v=inside(CI+'print(json.dumps(run()))');assert v['state']=='Aguardando aprovação' and v['digest'],v;report['executor_fora']=dict(durante=r['state'],depois=v['state'])
    # 4. Tempo esgotado: teste que nunca termina é interrompido e o próximo funciona.
    r=inside(CI+'''f=dict(M.SAMPLE);f['test_frete.py']+='\\n    def test_infinito(self):\\n        while True:\\n            pass\\n';a=run(f);print(json.dumps([a,run()]))''');assert r[0]['state'] in ('Reprovada','Indisponível') and not r[0]['digest'] and r[0]['s']<60 and r[1]['state']=='Aguardando aprovação',r;report['tempo_esgotado']=dict(situacao=r[0]['state'],interrompido_em_s=r[0]['s'],seguinte=r[1]['state'])
    # 5. Rajada de leituras: mede a espera; nenhuma resposta errada.
    r=inside('''
import json,time,statistics
from concurrent.futures import ThreadPoolExecutor
def one(i):
    t=time.perf_counter()
    try:evo.call('Aurora' if i%2 else 'Boreal','Davi' if i%2 else 'Teo','Central de atendimento','list',{});k='ok'
    except HTTPException as e:k=str(e.status_code)
    return k,(time.perf_counter()-t)*1000
def burst(n,w):
    with ThreadPoolExecutor(w) as p:R=list(p.map(one,range(n)))
    ms=sorted(m for _,m in R);return dict(pedidos=n,simultaneos=w,ok=sum(k=='ok' for k,_ in R),recusas=sorted({k for k,_ in R}-{'ok'}),p50_ms=round(ms[n//2]),p95_ms=round(ms[int(.95*n)-1]))
print(json.dumps([burst(20,1),burst(60,6)]))
''');assert all(k['ok']==k['pedidos'] for k in r),r;report['rajada']=r
finally:
    for n in (worker,tools):docker('start',n)
    for n in (worker,tools):healthy(n)
# 6. Banco parado: a API segue viva, avisa que não está pronta e volta sem intervenção.
t=time.time();o=subprocess.run(['sh','tests/recovery33.sh'],capture_output=True,text=True,timeout=170);assert o.returncode==0 and 'readiness 503' in o.stdout and 'readiness 200' in o.stdout,o.stdout+o.stderr;report['banco_parado']=dict(durante='liveness 200, readiness 503',depois='readiness 200',total_s=round(time.time()-t,1))
print(json.dumps(report,ensure_ascii=False,indent=1));print('resiliencia117 OK')
