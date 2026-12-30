"""Consulta a banco de fora, só leitura. A API monta e valida o texto; quem conecta é o serviço de saída (ou a base de ensaio, na simulação).
Quatro barreiras independentes: conta conferida como somente leitura, transação somente leitura, tabelas trocadas por recortes só com as colunas liberadas e tempo e linhas limitados."""
import json,os,re,socket,ssl
import psycopg
import sqltext85 as texto

ESCRITA=('pg_write_all_data','pg_write_server_files','pg_execute_server_program','pg_read_server_files','pg_signal_backend','pg_maintain','pg_create_subscription','pg_checkpoint')
LINHAS,SEGUNDOS,BYTES=200,15,400_000
NOME=re.compile(r'[A-Za-z_][A-Za-z0-9_]{0,62}')
TIPOS={'inteiro':'bigint','decimal':'numeric','texto':'text','data':'date','booleano':'boolean'}
MAPA="""SELECT n.nspname,c.relname,array_agg(a.attname::text ORDER BY a.attnum) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace JOIN pg_attribute a ON a.attrelid=c.oid AND a.attnum>0 AND NOT a.attisdropped
 WHERE c.relkind IN ('r','v','m','p','f') AND n.nspname NOT LIKE 'pg\\_%%' AND n.nspname<>'information_schema' AND has_column_privilege(c.oid,a.attnum,'SELECT') AND has_schema_privilege(n.oid,'USAGE') GROUP BY 1,2 ORDER BY 1,2 LIMIT %(n)s"""


class Recusa(Exception):
    """Motivo pronto para a pessoa e para o agente. Nunca leva linha, senha nem texto do banco."""


# ---------- Texto da consulta ----------
def id_(v):
    if not isinstance(v,str) or not NOME.fullmatch(v):raise Recusa('Nome de tabela ou coluna inválido')
    return '"'+v+'"'
def palavras(sql):return [(k,v.strip('"') if k=='quoted' else v) for k,v in texto.lex(sql) if k in ('word','quoted')]
def confere(sql,tabelas):
    """Problemas de uma consulta escrita por pessoa ou por modelo. `tabelas`: apelido → dict(esquema,tabela,colunas). Só o apelido vale."""
    from fastapi import HTTPException
    try:r=texto.analyse(sql,'PostgreSQL',list(tabelas));W=palavras(sql);toks=texto.code(sql)
    except HTTPException as e:return [str(e.detail)]
    P=list(r['problems']);low=[v.casefold() for _,v in W]
    if any(v.startswith('pg_') or v=='information_schema' for v in low):P.append('O catálogo do banco não pode ser consultado')
    if any(k=='word' and v.upper()=='TABLE' for k,v in W):P.append('Comando não permitido: TABLE')
    # A forma `FROM (a JOIN b)` some da lista de relações: só subconsulta pode vir entre parênteses ali.
    U=[v.upper() for _,v in toks]
    if any(U[i] in ('FROM','JOIN') and U[i+1]=='(' and U[i+2] not in ('SELECT','WITH','VALUES') for i in range(len(U)-2)):P.append('Junte as tabelas sem parêntese depois de FROM ou JOIN')
    alvos={t['esquema'].casefold() for t in tabelas.values()}
    if alvos&set(low):P.append('Use só o nome da tabela liberada, sem o esquema')
    return list(dict.fromkeys(P))
def visao(v,pedido):
    """Consulta montada aqui a partir de uma visão liberada: tabela, colunas, filtros por igualdade, ordem. Nada do modelo vira texto de SQL."""
    P={};W=[]
    for c in v['filtros']:
        if pedido.get(c) is not None:W.append(f'CAST({id_(c)} AS text)=%(p_{c})s');P['p_'+c]=str(pedido[c])
    n=min(int(pedido.get('linhas') or v['linhas']),v['linhas']);ordem=v.get('ordem') or ''
    return f"SELECT {', '.join(map(id_,v['colunas']))} FROM {id_(v['tabela'])}"+(' WHERE '+' AND '.join(W) if W else '')+(f" ORDER BY {id_(ordem)}" if ordem else ''),P,n
def tipada(sql,tipos):
    """Troca :nome pelo parâmetro com o tipo declarado. Textos e comentários não são tocados."""
    return ''.join(f'CAST(%({v[1:]})s AS {TIPOS[tipos[v[1:]]]})' if k=='param' else ' ' if k=='comment' else v.replace('%','%%') for k,v in texto.lex(sql)).strip().rstrip(';')
def composta(sql,tabelas):
    """Cada tabela liberada vira um recorte com o mesmo nome e só as colunas permitidas. Coluna negada deixa de existir."""
    R=', '.join(f"{id_(a)} AS (SELECT {', '.join(map(id_,t['colunas']))} FROM {id_(t['esquema'])}.{id_(t['tabela'])})" for a,t in tabelas.items())
    return f'WITH {R} SELECT * FROM (\n{sql}\n) AS resultado LIMIT %(limite_)s'


# ---------- Execução ----------
def so_leitura(db):
    r=db.execute("""SELECT rolsuper OR rolcreaterole OR rolcreatedb OR rolreplication OR rolbypassrls,
      (SELECT count(*) FROM pg_roles g WHERE g.rolname=ANY(%s) AND pg_has_role(current_user,g.oid,'MEMBER')),
      (SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE c.relkind IN ('r','v','m','p','f') AND n.nspname NOT LIKE 'pg\\_%%' AND n.nspname<>'information_schema' AND (has_table_privilege(c.oid,'INSERT,UPDATE,DELETE,TRUNCATE') OR has_any_column_privilege(c.oid,'INSERT,UPDATE') OR pg_has_role(current_user,c.relowner,'MEMBER'))),
      (SELECT count(*) FROM pg_namespace n WHERE n.nspname NOT LIKE 'pg\\_%%' AND has_schema_privilege(n.oid,'CREATE')),
      (SELECT ssl FROM pg_stat_ssl WHERE pid=pg_backend_pid()) FROM pg_roles WHERE rolname=current_user""",(list(ESCRITA),)).fetchone()
    if r[0] or r[1]:raise Recusa('A conta do banco tem poder de administração. Use uma conta que só lê')
    if r[2] or r[3]:raise Recusa('A conta do banco consegue gravar. Use uma conta que só lê')
    if not r[4]:raise Recusa('A conexão com o banco não está cifrada')
def roda(db,pedido):
    """Uma transação somente leitura por pedido. Devolve colunas, linhas e se havia mais."""
    n=max(1,min(int(pedido['linhas']),LINHAS));ms=max(1,min(int(pedido['segundos']),SEGUNDOS))*1000
    try:
        db.rollback();db.execute('SET TRANSACTION ISOLATION LEVEL READ COMMITTED READ ONLY');db.execute(f"SELECT set_config('statement_timeout','{ms}',true),set_config('lock_timeout','1000',true),set_config('idle_in_transaction_session_timeout','20000',true),set_config('search_path','',true)")
        so_leitura(db)
        if pedido.get('mapa'):cur=db.execute(MAPA,dict(n=300));return dict(mapa=[dict(esquema=a,tabela=b,colunas=c[:200]) for a,b,c in cur.fetchall()],versao=str(db.info.server_version))
        T=pedido['tabelas'];nomes={r[0].casefold() for r in db.execute('SELECT nspname FROM pg_namespace')}
        if why:=texto.ambigua(pedido['sql'].replace('%%','')):raise Recusa('A consulta não pode ser conferida: '+why)
        # Fora dos recortes, chegar a uma tabela exige escrever o esquema dela: o caminho de busca está vazio.
        if any(v.casefold() in nomes for _,v in palavras(pedido['sql'].replace('%%','')) if v.casefold() not in {t.casefold() for t in T}):raise Recusa('A consulta cita um esquema do banco. Use só os nomes liberados')
        cur=db.execute(composta(pedido['sql'],T),{**pedido['valores'],'limite_':n+1});cols=[d[0] for d in cur.description];out=[];size=0;mais=False
        for row in cur:
            v=[c if c is None or type(c) in (int,float,bool) else str(c)[:2000] for c in row];size+=len(json.dumps(v,ensure_ascii=False))
            if len(out)>=n or size>BYTES:mais=True;break
            out.append(v)
        return dict(colunas=cols,linhas=out,mais=mais)
    except psycopg.errors.QueryCanceled:raise Recusa('A consulta passou do tempo limite e foi encerrada') from None
    except psycopg.errors.ReadOnlySqlTransaction:raise Recusa('A consulta tentou gravar e foi recusada') from None
    except (psycopg.errors.UndefinedColumn,psycopg.errors.UndefinedTable):raise Recusa('A consulta usa uma tabela ou coluna que não foi liberada') from None
    except psycopg.errors.InsufficientPrivilege:raise Recusa('A conta do banco não pode ler o que a consulta pede') from None
    except (psycopg.errors.DataError,psycopg.errors.SyntaxErrorOrAccessRuleViolation):raise Recusa('O banco não aceitou a consulta. Confira os tipos, os nomes e os parâmetros') from None
    except psycopg.Error:raise Recusa('A conexão com o banco caiu durante a consulta') from None
    finally:
        try:db.rollback()
        except psycopg.Error:pass
def pelo_servico(d,ips,conta,pedido,call,No):
    """Só o serviço de saída chama: conecta no endereço já conferido, com o certificado conferido pelo nome."""
    user,_,password=conta.partition(':');root=os.getenv('SSL_CERT_FILE') or ssl.get_default_verify_paths().cafile or '/etc/ssl/certs/ca-certificates.crt';call.alive()
    try:db=psycopg.connect(host=d['nome'],hostaddr=ips[0],port=d['porta'],dbname=d['caminhos'][0][1:],user=user,password=password,sslmode='verify-full',sslrootcert=root,connect_timeout=10,application_name='forgeia',autocommit=False)
    except psycopg.OperationalError as e:
        t=str(e).casefold();raise No('O banco recusou a conta ou a senha' if 'authentication failed' in t or 'no pg_hba' in t else 'O certificado do banco não é válido' if 'certificate' in t or 'ssl' in t else 'O banco não respondeu') from None
    try:
        call.hold(socket.socket(fileno=os.dup(db.fileno())))
        try:return roda(db,pedido)
        except Recusa as e:call.alive();raise No(str(e)) from None
    finally:db.close()
