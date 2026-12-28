"""Memória da API com a simulação cheia: cinco pessoas abrem ao mesmo tempo as leituras que percorrem a história inteira.
O pico precisa ficar em até dois terços do limite do contêiner, e as contas precisam ser iguais às feitas com o registro completo.
Uso, na simulação no ar: . ./engine.sh; python3 -B tests/memoria141.py"""
import json,subprocess,time
from concurrent.futures import ThreadPoolExecutor
from urllib.error import HTTPError
from urllib.request import HTTPCookieProcessor,Request,build_opener
API,ORIGEM='forgeia33-simulation-api-1','http://127.0.0.1:4232'
class Pessoa:
    def __init__(s,nome):s.web,s.head=build_opener(HTTPCookieProcessor()),{'Origin':ORIGEM,'X-Lab':'1','Content-Type':'application/json'};s.head['X-CSRF']=s.post('session/'+nome,{})[1]['csrf']
    def post(s,rota,corpo):
        try:r=s.web.open(Request(f'{ORIGEM}/api/{rota}',json.dumps(corpo).encode(),s.head),timeout=40)
        except HTTPError as e:return e.code,None
        return r.status,json.loads(r.read())
def dentro(code):
    r=subprocess.run(['docker','exec','-i',API,'python','-B','-'],input=code,capture_output=True,text=True,timeout=170);assert not r.returncode,(r.returncode,r.stderr[-900:]);return r.stdout.strip().splitlines()[-1]
IGUAL='''
import time;agora=time.time();time.time=lambda:agora
import backlog,evo,fin112,json,metr113,obs103
from catalog import connect,dict_row
def conta(leve,pessoa):
    obs103.contas=contas if leve else lambda x:x.items('requisicao',obs103.AREA)
    with connect() as db:
        c=db.cursor(row_factory=dict_row);backlog.context(c,'Aurora',pessoa);org=c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id'];x=lambda a:evo.Ctx(c,org,'Aurora',pessoa,a,{},0,None)
        return [json.dumps(v,default=str,sort_keys=True) for v in (fin112.view(x(fin112.AREA)),metr113.view(x(metr113.AREA)),metr113.ai_quality(x(metr113.AREA),365,'prompt'),metr113.trend(x(metr113.AREA),365))]
contas=obs103.contas
for p in ('Ana','Lia'):assert conta(True,p)==conta(False,p),p
print('iguais')
'''
LE="""import json,pathlib
s=dict(l.split(':',1) for l in pathlib.Path('/proc/1/status').read_text().splitlines());m=lambda k:int(s[k].split()[0])//1024
v=dict(l.split() for l in pathlib.Path('/sys/fs/cgroup/memory.events').read_text().splitlines())
print(json.dumps(dict(agora=m('VmRSS'),pico=m('VmHWM'),limite=int(pathlib.Path('/sys/fs/cgroup/memory.max').read_text())>>20,mortes=int(v['oom_kill']))))"""
if __name__=='__main__':
    assert dentro(IGUAL)=='iguais';print('Custos e Métricas iguais às contas com o registro completo: OK')
    subprocess.run(['docker','restart','-t','5',API],check=True,capture_output=True)
    while subprocess.run(['docker','inspect','-f','{{.State.Health.Status}}',API],capture_output=True,text=True).stdout.strip()!='healthy':time.sleep(1)
    P=[Pessoa(n) for n in ('Ana','Davi','Lia','Rui','Carla')];antes=json.loads(dentro(LE));vistos={}
    def abre(j):
        p,area=j;code,r=p.post('admin/Aurora',dict(area=area,op='list',args={},expected=0));vistos[code]=vistos.get(code,0)+1;return code,area
    with ThreadPoolExecutor(5) as e:r=list(e.map(abre,[(p,a) for _ in range(4) for a in ('Custos e orçamento','Métricas e capacidade','Observabilidade de IA','Relatórios e painéis') for p in P]))
    assert vistos=={200:len(r)},vistos
    m=json.loads(dentro(LE));print(f"{len(r)} aberturas, cinco por vez: {vistos}; API de {antes['agora']} para {m['agora']} MB, pico {m['pico']} de {m['limite']} MB")
    assert m['mortes']==antes['mortes'] and m['pico']<=m['limite']*2/3,m;print('memoria141 OK')
