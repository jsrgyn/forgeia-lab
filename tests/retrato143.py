"""Retrato de leitura de um ambiente: esquema, contagem e resumo por tabela, e volumes. Não grava nada no ambiente.
Banco no ar: transação somente leitura. Banco parado: lê uma cópia descartável do volume, montado só para leitura.
Uso: python3 -B tests/retrato143.py staging|production|simulation [ARQUIVO.json]   (com ARQUIVO, compara com o retrato guardado; o batimento do executor muda sozinho e fica fora)
Rode depois de `. ./engine.sh`."""
import hashlib,json,os,re,secrets,subprocess,sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import alvo
from alvo import docker

PG=os.getenv('BANCO_IMAGEM') or 'postgres:17-alpine@sha256:69bacad2d537e24ac7f3e54cf875c3f0c2e8a985a40db3f63d27ab777748cd67'

def sql(name,query):
    text='BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY;'+query+';COMMIT'
    return docker('exec','-i',name,'psql','-XAtq','-v','ON_ERROR_STOP=1','-U','postgres','-d','lab',data=text.encode())

def read(name):
    tables=sql(name,"select tablename from pg_tables where schemaname='public' order by 1").splitlines()
    parts=[f"select '{t}',count(*),encode(sha256(convert_to(coalesce(string_agg(h,'' order by h),''),'UTF8')),'hex') from (select encode(sha256(convert_to(to_jsonb(x)::text,'UTF8')),'hex') h from public.\"{t}\" x) q" for t in tables]
    rows=[r.split('|') for r in sql(name,' union all '.join(parts)).splitlines()]
    columns=sql(name,"select table_name,column_name,data_type,is_nullable from information_schema.columns where table_schema='public' order by 1,ordinal_position")
    return dict(alembic=sql(name,'select version_num from alembic_version'),colunas=hashlib.sha256(columns.encode()).hexdigest(),tabelas={t:[int(n),h] for t,n,h in rows})

def snapshot(env):
    alvo.exclusive();db=f'forgeia33-{env}-db-1';volume=f'forgeia33-{env}_pgdata'
    running=docker('inspect',db,'--format','{{.State.Running}}')=='true'
    if running:data=read(db)
    else:
        # A cópia vive na memória do contêiner temporário, que este comando cria e remove.
        name='forgeia143-'+secrets.token_hex(4)
        docker('run','-d','--name',name,'--pull','never','--network','none','--memory','700m','--mount',f'type=volume,src={volume},dst=/origem,readonly','--tmpfs','/copia:rw,size=512m','--entrypoint','sh',PG,
               '-ec','echo "local all all trust" >/tmp/hba; cp -a /origem/. /copia/ && chown -R postgres /copia && chmod 700 /copia && rm -f /copia/postmaster.pid && exec gosu postgres postgres -D /copia -c listen_addresses= -c hba_file=/tmp/hba -c shared_buffers=32MB')
        try:
            for _ in range(60):
                if docker('exec',name,'pg_isready','-q','-U','postgres','-d','lab',check=False) is not None:break
                if docker('inspect',name,'--format','{{.State.Running}}')!='true':sys.exit('A cópia do banco não abriu: '+docker('logs',name))
                time.sleep(.5)
            else:sys.exit('A cópia do banco não abriu: '+str(docker('logs',name)))
            data=read(name)
        finally:docker('rm','-f',name)
    return dict(ambiente=env,banco='no ar' if running else 'parado, lido de uma cópia',quando=time.strftime('%Y-%m-%dT%H:%M:%S%z'),volumes=sorted(v for v in docker('volume','ls','-q').splitlines() if v.startswith(f'forgeia33-{env}_')),**data)

if __name__=='__main__':
    if len(sys.argv) not in (2,3) or sys.argv[1] not in ('simulation','staging','production'):sys.exit(__doc__)
    now=snapshot(sys.argv[1])
    if len(sys.argv)==2:print(json.dumps(now,ensure_ascii=False,indent=1));sys.exit()
    old=json.loads(Path(sys.argv[2]).read_text());diff=[t for t in sorted(set(old['tabelas'])|set(now['tabelas'])) if old['tabelas'].get(t)!=now['tabelas'].get(t) and t!='heartbeat']
    for t in diff:print(t,(old['tabelas'].get(t) or ['ausente'])[0],'->',(now['tabelas'].get(t) or ['ausente'])[0])
    same=not diff and all(old[k]==now[k] for k in ('alembic','colunas','volumes'));print('retrato igual' if same else 'retrato diferente');sys.exit(not same)
