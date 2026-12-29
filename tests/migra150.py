"""Etapa 150 · registros de antes viram conexões do cadastro único. Em instância descartável: volta a marca para 0029, grava registros no formato antigo e migra de verdade.
Uso: . ./engine.sh; python3 -B tests/migra150.py <instância>"""
import json,sys,uuid
sys.path[:0]=['tests','.']
from apoio123 import Instance
t=Instance(sys.argv[1]);S=uuid.uuid4().hex[:5]
if t.sql('select count(*) from people where owner')=='0':t.sql("insert into people(person,name,login,owner) values('Pdonoinstancia','Marta Reis','marta',true)")
O=t.sql('select person from people where owner')
A=t.python(f"""
import people
from catalog import connect,dict_row
with connect() as db:
    c=db.cursor(row_factory=dict_row);print(people.create_factory(c,{O!r},'Fábrica Antiga {S}','Geral','Produto'))""").splitlines()[-1]
org=t.sql(f"select org_id from lab_orgs where project='{A}'");ids={k:str(uuid.uuid4()) for k in ('fila','parada','velha','pessoal','revogada')}
def log(area,info):t.sql(f"insert into admin_log(org,actor,area,action,info) values('{org}','{O}','{area}','teste',$j${json.dumps(info,ensure_ascii=False)}$j$::jsonb)")
prov=lambda i,name,on:dict(kind='provider',id=i,project=A,env='staging',name=name,ref='',adapter='fake',budget=7,quota=3,enabled=on,author=O)
log('Gateway de IA',prov(ids['fila'],'antigo',True));log('Gateway de IA',prov(ids['parada'],'parado',True));log('Gateway de IA',prov(ids['parada'],'parado',False))
old=lambda i,p,**k:dict(item=dict(dict(id=i,provider=p,account='conta '+p,model='modelo-x',region='br',quota=5,used=2,expires='2030-01-01',scope=A,owner=O,status='Configurado',real='Não verificado',enabled=False,last=None),**k))
log('IA · Conexões',old(ids['velha'],'OpenAI'));log('IA · Conexões',old(ids['pessoal'],'Claude Code'));log('IA · Conexões',old(ids['revogada'],'Groq',status='Revogado'))
log('IA · Modelos e perfis',dict(item=dict(id=str(uuid.uuid4()),profile='Análise',connection=ids['velha'],model='modelo-antigo',revision='r1',parameters='',context=4096,output=512,tools=False,structured=True,embeddings=False,unit='BRL por milhão de tokens',price=1.5,pricing='2026-12-01',policy='Sintéticos',variant='A',verified=[],status='Informado',by=O)))
before=int(t.sql('select count(*) from admin_log'));t.sql("update alembic_version set version_num='0029'")
up=lambda:t.docker('run','--rm','--network',t.project+'_default','--volumes-from',t.project+'-migrate-1',*[x for e in json.loads(t.docker('inspect',t.project+'-migrate-1'))[0]['Config']['Env'] if e.startswith(('FORGEIA','DB','PG')) for x in ('-e',e)],json.loads(t.docker('inspect',t.project+'-migrate-1'))[0]['Image'],'alembic','upgrade','head')
up();got=int(t.sql('select count(*) from admin_log'))-before;assert got==5,got
row=lambda i:json.loads(t.sql(f"select info->'item' from admin_log where area='IA · Conexões' and info->'item'->>'id'='{i}' order by seq desc limit 1"))
f=row(ids['fila']);assert (f['provider'],f['teto'],f['fila']['budget'],f['fila']['quota'],f['fila']['enabled'])==('Simulador',7,7,3,True);assert row(ids['parada'])['fila']['enabled'] is False
v=row(ids['velha']);assert v['teto'] is None and v['situacao']=='Não verificada' and not {'quota','used','region','enabled'}&set(v) and v['account']=='conta OpenAI';assert row(ids['revogada'])['status']=='Revogado'
assert t.sql("select count(*) from pg_class where relname in ('admin_log','lab_orgs','event_outbox','live_clock') and not relforcerowsecurity")=='0'
# De novo: nada a fazer.
t.sql("update alembic_version set version_num='0029'");up();assert int(t.sql('select count(*) from admin_log'))-before==5
out=t.python(f"""
import access,admin,evo,people
from catalog import connect,dict_row
with connect() as db:
    c=db.cursor(row_factory=dict_row);people.enter(c,{A!r},{O!r});v=admin.manage(c,{A!r},{O!r},admin.Operation(area='IA · Conexões',op='list',args=dict(),expected=0))
    for r in v['records']:print(r['provider'],'|',r['situacao'],'|',r['impede'],'|',[(m['modelo'],m['trabalho'],m['preco'][:18]) for m in r['modelos']])""")
assert out.count('|')==15 and "('modelo-antigo', 'Análise', 'Custo desconhecido')" in out and 'Claude Code | Fora de uso' in out and 'OpenAI | Não verificada | Defina o teto' in out and 'Groq | Revogada' in out,out;print(out);print('migra150 OK: 5 registros antigos no cadastro único, nenhum repetido, regra de leitura de volta')
