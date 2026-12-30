"""Disposable synthetic data sources. Called only by profiles32 after target verification."""
from pathlib import Path
import secrets,sqlite3,subprocess

def configure(config,folder,profile,action):
    base=folder/'data48'
    # A base de ensaio é exemplo: nasce só na simulação. Um perfil antigo que já a tem continua com ela.
    if action=='up' and profile=='simulation' and not base.exists():
        base.mkdir(mode=0o700)
        for name in ('manager','reader'):
            (base/name).write_text(secrets.token_hex(32))
        subprocess.run(['openssl','req','-x509','-newkey','ec','-pkeyopt','ec_paramgen_curve:P-256',
            '-noenc','-days','30','-subj','/CN=data48','-addext','subjectAltName=DNS:data48',
            '-keyout',str(base/'local_key'),'-out',str(base/'local_cert')],check=True)
        sql=f"""CREATE TABLE sample(id integer PRIMARY KEY, label text NOT NULL);
INSERT INTO sample VALUES(1,'Aurora'),(2,'Boreal');
CREATE TABLE destination(profile text NOT NULL);
INSERT INTO destination VALUES('{profile}');"""
        with sqlite3.connect(base/'data.sqlite') as db:db.executescript(sql)
        (base/'seed.sql').write_text(sql+"""
REVOKE ALL ON DATABASE demo FROM PUBLIC;
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
DO $setup$
BEGIN
 EXECUTE format('CREATE ROLE reader LOGIN PASSWORD %L',pg_read_file('/run/secrets/reader'));
END $setup$;
ALTER ROLE reader SET default_transaction_read_only=on;
GRANT CONNECT ON DATABASE demo TO reader;
GRANT SELECT ON sample,destination TO reader;
""")
        for item in base.iterdir():item.chmod(0o444)
    if not base.exists():return
    if base.resolve()!=base or any(x.is_symlink() for x in base.iterdir()):raise ValueError('Destino inválido')
    services=config['services']
    for name in ('manager','reader','local_key','local_cert'):
        config['secrets'][name]={'file':str(base/name)}
    services['api']['secrets'].extend(['reader','local_cert'])
    # O agente consulta o banco de ensaio pelo executor.
    services['worker']['secrets']=[*services['worker'].get('secrets',[]),'reader','local_cert']
    services['api']['volumes'].append(str(base/'data.sqlite')+':/srv/data.sqlite:ro')
    services['data48']=dict(image=services['db']['image'],user='postgres',pull_policy='never',
        environment=dict(POSTGRES_DB='demo',POSTGRES_PASSWORD_FILE='/run/secrets/manager',PGDATA='/var/lib/postgresql/data/pg'),
        secrets=['reader','manager','local_cert','local_key'],
        entrypoint=['sh','-ec','umask 077; cp /run/secrets/local_key /tmp/local_key; chmod 600 /tmp/local_key; exec docker-entrypoint.sh postgres -c ssl=on -c ssl_cert_file=/run/secrets/local_cert -c ssl_key_file=/tmp/local_key -c shared_buffers=16MB'],
        tmpfs=['/var/lib/postgresql/data:uid=70,gid=70,mode=0700,size=128m','/tmp'],
        volumes=[str(base/'seed.sql')+':/docker-entrypoint-initdb.d/01.sql:ro'],
        security_opt=['no-new-privileges:true'],cap_drop=['ALL'],mem_limit='192m',cpus=0.5,pids_limit=50,
        healthcheck=dict(test=['CMD','pg_isready','-h','127.0.0.1','-d','demo','-U','reader'],interval='3s',timeout='3s',retries=15))
