"""Etapa 120 · fábrica criada em banco, funções compartilhadas, vínculo, isolamento, worker, cofre e recusas.
Roda só em banco descartável: sh tests/descartavel120.sh rodar <instância> tests/pessoas120.py"""
import os,uuid
from fastapi import HTTPException
from psycopg import Error
from psycopg.types.json import Jsonb
import access,admin,agents,backlog as b,catalog,evo,jobs,library,people,providers,scheduler,support89
from catalog import connect,dict_row
assert os.path.isdir('/tests'),'use o banco descartável'
S=uuid.uuid4().hex[:5];letters=''.join(chr(97+int(k,16)) for k in S)
def tx(fn,who=None,project=None):
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        if who:people.enter(c,project,who)
        return fn(c)
def no(code,fn,who=None,project=None):
    """Recusa pela aplicação (código) ou pelo banco (nome do erro). A transação inteira é desfeita."""
    try:tx(fn,who,project)
    except HTTPException as e:assert e.status_code==code,(e.status_code,e.detail);return e.detail
    except Error as e:assert type(e).__name__==code,(type(e).__name__,str(e));return str(e)
    raise AssertionError('aceitou')

# 1 · Fábrica de nome livre, criada por dono; chave gerada só com letras.
NAME='Fábrica São João '+S
no(422,lambda c:people.create_factory(c,'Ana',' '));no(422,lambda c:people.create_factory(c,'Ana',NAME,'Geral','Chefe'));no(403,lambda c:people.create_factory(c,'Lia',NAME));no(403,lambda c:people.create_factory(c,'Ninguem',NAME))
F=tx(lambda c:people.create_factory(c,'Ana',NAME,'Pedidos','Produto'))
assert F.isascii() and F.isalpha() and F not in NAME;no(409,lambda c:people.create_factory(c,'Ana',NAME.upper()))
def crew(c):
    out={}
    for key,(name,function,lead) in dict(a1=('Íris Conceição','Autoria',True),a2=('Zeca Müller','Autoria',False),e1=('Noé Lima','Engenharia',False),e2=('Rita Sá','Engenharia',False),o1=('Gil Paz','Operações',True),q1=('Nair Luz','QA',True)).items():
        out[key]=people.add_person(c,F,name,key+letters,f'{key}.{S}@example.invalid');people.link(c,F,out[key],function,lead=lead)
    return out
P=tx(crew,'Ana',F)
no(409,lambda c:people.add_person(c,F,'Outra','A1'+letters),'Ana',F);no(422,lambda c:people.add_person(c,F,'x'),'Ana',F);no('InsufficientPrivilege',lambda c:people.add_person(c,F,'Pessoa'),P['a1'],F)
no('InsufficientPrivilege',lambda c:c.execute("INSERT INTO people(person,name,owner) VALUES('Intruso','Intruso',true)"),P['a1'],F)
no('RaiseException',lambda c:c.execute('UPDATE people SET person=%s WHERE person=%s',('Trocada',P['a1'])),'Ana',F);no('RaiseException',lambda c:c.execute('UPDATE factories SET vault=%s WHERE project=%s',('arquivo',F)),'Ana',F)
assert tx(lambda c:c.execute('UPDATE factories SET name=%s WHERE project=%s',(NAME+' II',F)).rowcount,'Ana',F)==1

# 2 · Entrada: chave, login e e-mail, com maiúsculas; fora disso, nada.
for k in (P['a1'],'A1'+letters,f'A1.{S}@Example.invalid'):assert access.authenticate(k,None)['person']==P['a1']
w=access.authenticate('Ana',None);K=[f['project'] for f in w['factories']];assert w['project']==K[0]=='Aurora' and K[-1]==F,K;assert access.authenticate('Ana',None,F)['factory']==NAME+' II'
for bad in (lambda c:access.authenticate('nao-existe',None),lambda c:access.authenticate(P['a1'],None,'Aurora'),lambda c:access.authenticate(P['a1'],'convite-errado'),lambda c:access.authenticate(['Ana'],None)):no(403,bad)
seen=tx(lambda c:people.login(c,'ana'));assert set(seen)=={'person','status','factories'}

# 3 · Sem regras, a fábrica diz o que falta; com regras aprovadas, segue até o trabalho concluído.
T=b.Ticket(problema='Pedido sem filtro',objetivo='Filtrar pedidos por situação',perfis='Atendimento',fluxo='Abrir pedidos',regras='Só pedidos ativos',referencias='P-01',prioridade='Alta',responsavel=P['a1'],dependencias=[])
def go(who,action,n,code='D01',content=None):return tx(lambda c:b.execute(c,F,who,b.Command(action=action,code=code,expected=n,key=f'{code}-{n}-{who}'[:40],reason='Motivo',evidence='Evidência',content=content)),who,F)
ev=go(P['a1'],'Cadastrar',0,content=T);assert ev['module']=='Pedidos' and ev['project']==F and ev['actor']==P['a1']
order=lambda c,**k:jobs.manage(c,F,P['a1'],jobs.Order(**dict(dict(code='D01',version=1,action='solicitar',specialty='Analista'),**k)))
text=no(409,order,P['a1'],F);assert 'Cadastre e aprove: regras globais' in text and 'incompleto' not in text;print('Orientação:',text)
text=no(409,lambda c:catalog.run(c,F,P['a1'],catalog.Action(op='open',text='Atividade')),P['a1'],F);assert text.startswith('Faltam regras aprovadas nesta fábrica')
BODY=dict({'global':dict(formato='JSON',nivel='obrigatória'),'sistema':dict(formato='XML',nivel='preferência'),'modulo':dict(limite=80,nivel='obrigatória'),'metamodelo':dict(entidades=[dict(nome='pedido',atributos=[dict(nome='situacao')])]),'fisico':dict(relacoes=['item.id → pedido.id']),'codigo':dict(regras=['Validar antes de gravar'])})
def write(kind,data):return lambda c:c.execute('INSERT INTO ledger(project,module,actor,kind,data) VALUES(%s,%s,lab_person(),%s,%s) RETURNING id',(F,'Pedidos',kind,Jsonb(data))).fetchone()['id']
for k,v in BODY.items():
    d=tx(write('document',dict(key=k,version=1,body=v,critical=False)),P['a1'],F);tx(write('approval',dict(document=d,reason='Revisado')),P['q1'],F)
no('InsufficientPrivilege',write('approval',dict(document=d,reason='x')),P['a2'],F)
made=tx(order,P['a1'],F)['jobs'][0]
def work(c):
    job=scheduler.claim(c);assert job and job['project']==F,job and job['project']
    assert scheduler.verify_package(c,job);out=providers.run(job['payload']);assert scheduler.finish(c,job,out.model_dump());return job
others=tx(lambda c:(scheduler.scheduler(c),c.execute("SELECT count(*) n FROM jobs WHERE state IN ('fila','executando')").fetchone()['n'])[1])
job=None
with connect() as db:   # trabalhos de outras fábricas na cópia ficam fora desta transação de prova
    c=db.cursor(row_factory=dict_row);scheduler.scheduler(c);c.execute("UPDATE jobs SET available=now()+interval '1 day' WHERE state='fila' AND project<>%s",(F,));c.execute("UPDATE jobs SET state='pausado',slot=NULL,lease=NULL,token=NULL WHERE state='executando' AND project<>%s",(F,));job=work(c)
done=tx(lambda c:c.execute('SELECT state,result FROM jobs WHERE id=%s',(job['id'],)).fetchone(),P['a1'],F);assert done['state']=='concluído' and done['result']['responsavel']=='Ana'

# 4 · Duas pessoas na mesma função; quem fez não aprova; quem responde precisa ser indicado.
go(P['a1'],'Especificar',1);no(403,lambda c:b.execute(c,F,P['a2'],b.Command(action='Aprovar',code='D01',expected=2,key='k'*8,reason='r',evidence='e')),P['a2'],F)
go('Ana','Aprovar',2);go(P['a2'],'Planejar',3)                  # a segunda autora assume o plano
assert go(P['e2'],'Aprovar',4)['actor']==P['e2'];go(P['a1'],'Programar',5)
tx(lambda c:people.link(c,F,P['a1'],'Engenharia'),'Ana',F)     # a autora muda de função: ainda assim não aprova o que fez
no(403,lambda c:b.execute(c,F,P['a1'],b.Command(action='Aprovar',code='D01',expected=6,key='x'*8,reason='r',evidence='e')),P['a1'],F)
assert go(P['e1'],'Aprovar',6)['state']==b.I
tx(lambda c:people.link(c,F,P['a1'],'Autoria',lead=True),'Ana',F)
assert 'Indique quem responde' in no(409,lambda c:people.holder(F,'Engenharia'),'Ana',F);tx(lambda c:people.link(c,F,P['e2'],'Engenharia',lead=True),'Ana',F)
assert tx(lambda c:people.holder(F,'Engenharia'),'Ana',F)==P['e2'];tx(lambda c:people.link(c,F,P['e1'],'Engenharia',lead=True),'Ana',F);assert tx(lambda c:people.holder(F,'Engenharia'),'Ana',F)==P['e1']
q=evo.call(F,'Ana',support89.AREA,'setup');assert q['filas']==3

# 5 · Pessoa de duas fábricas só vê a ativa; o banco recusa leitura e escrita cruzadas na mesma conexão.
def crossed(c):
    count=lambda t,p:c.execute(f'SELECT count(*) n FROM {t} WHERE project=%s',(p,)).fetchone()['n'];T=('demand_events','queue_members','jobs','lab_orgs','factories','projects','modules')
    people.enter(c,F,'Ana');here=[count(t,F) for t in T];there=[count(t,'Aurora') for t in T];org=c.execute('SELECT org_id FROM lab_orgs').fetchall();logs=c.execute('SELECT count(*) n FROM admin_log').fetchone()['n']
    assert all(here) and not any(there) and len(org)==1,(here,there);people.enter(c,'Aurora','Ana');assert not count('demand_events',F) and count('demand_events','Aurora') and c.execute('SELECT count(*) n FROM admin_log').fetchone()['n']!=logs
    return org[0]['org_id']
org=tx(crossed)
no('InsufficientPrivilege',lambda c:c.execute('INSERT INTO admin_log(org,actor,area,action,info) VALUES(%s,%s,%s,%s,%s)',(org,'Ana','x','x','{}')),'Ana','Aurora')
no('InsufficientPrivilege',lambda c:c.execute("INSERT INTO queue_members(project,person,responsibility) VALUES(%s,'Lia','Autoria')",(F,)),'Ana','Aurora')
no('InsufficientPrivilege',lambda c:c.execute("INSERT INTO queue_members(project,person,responsibility) VALUES(%s,%s,'QA')",(F,'Lia')),P['a1'],F);no(403,lambda c:people.enter(c,F,'Lia'));no(403,lambda c:people.enter(c,'Boreal','Ana'))
assert tx(lambda c:c.execute('SELECT count(*) n FROM people').fetchone()['n'])==0  # sem contexto, nada
assert {'Eva','Bia'}.isdisjoint(r['person'] for r in tx(lambda c:c.execute('SELECT person FROM people').fetchall(),'Lia','Aurora'))
page=evo.call(F,'Ana',support89.AREA);assert 'Aurora' not in str(page) and 'Lia' not in str(page)

# 6 · Cofre: derivado por fábrica, estável, diferente das demais; as duas antigas seguem com o próprio arquivo.
k=tx(lambda c:library.secret(org,F,'ref-1'),'Ana',F);assert len(k)==32 and k==tx(lambda c:library.secret(org,F,'ref-1'),P['a1'],F)!=tx(lambda c:library.secret(org,F,'ref-2'),'Ana',F)
old=lambda c:(library.secret(o:=c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id'],'Aurora','ref-1'),__import__('hmac').digest(open('/run/secrets/library_Aurora','rb').read(),f'{o}/ref-1'.encode(),'sha256'));a_,b_=tx(old,'Ana','Aurora');assert a_==b_!=k

# 7 · Vínculo encerrado: a pessoa deixa de entrar e de decidir; o histórico continua com a chave e o nome dela.
g=access.authenticate(P['a2'],None)['generation'];tx(lambda c:people.unlink(c,F,P['a2']),'Ana',F)
no(403,lambda c:access.authenticate(P['a2'],None));no(403,lambda c:access.check(c,F,P['a2'],'Ler',g));no(404,lambda c:people.unlink(c,F,P['a2']),'Ana',F)
assert [e['actor'] for e in tx(lambda c:b.history(c)['D01'],'Ana',F)][3]==P['a2'];assert tx(lambda c:(P['a2'] in people.names(F),people.label(F,P['a2'])),'Ana',F)==(False,'Zeca Müller')
tx(lambda c:people.link(c,F,P['a2'],'Autoria'),'Ana',F);assert access.authenticate(P['a2'],None)['generation']>g
tx(lambda c:c.execute("UPDATE people SET status='Bloqueado' WHERE person=%s",(P['a2'],)),'Ana',F);no(403,lambda c:access.authenticate(P['a2'],None))
tx(lambda c:people.link(c,F,P['o1'],'Operações',roles=['Administrador','Gestor','Operador','Aprovador'],lead=True),'Ana',F)
for change in ("status='Ativo'","owner=true"):no('RaiseException',lambda c:c.execute(f'UPDATE people SET {change} WHERE person=%s',(P['a2'],)),P['o1'],F)
no(403,lambda c:people.create_factory(c,P['o1'],'Outra '+S))
# 8 · Sem função: participa e lê, mas não decide nem edita.
v=tx(lambda c:(lambda n:(people.link(c,F,n),n)[1])(people.add_person(c,F,'Só Leitura')),'Ana',F);assert access.authenticate(v,None)['job']=='';tx(lambda c:access.check(c,F,v,'Ler'));no(403,lambda c:access.check(c,F,v,'Editar'))
assert tx(lambda c:b.execute(c,F,v,b.Command(action='Consultar')),v,F)['options']['D01']=={}
print('pessoas120 OK ·',F)
