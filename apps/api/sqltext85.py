"""Etapa 85 · análise léxica de SQL: formatação, validação por dialeto e restrição a uma única consulta de leitura.
Trabalha sobre tokens (textos e comentários nunca são confundidos com comandos). Não substitui a conta restrita do banco."""
import re

def require(ok,code=422,message=''):
    """A recusa da API, carregada só quando acontece: este módulo também roda no serviço de saída, que não tem banco."""
    if not ok:
        import catalog
        catalog.require(False,code,message)

DIALECTS=['MySQL 5.7','MySQL 8','MariaDB','PostgreSQL','Oracle','SQL Server','SQLite']
TOKEN=re.compile(r"""(?P<comment>--[^\n]*|/\*.*?\*/)|(?P<string>'(?:[^']|'')*')|(?P<quoted>"(?:[^"]|"")*"|`[^`]*`|\[[A-Za-z_][^\]\n]*\])|(?P<param>(?<![:\w]):[A-Za-z_]\w*)
|(?P<number>\d+(?:\.\d+)?)|(?P<word>[^\W\d][\w$]*)|(?P<op>::|<=|>=|<>|!=|\|\||->>|->|[-+*/%=<>(),.;:?\[\]])|(?P<space>\s+)|(?P<bad>.)""",re.X|re.S)
KEYWORDS=set('''SELECT FROM WHERE GROUP BY HAVING ORDER LIMIT OFFSET FETCH FIRST NEXT ROWS ROW ONLY TOP DISTINCT ALL AS ON USING JOIN LEFT RIGHT FULL INNER OUTER CROSS NATURAL
UNION INTERSECT EXCEPT MINUS WITH RECURSIVE AND OR NOT IN IS NULL LIKE ILIKE BETWEEN EXISTS CASE WHEN THEN ELSE END ASC DESC NULLS LAST OVER PARTITION RANGE UNBOUNDED PRECEDING FOLLOWING CURRENT
VALUES TRUE FALSE INTERVAL ANY SOME FILTER WITHIN WINDOW ESCAPE COLLATE LATERAL'''.split())
FORBIDDEN=set('''INSERT UPDATE DELETE MERGE REPLACE UPSERT TRUNCATE DROP CREATE ALTER GRANT REVOKE CALL EXEC EXECUTE DO COPY VACUUM ANALYZE REINDEX CLUSTER LOCK UNLOCK SET RESET PRAGMA ATTACH DETACH
LISTEN NOTIFY PREPARE DEALLOCATE LOAD HANDLER BEGIN COMMIT ROLLBACK SAVEPOINT DECLARE INTO OUTFILE DUMPFILE SHUTDOWN KILL SHOW EXPLAIN IMPORT BACKUP RESTORE USE REFRESH RETURNING'''.split())
FUNCTIONS=set('''count sum avg min max coalesce nullif lower upper length char_length substr substring trim ltrim rtrim round abs ceil ceiling floor cast date extract date_trunc row_number rank dense_rank
percent_rank ntile lag lead first_value last_value string_agg group_concat concat replace greatest least to_char to_date ifnull isnull nvl strftime datediff year month day mod power sqrt json_extract json_value
jsonb_array_length left right position percentile_cont stddev variance decimal numeric varchar char nvarchar int integer'''.split())
BREAK=('SELECT','FROM','WHERE','GROUP','HAVING','ORDER','LIMIT','OFFSET','FETCH','UNION','INTERSECT','EXCEPT','MINUS','WITH','LEFT','RIGHT','FULL','INNER','CROSS','JOIN','NATURAL','WINDOW')


def lex(sql):
    require(isinstance(sql,str) and 1<=len(sql.strip()) and len(sql)<=8000,422,'SQL de 1 a 8000 caracteres')
    out=[(m.lastgroup,m.group()) for m in TOKEN.finditer(sql)]
    bad=[v for k,v in out if k=='bad']
    require(not bad,422,f'Caractere não reconhecido: {bad[0]!r}' if bad else '')
    return out


def code(sql):
    toks=[(k,v) for k,v in lex(sql) if k not in ('space','comment')]
    while toks and toks[-1]==('op',';'):toks.pop()
    require(toks,422,'Consulta vazia')
    return toks


def fmt(sql):
    """Formatação textual: caixa de palavras-chave, quebras por cláusula e recuo por parênteses. Não executa nada."""
    out,depth,start,prev,stack='',0,True,None,[]
    toks=[t for t in lex(sql) if t[0]!='space']
    for n,(k,v) in enumerate(toks):
        up=v.upper()
        word=k=='word' and up in KEYWORDS|FORBIDDEN
        text=up if word else v
        after=lambda:'' if start else (' ' if not out.endswith(('\n',' ')) else '')
        if k=='comment':
            out=out.rstrip()+('' if start else '\n')+'  '*depth+text+'\n'+'  '*depth;start=False;prev=(k,v);continue
        if v==')':
            depth=max(0,depth-1)
            if stack and stack.pop():out=out.rstrip()+'\n'+'  '*depth
            out+=')'
        elif v=='(':
            sub=n+1<len(toks) and toks[n+1][1].upper() in ('SELECT','WITH')
            out+=('' if prev and prev[0]=='word' and prev[1].upper() not in KEYWORDS or prev and prev[1]=='(' else after())+'('
            depth+=1;stack.append(sub)
            if sub:out+='\n'+'  '*depth
        elif word and up in BREAK and not start and not (stack and not stack[-1]) and not (prev and prev[1].upper() in ('LEFT','RIGHT','FULL','INNER','CROSS','NATURAL','OUTER','UNION')) and not out.endswith('\n'+'  '*depth):
            out=out.rstrip()+'\n'+'  '*depth+text
        elif word and up in ('AND','OR') and not (stack and not stack[-1]) and 'BETWEEN' not in out.upper().rsplit('\n',1)[-1]:
            out=out.rstrip()+'\n'+'  '*(depth+1)+text
        elif v in (',',';'):out=out.rstrip()+v
        elif v in ('.','::') or (prev and prev[1] in ('.','::','(')):out+=text
        else:out+=after()+text
        start=False;prev=(k,v)
    return out.strip()+'\n'


def ambigua(sql):
    """O que o PostgreSQL lê de um jeito e esta análise de outro. Na dúvida o texto é recusado: o que a análise não vê não foi conferido."""
    T=lex(sql)
    if any(k=='string' and '\\' in v for k,v in T):return 'barra invertida dentro de texto não é aceita'
    if any(v[0] in '[]' for k,v in T if k in ('quoted','op')):return 'colchetes não são aceitos'
    if any(k=='comment' and ('/*' in v[2:] or re.search(r'\r(?!\n|$)',v)) for k,v in T):return 'comentário dentro de comentário não é aceito'
    return ''


def params(sql):return list(dict.fromkeys(v[1:] for k,v in code(sql) if k=='param'))


def analyse(sql,dialect,tables=None):
    """Relatório estático. problems bloqueiam publicação e execução; tables limita as relações quando há conexão."""
    toks=code(sql);problems=[];warn=[]
    words=[(k,v.upper() if k=='word' else v) for k,v in toks]
    if ('op',';') in toks:problems.append('Instruções múltiplas não são permitidas')
    if words[0][1] not in ('SELECT','WITH'):problems.append('Somente SELECT ou WITH de leitura')
    level=0
    for k,v in toks:
        level+=v=='(' if k=='op' else 0
        level-=v==')' if k=='op' else 0
        if level<0:break
    if level:problems.append('Parênteses desbalanceados')
    for k,v in words:
        if k=='word' and v in FORBIDDEN and v!='REPLACE':problems.append(f'Comando com efeito ou não permitido: {v}')
    for i,(k,v) in enumerate(words[:-1]):
        if v=='FOR' and words[i+1][1] in ('UPDATE','SHARE','NO','KEY'):problems.append('Bloqueio de linhas (FOR UPDATE) não permitido')
    # CTEs declaradas: nome [ (colunas) ] AS (
    ctes=set()
    if words[0][1]=='WITH':
        depth=0
        for i,(k,v) in enumerate(toks):
            if v=='(':depth+=1
            elif v==')':depth-=1
            elif depth==0 and k in ('word','quoted') and i and (words[i-1][1] in ('WITH','RECURSIVE',',')) and v.upper()!='RECURSIVE':ctes.add(v.strip('"`[]').lower())
    refs=[];state=[False]
    for i,(k,v) in enumerate(words):
        if v=='(' and k=='op':state.append(False);continue
        if v==')' and k=='op':
            if len(state)>1:state.pop()
            continue
        if k=='word' and v in ('FROM','JOIN'):
            if v=='FROM' and any(t[1] in ('EXTRACT','TRIM','SUBSTRING') for t in words[max(0,i-4):i]) and len(state)>1:continue
            state[-1]='table';continue
        if k=='word' and v in ('WHERE','GROUP','ORDER','ON','USING','HAVING','LIMIT','UNION','SELECT','WINDOW'):state[-1]=False;continue
        if v==',' and state[-1]=='alias':state[-1]='table';continue
        if state[-1]=='table' and k in ('word','quoted') and v not in ('LATERAL','ONLY'):
            name=toks[i][1].strip('"`[]')
            j=i
            while j+2<len(toks) and toks[j+1][1]=='.':name+='.'+toks[j+2][1].strip('"`[]');j+=2
            if not (i>=1 and toks[i-1][1]=='.'):refs.append(name.lower())
            state[-1]='alias'
    external=sorted({r for r in refs if r not in ctes})
    if tables is not None:
        out=[r for r in external if r not in {t.lower() for t in tables}]
        if out:problems.append('Relação fora dos metadados autorizados: '+', '.join(out))
    for i,(k,v) in enumerate(toks[:-1]):
        if k in ('word','quoted') and toks[i+1][1]=='(' and v.upper() not in KEYWORDS and v.strip('"`[]').lower() not in ctes and v.lower() not in FUNCTIONS and v.upper() not in FORBIDDEN:
            problems.append(f'Função fora da lista de leitura: {v}')
        if k=='word' and v.upper()=='REPLACE' and toks[i+1][1]!='(':problems.append('Comando com efeito ou não permitido: REPLACE')
    W={v for k,v in words if k=='word'};O={v for k,v in toks if k=='op'}
    ticks=any(k=='quoted' and v[0]=='`' for k,v in toks)
    rule=lambda bad,msg:problems.append(f'{dialect}: {msg}') if bad else None
    if dialect=='PostgreSQL':rule(why:=ambigua(sql),why)
    my=dialect.startswith('MySQL') or dialect=='MariaDB'
    if dialect=='MySQL 5.7':
        rule('WITH' in W,'CTE (WITH) só existe a partir do MySQL 8.0');rule('OVER' in W,'função de janela só existe a partir do MySQL 8.0')
    rule('LIMIT' in W and dialect in ('Oracle','SQL Server'),'LIMIT não existe; use '+('FETCH FIRST n ROWS ONLY' if dialect=='Oracle' else 'TOP ou OFFSET FETCH'))
    rule('TOP' in W and dialect!='SQL Server','TOP é específico do SQL Server')
    rule('ILIKE' in W and dialect!='PostgreSQL','ILIKE é específico do PostgreSQL')
    rule('::' in O and dialect!='PostgreSQL','conversão com :: é específica do PostgreSQL; use CAST')
    rule(ticks and not my and dialect!='SQLite','crase não delimita identificadores; use aspas duplas')
    rule('FULL' in W and my,'FULL JOIN não é suportado')
    rule('FETCH' in W and (my and dialect!='MariaDB' or dialect=='SQLite'),'FETCH FIRST não é suportado; use LIMIT')
    rule(bool({'IFNULL'}&W) and dialect in ('PostgreSQL','Oracle','SQL Server'),'IFNULL não existe; use COALESCE')
    rule('NVL' in W and dialect not in ('Oracle','MariaDB'),'NVL não existe; use COALESCE')
    if ('op','*') in toks and any(toks[i][1].upper()=='SELECT' and toks[i+1][1]=='*' for i in range(len(toks)-1)):warn.append('SELECT * dificulta contrato de colunas')
    if 'ORDER' not in W:warn.append('Sem ORDER BY: a paginação aplica a ordenação escolhida na tela')
    return dict(ok=not problems,problems=list(dict.fromkeys(problems)),warnings=warn,tables=external,ctes=sorted(ctes),params=params(sql),dialect=dialect)


def bind(sql,dialect):
    """Converte :nome para o marcador do driver, preservando textos e comentários."""
    if dialect!='PostgreSQL':return sql.rstrip().rstrip(';')
    return ''.join(f'%({v[1:]})s' if k=='param' else v.replace('%','%%') for k,v in lex(sql)).rstrip().rstrip(';')
