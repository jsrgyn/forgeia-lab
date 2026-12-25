"""Operador local da etapa 95. Só cria e remove recursos com os rótulos deste laboratório e desta etapa."""
import hashlib,json,os,secrets,subprocess,sys,time,urllib.request
from pathlib import Path

API='forgeia33-simulation-api-1';OWNER={'forgeia.owner':'forgeia-lab','forgeia.step':'95'}
HOME=Path('.local/share/33/efemeros')
# Servidor mínimo dentro do contêiner: revisão, dados sintéticos e chamada das funções da própria revisão.
SERVER=r'''
import hashlib,importlib,json,os,sys,urllib.parse as u
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
S=json.loads(os.environ.pop("SPEC"));os.makedirs("/tmp/app");sys.path.insert(0,"/tmp/app")
for n,t in S["files"].items():open("/tmp/app/"+n,"w").write(t)
M={n[:-3]:importlib.import_module(n[:-3]) for n in S["files"]}
class H(BaseHTTPRequestHandler):
    def log_message(s,*a):print(s.command,s.path.split("?")[0],a[1] if len(a)>1 else "",flush=True)
    def do_GET(s):
        q=dict(u.parse_qsl(u.urlsplit(s.path).query));t=s.headers.get("Authorization","").removeprefix("Bearer ") or q.get("codigo","");p=u.urlsplit(s.path).path;c,b=200,{}
        if hashlib.sha256(t.encode()).hexdigest()!=S["token_hash"]:c,b=401,{"erro":"Código de acesso ausente ou inválido"}
        elif p=="/":b={"ambiente":S["name"],"revisao":S["sha"],"arquivos":list(S["files"]),"dados":S["data"]}
        elif p=="/chamar":
            try:b={"resultado":getattr(M[q["modulo"]],q["funcao"])(*json.loads(q["args"]))}
            except Exception as e:c,b=422,{"erro":type(e).__name__}
        else:c,b=404,{"erro":"Caminho inexistente"}
        d=json.dumps(b,ensure_ascii=False).encode();s.send_response(c);s.send_header("Content-Type","application/json; charset=utf-8");s.send_header("Cache-Control","no-store");s.end_headers();s.wfile.write(d)
ThreadingHTTPServer(("0.0.0.0",8080),H).serve_forever()
'''


def docker(*a,check=True,data=None):
    r=subprocess.run(['docker',*a],input=data,capture_output=True,text=True,timeout=60)
    if check and r.returncode:raise RuntimeError(r.stderr.strip()[-400:])
    return r.stdout.strip() if check else r
def portal(command,**a):
    code=f"import json,env95;print('R95'+json.dumps(env95.host({command!r},**json.loads({json.dumps(a)!r}))))"
    out=docker('exec','-i',API,'python','-B','-c',code);return json.loads(out.split('R95')[-1])
def owned(kind,name):
    """Confere os rótulos antes de qualquer remoção."""
    r=docker(kind,'inspect',name,check=False)
    if r.returncode:return False
    d=json.loads(r.stdout)[0];labels=(d['Config'] if kind=='container' else d)['Labels'] or {}
    if any(labels.get(k)!=v for k,v in OWNER.items()):raise RuntimeError(f'{name} não pertence a esta etapa: nada foi removido')
    return True
def remove(name):
    for kind,cmd in (('container',['rm','-f']),('network',['network','rm'])):
        if owned(kind,name):docker(*cmd,name)
    (HOME/(name+'.json')).unlink(missing_ok=True)
def evidence(name):
    r=docker('logs','--tail','40',name,check=False);i=docker('inspect',name,'--format','{{.Image}} {{.State.Status}} {{.State.ExitCode}} {{.State.OOMKilled}}',check=False).stdout.split()
    return dict(registro=(r.stdout+r.stderr)[-1500:],imagem=i[0] if i else '',situacao_final=' '.join(i[1:]),recolhido=time.strftime('%Y-%m-%dT%H:%M:%S%z'))
def get(port,token,path='/'):
    q=urllib.request.Request(f'http://127.0.0.1:{port}{path}',headers={'Authorization':'Bearer '+token} if token else {})
    with urllib.request.urlopen(q,timeout=3) as r:return json.loads(r.read())
def subnet():
    """Faixa própria 10.95.0.0/16 em blocos /28: não disputa os blocos padrão do motor."""
    names=docker('network','ls','-q').split();used=docker('network','inspect','--format','{{range .IPAM.Config}}{{.Subnet}} {{end}}',*names).split()
    return next(f'10.95.{n}.0/28' for n in range(1,250) if f'10.95.{n}.0/28' not in used)
def create(e):
    name='forgeia95-'+e['name'];token=secrets.token_urlsafe(24);h=hashlib.sha256(token.encode()).hexdigest();lab=[k for a,b in {**OWNER,'forgeia.env':e['id']}.items() for k in ('--label',f'{a}={b}')];image=Path('.local/share/33/python.id').read_text().strip();L=e['limits']
    if owned('container',name) or owned('network',name):remove(name)
    try:
        # Rede própria, sem tradução de saída: publica só em loopback e não alcança a internet nem outros ambientes.
        docker('network','create','--driver','bridge','--subnet',subnet(),'-o','com.docker.network.bridge.enable_ip_masquerade=false','-o','com.docker.network.bridge.enable_icc=false',*lab,name)
        spec=json.dumps(dict({k:e[k] for k in ('name','sha','files','data')},token_hash=h))
        docker('run','-d','--name',name,'--network',name,*lab,'--read-only','--tmpfs',f"/tmp:size={L['disco_mb']}m,noexec,nosuid",'--cap-drop','ALL','--security-opt','no-new-privileges:true','--pids-limit',str(L['processos']),'--memory',f"{L['memoria_mb']}m",'--memory-swap',f"{L['memoria_mb']}m",'--cpus',str(L['cpu']),'--user','10001:10001','--log-opt','max-size=200k','--log-opt','max-file=1','--pull','never','-p','127.0.0.1::8080','-e','SPEC='+spec,image,'python','-B','-c',SERVER)
        port=None
        for _ in range(40):
            if docker('inspect',name,'--format','{{.State.Running}}')!='true':raise RuntimeError('O serviço encerrou durante a partida')
            port=port or docker('port',name,'8080').rsplit(':',1)[-1]
            try:
                if get(port,token)['revisao']==e['sha']:break
            except OSError:time.sleep(.3)
        else:raise RuntimeError('O serviço não respondeu no prazo')
    except Exception as error:
        proof=evidence(name) if docker('inspect',name,check=False).returncode==0 else {};remove(name);portal('record',project=e['project'],id=e['id'],state='Falhou',evidence=dict(proof,motivo=str(error)));return dict(nome=e['name'],estado='Falhou',motivo=str(error))
    HOME.mkdir(parents=True,exist_ok=True);f=HOME/(name+'.json');f.touch(0o600);f.write_text(json.dumps(dict(port=port,token=token,id=e['id'],sha=e['sha'])))
    portal('record',project=e['project'],id=e['id'],state='Ativo',url=f'http://127.0.0.1:{port}/',token_hash=h,evidence=dict(imagem=image,partida=time.strftime('%Y-%m-%dT%H:%M:%S%z')));return dict(nome=e['name'],estado='Ativo',endereco=f'http://127.0.0.1:{port}/',codigo_em=str(f))
def close(e,state):
    name='forgeia95-'+e['name'];proof=evidence(name);remove(name);portal('record',project=e['project'],id=e['id'],state=state,evidence=proof);return dict(nome=e['name'],estado=state)
def sync():
    out=[]
    for e in portal('desired'):
        if e['state']=='Encerrando':out.append(close(e,'Encerrado'))
        elif e['due']:out.append(close(e,'Expirado'))
        elif e['state']=='Solicitado':out.append(create(e))
        elif docker('inspect','forgeia95-'+e['name'],'--format','{{.State.Running}}',check=False).stdout.strip()!='true':out.append(close(e,'Falhou'))
    # Contêiner com o nosso rótulo e sem pedido aberto no portal: sobra de uma interrupção.
    for k in listing():
        if not k['no_portal']:remove(k['nome']);out.append(dict(nome=k['nome'],estado='Sobra removida'))
    return out
def listing():
    f=[k for a,b in OWNER.items() for k in ('--filter',f'label={a}={b}')];known={e['id'] for e in portal('desired')}
    return [dict(nome=n,situacao=s,no_portal=i in known) for n,s,i in (l.split('\t') for l in docker('ps','-a',*f,'--format','{{.Names}}\t{{.Status}}\t{{.Label "forgeia.env"}}').splitlines())]


if __name__=='__main__':
    # A partida exige o motor exclusivo do laboratório, já conferido por engine.sh.
    if docker('info','--format','{{.Name}}')!='colima-forgeia-lab':sys.exit('Motor diferente do laboratório')
    cmd=sys.argv[1] if len(sys.argv)>1 else ''
    if cmd not in ('sync','list'):sys.exit('Use: sh efemero95 sync | list')
    print(json.dumps(sync() if cmd=='sync' else listing(),ensure_ascii=False,indent=1))
