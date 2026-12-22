"""Isolated runtime runner. Run through lab53 after sourcing engine.sh.

  sh lab53 check            confirm isolation, architecture and installed images
  sh lab53 run [Runtime]    valid and invalid examples per runtime and format, limits, cleanup
Every job runs in a disposable container: no network, read-only root, no capabilities, non-root user,
no secrets, no host mounts, no engine socket. Files enter through stdin as a tar stream.
"""
import hashlib,io,json,re,secrets,subprocess,sys,tarfile,time
from pathlib import Path
from xml.sax.saxutils import quoteattr,escape
sys.path.insert(0,'apps/api')
from registry53 import RUNTIMES,FORMATS,LIMITS,ARCH,PYTHON

FIX=Path('fixtures/runtimes53')
OUT=Path('.local/share/53')
LABEL='forgeia53'


def docker(*args,**kw):
    return subprocess.run(['docker',*args],capture_output=True,text=True,**kw)


def present(image):
    r=docker('image','inspect',image,'--format','{{.Architecture}}')
    return r.returncode==0 and r.stdout.strip()==ARCH


def pack(names,extra=None):
    buf=io.BytesIO()
    with tarfile.open(fileobj=buf,mode='w') as t:
        for name in names:
            data=(extra or {}).get(name) or (FIX/name).read_bytes()
            info=tarfile.TarInfo(name);info.size=len(data);info.mode=0o444
            t.addfile(info,io.BytesIO(data))
    return buf.getvalue()


def run(image,command,files=(),extra=None,seconds=LIMITS['seconds'],network='none',disk=LIMITS['disk']):
    run_id=secrets.token_hex(6)
    payload=pack(files,extra)
    args=['run','--rm','-i','--name',f'{LABEL}-{run_id}','--label',f'{LABEL}={run_id}','--network',network,
          '--read-only','--tmpfs',f'/work:size={LIMITS["disk"]},mode=1777','--tmpfs',f'/tmp:size={disk},mode=1777',
          '--tmpfs',f'/cache:size={LIMITS["disk"]},mode=1777','--cap-drop','ALL','--security-opt','no-new-privileges:true',
          '--pids-limit',str(LIMITS['pids']),'--memory',LIMITS['memory'],'--memory-swap',LIMITS['memory'],'--cpus',LIMITS['cpus'],
          '--user','65534:65534','--workdir','/work','-e','HOME=/tmp','-e','PIP_CACHE_DIR=/cache','-e','npm_config_cache=/cache',
          image,'sh','-c',f'tar -x -f - && timeout -s KILL {seconds} sh -c {quote(command)}']
    start=time.monotonic()
    try:
        r=subprocess.run(['docker',*args],input=payload,capture_output=True,timeout=seconds+20)
        code,out,err=r.returncode,r.stdout,r.stderr
    except subprocess.TimeoutExpired:
        docker('kill',f'{LABEL}-{run_id}')
        code,out,err=124,b'',b'tempo do host esgotado'
    duration=round(time.monotonic()-start,3)
    left=docker('ps','-aq','--filter',f'label={LABEL}={run_id}').stdout.strip()
    return dict(id=run_id,exit=code,duration=duration,stdout=out.decode(errors='replace')[:LIMITS['output']],
                stderr=err.decode(errors='replace')[:LIMITS['output']],source=hashlib.sha256(payload).hexdigest(),cleaned=not left)


def quote(text):
    return "'"+text.replace("'","'\"'\"'")+"'"


def isolation():
    """All conditions must hold, otherwise every execution is blocked."""
    checks={}
    info=json.loads(docker('info','--format','{{json .}}').stdout or '{}')
    checks['seccomp']=any('seccomp' in x for x in info.get('SecurityOptions',[]))
    checks['cgroup v2']=info.get('CgroupVersion')=='2'
    checks['arquitetura']=info.get('Architecture') in ('aarch64','arm64')
    checks['imagem base']=present(PYTHON)
    if not checks['imagem base']:return checks,False
    probe=run(PYTHON,'python - <<"EOF"\n'
        'import os,socket,json\n'
        'caps=[l.split()[1] for l in open("/proc/self/status") if l.startswith("CapEff")][0]\n'
        'try:\n  socket.create_connection(("1.1.1.1",53),timeout=1);net=True\nexcept OSError:net=False\n'
        'try:\n  open("/etc/forgeia53","w");rootfs=True\nexcept OSError:rootfs=False\n'
        'print(json.dumps(dict(uid=os.getuid(),caps=caps,net=net,rootfs=rootfs,sock=os.path.exists("/var/run/docker.sock"),'
        'secrets=os.path.exists("/run/secrets"),ifaces=sorted(os.listdir("/sys/class/net")),nnp=[l.split()[1] for l in open("/proc/self/status") if l.startswith("NoNewPrivs")][0])))\n'
        'EOF')
    seen=json.loads(probe['stdout'] or '{}')
    checks['usuário sem privilégio']=seen.get('uid')==65534
    checks['sem capacidades']=seen.get('caps')=='0000000000000000'
    checks['no-new-privileges']=seen.get('nnp')=='1'
    checks['sem rede']=seen.get('net') is False and seen.get('ifaces')==['lo']
    checks['raiz somente leitura']=seen.get('rootfs') is False
    checks['sem socket do motor']=seen.get('sock') is False
    checks['sem segredos']=seen.get('secrets') is False
    checks['limpeza']=probe['cleaned']
    return checks,all(checks.values())


def lock_ok(project,name):
    spec=json.loads((FIX/'project.json').read_text())[project].get(name)
    if spec is None:return False,'Runtime não declarado no projeto'
    if not spec['lock']:return True,'Sem dependências'
    digest=hashlib.sha256((FIX/spec['lock']).read_bytes()).hexdigest()
    return digest==spec.get('sha256'),digest


def runtime_jobs(name,r,project):
    cases=[]
    if not r['image'] or not present(r['image']):
        for kind in ('valid','invalid'):
            cases.append(dict(runtime=name,example=r['examples'][kind],kind=kind,status='bloqueado',
                              detail='Imagem não instalada ou arquitetura incompatível. Nada foi baixado.'))
        return cases,None
    version=run(r['image'],' '.join(quote(x) for x in r['version']))
    ok,lock=lock_ok(project,name)
    if not ok:
        return [dict(runtime=name,example='*',kind='lock',status='bloqueado',detail='Lock divergente '+lock)],version
    files=[r['examples']['valid'],r['examples']['invalid']]+{'Python':['test_ok.py'],'JavaScript':['ok.test.mjs']}.get(name,[])
    if r['lock']:files.append(r['lock'])
    approved=json.loads((FIX/'project.json').read_text())[project][name]['commands']
    for kind in ('valid','invalid'):
        f=r['examples'][kind]
        for step,template in r['commands'].items():
            if step not in approved:continue
            if step=='test' and kind=='invalid':continue
            res=run(r['image'],template.format(file=f),files,disk=r.get('disk',LIMITS['disk']))
            expected=res['exit']==0 if kind=='valid' else res['exit']!=0 and re.search(r.get('error','.'),res['stderr']+res['stdout']) is not None
            cases.append(dict(runtime=name,example=f,kind=kind,step=step,status='passou' if expected else 'falhou',
                              exit=res['exit'],duration=res['duration'],source=res['source'],cleaned=res['cleaned'],
                              stdout=res['stdout'][-300:],stderr=res['stderr'][-300:]))
    return cases,version


def format_jobs():
    cases=[]
    code=(Path('apps/api/formats53.py')).read_bytes()
    for kind,spec in FORMATS.items():
        if kind=='SQL':continue
        for which in ('valid','invalid'):
            f=spec[which]
            res=run(PYTHON,f'python formats53.py {kind} {spec.get("encoding","utf-8")} < {f}',[f,'formats53.py'],extra={'formats53.py':code})
            expected=res['exit']==0 if which=='valid' else res['exit']!=0
            cases.append(dict(runtime='Formato '+kind,example=f,kind=which,step='validar',status='passou' if expected else 'falhou',
                              exit=res['exit'],duration=res['duration'],source=res['source'],cleaned=res['cleaned'],stdout=res['stdout'][-300:]))
    return cases


def limit_jobs():
    cases=[]
    tests={'tempo':('python -c "while True: pass"',lambda r:r['exit'] in (124,137) and r['duration']<LIMITS['seconds']+8),
           'disco':('python -c "open(\'/work/x\',\'wb\').write(b\'0\'*32*1024*1024)"',lambda r:r['exit']!=0 and 'No space' in r['stderr']),
           'processos':('python -c "import threading,time;[threading.Thread(target=time.sleep,args=(3,)).start() for _ in range(200)]"',lambda r:r['exit']!=0),
           'memória':('python -c "x=bytearray(512*1024*1024)"',lambda r:r['exit']!=0),
           'rede':('python -c "import urllib.request;urllib.request.urlopen(\'http://example.com\',timeout=2)"',lambda r:r['exit']!=0)}
    for name,(command,check) in tests.items():
        res=run(PYTHON,command,seconds=3 if name=='tempo' else LIMITS['seconds'])
        cases.append(dict(runtime='Limites',example=name,kind='limite',step='conter',status='passou' if check(res) and res['cleaned'] else 'falhou',
                          exit=res['exit'],duration=res['duration'],cleaned=res['cleaned'],stderr=res['stderr'][-200:]))
    return cases


def junit(cases):
    body=''
    for c in cases:
        name=f"{c['runtime']} {c.get('step','')} {c['example']} ({c['kind']})"
        inner=''
        if c['status']=='bloqueado':inner=f'<skipped message={quoteattr(c["detail"])}/>'
        elif c['status']!='passou':inner=f'<failure message={quoteattr("exit "+str(c.get("exit")))}>{escape(c.get("stderr","")[-200:])}</failure>'
        body+=f'<testcase classname="runtimes53" name={quoteattr(name)} time="{c.get("duration",0)}">{inner}</testcase>'
    fails=sum(c['status']=='falhou' for c in cases)
    return f'<testsuite name="runtimes53" tests="{len(cases)}" failures="{fails}">{body}</testsuite>'


def main():
    action=sys.argv[1] if len(sys.argv)>1 else 'check'
    checks,ok=isolation()
    print(json.dumps(dict(isolation=checks,allowed=ok),ensure_ascii=False))
    if action=='check':return 0 if ok else 1
    if not ok:
        print('Execução bloqueada: isolamento insuficiente');return 1
    only=sys.argv[2] if len(sys.argv)>2 else None
    cases,versions=[],{}
    for name,r in RUNTIMES.items():
        if only and name!=only:continue
        got,version=runtime_jobs(name,r,'Aurora')
        cases+=got
        versions[name]=dict(reference=r['reference'],image=r['image'],installed=version is not None,
                            version=(version['stdout'] or version['stderr']).strip()[:80] if version else None,
                            note=r.get('note',''),license=r['license'])
    if not only:cases+=format_jobs()+limit_jobs()
    sha=subprocess.run(['git','rev-parse','HEAD'],capture_output=True,text=True).stdout.strip()
    report=dict(sha=sha,artifact=PYTHON,environment='runner isolado',pipeline='runtimes53',isolation=checks,versions=versions,cases=cases,
                limits=LIMITS,runner=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),content=junit(cases),at=time.time())
    OUT.mkdir(parents=True,exist_ok=True)
    path=OUT/f'report-{int(time.time())}.json'
    path.write_text(json.dumps(report,ensure_ascii=False))
    counts={s:sum(c['status']==s for c in cases) for s in ('passou','falhou','bloqueado')}
    print(json.dumps(dict(report=str(path),counts=counts),ensure_ascii=False))
    return 0 if not counts['falhou'] else 1


if __name__=='__main__':
    sys.exit(main())
