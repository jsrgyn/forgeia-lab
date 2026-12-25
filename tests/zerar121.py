"""Etapa 121 · subir mantendo, recusas, zerar, retomada e recuperação. Só age em instância descartável já povoada por vazio121.py.
Nunca chama --zerar na homologação do usuário. Uso: . ./engine.sh; python3 -B tests/zerar121.py <instância>"""
import json,os,pty,select,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];name=sys.argv[1];project='forgeia121-'+name;folder=ROOT/'.local/share/33/instancias'/name
def docker(*a,check=True):
    r=subprocess.run(['docker',*a],capture_output=True,text=True,timeout=60);assert not check or not r.returncode,r.stderr
    return r.stdout.strip()
assert docker('inspect',project+'-db-1','--format','{{index .Config.Labels "forgeia.instancia"}}')==name and (folder/'ambiente').read_text()=='staging'
base={k:v for k,v in os.environ.items() if not k.startswith('FORGEIA_')}
own=dict(base,FORGEIA_ENV='staging',FORGEIA_INSTANCIA=name)
def plain(env,*args):
    r=subprocess.run(['sh','lab32',*args],env=env,stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=170,cwd=ROOT);return r.returncode,r.stdout+r.stderr
def typed(env,answer,*args):
    """Terminal de verdade (pty): digita a resposta quando o comando pergunta."""
    pid,fd=pty.fork()
    if not pid:os.chdir(ROOT);os.execvpe('sh',['sh','lab32',*args],env)
    out='';sent=False;end=time.time()+170
    while time.time()<end:
        if select.select([fd],[],[],1)[0]:
            try:part=os.read(fd,65536).decode(errors='replace')
            except OSError:break
            if not part:break
            out+=part
        if not sent and 'digite ZERAR HOMOLOGACAO:' in out:os.write(fd,(answer+'\n').encode());sent=True
    return os.waitstatus_to_exitcode(os.waitpid(pid,0)[1]),out
def sql(p,t):return docker('exec',p+'-db-1','psql','-XAtq','-U','postgres','-d','lab','-c',t)
def print_of(p):
    """Impressão da base: volume, marcador e resumo de cada tabela que não muda sozinha."""
    names=sql(p,"select string_agg(tablename,' ' order by 1) from pg_tables where schemaname='public' and tablename not in ('heartbeat','live_clock','live_events','event_outbox')").split()
    q=' union all '.join(f"select '{n}',count(*)::text||md5(coalesce(string_agg(md5(t::text),'' order by md5(t::text)),'')) from {n} t" for n in names)
    return docker('volume','inspect',p+'_pgdata','--format','{{.CreatedAt}}'),sql(p,'select target from forgeia_guard.destination'),sql(p,q)
def users():return docker('volume','ls','--format','{{.Name}}').split(),print_of('forgeia33-staging')
def health():return docker('inspect',project+'-web-1','--format','{{.State.Health.Status}}',check=False)
def ready():
    for _ in range(60):
        if health()=='healthy':return
        time.sleep(1)
    raise AssertionError('portal não voltou')
others,staging=users();mine=print_of(project);ok=lambda t:print('·',t,flush=True)
assert int(sql(project,'select count(*) from people'))>=5

# 1 · Recusas sem tocar em nada.
for env,args,text in ((dict(base,FORGEIA_ENV='simulation'),('up','--zerar'),'só vale para a homologação'),(dict(base,FORGEIA_ENV='production'),('up','--zerar'),'só vale para a homologação'),
        (own,('up','--apagar'),'Opção não reconhecida'),(own,('up','--zerar','--sim'),'Opção não reconhecida'),(own,('health','--zerar'),'Opção não reconhecida'),(own,('stop','--zerar'),'Opção não reconhecida'),
        (own,('up','--zerar'),'terminal interativo')):
    code,out=plain(env,*args);assert code and text in out,(args,out[-300:])
code,out=typed(dict(base,FORGEIA_ENV='production'),'ZERAR HOMOLOGACAO','up','--zerar');assert code and 'só vale' in out
code,out=typed(own,'zerar homologacao','up','--zerar');assert code and 'Nada foi apagado' in out and '1 fábricas' in out and '5 usuários' in out,out[-600:]
assert print_of(project)==mine;ok('Recusados: simulação, produção, opção desconhecida, ação errada, sem terminal e confirmação errada')
# 2 · Destino divergente e cópia que falha.
target=(folder/'target').read_text();(folder/'target').write_text('staging-'+'0'*32)
try:code,out=typed(own,'ZERAR HOMOLOGACAO','up','--zerar');assert code and 'marcador' in out,out[-400:]
finally:(folder/'target').write_text(target)
keys=ROOT/'.local/recovery-keys'/('instancia-'+name);(keys/'private.pem').rename(keys/'fora')
try:code,out=typed(own,'ZERAR HOMOLOGACAO','up','--zerar');assert code and 'nada foi apagado' in out,out[-600:]
finally:(keys/'fora').rename(keys/'private.pem')
ready();assert print_of(project)==mine;ok('Marcador divergente e falha na cópia: nada apagado e portal de volta')
# 3 · Subir sem o parâmetro mantém tudo.
code,out=plain(own,'up');assert not code,out[-400:];assert print_of(project)==mine;ok('sh lab32 up manteve volume, marcador e cada tabela')
# 4 · Queda depois de apagar: a base pela metade não é apresentada como pronta; repetir conclui.
cert=(folder/'tls_cert').read_bytes();secret=(folder/'app').read_bytes();(folder/'app').chmod(0o600);(folder/'app').write_bytes(b'x')
try:code,out=typed(own,'ZERAR HOMOLOGACAO','up','--zerar')
finally:(folder/'app').write_bytes(secret);(folder/'app').chmod(0o444)
assert code and 'Chave inválida' in out and 'Base anterior apagada' in out,out[-600:]
pending=json.loads((folder/'zerando.json').read_text());ref,kept=pending['ref'],pending['restored']
for action in ('up','health'):code,out=plain(own,action);assert code and 'não terminou' in out,out
code,out=plain(own,'up','--zerar');assert not code and 'Continuando a zeragem' in out and 'sem nenhum registro' in out and ref in out,out[-800:]
new=print_of(project);assert new[0]!=mine[0] and new[1]!=mine[1] and not (folder/'zerando.json').exists();ready()
assert [sql(project,'select count(*) from '+t) for t in ('projects','people','principals','queue_members','demand_events','ledger','admin_log','jobs','nodes')]==['0']*9
assert (folder/'tls_cert').read_bytes()==cert and (keys/'private.pem').is_file();ok('Retomada concluiu a criação: zero registros, marcador novo, certificado e chaves mantidos')
# 5 · A cópia volta em destino isolado com inventário igual.
r=subprocess.run(['sh','recovery38','restore',ref],env=own,capture_output=True,text=True,cwd=ROOT,timeout=120);assert not r.returncode,r.stdout+r.stderr
again=json.loads(r.stdout.strip().splitlines()[-1]);assert again['comparisons']>=28;ok(f"Cópia {ref} recuperada: {again['comparisons']} comparações iguais")
# 6 · Zerar de uma vez só, com a base nova vazia.
code,out=typed(own,'ZERAR HOMOLOGACAO','up','--zerar');assert not code and '0 fábricas' in out and 'Homologação nova' in out,out[-800:];ok('Zeragem direta concluída')
# 7 · O que é do usuário não mudou.
after,end=users();assert end==staging and set(others)<=set(after),'volume do usuário mudou';ok('Homologação do usuário idêntica, demais volumes presentes')
print('zerar121 OK')
