"""Cria e remove instâncias descartáveis. Só remove o que tem o rótulo e a pasta que este comando criou."""
import json,os,re,secrets,shutil,socket,subprocess,sys
import alvo
from alvo import docker,SHARE,ROOT
from apps.api.environment32 import INSTANCE,INSTANCE_PORTS

HOME=SHARE/'instancias';LABEL='forgeia.instancia'
RECOVERY=[ROOT/'.local/recovery-keys',ROOT/'.local/recovery']


def names():return sorted(p.name for p in HOME.iterdir() if (p/'porta').is_file()) if HOME.is_dir() else []
def environ(name):
    clean={k:v for k,v in os.environ.items() if not k.startswith('FORGEIA_')}
    return dict(clean,FORGEIA_ENV=(HOME/name/'ambiente').read_text(),FORGEIA_INSTANCIA=name)
def run(name,program,*args):
    code=subprocess.run([sys.executable,'-B',program,*args],env=environ(name)).returncode
    if code:sys.exit(code)
def known(name):
    if name not in names():sys.exit('Instância inexistente. Use sh instancia listar')


def busy(port):
    """Outro programa já escuta aqui, como o portal de uma instância que foi removida."""
    with socket.socket() as probe:probe.settimeout(.5);return not probe.connect_ex(('127.0.0.1',port))


def create(env,name=None):
    name=name or 't'+secrets.token_hex(4)
    if env not in ('staging','production') or not re.fullmatch(INSTANCE,name) or name in ('simulation','staging','production'):
        sys.exit('Informe staging ou production e um nome de 4 a 16 letras minúsculas ou números')
    used={int((HOME/n/'porta').read_text()) for n in names()}
    port=next((p for p in INSTANCE_PORTS if p not in used and not busy(p)),None)
    if port is None or (HOME/name).exists() or docker('ps','-aq','--filter',f'label={LABEL}={name}') or docker('volume','ls','-q','--filter',f'label={LABEL}={name}'):
        sys.exit('Nome já usado ou sem porta livre')
    os.umask(0o077);(HOME/name).mkdir(parents=True)
    (HOME/name/'ambiente').write_text(env);(HOME/name/'porta').write_text(str(port))
    run(name,'profiles32.py','prepare');run(name,'recovery38.py','init');run(name,'profiles32.py','up')
    print(f'Instância {name} · {env} · porta {port}. Para abrir: sh instancia portal {name}. Para criar o dono: sh instancia convite {name}. Para remover: sh instancia remover {name}')


def remove(name):
    """Confere o rótulo de cada recurso antes de remover o primeiro."""
    known(name);project='forgeia121-'+name;found={}
    for kind,args in (('container',('ps','-aq')),('volume',('volume','ls','-q')),('network',('network','ls','-q'))):
        found[kind]=(docker(*args,'--filter',f'label={LABEL}={name}') or '').split()
        for key in found[kind]:
            data=json.loads(docker(kind,'inspect',key))[0];labels=(data['Config'] if kind=='container' else data)['Labels']
            title=data['Name'].lstrip('/')
            if labels.get(LABEL)!=name or not title.startswith((project+'-',project+'_','forgeia38-')):sys.exit(f'{title} não pertence a esta instância. Nada foi removido')
    if found['container']:docker('rm','-f',*found['container'])
    if found['volume']:docker('volume','rm',*found['volume'])
    if found['network']:docker('network','rm',*found['network'])
    for title in (t for t in found['volume'] if t.startswith('forgeia38-')):(ROOT/'.local/share'/title).unlink(missing_ok=True)
    for folder in [HOME/name]+[p/('instancia-'+name) for p in RECOVERY]:
        if folder.is_symlink():sys.exit('Pasta inválida')
        if folder.is_dir():shutil.rmtree(folder)
    print(f'Instância {name} removida: '+', '.join(f'{len(v)} {k}' for k,v in found.items()))


def main():
    alvo.exclusive();action,*args=sys.argv[1:] or ['']
    if action=='criar' and len(args) in (1,2):create(*args)
    elif action=='listar' and not args:
        for n in names():print(n,(HOME/n/'ambiente').read_text(),(HOME/n/'porta').read_text())
    elif action in ('subir','portal','convite','recuperar') and len(args)==1:known(args[0]);run(args[0],'profiles32.py','up' if action=='subir' else action)
    elif action=='workers' and len(args) in (1,2):known(args[0]);run(args[0],'profiles32.py','workers',*args[1:])
    elif action=='remover' and len(args)==1:remove(args[0])
    else:sys.exit('Uso: sh instancia criar staging|production [nome] | listar | subir NOME | portal NOME | convite NOME | recuperar NOME | workers NOME [1 a 4] | remover NOME')


if __name__=='__main__':main()
