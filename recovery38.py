"""Offline PostgreSQL recovery console. Only the dedicated local lab is accepted."""
from pathlib import Path
import base64, hashlib, json, os, re, secrets, subprocess, sys, time
from datetime import datetime, timezone
import alvo

os.umask(0o077)
if os.getenv('DOCKER_CONTEXT')!='colima-forgeia-lab':
    sys.exit('Ambiente inválido')
place=alvo.resolve()
root=alvo.ROOT
env=place.env
project=place.project
db=project+'-db-1'
vault=root/'.local/recovery-keys'/place.key
store=root/'.local/recovery'/place.key
public=place.folder/'recovery'
for path in (vault,store,public):
    if path.is_symlink():sys.exit('Diretório inválido')
    path.mkdir(parents=True,exist_ok=True)
key=vault/'private.pem'
cert=vault/'public.pem'
# A mesma imagem que o ambiente usa: a cópia traz colunas da busca por significado.
pg=os.getenv('BANCO_IMAGEM') or 'postgres:17-alpine@sha256:69bacad2d537e24ac7f3e54cf875c3f0c2e8a985a40db3f63d27ab777748cd67'
tables='absences activity_notices admin_log affiliations agent_facts agent_nodes agent_turns alembic_version assignments channel_msgs conteudo107 credentials defects demand_events effects event_outbox factories file_blobs file_events file_requests files flow_events flow_points flow_runs flow_steps grants_lab heartbeat instance_log instance_settings invites item_homes jobs knowledge_vectors lab_orgs last_use ledger live_clock live_events login_failures login_tries members memory68 memory_reach modules nodes org_events people principals profiles projects queue_members rag81 recovery_codes scope_settings sector_events sector_legs sector_shares sector_works selection_flags sessions stewards team_events team_runs team_tasks vault_keys vault_secrets'.split()
def run(*args,data=None):
    return subprocess.run(args,input=data,capture_output=True,check=True,timeout=180).stdout

def docker(*args,data=None):return run('docker',*args,data=data)
def stamp():return datetime.now(timezone.utc).isoformat()
def sha(data):return hashlib.sha256(data).hexdigest()
def sql(container,statement):
    return docker('exec',container,'psql','-XAtq','-v','ON_ERROR_STOP=1','-U','postgres','-d','lab','-c',statement).decode().strip()
def validate_source():
    label=docker('inspect',db,'--format','{{index .Config.Labels "com.docker.compose.project"}}').decode().strip()
    if label!=project or sql(db,'select target from forgeia_guard.destination')!=(public.parent/'target').read_text():
        raise ValueError('Destino divergente')
    # Copiar antes de atualizar é o uso principal: o ambiente ainda tem o esquema anterior.
    found=sql(db,"select tablename from pg_tables where schemaname='public' order by 1").splitlines()
    if found not in known():raise ValueError('Revisar inventário antes do backup')
    return found


NEW38=('sector_events','sector_legs','sector_works')
NEW37=('channel_msgs',)
NEW34=('flow_events','flow_points','flow_runs','flow_steps')
NEW33=('knowledge_vectors','memory_reach')
NEW32=('team_events','team_runs','team_tasks')
NEW31=('agent_turns',)
NEW29=('vault_keys','vault_secrets')
NEW28=('item_homes','scope_settings','sector_shares')
NEW25=('agent_facts',)
NEW24=('file_blobs','file_events','file_requests','files')
NEW23=('activity_notices',)
NEW22=('absences',)
NEW21=('last_use','login_failures','stewards')
NEW20=('agent_nodes','profiles')
NEW19=('instance_settings','login_tries','recovery_codes','sessions')
NEW18=('credentials','instance_log','invites')
def known():
    """Esquema atual e os anteriores. As tabelas são aditivas por etapa: uma cópia antiga só pode faltar as que não existiam."""
    older=(NEW20,NEW20+NEW19,NEW20+NEW19+NEW18,*(NEW20+NEW19+NEW18+('people','factories')+old for old in ((),('conteudo107',),('conteudo107','rag81'),('conteudo107','rag81','memory68'))))
    return [[t for t in tables if t not in gone] for gone in ((),*(NEW38+g for g in ((),*(NEW37+h for h in ((),*(NEW34+i for i in ((),*(NEW33+j for j in ((),*(NEW32+k for k in ((),*(NEW31+u for u in ((),*(NEW29+v for v in ((),*(NEW28+w for w in ((),*(NEW25+z for z in ((),*(NEW24+y for y in ((),*(NEW23+x for x in ((),NEW22,NEW22+NEW21,*(NEW22+NEW21+x for x in older))))))))))))))))))))))))]


def report(state,**details):
    value=dict(state=state,time=stamp(),environment=env,**details)
    path=public/('status-'+secrets.token_hex(6)+'.tmp')
    path.write_text(json.dumps(value))
    path.chmod(0o444)
    os.replace(path,public/'status.json')
    print(json.dumps(value,ensure_ascii=False))


def inventory(container,snap=None,*,names=None):
    # Hash rows on the DB side. Only aggregate counts and digests leave the server.
    prefix="BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY; "
    if snap:prefix+="SET TRANSACTION SNAPSHOT '"+snap+"';"
    parts=[]
    for name in (tables if names is None else names):
        parts.append(f"""select '{name}',count(*),encode(sha256(convert_to(coalesce(string_agg(h,'' order by h),''),'UTF8')),'hex')
            from (select encode(sha256(convert_to(to_jsonb(t)::text,'UTF8')),'hex') h from public.{name} t) as rows""")
    parts.append("""select 'policies',count(*),encode(sha256(convert_to(string_agg(to_jsonb(p)::text,'' order by tablename,policyname),'UTF8')),'hex')
        from pg_policies p where schemaname='public'""")
    rows=sql(container,prefix+' UNION ALL '.join(parts)+'; COMMIT;')
    return {k:[int(n),h] for k,n,h in (row.split('|') for row in rows.splitlines())}


def init():
    if key.exists() or cert.exists():sys.exit('Material já provisionado')
    run('openssl','req','-x509','-newkey','rsa:3072','-noenc','-days','365','-subj','/CN=forgeia-lab-recovery',
        '-keyout',key,'-out',cert)
    print('Material local separado do backup')


def decrypt(raw,private=key):
    if not private.is_file():raise ValueError('Chave indisponível')
    value=run('openssl','cms','-decrypt','-binary','-inform','DER','-recip',cert,'-inkey',private,data=raw)
    obj=json.loads(value)
    dump=base64.b64decode(obj.pop('dump'),validate=True)
    if obj['env']!=env or obj['hash']!=sha(dump):raise ValueError('Conteúdo inválido')
    return obj,dump


def backup():
    names=validate_source()
    started=time.monotonic()
    at=time.time()
    ref=str(time.time_ns())
    command=['docker','exec','-i',db,'psql','-XAtq','-v','ON_ERROR_STOP=1','-U','postgres','-d','lab']
    with subprocess.Popen(command,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as process:
        try:
            process.stdin.write("BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY; SELECT pg_export_snapshot();\n")
            process.stdin.flush()
            snapshot=process.stdout.readline().strip()
            if not re.fullmatch('[0-9A-F-]+',snapshot):raise ValueError('Snapshot indisponível')
            before=inventory(db,snapshot,names=names)
            dump=docker('exec',db,'pg_dump','-U','postgres','-Fc','--snapshot='+snapshot,'-n','public','lab')
        finally:
            process.stdin.write('ROLLBACK;\n\\q\n')
            process.stdin.flush()
    payload=json.dumps(dict(env=env,at=at,inventory=before,hash=sha(dump),dump=base64.b64encode(dump).decode())).encode()
    encrypted=run('openssl','cms','-encrypt','-binary','-outform','DER','-aes-256-gcm',cert,data=payload)
    if decrypt(encrypted)[1]!=dump:raise ValueError('Verificação divergente')
    path=store/(ref+'.cms')
    with path.open('xb') as f:
        f.write(encrypted);f.flush();os.fsync(f.fileno())
    # External signature authenticates the encrypted file before processing any SQL.
    with (store/(ref+'.sig')).open('xb') as signature:
        signature.write(run('openssl','dgst','-sha256','-sign',key,data=encrypted))
    verified(ref)
    report('Backup verificado',ref=ref,seconds=round(time.monotonic()-started,3),tables=len(names))
    return ref


def verified(ref):
    if not re.fullmatch('[0-9]{19}',ref):raise ValueError('Referência inválida')
    data=(store/(ref+'.cms')).read_bytes()
    pub=run('openssl','x509','-in',cert,'-pubkey','-noout')
    import tempfile
    with tempfile.NamedTemporaryFile() as f:
        f.write(pub);f.flush()
        run('openssl','dgst','-sha256','-verify',f.name,'-signature',store/(ref+'.sig'),data=data)
    return decrypt(data)


def restore(ref,sanitize=False):
    start=time.monotonic()
    meta,dump=verified(ref)
    age=round(time.time()-meta['at'],3)
    name='forgeia38-'+secrets.token_hex(6)
    pw=root/'.local/share'/name
    with pw.open('xb') as f:f.write(secrets.token_hex(32).encode())
    pw.chmod(0o444)
    if docker('volume','ls','-q','--filter','name=^'+name+'$').strip():raise ValueError('Destino ocupado')
    # Na instância descartável, o ensaio de restauração leva o rótulo dela e sai junto na remoção.
    owned=['--label','forgeia.instancia='+place.instance] if place.instance else []
    docker('volume','create',*owned,name)
    docker('run','-d','--pull','never','--name',name,*owned,'--network','none','--user','postgres','--cap-drop','ALL',
           '--security-opt','no-new-privileges','--memory','384m','--cpus','0.75','--pids-limit','96',
           '-v',name+':/var/lib/postgresql/data','-v',str(pw)+':/run/secrets/new:ro',
           '-e','POSTGRES_PASSWORD_FILE=/run/secrets/new','-e','POSTGRES_DB=lab',pg)
    try:
        for _ in range(60):
            try:
                docker('exec',name,'pg_isready','-h','127.0.0.1','-U','postgres','-d','lab')
                break
            except subprocess.CalledProcessError:time.sleep(.5)
        if sql(name,"select count(*) from pg_tables where schemaname='public'")!='0':
            raise ValueError('Banco não vazio')
        sql(name,'CREATE ROLE app NOLOGIN; ALTER SCHEMA public OWNER TO app;')
        # A cópia leva as tabelas, não a extensão. Cópia de antes dela restaura do mesmo jeito.
        sql(name,"DO $$ BEGIN IF EXISTS(SELECT 1 FROM pg_available_extensions WHERE name='vector') THEN CREATE EXTENSION vector; END IF; END $$")
        opts=['--single-transaction','--exit-on-error']
        if sanitize and env!='simulation':raise ValueError('Sanitização limitada ao conjunto fictício')
        listing=docker('exec','-i',name,'pg_restore','-l',data=dump)
        clean=b'\n'.join(x for x in listing.splitlines() if b' SCHEMA - public ' not in x and
                         not (sanitize and b'TABLE DATA public principals ' in x))+b'\n'
        docker('exec','-i',name,'sh','-ec','cat >/tmp/restore.list',data=clean)
        opts+=['-L','/tmp/restore.list']
        docker('exec','-i',name,'pg_restore','-U','postgres','-d','lab',*opts,data=dump)
        expected=meta['inventory']
        # Older snapshots predate the dedicated memory table. Only accept the
        # previous inventory when both manifest and restored schema agree.
        restored=sql(name,"select tablename from pg_tables where schemaname='public' order by 1").splitlines()
        if restored not in known() or set(expected)!=set(restored)|{'policies'}:
            raise ValueError('Inventário de restauração divergente')
        actual=inventory(name,names=restored)
        if sanitize:
            if actual['principals'][0]:raise ValueError('Contas importadas')
            expected.pop('principals');actual.pop('principals')
        if expected!=actual:
            print('Divergência em',sorted(k for k in expected if expected[k]!=actual.get(k)))
            raise ValueError('Restauração divergente')
        if sql(name,"select count(*) from pg_roles where rolname='app' and not rolcanlogin and not rolbypassrls")!='1':
            raise ValueError('Identidade insegura')
        report('Cópia sanitizada' if sanitize else 'Restauração verificada',ref=ref,volume=name,
               comparisons=len(actual),seconds=round(time.monotonic()-start,3),snapshotAge=age,
               effects=actual['effects'][0],outbox=actual['event_outbox'][0],dispatch=False)
    finally:
        docker('stop',name)


def tests(ref):
    verified(ref)
    data=(store/(ref+'.cms')).read_bytes()
    for sample,k in [(data[:len(data)//2],key),(data,vault/'unavailable')]:
        try:decrypt(sample,k)
        except (ValueError,subprocess.CalledProcessError):continue
        raise AssertionError('Controle negativo falhou')
    print('Arquivo truncado e chave indisponível recusados')


def main():
    action=sys.argv[1]
    if action=='init':init()
    elif action=='backup':backup()
    elif action in ('restore','sanitize'):restore(sys.argv[2],action=='sanitize')
    elif action=='test':tests(sys.argv[2])
    elif action=='list':
        for p in sorted(store.glob('*.cms')):
            print(p.stem,'revisar retenção' if time.time()-p.stat().st_mtime>30*86400 else 'reter')
    elif action=='schedule':
        while True:
            backup()
            time.sleep(3600)
    else:sys.exit('Use init, backup, restore, sanitize, test, list ou schedule')


if __name__=='__main__':
    try:main()
    except Exception as exc:
        report('Falha de recuperação',category=type(exc).__name__)
        if isinstance(exc,subprocess.CalledProcessError):
            print('Comando',exc.cmd[0], 'saída',exc.returncode)
        sys.exit(1)
