"""Create a private Compose project from the existing lab definition."""
import json
import os
from pathlib import Path
import re
import secrets
import subprocess
import sys
import alvo, zerar
from apps.api.environment32 import PORTS, networks, validate
from apps.api.sementes import base as exemplos

ACTIONS = ('prepare','validate','up','health','stop','portal','convite','recuperar','rotate-tls','ponte-ia','workers')
# Argumento a mais, desconhecido ou na ação errada é recusado: ninguém pode achar que uma opção valeu.
action, *options = sys.argv[1:] or ['']
if action not in ACTIONS or os.environ.get('FORGEIA_ENV') not in PORTS:
    sys.exit('Informe FORGEIA_ENV e prepare, validate, up, health, portal, convite, recuperar, rotate-tls, ponte-ia, workers ou stop')
wipe = action == 'up' and options == ['--zerar']
if options and not wipe and not (action == 'workers' and len(options) == 1 and re.fullmatch('[1-4]', options[0])) and not (action == 'recuperar' and len(options) == 1 and re.fullmatch('[A-Za-z0-9][A-Za-z0-9._-]*', options[0])):
    sys.exit('Opção não reconhecida: '+' '.join(options)+'. Só existe sh lab32 up --zerar')
if any(k for k in os.environ if (k.startswith('FORGEIA_') and k not in ('FORGEIA_ENV','FORGEIA_INSTANCIA')) or k == 'DEBUG'):
    sys.exit('Configuração ambígua')
place = alvo.resolve()
name, folder, project, root = place.env, place.folder, place.project, alvo.SHARE
if action != 'prepare' and not (folder/'target').is_file():
    sys.exit('Perfil não preparado. Execute sh lab32 prepare uma vez para '+name)
os.umask(0o077)
if action == 'workers':
    # Quantos executores a fila tem. Cada um usa memória própria; a soma dos trabalhos continua nas vagas da tela.
    if options:(folder/'workers').write_text(options[0])
    print('Executores:',(folder/'workers').read_text() if (folder/'workers').is_file() else '1',*(['· vale na próxima vez que o ambiente subir'] if options else []))
    sys.exit(0)
def issue_tls(dest):
    subprocess.run(['openssl','req','-x509','-newkey','ec','-pkeyopt','ec_paramgen_curve:P-256',
                    '-noenc','-days','7','-subj','/CN=127.0.0.1','-addext','subjectAltName=IP:127.0.0.1',
                    '-keyout',str(dest/'tls_key'),'-out',str(dest/'tls_cert')],check=True)
    for key in ('tls_key','tls_cert'):
        (dest/key).chmod(0o444)

if action == 'prepare':
    if place.instance:
        if (folder/'target').exists():sys.exit('Instância já preparada')
    else:folder.mkdir(exist_ok=False)
    # A chave mestra deriva a de cada fábrica criada. Só as de exemplo, na simulação, têm arquivo próprio.
    for key in ('app','admin','factory_master')+(tuple('library_'+f for f in exemplos.FACTORIES) if name=='simulation' else ()):
        data = secrets.token_bytes(32)
        path = folder/key
        path.write_bytes(data if key.startswith(('library','factory')) else data.hex().encode())
        # The parent directory is private. Non-root container users need read access.
        path.chmod(0o444)
    if name != 'simulation':
        issue_tls(folder)
    zerar.mark(place)
    sys.exit(0)

if action in ('up','health','portal','convite','recuperar','ponte-ia'):
    zerar.gate(place, wipe)
if action in ('convite','recuperar'):
    import entrada
    entrada.invite(place) if action == 'convite' else entrada.recover(place, options)
    sys.exit(0)
if wipe:
    zerar.erase(place)
env = dict(FORGEIA_ENV=name, FORGEIA_PORT=str(place.port), FORGEIA_ENSAIO='ciclo',
           FORGEIA_NETWORK='internal', FORGEIA_TARGET=(folder/'target').read_text(),
           FORGEIA_SIMULATION='local' if name == 'simulation' else '')
if place.instance:
    env['FORGEIA_INSTANCIA'] = place.instance
validate(env)
# A máquina virtual não enxerga a memória do Mac. Serve para avisar se um modelo local cabe.
if sys.platform=='darwin':
    seen = subprocess.run(['sysctl','-n','hw.memsize'],capture_output=True,text=True).stdout.strip()
    if seen.isdecimal():
        env['FORGEIA_MAC_MEMORIA'] = seen
tls_folder=folder
pointer=folder/'certificate'
if pointer.exists():
    version=pointer.read_text()
    if not re.fullmatch('tls-[0-9a-f]{16}', version):
        sys.exit('Versão TLS inválida')
    tls_folder=folder/version
if action=='rotate-tls':
    if name=='simulation':
        sys.exit('TLS não habilitado na simulação')
    dest=folder/('tls-'+secrets.token_hex(8))
    dest.mkdir()
    issue_tls(dest)
    pending=folder/(dest.name+'.next')
    pending.write_text(dest.name)
    pending.replace(pointer)
    print('Certificado preparado. Execute up e confirme readiness.')
    sys.exit(0)
if action == 'ponte-ia':
    if name == 'simulation':
        sys.exit('A simulação não oferece a ponte pessoal. Use a homologação.')
    import ponte_ia
    ponte_ia.servir(project)
    sys.exit(0)
if action == 'portal':
    import ponte
    ponte.serve(project+'-web-1',place.port)

base = ['docker','compose','--env-file','/dev/null','-p',project]
config = json.loads(subprocess.check_output(base+['-f','compose.yaml','config','--format','json']))
config['networks'] = {'default': {'internal':True,'ipam':{'config':[{'subnet':place.subnet}]}}}
config['volumes'] = {'pgdata':{}}
services = config['services']
services['db']['volumes'][1]['source'] = str(folder/'init.sql')
if action=='up' and not (folder/'factory_master').exists():
    # Perfil preparado antes das fábricas cadastradas: a chave nasce uma única vez e nunca é trocada aqui.
    with (folder/'factory_master').open('xb') as f:f.write(secrets.token_bytes(32))
    (folder/'factory_master').chmod(0o444)
libraries = [p.name for p in sorted(folder.glob('library_*'))]
for key in ['admin','app',*libraries]+(['factory_master'] if (folder/'factory_master').exists() else []):
    path = folder/key
    if path.is_symlink() or path.stat().st_size != (32 if key.startswith(('library','factory')) else 64):
        sys.exit('Chave inválida')
    config['secrets'][key] = {'file':str(path)}
services['api']['secrets'] = ['app',*libraries]+(['factory_master'] if 'factory_master' in config['secrets'] else [])
# Exemplo só entra na simulação. Os outros perfis recebem a estrutura e a projeção do que já existe neles.
services['migrate']['command'] = ['sh','-ec','alembic upgrade head'+(' && python fixtures.py' if name=='simulation' else '')+' && python backfill.py']
if action=='up':
    (folder/'recovery').mkdir(exist_ok=True)
    (folder/'recovery').chmod(0o755)
services['api']['volumes']=[str(folder/'recovery')+':/srv/recovery:ro']
if action=='up' and not (folder/'export_key').exists():
    subprocess.run(['openssl','genpkey','-algorithm','EC','-pkeyopt','ec_paramgen_curve:P-256',
                    '-out',str(folder/'export_key')],check=True)
    (folder/'export_key').chmod(0o444)
    subprocess.run(['openssl','pkey','-in',str(folder/'export_key'),'-pubout','-out',str(folder/'export_pub')],check=True)
# Antes do primeiro up o par ainda não existe, e validate não grava nada.
if (folder/'export_pub').exists(): (folder/'export_pub').chmod(0o444)
if name!='production':
    config['secrets']['export_key']={'file':str(folder/'export_key')}
    services['api']['secrets'].append('export_key')
services['api']['labels']={'forgeia.export':'1'}
for source in [name] if place.instance else PORTS:
    public=(folder if place.instance else root/source)/'export_pub'
    if public.is_file():
        key='trust_'+source
        config['secrets'][key]={'file':str(public)}
        services['api']['secrets'].append(key)
if name != 'simulation':
    services['web']['labels']={'forgeia.tls.version':tls_folder.name}
    services['web']['secrets']=['tls_key','tls_cert']
    for key in services['web']['secrets']:
        config['secrets'][key]={'file':str(tls_folder/key)}
    services['web']['healthcheck']['test']=['CMD','node','-e',
        "require('https').get('https://127.0.0.1:4173/api/readiness',{ca:require('fs').readFileSync('/run/secrets/tls_cert')},r=>process.exit(r.statusCode===200?0:1))"]
services['api']['command']=['uvicorn','main:app','--host','0.0.0.0','--port','8000',
                            '--no-access-log','--timeout-graceful-shutdown','15']
for service, spec in services.items():
    spec.update(mem_limit='384m',cpus=0.75,pids_limit=96,stop_grace_period='30s',
                security_opt=['no-new-privileges:true'],cap_drop=['ALL'])
    spec['pull_policy'] = 'never'
    receita = root/{'web':'web.id','db':'db.id'}.get(service,'python.id')
    image = receita.read_text().strip() if receita.is_file() else ''
    if not re.fullmatch('sha256:[a-f0-9]{64}', image):
        sys.exit('Falta construir a imagem '+receita.name+'. Rode uma vez, com internet: sh lab32 build --rede')
    spec['image'] = image
    if service != 'db':spec['environment'] = env
# Conferir senha é pesado de propósito. Com menos de um processador, seis pessoas entrando juntas deixavam a API cinco segundos parada à espera da própria cota.
services['api']['cpus']=1.5
services['api']['environment']={**services['api']['environment'],'MALLOC_ARENA_MAX':'2'}
if name == 'simulation':
    # Os testes de serviço rodam dentro deste contêiner; 384 MB esgotavam com três suítes simultâneas.
    services['api']['mem_limit']='768m'
import servicos122
servicos122.configure(config,name,project,root,action)
servicos122.studio(config)
servicos122.outbound(config,name,folder,place,action)
# Servidor MCP local: sem rede, sem banco e sem segredo. Na simulação também faz os exercícios de mídia, que pedem mais memória.
config['volumes']['mcp60'] = {}
services['mcp60'] = dict(image=services['api']['image'], command=['python','-B','bridge60.py'],
    network_mode='none', read_only=True, tmpfs=['/tmp:rw,noexec,nosuid,size=16m'],
    volumes=['mcp60:/channel'], cap_drop=['ALL'], security_opt=['no-new-privileges:true'],
    mem_limit='384m' if name=='simulation' else '256m', cpus=0.75, pids_limit=32, pull_policy='never',
    healthcheck=dict(test=['CMD','python','-c','from pathlib import Path; assert Path("/channel/mcp.sock").is_socket()'], interval='5s'))
for key in ('api','worker'):services[key]['volumes']=[*services[key].get('volumes',[]),'mcp60:/channel:ro']
if name=='simulation':services['api']['depends_on']['mcp60'] = {'condition':'service_healthy'}
import data48
data48.configure(config,folder,name,action)
import data52
data52.configure(config,folder,name,action)
executores = (folder/'workers').read_text() if (folder/'workers').is_file() else '1'
if not re.fullmatch('[1-4]', executores):sys.exit('Quantidade de executores inválida: use de 1 a 4')
services['worker']['deploy'] = {'replicas':int(executores)}
services['web']['ports'] = [f'127.0.0.1:{place.port}:4173']
# Processo que cai por erro ou falta de memória volta sozinho. Parada pedida por uma pessoa continua parada.
for service, spec in services.items():
    if service != 'migrate':
        spec['restart'] = 'on-failure:10'
    if 'healthcheck' in spec:
        # Ao subir, confere a cada 2 s para liberar logo. Depois de pronto, a cada 15 s: cada conferência abre um programa, e a cada 2 s os ambientes parados ocupavam perto de metade da máquina virtual.
        spec['healthcheck'].update(interval='15s',retries=3,start_period='120s',start_interval='2s')
if place.instance:
    # O rótulo é o que autoriza a remoção: só sai o que este comando criou.
    mark = {'forgeia.instancia':place.instance}
    for group in (services,config['volumes'],config['networks']):
        for spec in group.values():
            spec.setdefault('labels',{}).update(mark)
networks(config, name)
args = {'validate':['config','-q'],'up':['up','-d','--wait','--wait-timeout','120'],
        'health':['ps'],'stop':['stop']}[action]
done = subprocess.run(base+['-f','-']+args, input=json.dumps(config).encode())
if wipe:
    zerar.finish(place, done.returncode)
sys.exit(done.returncode)
