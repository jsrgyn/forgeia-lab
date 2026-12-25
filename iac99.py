"""Operador local da etapa 99. Aplica somente plano autorizado, com proteção obrigatória e rótulos do laboratório."""
import json,os,re,subprocess,sys
from pathlib import Path
from efemero95 import docker
API='forgeia33-simulation-api-1';LAB='colima-forgeia-lab';LABEL={'forgeia.owner':'forgeia-lab','forgeia.step':'99'}
def portal(command,**a):
    p=subprocess.run(['docker','exec','-i',API,'python','-B','-c',f"import json,iac99\nfrom fastapi import HTTPException\ntry:r=dict(ok=iac99.host({command!r},factory={os.getenv('FORGEIA_FABRICA')!r},**json.loads({json.dumps(a)!r})))\nexcept HTTPException as e:r=dict(erro=e.detail)\nprint('R99'+json.dumps(r))"],capture_output=True,text=True,timeout=60)
    r=json.loads(p.stdout.split('R99')[-1]) if 'R99' in p.stdout else dict(erro=p.stderr[-400:])
    if 'erro' in r:sys.exit('Recusado: '+str(r['erro']))
    return r['ok']
def compose(stack,doc,*args,check=True):
    p=subprocess.run(['docker','compose','-p','forgeia99-'+stack,'-f','-',*args],input=json.dumps(doc),capture_output=True,text=True,timeout=90)
    if check and p.returncode:raise RuntimeError(p.stderr[-800:])
    return p.stdout+p.stderr
def harden(d,image):
    """As proteções são impostas aqui, qualquer que seja o plano."""
    d=json.loads(json.dumps(d));net={'fechada':dict(internal=True,labels=LABEL,ipam=dict(config=[dict(subnet='10.99.0.0/28')]))}
    for s in d['services'].values():s.update(image=image,read_only=True,cap_drop=['ALL'],security_opt=['no-new-privileges:true'],user='10001:10001',pull_policy='never',pids_limit=min(int(s.get('pids_limit',32)),32),tmpfs=['/tmp:size=8m,noexec,nosuid'],networks=['fechada'],labels=LABEL,restart='no');s.pop('ports',None)
    return dict(services=d['services'],networks=net,volumes={k:dict(labels=LABEL) for k in d['volumes']})
def rows(stack):return [json.loads(l) for l in docker('ps','-a','--filter','label=com.docker.compose.project=forgeia99-'+stack,'--filter','label=forgeia.step=99','--format','{{json .}}').splitlines()]
def drift(stack):
    st=portal('state',stack=stack) or sys.exit('Pilha sem estado registrado');want=(st['desired'] or {}).get('services',{});have={}
    for r in rows(stack):i=json.loads(docker('inspect',r['Names']))[0];have[i['Config']['Labels']['com.docker.compose.service']]=i
    out=[f'{n}: ausente ou parado' for n in want if n not in have or not have[n]['State']['Running']]+[f'{n}: não está no plano' for n in have if n not in want]
    for n in set(want)&set(have):
        if have[n]['HostConfig']['Memory']!=int(want[n]['mem_limit'][:-1])<<20:out.append(f"{n}: memória {have[n]['HostConfig']['Memory']>>20}m, plano {want[n]['mem_limit']}")
        if want[n].get('command') and have[n]['Config']['Cmd']!=want[n]['command']:out.append(f'{n}: comando diferente')
    return portal('drift',stack=stack,drift=out)
def main(a):
    # O destino efetivo é lido do motor, não do plano nem do argumento.
    target=docker('info','--format','{{.Name}}')
    if a[:1]==['validate']:
        subprocess.run([sys.executable,'-B','profiles32.py','validate'],check=True,env=dict(os.environ,FORGEIA_ENV=os.getenv('FORGEIA_ENV','simulation')),stdout=subprocess.DEVNULL);return 'Configuração real do laboratório válida'
    if target!=LAB:sys.exit('Motor diferente do laboratório')
    if a[:1]==['inventory']:
        out=[]
        for n in docker('ps','--filter','label=com.docker.compose.project=forgeia33-simulation','--format','{{.Names}}').splitlines():i=json.loads(docker('inspect',n))[0];h=i['HostConfig'];out.append(dict(id=n,type='serviço',name=n,cpu=h['NanoCpus']/1e9,memory_mb=h['Memory']>>20,disk_gb=0,image=i['Image'],deps=sorted(i['NetworkSettings']['Networks'])+sorted(m['Name'] for m in i['Mounts'] if m['Type']=='volume')))
        info=json.loads(docker('info','--format','{{json .}}'));out.append(dict(id=target,type='servidor',name=target,cpu=info['NCPU'],memory_mb=info['MemTotal']>>20,disk_gb=0,deps=[]));return f"{portal('inventory',items=out)} recursos observados"
    if len(a)!=2 or a[0] not in ('apply','drift','destroy') or not re.fullmatch('[a-z0-9-]{3,30}',a[1]):sys.exit('Use: validate | inventory | apply ID | drift PILHA | destroy PILHA')
    if a[0]=='drift':return drift(a[1]) or 'Sem desvio'
    if a[0]=='destroy':
        for r in rows(a[1]):docker('rm','-f',r['Names'])
        for k in ('network','volume'):
            for n in docker(k,'ls','-q','--filter','label=forgeia.step=99','--filter','label=com.docker.compose.project=forgeia99-'+a[1]).splitlines():docker(k,'rm',n)
        portal('destroyed',stack=a[1]);return 'Pilha descartável removida'
    p=portal('begin',id=a[1],destination=target);doc=harden(p['desired'],Path('.local/share/33/python.id').read_text().strip())
    try:compose(p['stack'],doc,'config','-q');log=compose(p['stack'],doc,'up','-d','--remove-orphans');ok=True
    except Exception as e:log,ok=str(e),False
    portal('end',id=p['id'],ok=ok,log=log);return 'Aplicado' if ok else sys.exit('Falhou: '+log[-400:])
if __name__=='__main__':print(main(sys.argv[1:]))
