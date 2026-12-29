"""Destino dos comandos do host: um dos três perfis ou uma instância descartável, nunca os dois."""
import os,re,subprocess,sys
from pathlib import Path
from types import SimpleNamespace
from apps.api.environment32 import PORTS,INSTANCE,INSTANCE_PORTS

ROOT=Path('/Volumes/Dados/johnathansilvaresende/projetos/my/forgeia-lab')
SHARE=ROOT/'.local/share/33'


def docker(*args,data=None,check=True,timeout=180):
    done=subprocess.run(['docker',*args],input=data,capture_output=True,timeout=timeout)
    if check and done.returncode:raise RuntimeError('docker '+args[0]+': '+done.stderr.decode()[-400:].strip())
    return done.stdout.decode().strip() if done.returncode==0 else None


def exclusive():
    """O motor precisa ser o exclusivo do laboratório, conferido no destino efetivo e não só no nome do contexto."""
    if os.getenv('DOCKER_CONTEXT')!='colima-forgeia-lab' or docker('info','--format','{{.Name}}')!='colima-forgeia-lab':
        sys.exit('Motor de contêineres diferente do laboratório')


def resolve():
    if Path.cwd()!=ROOT:sys.exit('Execute na raiz do laboratório')
    env=os.getenv('FORGEIA_ENV');instance=os.getenv('FORGEIA_INSTANCIA')
    if env not in PORTS:sys.exit('Informe FORGEIA_ENV=simulation, staging ou production')
    if instance is None:
        return SimpleNamespace(env=env,instance='',key=env,project='forgeia33-'+env,folder=SHARE/env,port=PORTS[env],
            subnet=f'10.238.{PORTS[env]-4200}.0/24',outside=f'10.237.{PORTS[env]-4200}.0/28',command=f'FORGEIA_ENV={env} ')
    folder=SHARE/'instancias'/instance
    if not re.fullmatch(INSTANCE,instance) or env=='simulation':sys.exit('Instância descartável inválida')
    if not (folder/'porta').is_file() or (folder/'ambiente').read_text()!=env:sys.exit('Instância inexistente ou de outro ambiente. Use sh instancia listar')
    port=int((folder/'porta').read_text())
    if port not in INSTANCE_PORTS:sys.exit('Porta fora da faixa das instâncias')
    return SimpleNamespace(env=env,instance=instance,key='instancia-'+instance,project='forgeia121-'+instance,folder=folder,port=port,
        subnet=f'10.239.{port-INSTANCE_PORTS.start}.0/24',outside=f'10.236.{port-INSTANCE_PORTS.start}.0/28',command=f'FORGEIA_ENV={env} FORGEIA_INSTANCIA={instance} ')
