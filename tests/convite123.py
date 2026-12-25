"""Etapa 123 · convite único, dono, senha e propriedade. Só roda em instância descartável vazia.
Uso: . ./engine.sh; python3 -B tests/convite123.py <instância> [--copia, só a parte da cópia, em instância já usada]"""
import os,subprocess,sys,time
from apoio123 import *
t=Instance(sys.argv[1]);ok=lambda x:print('·',x,flush=True)
PASS='Jardim calmo às sete';REFUSED='Convite inválido ou vencido. Confira o código ou peça outro a quem instalou a plataforma.'
form=lambda code,n=0,**k:['account/primeiro',dict(convite=code,nome='Marta Reis',email=f'marta{n or ""}@example.invalid',login=f'marta{n or ""}',senha=PASS,confirma=PASS,**k)]
again='--copia' in sys.argv;first=live='convite-de-outra-rodada'
if not again:
  assert t.sql('select count(*) from people')=='0','use uma instância vazia'
  # 1 · O comando: só em terminal, só fora da simulação.
  code,out=t.plain('convite',t.name);assert code and 'terminal interativo' in out,out
  code,out=typed(dict(t.clean_env(),FORGEIA_ENV='simulation'),['lab32','convite']);assert code and 'não usa convite' in out,out
  code,out,first=t.invite();assert not code and first and '/primeiro-acesso' in out and first not in out.split('Convite:')[0],out
  assert t.post('session/mode',{})[1]=={'simulation':False,'profiles':[],'first':True}
  assert t.post('session/Ana',{})[0]==403;ok('Comando mostra endereço e convite; sem terminal e na simulação recusa')
  # 2 · Convite trocado, errado e vencido: a mesma resposta.
  code,out,second=t.invite();assert not code and second!=first and 'anterior deixou de valer' in out
  seen=[t.post(*form(first)),t.post(*form('x'*53))]
  t.sql("update invites set expires=now()-interval '1 second' where state='vigente'");seen.append(t.post(*form(second)))
  assert {(s,b['detail']) for s,b,_ in seen}=={(403,REFUSED)},seen
  code,out,live=t.invite();assert not code;ok('Trocado, errado e vencido têm a mesma resposta')
  # 3 · Campos inválidos não gastam o convite e não devolvem o que foi digitado.
  s,b,_=t.post('account/primeiro',dict(convite=live,nome='M',email='marta',login='Ma rta',senha='curta',confirma='outra'))
  assert s==422 and set(b['detail']['campos'])=={'nome','email','login','senha','confirma'} and 'curta' not in str(b),b
  assert t.sql("select state||tries from invites order by id desc limit 1")=='vigente0'
  # 4 · Vinte envios simultâneos: um dono.
  got=t.many([form(live,n) for n in range(1,21)]);good=[g for g in got if g[0]==200]
  assert len(good)==1 and {(s,b['detail']) for s,b,_ in got if s!=200}=={(403,REFUSED)},[g[:2] for g in got]
  assert t.sql("select count(*)||','||count(*) filter (where owner) from people")=='1,1' and t.sql("select count(*) from credentials")=='1'
  me,jar=good[0][1],cookie(good[0]);assert me['project'] is None and me['owner'] and all(x in good[0][2] for x in ('HttpOnly','Secure','SameSite=strict'));ok('Vinte envios simultâneos criaram um dono e abriram uma sessão')
  login,person=t.sql('select login from people'),me['person']
  assert t.post('session/mode',{})[1]['first'] is False
  # 5 · Depois do dono: comando recusa, convite usado recusa, entrada por senha vale.
  code,out,again=t.invite();assert code and not again and 'já tem dono' in out,out
  assert t.post(*form(live))[:2]==[403,{'detail':REFUSED}]
  t.restart();code,out,again=t.invite();assert code and not again;assert t.post(*form(live))[0]==403;ok('Com dono, o comando recusa. Reiniciar a API não reabre o convite')
  bad=t.post('account/entrar',dict(quem=login,senha='Senha errada mesmo'));none=t.post('account/entrar',dict(quem='ninguem',senha='Senha errada mesmo'));assert bad[:2]==none[:2] and bad[0]==401
  got=t.post('account/entrar',dict(quem=login.upper(),senha=PASS));assert got[0]==200;me,jar=got[1],cookie(got)
  # 6 · Primeira fábrica.
  assert t.post('account/fabrica',dict(nome='Fábrica São João'),jar)[0]==403,'sem CSRF'
  s,b,_=t.post('account/fabrica',dict(nome='Fábrica São João',modulo='Geral',funcao='Produto'),jar,me['csrf']);assert s==200 and b['factory']=='Fábrica São João' and b['job']=='Produto',b
  F,csrf=b['project'],b['csrf']  # a sessão é a mesma: trocar de fábrica não emite cookie
  s,b,_=t.post('admin/'+F,dict(area='Pessoas e acesso'),jar,csrf);assert s==200 and b['accounts'][0]['admin'] is True,(s,str(b)[:600])
  s,b,_=t.post('admin/'+F,dict(area='Pessoas e acesso',op='invite',args=dict(subject=person),expected=b['version']),jar,csrf);assert s in (403,422) and 'convite' not in str(b).lower(),b
  ok('Dono criou a primeira fábrica; a operação de convite por pessoa não existe mais')
  # 7 · Dono protegido no serviço e no banco. Transferência com a senha atual.
  second=t.python("""
import os,access,people,conta,senha
from catalog import connect,dict_row
from psycopg import errors
F,O=os.environ['F'],os.environ['O']
with connect() as db:
    c=db.cursor(row_factory=dict_row);people.enter(c,F,O);p=people.add_person(c,F,'Nair Luz','nair','nair@example.invalid')
    people.link(c,F,p,'QA',roles=['operador']);c.execute('UPDATE people SET admin=true WHERE person=%s',(p,));conta.store(c,p,senha.make('Chuva fina na serra'))
for text in ("UPDATE people SET status='Bloqueado' WHERE owner","UPDATE people SET owner=false WHERE owner","DELETE FROM people WHERE owner","UPDATE principals SET blocked=true WHERE person='%s'"%O,"UPDATE principals SET roles='{usuario}' WHERE person='%s'"%O):
    try:
        with connect() as db:c=db.cursor(row_factory=dict_row);people.enter(c,F,O);n=c.execute(text).rowcount
    except errors.RaiseException:continue
    assert n==0 and text.startswith('DELETE'),text
try:
    with connect() as db:
        c=db.cursor(row_factory=dict_row);people.system(c);c.execute("INSERT INTO people(person,name,owner) VALUES('Psegundodono','Outro Dono',true)")
    raise SystemExit('segundo dono sem convite')
except errors.InsufficientPrivilege:pass
print(p)
""",F=F,O=person)
  got=t.post('account/entrar',dict(quem='NAIR@example.invalid',senha='Chuva fina na serra'));assert got[0]==200,got;other=(cookie(got),got[1]['csrf'])
  s,b,_=t.post('admin/'+F,dict(area='Pessoas e acesso'),*other);s,b,_=t.post('admin/'+F,dict(area='Pessoas e acesso',op='block',args=dict(subject=person),expected=b['version']),*other);assert s==409 and 'dono' in b['detail'],b
  assert t.post('account/propriedade',dict(pessoa=person,atual='Chuva fina na serra'),*other)[0]==403
  assert t.post('account/propriedade',dict(pessoa=second,atual='errada errada'),jar,csrf)[0]==422
  s,b,_=t.post('account/propriedade',dict(pessoa=second,atual=PASS),jar,csrf);assert s==200,b
  assert t.sql('select string_agg(person,\',\') from people where owner')==second and t.sql("select actor||subject from instance_log where action='propriedade'")==person+second
  code,out,again=t.invite();assert code and not again;ok('Dono protegido; propriedade passou com a senha atual e ficou registrada; ainda não há convite novo')
# 8 · Nada em claro em log, auditoria, tabelas e cópia.
secrets=[PASS,'Chuva fina na serra',first,live];texts={n:t.docker('logs',t.project+'-'+n) for n in ('api-1','web-1','worker-1','db-1')}
texts['base']=t.docker('exec',t.project+'-db-1','pg_dump','-U','postgres','-d','lab','--data-only')
for x in secrets:
    for where,text in texts.items():assert x not in text and x.replace(' ','+') not in text,where
assert texts['base'].count('scrypt$')==2 and 'scrypt$' not in t.sql('select string_agg(info::text,\'\') from instance_log')
env=dict(t.clean_env(),FORGEIA_ENV=t.env,FORGEIA_INSTANCIA=t.name);import json
def recovery(*a):
    r=subprocess.run([sys.executable,'-B','recovery38.py',*a],env=env,cwd=ROOT,capture_output=True,text=True,timeout=170);assert not r.returncode,r.stdout+r.stderr;return r.stdout.strip().splitlines()[-1]
ref=json.loads(recovery('backup'))['ref'];recovery('test',ref);kept=json.loads(recovery('restore',ref))
raw=b''.join(p.read_bytes() for p in (ROOT/'.local/recovery'/('instancia-'+t.name)).rglob('*') if p.is_file())
assert raw and all(x.encode() not in raw for x in secrets)
box=kept['volume'];t.docker('start',box)
for _ in range(40):
    if t.docker('exec',box,'pg_isready','-h','127.0.0.1','-U','postgres','-d','lab',check=False).endswith('accepting connections'):break
    time.sleep(.5)
q=lambda x:t.docker('exec',box,'psql','-XAtq','-U','postgres','-d','lab','-c',x)
assert q("select count(*) from invites where state='vigente'")=='0' and q("select count(*) from invites where state='usado'")=='1' and q('select count(*) from people where owner')=='1'
t.docker('stop',box);ok('Sem senha nem convite em log, tabela ou cópia; a restauração manteve o convite usado')
# 9 · Limite de tentativas do convite: conferido na base restaurada pelo mesmo serviço seria outra instância; aqui, direto na regra.
t.python("""
import convite
from catalog import connect,dict_row
class Undo(Exception):pass
try:
    with connect() as db:
        c=db.cursor(row_factory=dict_row);convite.people.system(c);c.execute("INSERT INTO invites(digest,expires) VALUES(%s,now()+interval '1 hour')",(convite.digest('certo'),))
        assert convite.valid(c,' CERTO ')
        for _ in range(convite.TRIES):assert not convite.valid(c,'errado')
        assert not convite.valid(c,'certo');raise Undo
except Undo:pass
""");ok('Dez erros esgotam o convite')
print('convite123 OK ·',t.env)
