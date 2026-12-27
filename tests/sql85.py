"""Etapa 85 · biblioteca SQL: análise léxica, prévias sem execução, leitura real, timeout, cancelamento, máscara, exportação e agente."""
import base64,io,json,time,uuid,zipfile
from unittest.mock import patch
import databases48,evo,sql85,sqltext85 as t
from fastapi import HTTPException
A=sql85.AREA;tag=uuid.uuid4().hex[:6]
def go(op='list',who='Ana',p='Aurora',area=A,**k):return evo.call(p,who,area,op,k)
def denied(code,*a,**k):
    try:go(*a,**k)
    except HTTPException as e:assert e.status_code==code,(e.status_code,e.detail);return str(e.detail)
    raise AssertionError('esperava recusa')
def wait(ticket,who='Ana'):
    for _ in range(80):
        r=go('result',who,ticket=ticket)
        if r['state']!='Executando':return r
        time.sleep(.05)
    raise AssertionError('sem término')
# Análise por tokens: textos e comentários não são comandos; efeitos e truques são recusados.
ok=lambda s,d='PostgreSQL',tb=None:t.analyse(s,d,tb)
assert ok("SELECT 'DELETE; DROP' AS x -- update\n")['ok']
for bad in ("DELETE FROM sample","SELECT 1; SELECT 2","WITH x AS (DELETE FROM sample RETURNING id) SELECT * FROM x","SELECT * INTO y FROM sample","SELECT pg_sleep(9)","SELECT id FROM sample FOR UPDATE","EXPLAIN ANALYZE SELECT 1","SELECT nextval('s')","SELECT (1"):
    assert not ok(bad)['ok'],bad
assert 'fora dos metadados' in ' '.join(ok('SELECT * FROM pg_catalog.pg_authid',tb=['sample'])['problems'])
assert ok('WITH a AS (SELECT id FROM sample) SELECT a.id FROM a JOIN sample s ON s.id=a.id',tb=['sample'])['ok']
assert not ok('SELECT x.id FROM sample s, segredo x',tb=['sample'])['ok']
for d,s in (('MySQL 5.7','WITH a AS (SELECT 1) SELECT * FROM a'),('MySQL 5.7','SELECT ROW_NUMBER() OVER (ORDER BY id) FROM t'),('Oracle','SELECT id FROM t LIMIT 1'),('SQL Server','SELECT id FROM t LIMIT 1'),('SQLite','SELECT TOP 1 id FROM t'),('MySQL 8',"SELECT id::text FROM t"),('PostgreSQL','SELECT `id` FROM t'),('MariaDB','SELECT * FROM a FULL JOIN b ON a.i=b.i')):
    assert not ok(s,d)['ok'],(d,s)
for d,s in (('MySQL 8','WITH a AS (SELECT 1 n) SELECT ROW_NUMBER() OVER (ORDER BY n) FROM a'),('Oracle','SELECT id FROM t ORDER BY id FETCH FIRST 5 ROWS ONLY'),('SQL Server','SELECT TOP 5 [id] FROM t ORDER BY id'),('MySQL 5.7','SELECT `id` FROM t ORDER BY id LIMIT 5')):
    assert ok(s,d)['ok'],(d,ok(s,d))
f=t.fmt("select id,label from sample where id>:a and label like 'x  y' order by id")
assert f=="SELECT id, label\nFROM sample\nWHERE id > :a\n  AND label LIKE 'x  y'\nORDER BY id\n",f
assert t.fmt(f)==f
assert t.bind("SELECT ':a %' FROM t WHERE x=:a",'PostgreSQL')=="SELECT ':a %%' FROM t WHERE x=%(a)s"
print('Análise léxica: sete dialetos, 9 comandos com efeito recusados, formatação estável')
pg,lite='pg85-'+tag,'lite85-'+tag
agent=next(k for k,v in go(area=databases48.AREA)['agents'].items() if v.split(' · ')[0]=='João')
for alias,engine in ((pg,'PostgreSQL'),(lite,'SQLite')):
    go('register',area=databases48.AREA,**databases48.template(engine),alias=alias,sector='Requisitos',default=False,agents=[agent])
SQL="SELECT id, demand, state FROM work_items WHERE id > :minimo ORDER BY id"
base=dict(name='Itens por etapa '+tag,slug='itens-'+tag,folder='Operação',description='Lista itens fictícios de trabalho.',goal='Conferir a fila.',category='Fila',module='Clientes',alias=pg,dialect='PostgreSQL',sql=SQL,params=dict(minimo='inteiro'),columns=['id','demand','state'],masked=['demand'],entities=['Cliente'],tags=['fila'],sectors=['Requisitos'])
# Abrir, formatar, validar e documentar não tocam o banco.
with patch.object(databases48,'connection',side_effect=AssertionError('tocou o banco')):
    q=go('save',**base,base=0)
    go('open',id=q['id']);go('format',sql=SQL);go('validate',sql=SQL,dialect='PostgreSQL')
    doc=go('document',id=q['id'])['markdown'];assert '## Parâmetros' in doc and '(mascarada)' in doc
    go()
print('Prévias de código e documentação: nenhuma conexão aberta')
assert 'concorrente' in denied(409,'save',**base,base=0)
assert 'Declare' in denied(422,'save',**dict(base,params={}),base=1)
meta=go('metadata',alias=pg);assert 'responsible' not in [c['name'] for c in meta['physical']['work_items']['columns']] and meta['conceptual']['entities']['Cliente']
r=wait(go('run',id=q['id'],values=dict(minimo='2'),limit=3)['ticket'])
assert r['state']=='Concluída' and [x[0] for x in r['rows']]==[3,4,5] and r['rows'][0][1]=='D***' and r['more'],r
r2=wait(go('run',id=q['id'],values=dict(minimo=0),limit=2,order='id',desc=True,filter='Concl',filter_column='state')['ticket']);assert [x[0] for x in r2['rows']]==[9,8]
assert 'mascarada' in denied(403,'run',id=q['id'],values=dict(minimo=0),filter='D1',filter_column='demand')
assert 'inteiro' in denied(422,'run',id=q['id'],values=dict(minimo='1 OR 1=1'))
print('Leitura real com parâmetro vinculado, máscara, filtro e ordenação')
assert denied(422,'run',**dict(base,sql='DELETE FROM work_items',params={},columns=['id'],masked=[]),values={})
x=wait(go('run',**dict(base,sql='SELECT responsible FROM work_items',params={},columns=['responsible'],masked=[]),values={})['ticket']);assert x['state']=='Falha' and 'InsufficientPrivilege' in x['error'],x
slow=dict(base,sql='WITH RECURSIVE r(n) AS (SELECT 1 UNION ALL SELECT n + 1 FROM r) SELECT count(*) AS n FROM r',params={},columns=['n'],masked=[])
x=wait(go('run',**slow,values={})['ticket']);assert x['state']=='Falha' and 'tempo limite' in x['error'],x
k=go('run',**dict(slow,alias=lite,dialect='SQLite'),values={})['ticket'];time.sleep(.3);go('cancel',ticket=k);x=wait(k);assert x['state']=='Cancelada',x
print('Escrita negada, coluna sem privilégio, tempo limite PostgreSQL e cancelamento SQLite')
assert 'incompatível' in denied(409,'run',id=q['id'],values=dict(minimo=1),alias=lite)
two=dict(base,sql='SELECT id, label FROM sample ORDER BY id',params={},columns=['id','label'],masked=['label'])
rows=[wait(go('run',**dict(two,alias=a,dialect=d),values={})['ticket'])['rows'] for a,d in ((pg,'PostgreSQL'),(lite,'SQLite'))]
assert rows[0]==rows[1]==[[1,'A***'],[2,'B***']]
p=wait(go('plan',id=q['id'],values=dict(minimo=1))['ticket']);assert 'Plan' in p['plan'][0] and 'Actual' not in json.dumps(p)
s=wait(go('sample',id=q['id'],values=dict(minimo=0))['ticket']);assert s['count']==5
files={f:base64.b64decode(go('export',ticket=k,format=f)['content']) for k in [go('run',id=q['id'],values=dict(minimo=0))['ticket']] for f in ('CSV','JSON','XLSX') if wait(k)}
assert files['CSV'].startswith(b'id,demand,state') and len(json.loads(files['JSON']))==9
assert '<f>' not in zipfile.ZipFile(io.BytesIO(files['XLSX'])).read('xl/worksheets/sheet1.xml').decode()
assert evo.to_csv(['a'],[['=1+1']]).endswith("'=1+1\n")
print('Troca de alias com o mesmo contrato, plano sem ANALYZE, amostra e exportação sem fórmulas')
assert denied(403,'grant','Carla',id=q['id'],agent=agent) and denied(409,'grant',id=q['id'],agent=agent)
denied(403,'approve',id=q['id']);go('approve','Rui',id=q['id'])
assert 'não liberada' in denied(403,'agent-run',agent=agent,slug=base['slug'],values=dict(minimo=1))
go('grant',id=q['id'],agent=agent)
a=wait(go('agent-run',agent=agent,slug=base['slug'],values=dict(minimo=7))['ticket']);assert a['count']==2
assert 'somente' in denied(422,'agent-run',agent=agent,slug=base['slug'],values=dict(minimo=7),sql='SELECT 1')
v2=go('save',**dict(base,description='Nova redação.'),base=1);go('approve','Rui',id=v2['id'])
denied(403,'agent-run',agent=agent,slug=base['slug'],values=dict(minimo=1))
assert not any(q['slug']==base['slug'] for q in go(who='Bia',p='Boreal')['records'])
go('status','Rui',id=v2['id'],to='Revogada')
print('Agente: liberação separada, versão fixada, sem SQL livre; nova versão exige nova liberação; Boreal isolado')
for alias in (pg,lite):go('revoke',area=databases48.AREA,id=next(r['id'] for r in go(area=databases48.AREA)['records'] if r['alias']==alias and r['active']))
print('sql85 OK',tag)
