"""Single-purpose Git transport. Fresh local bare repositories only."""
import json,os,re,subprocess,tempfile,time
from pathlib import Path

ROOT=Path('/Volumes/Dados/johnathansilvaresende/projetos/my/forgeia-lab')


def check(value):
    if not value:raise ValueError('Política local recusou a operação')


def prepare(code,project='Aurora'):
    check(Path.cwd().resolve()==ROOT and project in ('Aurora','Boreal') and re.fullmatch('D[0-9]{2,6}',code))
    base=ROOT/'.local'/'bare46'
    check(base.resolve()==base)
    base.mkdir(exist_ok=True)
    root=Path(tempfile.mkdtemp(dir=base,prefix=project+'-'))
    return dict(root=root,project=project,code=code,expires=time.monotonic()+120,
                destination=root/'origin.git',branch='tarefa/'+code)


def publish(scope,destination,branch,reviewed):
    root=scope['root']
    check(Path.cwd().resolve()==ROOT and root.resolve()==root and root.parent==ROOT/'.local/bare46')
    check(reviewed is True and time.monotonic()<scope['expires'])
    check(destination==root/'origin.git' and not destination.exists() and destination.resolve()==destination)
    check(branch=='tarefa/'+scope['code'] and re.fullmatch('tarefa/D[0-9]{2,6}',branch))
    check(scope['project'] in ('Aurora','Boreal') and root.name.startswith(scope['project']+'-'))
    work=root/'work'
    bot='forgeia-'+scope['project'].lower()
    env=dict(PATH='/usr/bin:/bin:/opt/homebrew/bin',HOME=str(root),GIT_CONFIG_NOSYSTEM='1',
             GIT_ALLOW_PROTOCOL='file',GIT_TERMINAL_PROMPT='0',GIT_AUTHOR_NAME='Autor local',
             GIT_AUTHOR_EMAIL='autor@example.invalid',GIT_COMMITTER_NAME=bot,GIT_COMMITTER_EMAIL=bot+'@example.invalid')
    def git(*args,cwd=root):
        return subprocess.run(['git',*args],cwd=cwd,env=env,capture_output=True,text=True,check=True,timeout=10).stdout.strip()
    git('init','--bare','--initial-branch=main',str(destination))
    git('config','receive.denyNonFastForwards','true',cwd=destination)
    git('config','receive.denyDeletes','true',cwd=destination)
    check(git('symbolic-ref','HEAD',cwd=destination)=='refs/heads/main' and branch!='main')
    git('init','--initial-branch='+branch,str(work))
    (work/'demanda.txt').write_text(scope['code']+'\n')
    git('add','demanda.txt',cwd=work)
    check(git('diff','--cached','--name-only',cwd=work)=='demanda.txt')
    git('commit','-m',scope['code']+' · evidência local',cwd=work)
    sha=git('rev-parse','HEAD',cwd=work)
    check(git('log','-1','--format=%an|%cn',cwd=work)=='Autor local|'+bot)
    check(time.monotonic()<scope['expires'] and destination.resolve()==destination)
    git('push',str(destination),'HEAD:refs/heads/'+branch,cwd=work)
    check(git('ls-remote','--heads',str(destination),cwd=work)==sha+'\trefs/heads/'+branch)
    result=dict(project=scope['project'],sha=sha,branch=branch,code=scope['code'],bot=bot,
                version=git('--version'),proposal=dict(head=branch,base='main',status='Pendente'))
    (root/'receipt.json').write_text(json.dumps(result))
    return result


if __name__=='__main__':
    import sys
    scope=prepare(sys.argv[1])
    for target,ref,review in [(ROOT,scope['branch'],True),(scope['destination'],'main',True),
                               (scope['destination'],scope['branch'],False)]:
        try:publish(scope,target,ref,review)
        except ValueError:pass
        else:raise AssertionError
    print('Destino alheio, branch protegida e falta de revisão recusados')
    print(json.dumps(publish(scope,scope['destination'],scope['branch'],True)))
    print(scope['root'].relative_to(ROOT))
