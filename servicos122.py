"""Serviços à parte: documentos (office66), ferramentas técnicas (tools67) e saída de rede (saida).
Os dois primeiros são iguais nos três ambientes, sem rede, sem privilégio e com limite próprio. Fora da simulação são opcionais: se faltar
a imagem ou a memória, o ambiente sobe sem eles e a tela do módulo diz o que falta. A saída só existe em homologação e produção."""
import re,secrets,subprocess,sys
import alvo

# need: quanto o serviço precisa livre para subir sem apertar os outros, medido com a carga dos testes.
SIDES={
    'office66':dict(label='documentos',id='office.id',path='/office',mode='/tmp:rw,noexec,nosuid,size=128m',pids=96,limit='512m',need=300,prepare='sh prepare66'),
    # Chromium e Node somam centenas de threads (contadas no pids_limit); 512 ainda contém fork bomb.
    'tools67':dict(label='ferramentas técnicas',id='tools.id',path='/tools',mode='/tmp:rw,nosuid,size=128m',pids=512,limit='1024m',need=300,prepare='sh prepare67'),
    # Mesma imagem, outro contêiner: um Chromium por vez para os agentes. Também sem rede; sai só pela passagem do serviço de saída.
    'navegador':dict(label='navegador dos agentes',id='tools.id',path='/navegador',mode='/tmp:rw,nosuid,size=192m',pids=512,limit='768m',need=450,prepare='sh prepare67',command=['/usr/bin/python3','-B','/srv/navegador.py']),
}
RESERVE=400


def free(project):
    """MiB livres na VM: total menos o uso atual de todos os contêineres e a reserva do sistema."""
    total=int(alvo.docker('info','--format','{{.MemTotal}}'))/2**20;used=0
    for line in (alvo.docker('stats','--no-stream','--format','{{.MemUsage}}') or '').splitlines():
        n,unit=re.match(r'([0-9.]+)([KMG]?i?B)',line).groups();used+=float(n)*{'B':2**-20,'KiB':2**-10,'MiB':1,'GiB':1024}[unit]
    return total-used-RESERVE


def configure(config,name,project,root,action):
    services=config['services'];left=None;optional=name!='simulation'
    for key,s in SIDES.items():
        path=root/s['id'];image=path.read_text().strip() if path.is_file() else ''
        volume=config['volumes'][key]={}
        # O canal é montado mesmo sem o serviço: assim ligá-lo depois não recria a API.
        services['api']['volumes'].append(f"{key}:{s['path']}:ro")
        # O executor também roda código de agente no contêiner isolado.
        if key in ('tools67','navegador'):services['worker']['volumes']=[*services['worker'].get('volumes',[]),f"{key}:{s['path']}:ro"]
        if not re.fullmatch('sha256:[a-f0-9]{64}',image):
            if not optional:sys.exit(f"Imagem de {s['label']} inválida")
            if action=='up':print(f"Serviço de {s['label']} fora do ar: imagem ausente. Rode {s['prepare']} e suba de novo.")
            continue
        if optional and action=='up' and not alvo.docker('ps','-q','--filter',f'name=^{project}-{key}-1$'):
            left=free(project) if left is None else left
            if left<s['need']:
                print(f"Serviço de {s['label']} fora do ar: precisa de {s['need']} MiB livres e há {max(0,int(left))}. O restante do ambiente sobe normalmente.");continue
            left-=s['need']
        services[key]=dict(image=image,init=True,network_mode='none',read_only=True,volumes=[f"{key}:{s['path']}"],
            tmpfs=[s['mode']],security_opt=['no-new-privileges:true'],cap_drop=['ALL'],
            pids_limit=s['pids'],mem_limit=s['limit'],cpus=1,pull_policy='never',stop_grace_period='3s',
            healthcheck=dict(test=['CMD','/usr/bin/python3','-c',f'from pathlib import Path; assert Path("{s["path"]}/service.sock").is_socket()'],interval='5s'))
        if s.get('command'):services[key]['command']=s['command']
        if not optional:services['api']['depends_on'][key]={'condition':'service_healthy'}


def studio(config):
    """Montagem de mídia, com a mesma imagem da API: sem rede, sem banco e sem segredo. Existe nos três ambientes."""
    services=config['services'];config['volumes']['montagem']={}
    for key in ('api','worker'):services[key]['volumes']=[*services[key].get('volumes',[]),'montagem:/montagem:ro']
    services['montagem']=dict(image=services['api']['image'],command=['python','-B','montagem.py'],user='10001:10001',init=True,network_mode='none',read_only=True,volumes=['montagem:/montagem'],
        tmpfs=['/tmp:rw,nosuid,noexec,size=160m'],security_opt=['no-new-privileges:true'],cap_drop=['ALL'],pids_limit=64,mem_limit='640m',cpus=1.5,pull_policy='never',stop_grace_period='3s',
        healthcheck=dict(test=['CMD','python','-c','import socket; s=socket.socket(socket.AF_UNIX); s.settimeout(2); s.connect("/montagem/service.sock"); s.sendall(b\'{"op":"estado"}\\n\'); assert b"true" in s.recv(400)'],interval='5s'))


def outbound(config,name,folder,place,action):
    """Único serviço com rede externa. A chave mestra do cofre é montada só nele; a de recibos, também em quem decide a saída."""
    if name=='simulation':return
    services=config['services']
    for key in ('saida_master','saida_recibo'):
        path=folder/key
        if action=='up' and not path.exists():
            # Nasce uma vez e fica fora da cópia de segurança. Trocar o arquivo invalida as credenciais guardadas.
            with path.open('xb') as f:f.write(secrets.token_bytes(32))
            path.chmod(0o444)
        if not path.exists():return
        if path.is_symlink() or path.stat().st_size!=32:sys.exit('Chave do serviço de saída inválida')
        config['secrets'][key]={'file':str(path)}
    config['volumes']['saida']={};config['volumes']['passagem']={}
    if 'navegador' in services:services['navegador']['volumes'].append('passagem:/passagem:ro')
    config['networks']['saida']={'driver':'bridge','ipam':{'config':[{'subnet':place.outside}]}}
    for key in ('api','worker'):
        services[key]['volumes']=[*services[key].get('volumes',[]),'saida:/saida:ro'];services[key]['secrets']=[*services[key]['secrets'],'saida_recibo']
    services['saida']=dict(image=services['api']['image'],command=['python','-B','saida.py'],user='10001:10001',init=True,read_only=True,
        environment=dict(FORGEIA_ENV=name,FORGEIA_NETWORK='saida'),secrets=['saida_master','saida_recibo'],networks=['saida'],
        volumes=['saida:/saida','passagem:/passagem'],tmpfs=['/tmp:rw,noexec,nosuid,size=16m'],security_opt=['no-new-privileges:true'],cap_drop=['ALL'],
        pids_limit=64,mem_limit='160m',cpus=0.75,pull_policy='never',stop_grace_period='5s',
        healthcheck=dict(test=['CMD','python','-c','import socket; s=socket.socket(socket.AF_UNIX); s.settimeout(2); s.connect("/saida/service.sock"); s.sendall(b\'{"op":"estado"}\\n\'); assert b"true" in s.recv(400)'],interval='5s'))
