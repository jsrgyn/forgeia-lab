"""Explicit data-source allowlist. No arbitrary SQL, hosts, files or driver imports."""
import os,re,sqlite3,time,threading
from contextlib import contextmanager,closing
from pathlib import Path
from pydantic import BaseModel,Field,ConfigDict
import psycopg
import access,roster
from catalog import require,digest

AREA='Bancos de dados'
ENV=os.getenv('FORGEIA_ENV')
DRIVERS={
    'SQLite':('sqlite3 3.46.1',0,'domínio público'),
    'PostgreSQL':('psycopg 3.3.10',5432,'LGPL-3.0'),
    'MySQL 5.7':('Connector/J 8.0.33',3306,'GPL-2.0 com exceção'),
    'MySQL 8':('Connector/J 9.3.0',3306,'GPL-2.0 com exceção'),
    'MariaDB':('MariaDB Connector/J 3.5.3',3306,'LGPL-2.1'),
    'Oracle':('python-oracledb 3.1.0 Thin',1521,'UPL-1.0 ou Apache-2.0'),
    'SQL Server':('mssql-jdbc 12.10.0',1433,'MIT')}
REAL=('SQLite','PostgreSQL')
pool=threading.BoundedSemaphore(1)


class Profile(BaseModel):
    model_config=ConfigDict(extra='forbid',strict=True)
    alias:str=Field(pattern='^[a-z][a-z0-9-]{1,31}$')
    engine:str
    sector:str
    host:str
    port:int=Field(ge=0,le=65535)
    database:str
    service:str=''
    instance:str=''
    schema_name:str
    tls:bool
    certificate:str
    reference:str
    timeout:int=Field(ge=1,le=3)
    pool_size:int=Field(ge=1,le=1)
    default:bool
    agents:list[str]=Field(max_length=8)


def template(engine,env=ENV):
    local=engine=='SQLite'
    return dict(engine=engine,host='' if local else 'data48' if engine=='PostgreSQL' else 'isolado.invalid',
        port=DRIVERS[engine][1],database='data.sqlite' if local else 'demo',service='DEMO' if engine=='Oracle' else '',
        instance='LAB' if engine=='SQL Server' else '',schema_name='main' if local else 'public' if engine=='PostgreSQL' else 'demo',
        tls=not local,certificate='' if local else 'local_cert',reference=env+'/reader',timeout=2,pool_size=1)


def validate(profile):
    require(profile.engine in DRIVERS,422)
    expected=template(profile.engine)
    require(all(getattr(profile,k)==v for k,v in expected.items() if k!='timeout'),422,'Perfil fora do contrato local')


def resolve(rows,alias,sector,env=ENV,agent=None):
    found=[x for x in rows if x['env']==env and x['sector']==sector and
           (x['alias']==alias if alias else x['default']) and x['active']]
    require(len(found)==1,409,'Alias ausente ou ambíguo')
    row=found[0]
    require(not agent or agent in row['agents'])
    return row


@contextmanager
def connection(p):
    validate(p)
    require(p.engine in REAL,409,'Contrato sem driver instalado')
    require(pool.acquire(timeout=p.timeout),429)
    try:
        if p.engine=='SQLite':
            db=sqlite3.connect('file:/srv/data.sqlite?mode=ro',uri=True,timeout=p.timeout)
            deadline=time.monotonic()+p.timeout
            db.set_progress_handler(lambda:int(time.monotonic()>deadline),100)
            db.execute('PRAGMA query_only=ON')
        else:
            db=psycopg.connect(host=p.host,port=p.port,dbname=p.database,user='reader',
                password=Path('/run/secrets/reader').read_text().strip(),connect_timeout=p.timeout,
                sslmode='verify-full',sslrootcert='/run/secrets/local_cert',options='-c statement_timeout=1000')
        with closing(db):
            require(db.execute('SELECT profile FROM destination').fetchone()[0]==ENV)
            require(db.execute('SELECT 1').fetchone()==(1,))
            if p.engine=='PostgreSQL':
                require(db.execute("SELECT ssl FROM pg_stat_ssl WHERE pid=pg_backend_pid()").fetchone()==(True,) and 170000<=db.info.server_version<180000)
                require(db.execute("""SELECT current_user='reader' AND NOT rolsuper AND NOT rolbypassrls
                  AND has_table_privilege('sample','SELECT')
                  AND NOT has_table_privilege('sample','INSERT,UPDATE,DELETE,TRUNCATE')
                  FROM pg_roles WHERE rolname=current_user""").fetchone()==(True,))
            else:
                require(sqlite3.sqlite_version=='3.46.1' and db.execute('PRAGMA query_only').fetchone()==(1,))
            yield db
    except (psycopg.Error,sqlite3.Error,OSError):
        require(False,502,'Verifique certificado, conta e disponibilidade local')
    finally:pool.release()


def contract(p):
    host=f'{p.host}:{p.port}'
    if p.engine.startswith('MySQL'):
        address=f'jdbc:mysql://{host}/{p.database}?sslMode=VERIFY_IDENTITY'
    elif p.engine=='MariaDB':
        address=f'jdbc:mariadb://{host}/{p.database}?sslMode=verify-full'
    elif p.engine=='Oracle':
        address=f'tcps://{host}/{p.service}'
    else:
        address=f'jdbc:sqlserver://{host};databaseName={p.database};instanceName={p.instance};encrypt=true;trustServerCertificate=false'
    return dict(status='Contrato local sem conexão real',driver=DRIVERS[p.engine][0],
        address=address,timeout=p.timeout,probe='SELECT 1 FROM DUAL' if p.engine=='Oracle' else 'SELECT 1')


def execute(p,op,values):
    validate(p)
    if p.engine not in REAL:
        require(op=='test',403)
        return contract(p)
    with connection(p) as db:
        if op=='test':
            return dict(status='Somente leitura',version=sqlite3.sqlite_version if p.engine=='SQLite' else db.info.server_version)
        if op=='metadata':
            cur=db.execute('SELECT id,label FROM sample WHERE 1=0')
            return dict(table='sample',columns=[x[0] for x in cur.description])
        require(op=='query' and set(values)=={'after','limit'})
        after,limit=values['after'],values['limit']
        require(type(after) is int and 0<=after<=1000000 and type(limit) is int and 1<=limit<=20,422)
        sql='SELECT id,label FROM sample WHERE id>? ORDER BY id LIMIT ?'
        if p.engine=='PostgreSQL':sql=sql.replace('?','%s')
        return dict(rows=[dict(id=x,label=y[:1]+'***') for x,y in db.execute(sql,(after,limit))])


def manage(c,org,project,actor,cmd,version,log):
    require(ENV in ('simulation','staging'))
    seat=access.row(c,project,actor)
    sector=seat['sector']
    access.check(c,project,actor,'Usar conexão')
    rows={x['info']['id']:x['info'] for x in c.execute("SELECT info FROM admin_log WHERE area=%s AND action IN ('register','revoke') ORDER BY seq",(AREA,))
          if x['info']['env']==ENV and x['info']['sector']==sector}
    agents={k:v['name'] for k,v in roster.roster(c,org,project).items() if v['status']=='Ativo' and v['human']==actor}
    if cmd.op=='list':
        return dict(version=version,sector=sector,agents=agents,templates={k:template(k) for k in DRIVERS},
            drivers=DRIVERS,records=list(rows.values()),audit=c.execute('SELECT seq,actor,action,created FROM admin_log WHERE area=%s AND actor=%s ORDER BY seq DESC LIMIT 30',(AREA,actor)).fetchall())
    require(cmd.expected==version,409)
    d,op=cmd.args,cmd.op
    if op in ('register','revoke'):
        access.check(c,project,actor,'Autorizar ferramenta')
        if op=='register':
            p=Profile.model_validate(d)
            validate(p)
            require(p.sector==sector and set(p.agents)<=agents.keys())
            ident=digest([str(org),ENV,sector,p.alias])
            require(not rows.get(ident,{}).get('active'),409)
            require(not p.default or not any(x['active'] and x['default'] for x in rows.values()),409)
            row=dict(**p.model_dump(),id=ident,active=True,env=ENV)
        else:
            row=rows[d['id']]
            row['active']=False
        log(c,org,actor,AREA,op,row)
        return {}
    require(op in ('test','metadata','query') and set(d)<={'alias','agent','values'},403,'Escrita desativada')
    agent=d.get('agent')
    require(not agent or agent in agents)
    row=resolve(rows.values(),d['alias'],sector,agent=agent)
    p=Profile.model_validate({k:row[k] for k in Profile.model_fields})
    result=execute(p,op,d.get('values',{}))
    log(c,org,actor,AREA,op,dict(id=row['id'],count=len(result.get('rows',[]))))
    return result
