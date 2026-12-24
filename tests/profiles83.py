"""Etapa 83 · personalidades, especializações, DBA, avaliação e roteamento. Roda no contêiner da API (simulação)."""
import json,uuid
import admin,databases48,profiles83 as P,roster
from catalog import connect,dict_row
from fastapi import HTTPException
tag=uuid.uuid4().hex[:6]


def call(area,op='list',actor='Ana',project='Aurora',**args):
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        view=admin.manage(c,project,actor,admin.Operation(area=area))
        if op=='list':return view
        return admin.manage(c,project,actor,admin.Operation(area=area,op=op,args=args,expected=view['version']))


def refused(status,fn,text=''):
    try:fn()
    except HTTPException as e:
        assert e.status_code==status and text in str(e.detail),(e.status_code,e.detail)
        return e.detail
    raise AssertionError('esperava recusa '+text)


pf=lambda op='list',**a:call(P.AREA,op,**a)
# Dados iniciais idempotentes.
first=pf('seed');second=pf('seed')
assert second=={'created':0,'agents':[]},second
v=pf()
assert len(v['levels'])>=9 and {x['name'] for x in v['levels']}>={l[0] for l in P.LEVELS}
assert {x['name'] for x in v['collections']}>=set(P.COLLECTIONS) and all(x['sources']==[] for x in v['collections'])
names={x['name']:x for x in v['profiles'] if x['alias'].startswith(('dba-','pers-')) and x['state']=='Ativo'}
dba=names['DBA Multiplataforma']
assert P.DBA_MD.strip() in dba['instructions'] and dba['state']=='Ativo'
dbas={x['name']:x['agent'] for x in v['cards']}
assert set(dbas)>={n for n,_,_ in P.DBA_AGENTS},dbas
import google83
assert {n for n,_,_ in google83.PERSONAS}<={x['name'] for x in v['profiles']}
print('Seed idempotente:',len(v['levels']),'níveis,',len(v['profiles']),'perfis,',len(v['collections']),'coleções,',len(dbas),'agentes DBA')
# Herança, combinação, conflito e ciclo.
def base(**k):
    d=dict(type='Especialização',owner='Ana',alias='t-'+uuid.uuid4().hex[:8],name='Teste '+uuid.uuid4().hex[:4])
    d.update(k);return d
a=pf('create',**base(limits='Somente leitura',autonomy='Júnior'))['id']
b=pf('create',**base(limits='Pode propor DDL',autonomy='Sênior'))['id']
combo=pf('create',**base(parents=[a,b],behaviors=['analítico','orientado a custos']))['id']
eff=next(x for x in pf()['profiles'] if x['id']==combo)['effective']
assert set(eff['conflicts'])=={'autonomy','limits'},eff['conflicts']
pf('activate',id=a);pf('activate',id=b)
refused(409,lambda:pf('activate',id=combo),'Conflito')
pf('edit',id=combo,version=1,limits='Somente leitura',autonomy='Júnior')
pf('activate',id=combo)
refused(409,lambda:pf('edit',id=a,version=1,parents=[combo]),'Ciclo')
refused(409,lambda:pf('edit',id=combo,version=1,description='x'),'Versão')
refused(422,lambda:pf('create',**base(instructions='senha: 123')),'segredos')
refused(422,lambda:pf('create',**base(competences=[dict(competence='CTE',vendor='MySQL',version='9.9',level='Pleno')])))
c2=pf('clone',id=dba['id'],name='DBA clone '+tag,alias='dba-clone-'+tag)['id']
assert next(x for x in pf()['profiles'] if x['id']==c2)['instructions']==dba['instructions']
print('Herança, combinação, conflito, ciclo, versão, segredo e clone OK')
# Exportação e importação sem segredos; importado entra como rascunho.
exp=pf('export',ids=[dba['id']])
assert 'password' not in json.dumps(exp).lower()
imp=pf('import',**exp)['ids']
got=next(x for x in pf()['profiles'] if x['id']==imp[0])
assert got['state']=='Rascunho' and got['instructions']==dba['instructions'] and got['alias']!=dba['alias'] and got['name']!=dba['name']
pf('archive',id=got['id'])
# Atribuição: personalidade principal + especializações. Perfil não concede permissão.
rui=next(k for k,n in pf()['agents'].items() if n=='Rui agente')
pers=names['Analítico orientado a evidências']['id']
refused(422,lambda:pf('assign',agent=rui,principal=dba['id']),'Personalidade')
pf('assign',agent=rui,principal=pers,specializations=[combo])
import kits57
with connect() as db:
    c=db.cursor(row_factory=dict_row)
    import backlog;backlog.context(c,'Aurora','Ana')
    org=c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id']
    before=kits57.effective(kits57.state(c,'Aurora'),rui,roster.roster(c,org,'Aurora'))
assert 'Somente leitura' in pf('card',agent=rui)['effective']['limits']
print('Exportação/importação, atribuição e permissões inalteradas pelo perfil OK',before['tools'])
# Avaliações em bases descartáveis com gabarito.
res={}
for name in ('Ricardo DBA','André DBA','Bruno DBA'):
    res[name]=pf('evaluate',agent=dbas[name],exercise='mysql57-otimizacao')
assert res['André DBA']['score']==100 and res['Bruno DBA']['score']<100  # Bruno declara 5.7, mas a avaliação mostra lacuna
r=res['Ricardo DBA']
assert r['score']<100 and not next(x for x in r['checks'] if 'janela' in x['check'])['ok'],r
assert 'OVER' not in res['André DBA']['answer'] and 'WITH' not in res['André DBA']['answer']
ora=pf('evaluate',agent=dbas['Fernanda DBA'],exercise='oracle-modelagem')
assert ora['score']==100,ora['checks']
mig=pf('evaluate',agent=dbas['Rafael DBA'],exercise='mssql-para-postgresql')
assert mig['score']==100 and 'LIMIT 2' in mig['answer'],mig
print('Avaliações: MySQL 5.7 André 100, Bruno',res['Bruno DBA']['score'],', Ricardo',r['score'],'(função de janela); Oracle',ora['score'],'; SQL Server→PostgreSQL',mig['score'])
m={x['competence']:x for x in pf()['matrix'] if x['name']=='Ricardo DBA' and x['vendor']=='MySQL'}
assert m['consultas e alterações']['level']=='Sênior' and m['consultas e alterações']['status']=='declarada, sem avaliação'
assert m['consultas lentas']['level'] is None and m['consultas lentas']['evaluated']<100 and m['consultas lentas']['status']=='avaliada'
# Roteamento: permissão antes da nota.
with connect() as db:
    c=db.cursor(row_factory=dict_row)
    view=admin.manage(c,'Aurora','Ana',admin.Operation(area=databases48.AREA))
    alias='pg-dba-'+tag
    admin.manage(c,'Aurora','Ana',admin.Operation(area=databases48.AREA,op='register',expected=view['version'],args=dict(
        databases48.template('PostgreSQL'),alias=alias,sector=view['sector'],default=False,
        agents=[dbas['Bruno DBA'],dbas['Ricardo DBA']])))
rt=pf('route',exercise='mysql57-otimizacao')
assert rt['chosen']==dbas['André DBA'],rt
ra=pf('route',exercise='mysql57-otimizacao',alias=alias)
andre=next(x for x in ra['candidates'] if x['name']=='André DBA')
assert ra['chosen']==dbas['Bruno DBA'] and not andre['eligible'] and andre['demonstrated']==100,ra
refused(403,lambda:pf('route',exercise='mysql57-otimizacao',alias=alias,manual=dbas['André DBA']))
assert pf('route',exercise='mysql57-otimizacao',alias=alias,manual=dbas['Ricardo DBA'])['chosen']==dbas['Ricardo DBA']
print('Roteamento: André (nota 100) sem autorização no alias excluído; Bruno escolhido; escolha manual restrita aos autorizados')
# Isolamento e permissão.
assert not [x for x in pf(actor='Bia',project='Boreal')['profiles'] if x['id'] in (dba['id'],combo)]
refused(403,lambda:pf('create',actor='Carla',**base()))
card=pf('card',agent=dbas['André DBA'])
assert card['evaluations'] and 'não concede' in card['permissions']
print(tag,'personalidades, DBA, avaliação, roteamento e isolamento OK')
