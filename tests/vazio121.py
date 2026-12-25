"""Etapa 121 · base nova sem registro, sem exemplo e sem erro 500. Só roda em instância descartável.
Uso: . ./engine.sh; python3 -B tests/vazio121.py <instância>"""
import json,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'apps/api'))
from sementes import base
name=sys.argv[1];project='forgeia121-'+name
def docker(*a,data=None):
    r=subprocess.run(['docker',*a],input=data,capture_output=True,text=True,timeout=170)
    if r.returncode:raise SystemExit(r.stdout[-1500:]+r.stderr[-1500:])
    return r.stdout.strip()
assert docker('inspect',project+'-api-1','--format','{{index .Config.Labels "forgeia.instancia"}}')==name,'não é instância descartável'
sql=lambda t:docker('exec',project+'-db-1','psql','-XAtq','-U','postgres','-d','lab','-c',t)
# 1 · Nenhuma linha além da versão do esquema e do batimento do worker.
rows=dict(l.split('|') for l in sql("select c.relname,(xpath('/row/n/text()',query_to_xml(format('select count(*) n from public.%I',c.relname),false,true,'')))[1] from pg_class c join pg_namespace s on s.oid=c.relnamespace where s.nspname='public' and c.relkind='r'").splitlines())
filled={k:v for k,v in rows.items() if v!='0'};fresh=set(filled)=={'alembic_version','heartbeat'}
if '--continuar' not in sys.argv:assert fresh,filled;print(len(rows),'tabelas; só alembic_version e heartbeat têm linha')
# 2 · A carga de exemplos se recusa a rodar aqui e não grava.
r=subprocess.run(['docker','exec',project+'-api-1','python','-B','fixtures.py'],capture_output=True,text=True);assert r.returncode and 'só roda na simulação' in r.stderr,r.stderr
r=subprocess.run(['docker','exec',project+'-api-1','python','-B','-c','from sementes.demandas import *\nseed(None)'],capture_output=True,text=True);assert r.returncode and 'só roda na simulação' in r.stderr,r.stderr
print('Semente recusada fora da simulação')
# 3 · Uma fábrica sem cadastro: cada função abre cada módulo pela rota real.
if fresh:sql("insert into people(person,name,login,owner) values('Pdonoinstancia','Marta Reis','marta',true)")
jsx=(ROOT/'apps/web/Admin.jsx').read_text();areas=re.findall(r"'((?:[^'\\])+)'",re.search(r'EVO_AREAS=\[(.*?)\]',(ROOT/'apps/web/Evo.jsx').read_text(),re.S)[1])
mapped=re.search(r'^const modules=\{(.*?)\}\s*$',jsx,re.S|re.M)[1];mapped=mapped.split('Evo])),',1)[1]
areas+=[a or b for a,b in re.findall(r"(?:'([^']+)'|(\b[A-ZÀ-Ú]\w+)):\w+",mapped)];areas=list(dict.fromkeys(areas+['Estrutura']))
INSIDE=r'''
import json,os,sys,re,urllib.request,urllib.error
import access,people
from catalog import connect,dict_row
areas,names,fresh=json.loads(sys.stdin.readline())
BAD=re.compile(r'(?<![\wÀ-ÿ])('+'|'.join(names)+r')(?![\wÀ-ÿ])|Lua Azul|Sol Verde|\bC00[12]\b')
def tx(fn,p=None,w=None):
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        if p:people.enter(c,p,w)
        return fn(c)
OWNER='Pdonoinstancia'
def crew(c):
    F=people.create_factory(c,OWNER,'Fábrica São João','Geral','Produto')
    for n,f in (('Íris Paz','Autoria'),('Noé Lima','Engenharia'),('Nair Luz','QA'),('Gil Sá','Operações')):
        people.link(c,F,people.add_person(c,F,n),f,lead=True)
    return F
F=tx(crew) if fresh else tx(lambda c:people.login(c,OWNER))['factories'][0]['project']
team=tx(lambda c:dict(people.jobs(F)),F,OWNER);origin='https://127.0.0.1:'+os.environ['FORGEIA_PORT'];bad=[];n=0;seen={}
BASE='http://127.0.0.1:8000'
def post(path,body,head={}):
    q=urllib.request.Request(BASE+'/api/'+path,json.dumps(body).encode(),{'Content-Type':'application/json','Origin':origin,'X-Lab':'1',**head})
    try:
        with urllib.request.urlopen(q,timeout=30) as r:return r.status,r.read().decode(),r.headers
    except urllib.error.HTTPError as e:return e.code,e.read().decode(),e.headers
mode=json.loads(post('session/mode',{})[1]);assert mode['profiles']==[] and not mode['simulation'],mode
for p in ('session/Ana','admin/'+F,'backlog/'+F,'jobs/'+F):
    s=post(p,{})[0];assert 400<=s<500,(p,s)
if os.environ['FORGEIA_ENV']=='production':
    # Produção recusa entrada por desenho. A leitura usa o mesmo aplicativo em outro processo, sem essa trava.
    s,t,_=post('session/invite',{'token':'x'});assert s==403 and 'Sem provedor oficial' in t,(s,t)
    import threading,time,uvicorn,operations33,importlib;operations33.env='ensaio'
    server=uvicorn.Server(uvicorn.Config(importlib.import_module('main').app,host='127.0.0.1',port=8001,log_level='error'))
    threading.Thread(target=server.run,daemon=True).start()
    while not server.started:time.sleep(.1)
    BASE='http://127.0.0.1:8001';print('produção: entrada recusada; leitura conferida sem a trava')
for who,job in team.items():
    code=tx(lambda c:access.issue(c,who),F,who)['convite'];s,t,h=post('session/invite',{'token':code});assert s==200,(who,t)
    me=json.loads(t);head={'Cookie':h['set-cookie'].split(';')[0],'X-CSRF':me['csrf']}
    calls=[('evo/' if a in seen.get('evo',()) else 'admin/',dict(area=a,op='list',args={},expected=0),a) for a in areas]
    calls+=[('backlog/',dict(action='Consultar'),'fila'),('catalog/',dict(op='state'),'catálogo'),('jobs/',dict(action='listar',code='D01',version=0),'execuções'),('live/',{},'ao vivo'),('display/',dict(mode='Ao vivo'),'TV')]
    for path,body,label in calls:
        if label=='TV' and job!='Produto':continue
        s,t,_=post(path+F,body,head);n+=1
        if s>=500:bad.append((job,label,s,t[:160]))
        hit=BAD.search(t)
        if hit:bad.append((job,label,'exemplo',hit[0],t[max(0,hit.start()-60):hit.end()+40]))
        seen.setdefault(label,{})[job]=(s,t)
print(n,'leituras com',len(team),'funções')
LISTS={}
def walk(v,path):
    if isinstance(v,list) and v and isinstance(v[0],dict) and path.split('.')[-1] not in ('audit',):LISTS.setdefault(path,len(v))
    if isinstance(v,dict):
        for k,x in v.items():walk(x,path+'.'+str(k))
for label,jobs in seen.items():
    for job,(s,t) in jobs.items():
        if s==200:walk(json.loads(t),label)
if os.environ.get('MOSTRAR'):
    for k,v in LISTS.items():print('  lista',k,v)
    for label,jobs in seen.items():
        if all(s!=200 for s,_ in jobs.values()):print('  fechado',label,{(s,t[:90]) for s,t in jobs.values()})
for b in bad:print('PROBLEMA',b)
sys.exit(bool(bad))
'''
import os
out=subprocess.run(['docker','exec','-i','-e','MOSTRAR='+os.getenv('MOSTRAR',''),project+'-api-1','python','-B','-c',INSIDE],input=json.dumps([areas,sorted({n for f,p,_ in base.MEMBERS for n in (f,p)}),fresh])+'\n',capture_output=True,text=True,timeout=170)
print(out.stdout.strip());
if out.returncode:raise SystemExit(out.stderr[-1500:] or 'vazio121 FALHA')
print(f'vazio121 OK · {len(areas)} módulos sem erro 500 e sem exemplo')
