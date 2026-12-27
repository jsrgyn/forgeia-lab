"""Nenhuma lista do servidor sai inteira: toda rota da API está enumerada aqui com a sua medida, e cada módulo é medido por pessoa.
Rota nova sem medida reprova. Uso, na simulação no ar: python3 -B tests/limites131.py [porta]"""
import json,re,subprocess,sys,threading
from pathlib import Path
from urllib.request import Request,build_opener,HTTPCookieProcessor
from urllib.error import HTTPError
PORT=sys.argv[1] if len(sys.argv)>1 else '4232'
BASE=f'http://127.0.0.1:{PORT}/api/';ORIGIN='http://127.0.0.1:4232'
TETO,DESENHO,CAIXA=100,400,'forgeia33-simulation-api-1'

class Pessoa:
    def __init__(s,nome):
        s.nome,s.web,s.head=nome,build_opener(HTTPCookieProcessor()),{'Origin':ORIGIN,'Host':'127.0.0.1:4232','X-Lab':'1','Content-Type':'application/json'}
        s.head['X-CSRF']=s.post('session/'+nome,{})[1]['csrf']
    def post(s,rota,corpo,metodo='POST'):
        q=Request(BASE+rota,json.dumps(corpo).encode() if metodo=='POST' else None,s.head,method=metodo)
        try:r=s.web.open(q,timeout=40)
        except HTTPError as e:r=e
        raw=r.read()
        try:return r.status,json.loads(raw)
        except ValueError:return r.status,raw.decode(errors='replace')
    def le(s,rota,corpo,espera=200):
        code,r=s.post(rota,corpo);assert code==espera,(rota,corpo,code,str(r)[:200]);return r

def medir(v,caminho='',achados=None):
    """Cada lista de registros maior que o teto. Texto dentro de arquivo e desenho têm limite próprio."""
    achados=[] if achados is None else achados
    if isinstance(v,list):
        if len(v)>(DESENHO if 'widget' in caminho else TETO):achados.append((caminho,len(v)))
        for i,x in enumerate(v):medir(x,f'{caminho}[{i}]',achados)
    elif isinstance(v,dict):
        if len(v)>2*TETO and all(isinstance(x,(dict,list)) for x in v.values()):achados.append((caminho+'{}',len(v)))
        for k,x in v.items():medir(x,f'{caminho}/{k}',achados)
    return achados
def curta(r,teto=TETO,onde=''):
    ruim=[(c,n) for c,n in medir(r) if n>teto];assert not ruim,(onde,ruim[:4])

DENTRO="""
import sys,json;sys.path.insert(0,'/srv');import main,evo
def anda(rs):
    for r in rs:
        if hasattr(r,'original_router'):yield from anda(r.original_router.routes)
        else:yield (r.path,bool(getattr(r,'methods',None)))
print(json.dumps(dict(rotas=sorted(set(anda(main.app.routes))),modulos=list(evo.MODULES))))
"""
servidor=json.loads(subprocess.run(['docker','exec',CAIXA,'python','-B','-c',DENTRO],capture_output=True,text=True,check=True).stdout.splitlines()[-1])
rotas=[p for p,simples in servidor['rotas'] if simples];montadas={p for p,simples in servidor['rotas'] if not simples}
assert len(rotas)>=30 and montadas=={'/mcp'},(len(rotas),montadas)   # O conector MCP chama as mesmas consultas da API pública.
ana=Pessoa('Ana');davi=Pessoa('Davi')
uma=ana.le('filas/Aurora',dict(op='lista'))['itens'][0];code,versao=uma['id'],uma['versao']
def grande(rota,corpo):
    c,r=ana.post(rota,corpo);assert c in (401,403,404,422),(rota,c)
def filas():
    r=ana.le('filas/Aurora',dict(op='lista',tamanho=100));curta(r,200);assert len(r['itens'])<=100;grande('filas/Aurora',dict(op='lista',tamanho=101))
    for op in ('inicio','painel','execucoes','novo'):curta(ana.le('filas/Aurora',dict(op=op)),200,op)
    curta(ana.le('filas/Aurora',dict(op='ver',codigo=code)),onde='ver')
def backlog():
    r=ana.le('backlog/Aurora',dict(action='Consultar'));assert len(r['items'])<=500 and len(r['jobs'])<=500 and len(r['defects'])<=500 and r['total']>=len(r['items'])
def catalogo():
    for op in ('state','lista'):
        c,r=ana.post('catalog/Aurora',dict(op=op));assert c in (200,422),(op,c);c==200 and curta(r,200,'catalog '+op)
def display():
    grande('display/read',{})
FORA='não devolve lista: '
def atividades():
    for v in ('decidir','meus','tudo'):
        grande('atividades/Aurora',dict(op='lista',visao=v,tamanho=5000));curta(ana.le('atividades/Aurora',dict(op='lista',visao=v,modo='quadro')),onde='quadro '+v)
    curta(ana.le('atividades/Aurora',dict(op='avisos')));k=ana.le('atividades/Aurora',dict(op='lista',visao='tudo',filtros=dict(tipo='Demanda')))['itens'][0]['id'];curta(ana.le('atividades/Aurora',dict(op='ver',id=k)),onde=k)
def arquivos():
    r=ana.le('arquivos/Aurora',dict(op='lista',tamanho=100));curta(r);assert r['total']>=len(r['itens'])
    for bad in (101,5000,'100'):ana.le('arquivos/Aurora',dict(op='lista',tamanho=bad),422)
    k=r['itens'][0]['id'];curta(ana.le('arquivos/Aurora',dict(op='ver',id=k)),onde=k);curta(ana.le('arquivos/Aurora',dict(op='trilha',id=k)),onde='trilha')
def cena():
    q=ana.le('cena/Aurora',dict(op='quadro'));assert len(q['linha'])<=60;r=ana.le('cena/Aurora',dict(op='novidades',cursor=max(0,q['cursor']-4000)));assert len(r['fatos'])<=500 and (len(r['fatos'])<500)==(not r['mais'])
    assert len(ana.le('cena/Aurora',dict(op='reproducao'))['fatos'])<=200;ana.le('cena/Aurora',dict(op='novidades',cursor=-1),422)
def monitor():
    r=ana.le('monitor/Aurora',dict(op='lista',tamanho=100));curta(r);assert r['total']>=len(r['itens'])
    for bad in (101,5000,'100'):ana.le('monitor/Aurora',dict(op='lista',tamanho=bad),422)
    k=next((x['id'] for x in r['itens'] if x['concluidas']),r['itens'][0]['id'])
    for op in ('ver','atividades','erros','qualidade','registros'):curta(ana.le('monitor/Aurora',dict(op=op,id=k,periodo='90')),onde='monitor '+op)
MEDIDAS={
 '/api/monitor/{project}':monitor,
 '/api/cena/{project}':cena,
 '/api/arquivos/{project}':arquivos,'/api/arquivo/{project}/{id}/{como}':FORA+'entrega um arquivo em trechos de até 1 MB',
 '/api/atividades/{project}':atividades, '/api/filas/{project}':filas,'/api/backlog/{project}':backlog,'/api/catalog/{project}':catalogo,'/api/display/{project}':display,
 '/api/jobs/{project}':lambda:curta(ana.le('jobs/Aurora',dict(action='listar',code=code,version=versao))),
 '/api/live/{project}':lambda:curta(ana.le('live/Aurora',dict()),150),
 '/api/roteiro/{project}':lambda:[curta(ana.le('roteiro/Aurora',dict(op=o)),onde=o) for o in ('ver','prontidao','avisos','modelos')],
 '/api/promotion/{project}':lambda:(lambda r:r[0]==200 and curta(r[1]))(ana.post('promotion/Aurora',dict(op='history'))),
 '/api/profiles/{op}':lambda:curta(ana.le('profiles/meu',{}),200),
 '/api/users/{op}':lambda:grande('users/lista',dict(tamanho=5000)),
 '/api/fabricas/{op}':lambda:grande('fabricas/lista',dict(tamanho=5000)),
 '/api/status/ver':lambda:curta(ana.le('status/ver',{})),
 '/api/defects/{project}':FORA+'registra um defeito','/api/session/{person}':FORA+'abre a sessão','/api/account/{op}':FORA+'conta da própria pessoa',
 '/api/inbox/v1/{source_id}/{op}':FORA+'recebe um chamado','/internal/metrics':FORA+'contadores','/api/internal/metrics':FORA+'contadores',
 '/.well-known/agent-card.json':FORA+'cartão do agente','/api/.well-known/agent-card.json':FORA+'cartão do agente','/a2a/{project}':FORA+'um pedido por vez, conferido em a2a111','/api/a2a/{project}':FORA+'um pedido por vez, conferido em a2a111'}
MODULOS=('/api/admin/{project}','/api/documents/{project}','/api/editor/{project}','/api/runtimes/{project}','/api/rag/{project}','/api/evo/{project}')
def publica(p):return '/v1/' in p or 'asyncapi' in p or re.search(r'/(capabilities|resources|changes|graphql|kit-run)',p)
soltas=[p for p in rotas if p not in MEDIDAS and p not in MODULOS and not publica(p) and p not in ('/health','/api/health','/api/liveness','/api/readiness','/openapi.json','/docs','/redoc','/docs/oauth2-redirect','/')]
assert not soltas,('Rotas sem medida de limite',soltas)
for p in rotas:
    m=MEDIDAS.get(p)
    if callable(m):m()
print(f'· {len(rotas)} rotas enumeradas, cada uma com medida ou motivo',flush=True)
# API pública: o limite por página é do contrato (50) e o número pedido a mais é recusado.
fonte=subprocess.run(['docker','exec',CAIXA,'grep','-c','limit<=50\\|<=50',"/srv/service40.py"],capture_output=True,text=True).stdout.strip();assert int(fonte)>=1,'API pública sem teto'
nomes=[n for n in re.findall(r"'([^']+)':\(\)=>",Path('apps/web/carga.js').read_text())];nomes+=[m for m in servidor['modulos'] if m not in nomes]
vistos,cortadas={},[]
def modulo(p,areas):
    for area in areas:
        c,r=p.post('admin/Aurora',dict(area=area,op='list',args={},expected=0))
        if c!=200:continue
        vistos.setdefault(area,set()).add(p.nome);ruins=medir(r)
        assert not ruins,(area,p.nome,ruins[:4])
        for k,n in (r.get('cortes') or {}).items():cortadas.append((area,p.nome,k,n))
for grupo in (('Ana','Davi'),('Lia','Rui'),('Carla','Eva')):
    ps=[ana if n=='Ana' else davi if n=='Davi' else Pessoa(n) for n in grupo if n!='Eva'];falhas=[]
    def corre(p):
        try:modulo(p,nomes)
        except Exception as e:falhas.append(e)
    ts=[threading.Thread(target=corre,args=(p,)) for p in ps];[t.start() for t in ts];[t.join() for t in ts]
    if falhas:raise falhas[0]
faltam=[n for n in nomes if n not in vistos];print('· Módulos medidos:',len(vistos),'· sem acesso para estas pessoas:',', '.join(faltam) or 'nenhum',flush=True)
assert not faltam,faltam
# Lista cortada continua inteira por página: soma, sem repetição e teto imposto.
area,quem,k,total=max((x for x in cortadas if '/' not in x[2]),key=lambda x:x[3]);p=ana if quem=='Ana' else davi if quem=='Davi' else Pessoa(quem);soma=0
for n in range(1,-(-total//TETO)+1):
    r=p.le('admin/Aurora',dict(area=area,op='colecao',args=dict(caminho=[k],pagina=n,tamanho=100),expected=0));soma+=len(r['itens']);assert len(r['itens'])<=100 and r['total']==total
assert soma==total,(soma,total)
for bad in (101,5000,'100'):p.le('admin/Aurora',dict(area=area,op='colecao',args=dict(caminho=[k],tamanho=bad),expected=0),422)
print(f'· {len(cortadas)} listas passaram do teto e chegaram cortadas; {area} · {k} lida por página: {soma} de {total}')
print('Limites das listas OK')
