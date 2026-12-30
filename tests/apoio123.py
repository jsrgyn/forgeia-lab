"""Apoio dos testes em instância descartável: confere o rótulo, digita em terminal de verdade e fala com a API por dentro do contêiner."""
import json,os,pty,re,select,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
CLIENT=r'''
import json,sys,os,urllib.request,urllib.error
from concurrent.futures import ThreadPoolExecutor
origin='https://127.0.0.1:'+os.environ['FORGEIA_PORT']
def call(path,body,cookie='',csrf='',head={}):
    q=urllib.request.Request('http://127.0.0.1:8000/api/'+path,json.dumps(body).encode(),{'Content-Type':'application/json','Origin':origin,'X-Lab':'1','X-CSRF':csrf,'Cookie':cookie,**head})
    try:
        with urllib.request.urlopen(q,timeout=60) as r:s,t,h=r.status,r.read().decode(),r.headers
    except urllib.error.HTTPError as e:s,t,h=e.code,e.read().decode(),e.headers
    try:t=json.loads(t)
    except ValueError:pass
    return s,t,(h.get('set-cookie') or ''),h.get_all('set-cookie') or []
jobs=json.loads(sys.stdin.readline())
with ThreadPoolExecutor(min(24,max(1,len(jobs)))) as pool:print(json.dumps(list(pool.map(lambda j:call(*j),jobs))))
'''


class Instance:
    def __init__(s,name):
        s.name,s.project=name,'forgeia121-'+name;s.env=(ROOT/'.local/share/33/instancias'/name/'ambiente').read_text()
        assert s.docker('inspect',s.project+'-api-1','--format','{{index .Config.Labels "forgeia.instancia"}}')==name,'não é instância descartável'
    def docker(s,*a,data=None,check=True,prazo=170):
        r=subprocess.run(['docker',*a],input=data,capture_output=True,text=True,timeout=prazo)
        assert not check or not r.returncode,r.stdout[-1500:]+r.stderr[-1500:]
        return r.stdout.strip()
    def sql(s,text):return s.docker('exec',s.project+'-db-1','psql','-XAtq','-v','ON_ERROR_STOP=1','-U','postgres','-d','lab','-c',text)
    def full(s,jobs):return json.loads(s.docker('exec','-i',s.project+'-api-1','python','-B','-c',CLIENT,data=json.dumps(jobs)+'\n'))
    def many(s,jobs):return [r[:3] for r in s.full(jobs)]
    def post(s,path,body,cookie='',csrf='',head={}):return s.many([[path,body,cookie,csrf,head]])[0]
    def python(s,code,prazo=170,**env):
        """Trecho dentro da API, para preparar dados pelo serviço."""
        # Na instância criada pelo convite, a pessoa dona tem outro código.
        if env.get('O')=='Pdonoinstancia':env['O']=s.sql("select person from people where owner order by person='Pdonoinstancia' desc limit 1") or env['O']
        return s.docker('exec','-i',*[x for k,v in env.items() for x in ('-e',k+'='+v)],s.project+'-api-1','python','-B','-',data=code,prazo=prazo)
    def restart(s):
        s.docker('restart',s.project+'-api-1')
        for _ in range(60):
            if s.docker('inspect',s.project+'-api-1','--format','{{.State.Health.Status}}')=='healthy':return
            time.sleep(1)
        raise AssertionError('a API não voltou')
    def clean_env(s):return {k:v for k,v in os.environ.items() if not k.startswith('FORGEIA_')}
    def plain(s,*args):
        r=subprocess.run(['sh','instancia',*args],env=s.clean_env(),stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=170,cwd=ROOT);return r.returncode,r.stdout+r.stderr
    def typed(s,*args,answer=None,ask=''):return typed(s.clean_env(),['instancia',*args],answer,ask)
    def invite(s):
        code,out=s.typed('convite',s.name);found=re.search(r'Convite:\s+(\S+)',out)
        return code,out,found and found[1]


def typed(env,argv,answer=None,ask=''):
    pid,fd=pty.fork()
    if not pid:os.chdir(ROOT);os.execvpe('sh',['sh',*argv],env)
    out='';sent=False;end=time.time()+170
    while time.time()<end:
        if select.select([fd],[],[],1)[0]:
            try:part=os.read(fd,65536).decode(errors='replace')
            except OSError:break
            if not part:break
            out+=part
        if answer is not None and not sent and ask in out:os.write(fd,(answer+'\n').encode());sent=True
    return os.waitstatus_to_exitcode(os.waitpid(pid,0)[1]),out


def cookie(answer):return answer[2].split(';')[0]


def cookies(answer):
    """Todos os cookies da resposta, para simular o mesmo navegador."""
    return '; '.join(x.split(';')[0] for x in answer[3])
