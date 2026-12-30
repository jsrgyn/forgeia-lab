"""Etapa 154 · divisão das vagas entre fábricas, com números. Quatro fábricas com fila cheia; uma pediu antes, pediu mais e tem prioridade maior.
Uso: . ./engine.sh; python3 -B tests/vagas154.py <instância>   (o worker fica parado durante a conta)"""
import json,sys
sys.path[:0]=['tests','.']
from apoio123 import Instance,ROOT
t=Instance(sys.argv[1]);assert t.env=='staging';W=[n for n in t.docker('ps','--format','{{.Names}}').split() if n.startswith(t.project+'-worker-')]
if t.sql('select count(*) from people where owner')=='0':t.sql("insert into people(person,name,login,owner) values('Pdonoinstancia','Marta Reis','marta',true)")
base=(ROOT/'tests/provedores150_base.py').read_text();t.docker('stop','-t','3',*W)
try:
    t.sql("update jobs set state='cancelado',slot=null,token=null,lease=null where state in ('fila','executando')")
    out=t.python(base+"\nprint('F',json.dumps([[*crew(f'Fábrica {n}')] for n in ('Um','Dois','Três','Quatro')]))",O='Pdonoinstancia',K='{}');F=json.loads(out.split('F ',1)[1].splitlines()[0]);setor=['Produto','Engenharia','Qualidade','Operações','Suporte']
    for i,(f,p) in enumerate(F):
        n=60 if i==0 else 20
        t.sql(f"""insert into demand_events(project,code,version,actor,request_id,fingerprint,event) select '{f}','D'||lpad(g::text,3,'0'),1,'{p}','vaga-'||g,'x',jsonb_build_object('code','D'||lpad(g::text,3,'0'),'version',1,'project','{f}','action','Cadastrar','actor','{p}','state','Triagem','utc',now(),'hash',md5(g::text),'content','{{}}'::jsonb,'decisions','{{}}'::jsonb) from generate_series(1,{n}) g;
          insert into jobs(project,code,version,specialty,emergency,priority,requested_by,payload) select '{f}','D'||lpad(g::text,3,'0'),1,'Analista',false,{50 if i==0 else 1},'{p}',jsonb_build_object('setor',(array{setor})[1+g%5]) from generate_series(1,{n}) g""")
    code=r"""
import json,os,scheduler
from psycopg.types.json import Jsonb
from catalog import connect,dict_row
F=json.loads(os.environ['F']);conf=json.loads(os.environ['CONF']);nome={f:n for (f,_),n in zip(F,('Um','Dois','Três','Quatro'))};run=[];ordem=[];pico={}
def tx(fn):
    with connect() as db:return fn(db.cursor(row_factory=dict_row))
def claim(c):return scheduler.claim(c)
def solta(c,j):scheduler.scheduler(c);c.execute("UPDATE jobs SET state='cancelado',slot=NULL,token=NULL,lease=NULL WHERE id=%s",(j['id'],))
def cheia(c):
    # Só a fábrica Um na fila: mede o máximo por fábrica.
    scheduler.scheduler(c);c.execute("UPDATE jobs SET available=now()+interval '1 day' WHERE state='fila' AND project<>%s",(F[0][0],))
while len(ordem)<40:
    j=tx(claim)
    if j:
        run.append(j);ordem.append(nome[j['project']]);now={};[now.__setitem__(nome[r['project']],now.get(nome[r['project']],0)+1) for r in run];assert j['slot']!=3
        for k,v in now.items():pico[k]=max(pico.get(k,0),v)
        assert len(run)<=conf['comuns']
    else:tx(lambda c:solta(c,run.pop(0)))
conta={k:ordem.count(k) for k in nome.values()};print('·','40 vagas seguidas:',conta,'· primeiras 12:',' '.join(ordem[:12]),'· máximo ao mesmo tempo:',pico);assert set(conta.values())=={10},conta
while run:tx(lambda c:solta(c,run.pop()))
tx(cheia);n=0
while tx(claim):n+=1
print('· Só uma fábrica com fila:',n,'de',conf['comuns'],'vagas');assert n==conf['fabrica'],n
def urgente(c):scheduler.scheduler(c);c.execute("UPDATE jobs SET available=now() WHERE state='fila'");return c.execute("SELECT id,project FROM jobs WHERE state='fila' AND project=%s ORDER BY id DESC LIMIT 1",(F[0][0],)).fetchone()
u=tx(urgente)
"""
    v=json.loads(t.python("import json,scheduler\nfrom catalog import connect,dict_row\nwith connect() as db:print(json.dumps(scheduler.vagas(db.cursor(row_factory=dict_row))))"))
    print(t.python(code,F=json.dumps(F),CONF=json.dumps(v)))
    # A emergência entra mesmo com as comuns da fábrica cheias, na vaga 3.
    t.sql(f"insert into jobs(project,code,version,specialty,emergency,priority,requested_by,payload) select project,code,version,'Suporte',true,1,requested_by,payload from jobs where project='{F[0][0]}' and code='D001'")
    print(t.python("import scheduler\nfrom catalog import connect,dict_row\nwith connect() as db:\n    j=scheduler.claim(db.cursor(row_factory=dict_row));assert j['slot']==3 and j['emergency'],j;print('· Emergência: vaga 3, com a fábrica no limite')\nwith connect() as db:\n    c=db.cursor(row_factory=dict_row);k='x|y';assert scheduler.ocupa(c,j,'provedor',k,1);o=dict(id=-1,token=None,project='x')\n    assert not scheduler.ocupa(c,o,'provedor',k,1) and scheduler.ocupa(c,o,'provedor',k,2) and scheduler.ocupa(c,o,'ferramenta',k,1);print('· Conexão cheia: o trabalho volta à fila')"));print('vagas154 OK')
finally:
    t.sql("update jobs set state='cancelado',slot=null,token=null,lease=null where state in ('fila','executando')");t.docker('start',*W)
