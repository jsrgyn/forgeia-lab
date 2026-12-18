"""Offline deterministic code broker. Never accepts shell commands or arbitrary diffs."""
from pathlib import Path
import subprocess,sys,json,os
sys.path.insert(0,str(Path.cwd()/'fixtures'))
sys.path.insert(0,str(Path.cwd()/'tests'))
from ciclo import Client
import fluxo as f
import isolado

PROGRAM="""
import os,sys,json,time
if os.getuid()!=10001 or os.listdir('/sys/class/net')!=['lo'] or os.path.exists('/var/run/docker.sock') or os.path.exists('/run/secrets') or not os.statvfs('/').f_flag&os.ST_RDONLY:
    sys.exit(77)
if sys.argv[1]=='timeout':
    time.sleep(3)
spec=json.load(sys.stdin)
if set(spec)!={'file','base','patch'} or spec['file']!='help_config.py':
    sys.exit(76)
from pathlib import Path
target=Path('/work/help_config.py')
target.write_text(spec['base'])
target.write_text(spec['patch'])
print(json.dumps({'file':target.name,'text':target.read_text()}))
"""


def sandbox(path,timeout=False):
    f.check(path=='help_config.py','Arquivo protegido ou fora do escopo')
    request=dict(file=path,base=f.BASE[path],patch=f.EXAMPLES[path])
    cmd=['docker','run','--pull=never','--rm','-i','--read-only','--network=none','--cap-drop=ALL',
         '--security-opt=no-new-privileges','--cpus=0.5','--pids-limit=24','--memory=96m','--memory-swap=96m',
         '--user=10001:10001','--tmpfs=/work:rw,noexec,nosuid,nodev,size=2m,mode=1777',
         isolado.IMAGE,'timeout','-k','1s','1s' if timeout else '10s','python','-IB','-c',PROGRAM,'timeout' if timeout else 'patch']
    result=subprocess.run(cmd,input=json.dumps(request),capture_output=True,text=True,timeout=20)
    if result.returncode==124:
        raise TimeoutError('Limite atingido')
    f.check(result.returncode==0,'Isolamento não comprovado')
    response=json.loads(result.stdout)
    f.check(response==dict(file=path,text=request['patch']),'Proposta não permitida')
    return response


def propose(root,profile):
    events=f.events_at(root)
    f.check(events and events[-1]['acao']=='aprovar' and events[-1]['pessoa']=='Rui','Plano sem aprovação')
    event=events[-1]
    f.check(event['codigo']=='D01' and event['fontes']==f.PIN,'Contexto inválido')
    repo=root/'clientes'
    f.check(f.git(repo,'rev-parse','homologacao')==event['base'] and not f.git(repo,'remote'),'Base inválida')
    patch=sandbox('help_config.py')
    files=f.snapshot(repo,event['base'])
    files[patch['file']]=patch['text']
    f.check(files=={**f.BASE,'help_config.py':f.EXAMPLES['help_config.py']},'Árvore não permitida')
    qa=isolado.executar('D01',files)
    f.check(qa['aprovado'],'QA recusou')
    who=profile['git']['author']
    f.check(who.startswith('João <') and who.endswith('@example.invalid>'),'Identidade inválida')
    os.environ.update(GIT_AUTHOR_NAME='João',GIT_AUTHOR_EMAIL=who.split('<')[1][:-1])
    pr=f.step(root,'D01','programar','Lia','Proposta simulada de João')
    f.check(f.snapshot(repo,pr['sha'])==files and f.git(repo,'show','-s','--format=%an <%ae>',pr['sha'])==who,'Autoria divergente')
    f.check(f.git(repo,'rev-parse','master')==event['base']==f.git(repo,'rev-parse','homologacao'),'Integração indevida')
    folder=root/'D01-v1'
    f.write(folder/'preflight.txt',qa['relatorio'])
    return dict(run=root.name,base=event['base'],sha=pr['sha'],plan=event['plano'],agent=profile['id'],
                author=who,owner=profile['human'],model=profile['model'],diff=(folder/'PR.patch').read_text(),
                tests=qa['relatorio'],digest=pr['patch'])


def main():
    f.check(sys.argv[1:]==['ensaio'],'Somente ensaio sintético')
    client=Client('Lia','Programação')
    profile=client.read()['profile']
    f.check(profile and profile['model'],'Perfil de código ausente')
    for path in ('../clientes.py','casos.py','fixtures/qa/casos.py'):
        try:
            sandbox(path)
        except ValueError:
            print('Recusado',path)
        else:
            raise AssertionError(path)
    try:
        sandbox('help_config.py',True)
    except TimeoutError:
        print('Timeout 124 OK')
    else:
        raise AssertionError('Timeout esperado')
    root=f.RUNS/f.init()
    f.step(root,'D01','autorizar','Ana','Ensaio de autorização fictícia')
    plan=f.step(root,'D01','planejar','Lia','Comparar alternativas')
    try:
        propose(root,profile)
    except ValueError as e:
        f.check(str(e)=='Plano sem aprovação','Negativa inesperada')
        print(e)
    else:
        raise AssertionError('Aprovação ausente')
    f.step(root,'D01','aprovar','Rui',plan['plano']+' Decisão da fixture isolada')
    f.check(client.read()['profile']==profile,'Cadastro alterado')
    result=propose(root,profile)
    client.do('report',**result)
    print('Proposta local',result['run'],result['sha'],'8 testes, sem merge')


if __name__=='__main__':
    main()
