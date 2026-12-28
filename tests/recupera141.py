"""Roteiros 7 e 8 · recuperação e atualização, só em instância descartável.
Uso: . ./engine.sh; python3 -B tests/recupera141.py copia <instância já usada>
     . ./engine.sh; python3 -B tests/recupera141.py anterior <homologação descartável vazia> <referência da cópia feita pela versão anterior>
`copia` guarda, confere e restaura a instância. `anterior` põe na instância o banco que a versão anterior gravou, atualiza, confere que
nada se perdeu nem apareceu, e por fim usa --zerar para chegar ao primeiro acesso."""
import importlib,json,os,subprocess,sys,time
from apoio123 import *
modo,t=sys.argv[1],Instance(sys.argv[2]);ok=lambda x:print('·',x,flush=True);inicio=time.time()
env=dict(t.clean_env(),FORGEIA_ENV=t.env,FORGEIA_INSTANCIA=t.name)


def recovery(*a):
    r=subprocess.run(['sh','recovery38',*a],env=env,stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=400,cwd=ROOT)
    assert not r.returncode,(r.stdout+r.stderr)[-1500:]
    return [json.loads(l) for l in r.stdout.splitlines() if l.startswith('{')] or r.stdout


def usuario():
    """Homologação do usuário: volume, marcador e contagens. Só leitura."""
    d='forgeia33-staging'
    return t.docker('volume','inspect',d+'_pgdata','--format','{{.CreatedAt}}'),t.docker('exec',d+'-db-1','psql','-XAtq','-U','postgres','-d','lab','-c',
        'select (select count(*) from projects),(select count(*) from principals),(select count(*) from demand_events),(select count(*) from admin_log),(select target from forgeia_guard.destination)')


def colunas():
    """Tabelas e colunas do esquema público, na ordem."""
    out={}
    for l in t.sql("select table_name||'|'||column_name from information_schema.columns where table_schema='public' order by table_name,ordinal_position").splitlines():
        k,c=l.split('|');out.setdefault(k,[]).append(c)
    return out


def resumo(cols):
    """Contagem e resumo de cada tabela, olhando só as colunas dadas: coluna nova não conta como perda."""
    q=' union all '.join("select '{0}',count(*),md5(coalesce(string_agg(h,'' order by h),'')) from (select md5(row({1})::text) h from \"{0}\") x".format(k,','.join('"'+c+'"' for c in v)) for k,v in cols.items())
    return {k:(int(n),h) for k,n,h in (l.split('|') for l in t.sql(q).splitlines())}


antes=usuario()
if modo=='copia':
    assert int(t.sql('select count(*) from people')),'a instância precisa já ter sido usada'
    if not (ROOT/'.local/recovery-keys'/('instancia-'+t.name)/'private.pem').exists():recovery('init')
    feito=recovery('backup')[-1];ref=feito['ref'];recovery('test',ref);volta=recovery('restore',ref)[-1]
    assert volta['state']=='Restauração verificada' and volta['comparisons']==feito['tables']+1
    ok(f"{t.env}: cópia de {feito['tables']} tabelas em {feito['seconds']} s; restauração com {volta['comparisons']} comparações iguais em {volta['seconds']} s; arquivo truncado e chave ausente recusados")
else:
    ref=sys.argv[3];assert t.env=='staging' and t.sql('select count(*) from people')=='0','use uma homologação descartável vazia'
    # 1 · O banco como a versão anterior deixou: a cópia é assinada e conferida antes de abrir.
    codigo="import sys,recovery38 as r;sys.stdout.buffer.write(r.verified(sys.argv[1])[1])"
    dump=subprocess.run(['python3','-B','-c',codigo,ref],env=dict(t.clean_env(),FORGEIA_ENV='staging'),capture_output=True,cwd=ROOT,check=True,timeout=120).stdout
    servicos=[t.project+'-'+s+'-1' for s in ('web','worker','api')];t.docker('stop',*servicos)
    db=t.project+'-db-1';t.sql('drop schema public cascade');lista=subprocess.run(['docker','exec','-i',db,'pg_restore','-l'],input=dump,capture_output=True,check=True).stdout
    nova=t.sql("select count(*) from pg_namespace where nspname='public'");assert nova=='0'
    r=subprocess.run(['docker','exec','-i',db,'pg_restore','-U','postgres','-d','lab','--single-transaction','--exit-on-error'],input=dump,capture_output=True);assert not r.returncode,r.stderr.decode()[-900:]
    versao=t.sql('select version_num from alembic_version');cols={k:v for k,v in colunas().items() if k not in ('alembic_version','heartbeat')};velho=resumo(cols)
    assert 'people' not in cols,'a cópia já é do esquema novo'
    ok(f"Instalação da versão anterior no ar da instância: esquema {versao}, {len(cols)} tabelas, {sum(n for n,_ in velho.values())} registros")
    # 2 · Atualizar mantendo os cadastros, como o manual manda.
    code,out=t.plain('subir',t.name);assert not code,out[-900:]
    novo=resumo(cols);difere={k:(velho[k][0],novo[k][0]) for k in cols if velho[k]!=novo[k]}
    print('  tabelas que mudaram:',difere,flush=True)
    assert all(novo[k][0]>=velho[k][0] for k in cols),'registro perdido: '+str(difere)
    assert set(difere)<={'live_clock','live_events','event_outbox','principals','members','affiliations','grants_lab','ledger','projects'},'mudança inesperada: '+str(difere)
    contas=t.sql('select count(*) from principals');pessoas=t.sql('select count(*) from people')
    assert novo['projects'][0]==velho['projects'][0] and novo['principals'][0]==velho['principals'][0],'apareceu cadastro que não existia: '+str(difere)
    ok(f"Atualizada para {t.sql('select version_num from alembic_version')}: nenhuma linha perdida, {pessoas} pessoas para {contas} contas, {novo['projects'][0]} fábricas, nada de exemplo criado")
    code,out,key=t.invite();ok('Convite depois de atualizar: '+('emitido' if key else 'recusado · '+out.strip().splitlines()[-1][:90]))
    # O dono volta pelo terminal: define a senha e encontra as fábricas dele.
    code,out=typed(env,['lab32','recuperar']);cod=re.search(r'Código:\s+(\S+)',out)
    if not cod:
        logins=t.sql('select login from people where owner and login is not null order by login').splitlines();print('  ',out.strip().splitlines()[-1][:160]);code,out=typed(env,['lab32','recuperar',logins[0]]);cod=re.search(r'Código:\s+(\S+)',out)
    assert cod,out[-400:];r=t.post('account/recuperar',dict(codigo=cod[1],senha='Farol antigo da serra',confirma='Farol antigo da serra'));assert r[0]==200,r
    ok('O dono recuperou o acesso pelo terminal e entrou em '+str(r[1].get('project') or r[1])[:80])
    # 3 · Recomeçar do zero.
    code,out=typed(env,['lab32','up','--zerar'],'ZERAR HOMOLOGACAO','digite ZERAR HOMOLOGACAO:');assert not code,out[-900:]
    assert t.sql('select count(*) from people')=='0' and t.sql('select count(*) from projects')=='0' and t.post('session/mode',{})[1]['first'] is True
    code,out,key=t.invite();assert not code and key;ok('--zerar levou ao primeiro acesso, com a base vazia e o convite emitido')
assert usuario()==antes;ok('Homologação do usuário igual antes e depois')
print(f'recupera141 {modo} OK · {t.env} · {round(time.time()-inicio)} s')
