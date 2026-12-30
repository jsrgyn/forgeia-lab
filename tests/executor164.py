"""Etapa 164 · banco que falha dentro de um trabalho não prende o executor: o trabalho volta à fila, os outros seguem e ele conclui depois.
Uso: . ./engine.sh; python3 -B tests/executor164.py <instância>   (os executores ficam parados durante a prova)"""
import json,sys
sys.path[:0]=['tests','.']
from apoio123 import Instance,ROOT
t=Instance(sys.argv[1]);assert t.env=='staging';W=[n for n in t.docker('ps','--format','{{.Names}}').split() if n.startswith(t.project+'-worker-')]
if t.sql('select count(*) from people where owner')=='0':t.sql("insert into people(person,name,login,owner) values('Pdonoinstancia','Marta Reis','marta',true)")
base=(ROOT/'tests/provedores150_base.py').read_text();t.docker('stop','-t','3',*W)
try:
    t.sql("update jobs set state='cancelado',slot=null,token=null,lease=null where state in ('fila','executando')")
    f,p=json.loads(t.python(base+"\nimport os;print('F',json.dumps([*crew('Fábrica '+os.urandom(3).hex())]))",O='Pdonoinstancia',K='{}').split('F ',1)[1].splitlines()[0])
    t.sql(f"""insert into demand_events(project,code,version,actor,request_id,fingerprint,event) select '{f}','D'||lpad(g::text,3,'0'),1,'{p}','exec-'||g,'x',jsonb_build_object('code','D'||lpad(g::text,3,'0'),'version',1,'project','{f}','action','Cadastrar','actor','{p}','state','Triagem','utc',now(),'hash',md5(g::text),'content','{{}}'::jsonb,'decisions','{{}}'::jsonb) from generate_series(1,3) g;
      insert into jobs(project,code,version,specialty,emergency,priority,requested_by,payload) select '{f}','D'||lpad(g::text,3,'0'),1,'Analista',false,1,'{p}',jsonb_build_object('setor','Produto') from generate_series(1,3) g""")
    # O laço de verdade do executor, com o conteúdo do trabalho trocado: o primeiro cai uma vez com tempo esgotado no banco.
    out=t.python(r"""
import json,os,threading,time,psycopg
import worker.main as m
vez=[];F=os.environ['F']
def process(job):
    vez.append(job['code'])
    if vez.count('D001')==1 and job['code']=='D001':raise psycopg.errors.QueryCanceled('x')
    return 'pronto'
def finish(c,job,out):
    # O segundo trabalho tem a gravação recusada pelo banco na primeira tentativa inteira.
    if job['code']=='D002' and vez.count('D002')==1:c.execute("UPDATE jobs SET state='não existe' WHERE id=%s",(job['id'],))
    c.execute("UPDATE jobs SET state='concluído',result='{}'::jsonb,slot=NULL,token=NULL,lease=NULL WHERE id=%s AND token=%s",(job['id'],job['token']))
m.process=process;m.finish=finish;m.apt=lambda c,j:True;m.verify_package=lambda c,j:True;import gov116;gov116.admit=lambda c,j:True
def fim():
    end=time.time()+25
    while time.time()<end:
        with m.connect() as db:
            c=db.cursor(row_factory=m.dict_row);m.scheduler(c);n=c.execute("SELECT count(*) n FROM jobs WHERE project=%s AND state='concluído'",(F,)).fetchone()['n']
        if n==3:break
        time.sleep(.3)
    m.stop()
m.signal.signal=lambda *a:None;m.release_error=lambda c,j,msg,**k:c.execute("UPDATE jobs SET state='fila',slot=NULL,token=NULL,lease=NULL WHERE id=%s AND token=%s",(j['id'],j['token']))
threading.Thread(target=fim,daemon=True).start();m.main();print('VEZ',json.dumps(vez))
""",F=f,prazo=60)
    V=json.loads(out.split('VEZ ',1)[1].splitlines()[0]);assert V.count('D001')==V.count('D002')==2 and V.count('D003')==1,(V,out[-600:])
    assert t.sql(f"select count(*) from jobs where project='{f}' and state='concluído'")=='3';print('· Um trabalho caiu com tempo esgotado no banco e outro teve a gravação recusada: os dois voltaram à fila, o terceiro seguiu e os três concluíram. Ordem:',' '.join(V))
    assert 'SO 1 0 1' in t.python("import midia\nwith midia.so_meu('peca') as a:\n    with midia.so_meu('peca') as b:x,y=int(a),int(b)\nwith midia.so_meu('peca') as c:print('SO',x,y,int(c))");print('· Peça de mídia: um executor por vez, e livre assim que ele solta')
finally:
    t.sql("update jobs set state='cancelado',slot=null,token=null,lease=null where state in ('fila','executando')");t.docker('start',*W)
print('executor164 OK')
