"""Gestão de usuários. Só em instância descartável vazia de homologação. Uso: . ./engine.sh; python3 -B tests/usuarios126.py <instância>"""
import json,re,sys,time
from apoio123 import *
t=Instance(sys.argv[1]);ok=lambda x:print('·',x,flush=True);PASS='Jardim calmo às sete';NEW='Vento leve na varanda'
assert t.sql('select count(*) from people')=='0','use uma instância vazia'
code=json.loads(t.docker('exec',t.project+'-api-1','python','-B','convite.py'))['convite']
got=t.post('account/primeiro',dict(convite=code,nome='Marta Reis',email='marta@example.invalid',login='marta',senha=PASS,confirma=PASS));assert got[0]==200,got
O,jar,csrf=got[1]['person'],cookie(got),got[1]['csrf'];U=lambda op,**d:t.post('users/'+op,d,jar,csrf)
F=[]
for n in ('Fábrica Um','Fábrica Dois'):s,b,_=t.post('account/fabrica',dict(nome=n,funcao='Produto'),jar,csrf);assert s==200,b;F.append(b['project'])
t.post('account/trocar',dict(fabrica=F[0]),jar,csrf);A=lambda area,op,**d:t.post('admin/'+F[0],dict(area=area,op=op,args=d,expected=t.post('admin/'+F[0],dict(area=area),jar,csrf)[1]['version']),jar,csrf)
unit=A('Estrutura','create',kind='Unidade',name='Escritório A',owner=O)[1]['id'];sector=A('Estrutura','create',kind='Setor',name='Setor A',parent=unit,owner=O)[1]['id']
link=lambda perfis,alcance={},funcao='',f=0:dict(fabrica=F[f],funcao=funcao,perfis=perfis,alcance=alcance)
# 1 · Cinco pessoas com perfis diferentes: cada uma entra, troca a senha e vê só o seu menu.
assert U('sugerir',nome='João da Conceição')[1]['login']=='joao.conceicao'
WHO=dict(op=('Olga Pires',[link(['operador'],funcao='Autoria')]),usu=('Ugo Lima',[link(['usuario'])]),mon=('Mina Sá',[link(['monitor-fabrica'])]),aud=('Aldo Reis',[link(['auditor'],funcao='QA')]),seta=('Sara Dias',[link(['resp-setor'],{'resp-setor':[sector]},'Autoria'),link(['operador'],f=1)]))
MENU=dict(op=['Visão geral','Demandas','Minha fila','Arquivos','Agentes','Conhecimento','Versões','Suporte','Processos','Operação','Administração'],usu=['Pedidos'],mon=['Visão geral','Demandas','Minha fila','Arquivos','Agentes','Versões','Suporte','Processos','Operação','Administração'],aud=['Visão geral','Demandas','Minha fila','Arquivos','Agentes','Conhecimento','Versões','Suporte','Processos','Operação','Administração'])
P,S={},{}
def enter(login,password):r=t.post('account/entrar',dict(quem=login,senha=password));return r
for k,(name,places) in WHO.items():
    s,b,_=U('criar',nome=name,email=k+'@example.invalid',login=k*3,administrador=False,fabricas=places);assert s==200 and b['horas']==72 and re.fullmatch('([a-z2-9]{5}-){3}[a-z2-9]{5}',b['senha']),b;P[k]=b['id']
    r=enter(k*3,b['senha']);assert r[0]==200 and r[1]['must'] and not r[1]['project'],r;assert t.post('profiles/meu',{},cookie(r),r[1]['csrf'])[0]==403
    r2=t.post('account/senha',dict(atual='',senha=NEW,confirma=NEW),cookie(r),r[1]['csrf']);assert r2[0]==200 and r2[1]['project']==F[0],r2;S[k]=(cookie(r2),r2[1]['csrf'])
    m=t.post('profiles/meu',{},*S[k])[1]['paginas'];assert k not in MENU or m==MENU[k],(k,m);assert enter(k*3,b['senha'])[0]==401
assert '***' not in str(t.sql("select coalesce(string_agg(info::text,''),'') from instance_log"));ok('Cinco pessoas criadas, com senha provisória de uso único e o menu do próprio perfil')
# 2 · Repetidos, maiúsculas e cadastro simultâneo.
base=dict(administrador=False,fabricas=[link(['usuario'])])
r=U('criar',nome='Outra Olga',email='OP@Example.INVALID',login='nova1',**base);assert r[0]==422 and 'email' in str(r[1]);r=U('criar',nome='Outra Olga',email='nova1@example.invalid',login='OPOPOP',**base);assert r[0]==422 and 'login' in str(r[1])
race=t.many([['users/criar',dict(nome='Rita Paz',email=('rita' if i%2 else 'RITA')+'@example.invalid',login='rita.paz'+str(i),**base),jar,csrf] for i in range(8)]);assert sorted(x[0] for x in race)==[200]+[422]*7,[x[:2] for x in race];rita=next(x[1] for x in race if x[0]==200)
direct=t.python("""
import people
from catalog import connect,dict_row
from psycopg import errors
import os
for q in ("INSERT INTO people(person,name,login) VALUES('Pduplicado','Dupla Um','OPOPOP')","INSERT INTO people(person,name,email) VALUES('Pduplicada','Dupla Dois','OP@EXAMPLE.invalid')"):
    try:
        with connect() as db:c=db.cursor(row_factory=dict_row);c.execute("SELECT set_config('lab.person',%s,true)",(os.environ['O'],));c.execute(q)
    except errors.UniqueViolation:print('recusado')
""",O=O);assert direct.split()==['recusado']*2;ok('Login e e-mail repetidos recusados: maiúsculas, oito cadastros simultâneos e direto no banco')
# 3 · Só o administrador; e-mail e uso não saem para os outros; ninguém mexe em si.
for k in S:
    for op in ('lista','ver','criar','suspender','acesso','opcoes'):assert t.post('users/'+op,dict(id=O) if op!='lista' else {},*S[k])[0]==403,(k,op)
pick=t.post('users/escolher',dict(busca='MINA SA'),*S['op'])[1]['pessoas'];assert pick==[dict(id=P['mon'],nome='Mina Sá',funcao='Sem função')],pick
seen=lambda k:t.post('users/ver',dict(id=P.get(k,k)),jar,csrf)[1];ver=lambda k:seen(k)['versao']
me=seen(O);assert me['eu'] and U('acesso',id=O,versao=me['versao'],administrador=False,fabricas=[])[0]==403==U('suspender',id=O,versao=me['versao'],motivo='teste')[0]==U('inativar',id=O,versao=me['versao'],motivo='teste')[0]==U('senha',id=O)[0]
s,b,_=U('criar',nome='Ana Costa',email='ana@example.invalid',login='ana.costa',administrador=True,fabricas=[link([],funcao='Operações')]);assert s==200,b;ana=b;r=enter('ana.costa',b['senha']);r=t.post('account/senha',dict(atual='',senha=NEW,confirma=NEW),cookie(r),r[1]['csrf']);V=lambda op,**d:t.post('users/'+op,d,cookie(r),r[1]['csrf'])
x=V('ver',id=O)[1];assert V('suspender',id=O,versao=x['versao'],motivo='teste')[0]==409 and V('acesso',id=ana['id'],versao=V('ver',id=ana['id'])[1]['versao'],administrador=False,fabricas=[])[0]==403;
s,b,_=V('criar',nome='Dora Paz',email='dora@example.invalid',login='dora.paz',administrador=False,fabricas=[link(['operador'],funcao='QA',f=1)]);assert s==200,b;assert V('ver',id=b['id'])[1]['vinculos'][0]['nome']=='Fábrica Dois';assert t.post('admin/'+F[1],dict(area='Estrutura'),cookie(r),r[1]['csrf'])[0]==403
for r_ in (V('senha',id=O),V('salvar',id=O,versao=x['versao'],nome='Outra Marta',email='ana2@example.invalid',login='outra')):assert r_[0]==403 and 'próprio dono' in str(r_[1]),r_
assert t.post('users/ver',dict(id=O),jar,csrf)[0]==200
ok('Só o administrador; ninguém muda nem suspende a si mesmo; o dono não é suspenso nem perde a senha para outro administrador; quem administra cuida de fábrica alheia sem abrir os dados')
# 4 · Mudança de perfil e função na chamada seguinte, sem novo login; conflito de versão.
old=ver('usu');assert U('acesso',id=P['usu'],versao=old,administrador=False,fabricas=[link(['monitor-fabrica'],funcao='QA')])[0]==200;assert t.post('profiles/meu',{},*S['usu'])[1]['paginas']==MENU['mon'];assert U('acesso',id=P['usu'],versao=old,administrador=False,fabricas=[link(['usuario'])])[0]==409
assert U('acesso',id=P['usu'],versao=ver('usu'),administrador=False,fabricas=[link(['resp-setor'])])[0]==422;assert U('acesso',id=P['usu'],versao=ver('usu'),administrador=False,fabricas=[link(['usuario'])])[0]==200 and t.post('profiles/meu',{},*S['usu'])[1]['paginas']==['Pedidos']
text=seen('seta');assert text['vinculos'][0]['alcance_nomes']=={'Responsável por setor':['Setor A']} and any('ver' in x for x in text['vinculos'][0]['efetivo']) and len(text['vinculos'])==2
assert U('salvar',id=P['usu'],versao=ver('usu'),nome='Ugo Lima Neto',email='ugo@example.invalid',login='ugo.lima')[0]==200 and seen('usu')['historico'][0]['acao']=='dados alterados' and enter('UGO@example.invalid',NEW)[0]==200;ok('Perfil e função valem na chamada seguinte, sem novo login; versão velha é recusada')
# 5 · Suspender com a pessoa conectada; responsabilidades, substituto e reativação.
assert A('Estrutura','edit',id=sector,name='Setor A',owner=P['seta'])[0]==200;A('Pessoas e agentes','create',name='Orquestrador da casa',function='Líder técnico',level='Orquestrador',human=P['op'],node=sector,ativar=True);agent=A('Pessoas e agentes','create',name='Agente Um',function='Analista',human=P['seta'],node=sector,superior=A('Pessoas e agentes','opcoes')[1]['chefes'][0]['id'])[1]['id'];A('Pessoas e agentes','activate',id=agent,conferir=True)
etapas=[dict(id='n1',kind='Triagem',owner=P['op'],queue='Triagem')];pr=A('Designer','draft',name='Atender',nodes=etapas)[1]['id'];r=[A('Designer',o,id=pr,**(dict(name='Atender',nodes=etapas) if o=='simulate' else {}))[0] for o in ('simulate','publish','activate')];assert r==[200]*3,r
card=dict(problema='Relatório trocado',objetivo='x',perfis='x',fluxo='x',regras='x',referencias='x',prioridade='Média',responsavel=P['seta']);r5=t.post('backlog/'+F[0],dict(action='Cadastrar',code='D01',key='chave-d01',reason='Ensaio',evidence='Local',content=card),*S['op']);assert r5[0]==200,r5
open_=seen('seta')['responsabilidades'];assert {(x['grupo'],x['nome']) for x in open_}>={('Setores','Setor · Setor A'),('Agentes','Agente Um'),('Demandas','D01 · Relatório trocado')},open_
assert t.post('profiles/meu',{},*S['seta'])[0]==200;v=ver('seta');no=U('suspender',id=P['seta'],versao=v,motivo='Férias');assert no[0]==422 and 'responsabilidade' in no[1]['detail'];assert t.post('profiles/meu',{},*S['seta'])[0]==200
assert [x['id'] for x in U('candidatos',id=P['seta'],busca='olga')[1]['pessoas']]==[P['op']];assert U('suspender',id=P['seta'],versao=v,motivo='Férias',volta='2020-01-01',destino='ninguem')[0]==422
before=t.sql("select md5(string_agg(event::text,'' order by code,version)) from demand_events");s,b,_=U('suspender',id=P['seta'],versao=v,motivo='Férias',volta='2099-01-31',destino='substituto',substituto=P['op']);assert s==200 and not b['soltas'] and b['passadas']==len(open_) and b['encerradas']>=1,b
assert t.post('profiles/meu',{},*S['seta'])[0]==401 and enter('setasetaseta',NEW)[0]==401 and not seen('seta')['responsabilidades'];assert {x['grupo'] for x in seen('op')['responsabilidades']}>={'Setores','Agentes','Demandas'} and before==t.sql("select md5(string_agg(event::text,'' order by code,version)) from demand_events")
assert U('reativar',id=P['seta'],versao=ver('seta'))[0]==200 and t.post('profiles/meu',{},*S['seta'])[0]==401;r=enter('setasetaseta',NEW);assert r[0]==200;S['seta']=(cookie(r),r[1]['csrf'])
s,b,_=U('suspender',id=P['op'],versao=ver('op'),motivo='Saiu da equipe',destino='ninguem');assert s==200 and len(b['soltas'])>=3;L=U('lista')[1];assert L['avisos'][0]['id']==P['op'] and L['avisos'][0]['soltas']==len(b['soltas']);assert t.post('users/escolher',dict(busca='olga'),*S['mon'])[1]['pessoas']==[]
assert U('transferir',id=P['op'],substituto=P['seta'])[0]==200 and not U('lista')[1]['avisos'];ok('Suspensão bloqueia a chamada seguinte, pede substituto ou aviso e preserva decisões; reativar não reabre sessão')
# 6 · Redefinir senha, encerrar sessões, inativar.
old=enter('monmonmon',NEW);s,b,_=U('senha',id=P['mon']);assert s==200 and t.post('profiles/meu',{},cookie(old),old[1]['csrf'])[0]==401 and enter('monmonmon',NEW)[0]==401 and enter('monmonmon',b['senha'])[1]['must']
t.sql("update credentials set expires=now()-interval '1 minute' where person='"+P['mon']+"'");assert enter('monmonmon',b['senha'])[0]==401
one=enter('audaudaud',NEW);assert U('encerrar',id=P['aud'])[1]['encerradas']>=1 and t.post('profiles/meu',{},cookie(one),one[1]['csrf'])[0]==401 and enter('audaudaud',NEW)[0]==200
assert U('inativar',id=P['aud'],versao=ver('aud'),motivo='Saiu',destino='ninguem')[0]==200 and enter('audaudaud',NEW)[0]==401 and seen('aud')['situacao']=='Inativo' and seen('aud')['nome']=='Aldo Reis'
try:t.sql("delete from people where person='"+P['aud']+"'");raise SystemExit('apagou')
except AssertionError as e:assert 'inative' in str(e)
ok('Senha provisória nova, sessões encerradas e inativação sem apagar')
# 7 · Uso igual ao banco.
before=seen('usu')['uso']['falhas'];assert before==1 # a senha provisória tentada de novo na primeira parte
for _ in range(3):assert enter('ugo.lima','senha errada mesmo')[0]==401
enter('ugo.lima',NEW);z=enter('ugo.lima',NEW);t.post('account/sair',{},cookie(z),z[1]['csrf']);u=seen('usu')['uso'];q=lambda x:int(t.sql(x.replace('$',"'"+P['usu']+"'")))
assert sum(d['acessos'] for d in u['por_dia'])==q("select count(*) from sessions where person=$ and entry") and u['falhas']==4==q('select count(*) from login_failures where person=$') and u['saidas']==1==q("select count(*) from sessions where person=$ and reason='Saída'")
m=seen(O)['uso']['por_modulo'];assert {x['modulo']:x['acoes'] for x in m}=={k:int(n) for k,n in (l.split('|') for l in t.sql("select area,count(*) from admin_log where actor='"+O+"' group by 1").splitlines())},m
own=t.post('account/conta',{},*S['seta'])[1]['uso'];assert own['retencao']==90 and own['por_dia']==seen('seta')['uso']['por_dia']
t.sql("update sessions set opened=now()-interval '91 days',until=now()-interval '90 days' where id=(select min(id) from sessions where ended is not null)");n=q('select count(*) from sessions');enter('ugo.lima',NEW);assert q('select count(*) from sessions')==n;ok('Uso igual à contagem do banco; acesso com mais de 90 dias some na entrada seguinte')
# 8 · Quinhentos usuários: até um segundo, páginas certas.
t.sql("insert into people(person,name,login,email) select 'Pmassa'||translate(to_char(i,'FM000'),'0123456789','abcdefghij'),'Pessoa Teste '||to_char(i,'FM000'),'massa'||i,'massa'||i||'@example.invalid' from generate_series(1,500) i; insert into queue_members(project,person) select '"+F[0]+"',person from people where person like 'Pmassa%'; insert into principals(org,person,roles) select o.org_id,p.person,'{usuario}' from people p,lab_orgs o where p.person like 'Pmassa%' and o.project='"+F[0]+"'")
def timed(**d):a=time.monotonic();s,b,_=U('lista',**d);assert s==200,b;return b,time.monotonic()-a
inside=t.python(r"""
import os,time,usuarios
from catalog import connect,dict_row
out=[]
for d in ({},{'pagina':20},{'busca':'teste 4'},{'filtros':{'perfil':'usuario'}},{'filtros':{'fabrica':os.environ['F'],'situacao':'Ativo'}}):
    with connect() as db:
        c=db.cursor(row_factory=dict_row);c.execute("SELECT set_config('lab.person',%s,true)",(os.environ['O'],));a=time.monotonic();usuarios.listing(c,os.environ['O'],d);out.append(round(time.monotonic()-a,3))
print(max(out))
""",O=O,F=F[0]);assert float(inside)<=1,inside
total=int(t.sql('select count(*) from people'));ids=[];page=1
while True:
    b,_=timed(pagina=page);ids+=[x['id'] for x in b['itens']]
    if page*b['tamanho']>=b['total']:break
    page+=1
assert b['total']==total==len(ids)==len(set(ids));f,_=timed(busca='PESSOA teste 49');assert f['total']==10;f,_=timed(filtros={'situacao':'Inativo'});assert [x['id'] for x in f['itens']]==[P['aud']];f,_=timed(filtros={'fabrica':F[1]});assert f['total']==3,f['total'];f,_=timed(busca='%');assert f['total']==0
ok(f'{total} usuários em {page} páginas, sem repetir; consulta mais lenta {inside} s')
# 9 · Nada sigiloso em log, resposta de lista ou histórico.
raw=json.dumps(U('lista')[1])+json.dumps(seen('usu'));assert 'scrypt' not in raw and NEW not in raw and 'digest' not in raw;logs=t.docker('logs','--since','20m',t.project+'-api-1');assert NEW not in logs and ana['senha'] not in logs and ana['senha'] not in t.sql("select coalesce(string_agg(info::text,''),'') from instance_log");print('usuarios126 OK')
