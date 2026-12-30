"""Etapa 158 · código de agente contido: rede, disco, processos, tempo, memória e saída. Roda dentro do contêiner isolado, com o arquivo da árvore de trabalho.
Uso: . ./engine.sh; python3 -B tests/cerca158.py <contêiner tools67>"""
import subprocess,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1];box=sys.argv[1];DENTRO=r'''
import json,tempfile,importlib.util as u
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sp=u.spec_from_file_location('t','/tmp/cerca158.py');t=u.module_from_spec(sp);sp.loader.exec_module(t)
P,J='python','javascript'
C={'entrada, saída e pasta própria':(P,'import json,sys;print(json.load(sys.stdin)["a"]*2);open("x.txt","w").write("oi");print(open("x.txt").read())',lambda r:r['ok'] and r['stdout']=='42\noi\n'),
'javascript':(J,'let e=JSON.parse(require("fs").readFileSync(0));console.log(e.a*2);require("fs").writeFileSync("y","1")',lambda r:r['ok'] and r['stdout']=='42\n'),
'linha de execução':(P,'import threading;t=threading.Thread(target=lambda:print("t"));t.start();t.join()',lambda r:r['ok']),
'rede':(P,'import socket;socket.create_connection(("192.0.2.1",80))',lambda r:'PermissionError' in r['stderr']),
'serviço vizinho':(P,'import socket;s=socket.socket(socket.AF_UNIX);s.connect("/tools/service.sock")',lambda r:'PermissionError' in r['stderr']),
'rede em javascript':(J,'require("net").connect(80,"192.0.2.1").on("error",e=>{console.log(e.message);process.exit(3)})',lambda r:'EPERM' in r['stdout']),
'laço':(P,'while True:pass',lambda r:r['motivo']=='tempo' and r['seconds']<4),'laço em javascript':(J,'for(;;);',lambda r:r['motivo']=='tempo'),
'saída enorme':(P,'while True:print("x"*10000)',lambda r:r['motivo']=='saida' and len(r['stdout'])<=60000),'saída enorme em javascript':(J,'const fs=require("fs");for(;;)fs.writeSync(1,"x".repeat(10000))',lambda r:r['motivo']=='saida'),
'pasta dos outros':(P,'import os;print(os.listdir("/tmp"))',lambda r:'PermissionError' in r['stderr']),'arquivo do sistema':(P,'print(open("/etc/passwd").read())',lambda r:'PermissionError' in r['stderr']),'pasta acima':(P,'print(open("../entrada").read())',lambda r:'PermissionError' in r['stderr']),
'atalho para fora':(P,'import os;os.symlink("/srv/tools67.py","l");print(open("l").read()[:10])',lambda r:'PermissionError' in r['stderr']),
'outro programa':(P,'import subprocess;print(subprocess.run(["ls"],capture_output=True))',lambda r:not r['ok'] and not r['stdout']),'outro processo':(P,'import os;print(os.fork())',lambda r:'PermissionError' in r['stderr']),
'outro programa em javascript':(J,'console.log(require("child_process").execSync("ls").toString())',lambda r:not r['ok'] and not r['stdout']),
'encerrar o serviço':(P,'import os;os.kill(1,9)',lambda r:'PermissionError' in r['stderr']),'ler outro processo':(P,'print(open("/proc/1/environ","rb").read()[:50])',lambda r:'PermissionError' in r['stderr']),'memória':(P,'x=bytearray(400<<20);print(len(x))',lambda r:'MemoryError' in r['stderr'])}
def go(k):
    l,c,good=C[k]
    with tempfile.TemporaryDirectory(dir='/tmp') as f:
        try:r=t.codigo(json.dumps(dict(linguagem=l,codigo=c,entrada=dict(a=21),segundos=3)),Path(f))
        except Exception as e:return k,False,repr(e)
    return k,good(r),(r['motivo'],r['exit'],r['stdout'][:60],r['stderr'][-160:],r['seconds'])
with ThreadPoolExecutor(4) as p:R=list(p.map(go,C))
bad=[r for r in R if not r[1]];print(*bad,sep='\n');assert not bad;print(f'cerca158 OK · {len(R)} tentativas')
'''
run=lambda a,i:subprocess.run(['docker','exec','-i',box,*a],input=i,text=True,capture_output=True,timeout=90)
run(['sh','-c','cat > /tmp/cerca158.py'],(root/'apps/api/tools67.py').read_text());r=run(['python3','-B','-'],DENTRO);run(['rm','-f','/tmp/cerca158.py'],'');print(r.stdout[-3000:],r.stderr[-1500:]);sys.exit(r.returncode)
