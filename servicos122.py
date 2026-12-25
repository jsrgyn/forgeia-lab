"""Serviços à parte dos três ambientes: documentos (office66) e ferramentas técnicas (tools67).
Mesma imagem, sem rede, sem privilégio, com limite próprio. Fora da simulação são opcionais: se faltar a imagem ou a memória,
o ambiente sobe sem eles e a tela do módulo diz o que falta."""
import re,subprocess,sys
import alvo

# need: quanto o serviço precisa livre para subir sem apertar os outros, medido com a carga dos testes.
SIDES={
    'office66':dict(label='documentos',id='office.id',path='/office',mode='/tmp:rw,noexec,nosuid,size=128m',pids=96,limit='512m',need=300,prepare='sh prepare66'),
    # Chromium e Node somam centenas de threads (contadas no pids_limit); 512 ainda contém fork bomb.
    'tools67':dict(label='ferramentas técnicas',id='tools.id',path='/tools',mode='/tmp:rw,nosuid,size=128m',pids=512,limit='1024m',need=300,prepare='sh prepare67'),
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
        if not optional:services['api']['depends_on'][key]={'condition':'service_healthy'}
