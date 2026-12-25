"""Passagem da homologação: uma base antiga com exemplos mantém tudo ao subir e só chega ao primeiro acesso com --zerar.
Usa uma instância descartável vazia e copia para ela os exemplos da simulação. Uso: . ./engine.sh; python3 -B tests/passagem124.py <instância>"""
import subprocess,sys,time
from apoio123 import *
t=Instance(sys.argv[1]);ok=lambda x:print('·',x,flush=True);assert t.env=='staging' and t.sql('select count(*) from people')=='0','use uma homologação descartável vazia'
SKIP=('alembic_version','heartbeat','admin_log','event_outbox','live_events','live_clock','sessions','login_tries')
mine=lambda:[l for l in t.docker('exec','forgeia33-staging-db-1','psql','-XAtq','-U','postgres','-d','lab','-c',"select (select count(*) from projects),(select count(*) from principals),(select count(*) from demand_events),(select target from forgeia_guard.destination)").splitlines()]+[t.docker('volume','inspect','forgeia33-staging_pgdata','--format','{{.CreatedAt}}')]
before=mine()
# 1 · A base antiga: fábricas, pessoas e demandas de exemplo.
dump=t.docker('exec','forgeia33-simulation-db-1','pg_dump','-U','postgres','-d','lab','--data-only','--disable-triggers',*[f'--exclude-table-data=public.{x}' for x in SKIP],'--schema=public')
t.docker('exec','-i',t.project+'-db-1','psql','-q','-U','postgres','-d','lab','-v','ON_ERROR_STOP=1',data=dump)
old=t.sql('select count(*) from people');assert int(old)>=10 and t.sql('select count(*) from demand_events')!='0'
assert t.post('session/mode',{})[1]=={'simulation':False,'profiles':[],'first':False} and t.post('session/Ana',{})[0]==403
env=dict(t.clean_env(),FORGEIA_ENV='staging',FORGEIA_INSTANCIA=t.name)
code,out=t.plain('subir',t.name);assert not code,out[-400:];assert t.sql('select count(*) from people')==old
code,out,key=t.invite();assert code and not key and 'já tem dono' in out;ok(f'Subir manteve {old} pessoas; o convite é recusado e não há primeiro acesso')
# 2 · Zerar, como o usuário faria no terminal dele.
code,out=typed(env,['lab32','up','--zerar'],'ZERAR HOMOLOGACAO','digite ZERAR HOMOLOGACAO:');assert not code,out[-900:];assert 'sh lab32 convite' in out
assert t.sql('select count(*) from people')=='0' and t.sql('select count(*) from projects')=='0' and t.post('session/mode',{})[1]['first'] is True
code,out,key=t.invite();assert not code and key;ok('Zerar levou ao primeiro acesso, com a base vazia e convite disponível')
assert mine()==before;ok('Homologação do usuário intacta: mesmo volume, marcador e contagens');print('passagem124 OK')
