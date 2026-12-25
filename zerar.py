"""`sh lab32 up --zerar`: troca a base da homologação por outra vazia. Quem decide e digita é a pessoa.
Ordem: conferir destino, mostrar o que será apagado, confirmação digitada, parar o portal, copiar, testar e restaurar a cópia,
conferir o destino de novo e só então apagar o volume de dados deste perfil."""
import json,os,secrets,subprocess,sys,time
from pathlib import Path
from uuid import NAMESPACE_URL,uuid5
import alvo
from alvo import docker
from apps.api.sementes import base as exemplos

WORDS='ZERAR HOMOLOGACAO'
AGENTS='Pessoas e agentes'


def mark(place):
    """Marcador novo do destino: a API só abre a base que tiver exatamente este valor."""
    target=place.env+'-'+secrets.token_hex(16)
    sql=Path('apps/api/init.sql').read_text()+f"""
CREATE SCHEMA forgeia_guard AUTHORIZATION postgres;
CREATE TABLE forgeia_guard.destination(target text PRIMARY KEY);
INSERT INTO forgeia_guard.destination VALUES ('{target}');
GRANT USAGE ON SCHEMA forgeia_guard TO app;
GRANT SELECT ON forgeia_guard.destination TO app;
"""
    for name,text in (('init.sql',sql),('target',target)):
        pending=place.folder/(name+'.novo');pending.write_text(text)
        if name=='init.sql':pending.chmod(0o444)
        pending.replace(place.folder/name)


def state(place):
    path=place.folder/'zerando.json'
    return json.loads(path.read_text()) if path.is_file() else None


def gate(place,reset):
    """Zeragem interrompida não vira base pronta: só repetir o comando a conclui."""
    if state(place) and not reset:
        sys.exit(f'A zeragem deste perfil não terminou e a base não está pronta. Repita: {place.command}sh lab32 up --zerar')


def sql(place,text):return docker('exec',place.project+'-db-1','psql','-XAtq','-v','ON_ERROR_STOP=1','-U','postgres','-d','lab','-c',text)


def volume(place):
    """O volume de dados deste perfil, conferido por nome e rótulos do Compose."""
    name=place.project+'_pgdata';raw=docker('volume','inspect',name,check=False)
    if raw is None:return None
    found=json.loads(raw)[0];labels=found.get('Labels') or {}
    if found['Name']!=name or labels.get('com.docker.compose.project')!=place.project or labels.get('com.docker.compose.volume')!='pgdata' \
            or (place.instance and labels.get('forgeia.instancia')!=place.instance):
        sys.exit('O volume não tem os rótulos deste perfil. Nada foi apagado')
    return found


def confirm_target(place):
    """Contêiner do projeto certo, usando este volume, com o marcador deste perfil."""
    db=place.project+'-db-1';raw=docker('inspect',db,check=False)
    if raw is None:sys.exit('O banco deste perfil não está criado. Suba antes com sh lab32 up. Nada foi apagado')
    found=json.loads(raw)[0]
    if found['Config']['Labels'].get('com.docker.compose.project')!=place.project or \
            [m.get('Name') for m in found['Mounts'] if m['Destination']=='/var/lib/postgresql/data']!=[place.project+'_pgdata']:
        sys.exit('O banco em execução não é o deste perfil. Nada foi apagado')
    if not found['State']['Running']:docker('start',db)
    for _ in range(60):
        if docker('exec',db,'pg_isready','-h','127.0.0.1','-U','postgres','-d','lab',check=False) is not None:break
        time.sleep(.5)
    else:sys.exit('O banco deste perfil não respondeu. Nada foi apagado')
    if sql(place,'SELECT target FROM forgeia_guard.destination')!=(place.folder/'target').read_text():
        sys.exit('O marcador do banco não é o deste perfil. Nada foi apagado')


def counts(place):
    """Só quantidades. Uma base antiga pode não ter o cadastro de pessoas da instância."""
    one=lambda text:int(sql(place,text) or 0)
    has=lambda table:sql(place,f"SELECT to_regclass('public.{table}') IS NOT NULL")=='t'
    if not has('projects'):return dict.fromkeys(('fábricas','usuários','agentes','demandas'),0)
    agents=set((sql(place,f"SELECT DISTINCT info->'item'->>'id' FROM admin_log WHERE area='{AGENTS}' AND info->'item'->>'id' IS NOT NULL") if has('admin_log') else '').splitlines())
    # Bases antigas com as fábricas de exemplo mostram quatro agentes que não têm evento próprio.
    for line in (sql(place,"SELECT project||'|'||org_id FROM lab_orgs") if has('lab_orgs') else '').splitlines():
        project,org=line.split('|')
        if project in exemplos.FACTORIES:agents|={str(uuid5(NAMESPACE_URL,org+n[0])) for n in exemplos.AGENTS}
    return {'fábricas':one('SELECT count(*) FROM projects'),
        'usuários':one('SELECT count(*) FROM people' if has('people') else 'SELECT count(DISTINCT person) FROM queue_members'),
        'agentes':len(agents),'demandas':one('SELECT count(*) FROM (SELECT DISTINCT project,code FROM demand_events) d')}


def recovery(place,*args):
    done=subprocess.run([sys.executable,'-B','recovery38.py',*args],capture_output=True,text=True,timeout=600,env=os.environ)
    if done.returncode:raise RuntimeError(done.stdout.strip()[-300:] or done.stderr.strip()[-300:])
    return done.stdout


def containers(place):
    return (docker('ps','-aq','--filter','label=com.docker.compose.project='+place.project) or '').split()


def erase(place):
    if place.env!='staging':
        sys.exit('--zerar só vale para a homologação. '+('A simulação guarda os exemplos' if place.env=='simulation' else 'A produção guarda dados reais')+' e nunca é apagada por este comando. Nada foi alterado')
    alvo.exclusive()
    before=state(place);current=volume(place)
    if before and (current is None or current['CreatedAt']!=before['volume'] or not containers(place)):
        # A tentativa anterior já copiou, testou e removeu os contêineres: nada pôde gravar depois. O que houver agora é resto dela.
        print('Continuando a zeragem interrompida. Cópia da base anterior: '+before['ref'],flush=True)
        rebuild(place,current);return
    if before:(place.folder/'zerando.json').unlink()
    if current is None:
        sys.exit('Este perfil ainda não tem base. Use sh lab32 up')
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        sys.exit('A confirmação precisa ser digitada em um terminal interativo. Nada foi apagado')
    confirm_target(place);found=counts(place)
    print(f"""
Ambiente: homologação{' · instância descartável '+place.instance if place.instance else ''} · https://127.0.0.1:{place.port}
Volume:   {current['Name']}
Serão apagados: {' · '.join(f'{n} {k}' for k,n in found.items())}, com todo o histórico.
Antes, o comando faz uma cópia e testa a restauração. Certificado, chaves e cópias permanecem.
""")
    try:typed=input(f'Para continuar, digite {WORDS}: ')
    except (EOFError,KeyboardInterrupt):typed=''
    if typed!=WORDS:sys.exit('Confirmação diferente. Nada foi apagado')
    # Nada pode gravar depois da cópia: só o banco continua no ar.
    db=place.project+'-db-1'
    running=[n for n in (docker('ps','--filter','label=com.docker.compose.project='+place.project,'--format','{{.Names}}') or '').split() if n!=db]
    if running:docker('stop',*running)
    try:
        print('Copiando e testando a restauração…',flush=True)
        ref=json.loads(recovery(place,'backup').strip().splitlines()[-1])['ref']
        recovery(place,'test',ref);kept=json.loads(recovery(place,'restore',ref).strip().splitlines()[-1])
        again=volume(place)
        if again is None or again['CreatedAt']!=current['CreatedAt']:raise RuntimeError('O volume mudou durante a cópia')
        confirm_target(place)
    except (RuntimeError,SystemExit,ValueError,KeyError,IndexError,subprocess.SubprocessError,KeyboardInterrupt) as error:
        if running:docker('start',*running)
        sys.exit(f'A cópia não pôde ser comprovada, então nada foi apagado. O portal voltou. Motivo: {error}')
    path=place.folder/'zerando.json'
    path.write_text(json.dumps(dict(ref=ref,volume=current['CreatedAt'],restored=kept['volume'],counts=found)))
    print(f'Cópia {ref} testada e restaurada em {kept["volume"]}.',flush=True)
    rebuild(place,current)


def rebuild(place,current):
    """Remove só os contêineres e o volume de dados deste perfil. Certificado, chaves e cópias ficam."""
    old=containers(place)
    if old:docker('rm','-f',*old)
    if current is not None:docker('volume','rm',current['Name'])
    sample=place.folder/'data48'
    # A base de ensaio trazia exemplos: sai de uso, sem ser apagada.
    if sample.exists():sample.rename(place.folder/f'data48.anterior-{int(time.time())}')
    mark(place)
    print('Base anterior apagada. Criando a nova…',flush=True)


def finish(place,code):
    """Só declara pronta uma base saudável e sem nenhum registro."""
    left=counts(place) if code==0 else None
    if code or any(left.values()):
        sys.exit(f'A base nova não ficou pronta. Repita: {place.command}sh lab32 up --zerar')
    done=state(place);(place.folder/'zerando.json').unlink()
    print(f"""
Homologação nova, sem nenhum registro: https://127.0.0.1:{place.port}
Para criar o dono: {place.command}sh lab32 convite
Cópia da base anterior: {done['ref']}
Para recuperar em destino isolado: {place.command}sh recovery38 restore {done['ref']}""")
