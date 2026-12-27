"""Entrada, sessão, senha, contenção, recuperação e regras. Só em instância descartável vazia. Uso: . ./engine.sh; python3 -B tests/sessao124.py <instância>"""
import json,re,statistics,sys,time
from apoio123 import *
t=Instance(sys.argv[1]);ok=lambda x:print('·',x,flush=True);FAIL=[401,{'detail':'Login ou senha não conferem.'}]
PASS='Jardim calmo às sete';NEW='Vento leve na varanda'
assert t.sql('select count(*) from people')=='0','use uma instância vazia'
code=json.loads(t.docker('exec',t.project+'-api-1','python','-B','convite.py'))['convite']
got=t.post('account/primeiro',dict(convite=code,nome='Marta Reis',email='marta@example.invalid',login='marta',senha=PASS,confirma=PASS));assert got[0]==200,got
O,jar,csrf=got[1]['person'],cookie(got),got[1]['csrf']
s,b,_=t.post('account/fabrica',dict(nome='Fábrica Um',funcao='Produto'),jar,csrf);A=b['project']
s,b,_=t.post('account/fabrica',dict(nome='Fábrica Dois'),jar,csrf);B=b['project'];assert s==200 and [f['project'] for f in b['factories']]==[A,B] and b['csrf']==csrf
P=json.loads(t.python("""
import os,json,people,conta,senha
from catalog import connect,dict_row
F,O=os.environ['F'],os.environ['O'];out={}
with connect() as db:
    c=db.cursor(row_factory=dict_row);people.enter(c,F,O)
    for k,n,f,prov in (('iris','Íris Paz','Autoria',False),('gil','Gil Sá','Operações',True),('noe','Noé Lima','QA',False)):
        out[k]=people.add_person(c,F,n,k,k+'@example.invalid');people.link(c,F,out[k],f);conta.store(c,out[k],senha.make('Vento leve na varanda'),prov,72 if prov else None)
print(json.dumps(out))
""",F=A,O=O))
enter=lambda who,password=NEW,jar='':t.post('account/entrar',dict(quem=who,senha=password),jar)
eu=lambda jar:t.post('account/eu',{},jar)[1]['session']
use=lambda jar,csrf,F=A:t.post('backlog/'+F,dict(action='Consultar'),jar,csrf)[0]
def fresh(who,password=NEW):
    g=enter(who,password);assert g[0]==200,g;return cookie(g),g[1]['csrf'],g
# 1 · Login, e-mail e maiúsculas; mesma resposta para senha errada e conta que não existe.
ids={fresh(w)[0] for w in ('iris','IRIS','Iris@Example.INVALID')};assert len(ids)==3
assert enter('iris','x'*20)[:2]==FAIL==enter('ninguem','x'*20)[:2]==enter(P['iris'],NEW)[:2]
assert t.post('session/Marta',{})[0]==403 and t.post('session/mode',{})[1]['profiles']==[]
me=fresh('iris');assert all(x in me[2][2] for x in ('HttpOnly','Secure','SameSite=strict')) and me[2][1]['project']==A
sid=me[0].split('=',1)[1];assert t.post('backlog/'+A,dict(action='Consultar'),me[0],'errado')[0]==403 and t.post('backlog/'+A,dict(action='Consultar'),me[0],me[1],{'Origin':'https://fora.example.invalid'})[0]==403
assert use(*me[:2])==200;name=me[0].split('=')[0]
rows=t.sql('select digest from sessions').split();assert sid not in rows and all(use(name+'='+d,me[1])==401 for d in rows[:3]);ok('Entrada por login e e-mail; o que está na tabela não abre sessão')
# 2 · Reinício, saída, expiração e bloqueio.
t.restart();assert use(*me[:2])==200 and eu(me[0])['person']==P['iris'];ok('Sessão sobreviveu ao reinício da API')
two=fresh('iris');assert t.post('account/sair',{},*two[:2])[0]==200 and use(*two[:2])==401 and eu(two[0]) is None
for change in ("until=now()","seen=now()-interval '31 minutes'"):
    x=fresh('iris');t.sql(f"update sessions set {change} where id=(select max(id) from sessions)");assert use(*x[:2])==401
x=fresh('iris');t.sql(f"alter table people disable trigger keep_key;update people set status='Bloqueado' where person='{P['iris']}'");assert use(*x[:2])==403 and t.post('account/conta',{},*x[:2])[0]==401 and enter('iris')[:2]==FAIL
t.sql(f"update people set status='Ativo' where person='{P['iris']}';alter table people enable trigger keep_key");ok('Sair, expirar por tempo, ficar parado e bloquear encerram na chamada seguinte')
# 3 · Troca de senha: outras caem, identificador muda.
a,b=fresh('noe'),fresh('noe');C=lambda **k:t.post('account/senha',dict(dict(atual=NEW,senha='Trem azul na ponte',confirma='Trem azul na ponte'),**k),*a[:2])
assert C(atual='errada')[1]['detail']['campos'].keys()=={'atual'} and 'senha' in C(senha='noe@example.invalid',confirma='noe@example.invalid')[1]['detail']['campos']
g=C();assert g[0]==200 and cookie(g)!=a[0] and use(*a[:2])==401==use(*b[:2]) and use(cookie(g),g[1]['csrf'])==200 and enter('noe')[:2]==FAIL and enter('noe','Trem azul na ponte')[0]==200;ok('Troca de senha encerrou as outras sessões e mudou o identificador')
# 4 · Provisória: nada abre antes da troca. Vencida não entra.
g=enter('gil');p=(cookie(g),g[1]['csrf']);assert g[1]['must'] and g[1]['project'] is None and use(*p)==403 and t.post('account/conta',{},*p)[0]==403 and eu(p[0])['must']
g=t.post('account/senha',dict(senha='Pedra clara no rio',confirma='Pedra clara no rio'),*p);assert g[0]==200 and g[1]['project']==A and not g[1]['must'] and use(cookie(g),g[1]['csrf'])==200
t.sql(f"update credentials set provisional=true,expires=now() where person='{P['gil']}'");assert enter('gil','Pedra clara no rio')[1]=={'detail':'A senha provisória venceu. Peça outra a um administrador'};ok('Senha provisória exige troca; vencida não entra')
# 5 · Fábricas: quem não participa não troca; depois da troca a anterior fecha.
o=fresh('marta',PASS);assert t.post('account/trocar',dict(fabrica=B),*me[:2])[0]==403 and t.post('account/fabrica',dict(nome='Terceira'),*me[:2])[0]==403
assert use(*o[:2])==200 and t.post('account/trocar',dict(fabrica=B),*o[:2])[1]['project']==B and use(*o[:2])==403 and use(*o[:2],B)==200;ok('Troca de fábrica revalida o acesso')
# 6 · Rajada: contém a conta atacada sem parar as outras nem o navegador conhecido.
t.sql('delete from login_tries');device=cookies(t.full([['account/entrar',dict(quem='iris',senha=NEW)]])[0]).split('; ');device=next(x for x in device if '_nav=' in x)
burst=t.many([['account/entrar',dict(quem='iris',senha='errada mesmo %d'%n)] for n in range(24)]);seen=[g[0] for g in burst];assert seen.count(401)<=5 and seen.count(429)>=19,seen
none=[g[0] for g in t.many([['account/entrar',dict(quem='naoexiste',senha='errada mesmo %d'%n)] for n in range(24)])];assert none.count(401)==seen.count(401),none
enter('iris','errada mesmo');g=enter('iris');assert g[0]==429 and 'Espere' in g[1]['detail'];assert enter('marta',PASS)[0]==200 and enter('iris',NEW,device)[0]==200,'navegador conhecido travado'
t.sql("update login_tries set wait=now()-interval '1 second'");waits=[]
for _ in range(3):
    enter('iris','errada mesmo');waits.append(int(re.search(r'\d+',enter('iris','errada mesmo')[1]['detail'])[0]));t.sql("update login_tries set wait=now()-interval '1 second'")
assert waits==sorted(waits) and waits[-1]>waits[0],waits;ok(f'Rajada contida; espera cresceu {waits} s; outra pessoa entrou')
# 7 · Tempo parecido para conta que existe e que não existe.
def spent(who):
    out=[]
    for n in range(6):
        t.sql('delete from login_tries');a=time.time();enter(who,'errada mesmo');out.append(time.time()-a)
    return statistics.median(out)
a,b=spent('iris'),spent('naoexiste');assert abs(a-b)<.25*max(a,b),(a,b);ok(f'Tempo de resposta: {a:.2f} s com conta e {b:.2f} s sem conta')
# 8 · Limite da instância: muitos nomes diferentes esperam; navegador conhecido passa.
t.sql("delete from login_tries;insert into login_tries(key,fails,last) values('%s',100,now())"%__import__('hashlib').sha256(b'@todos').hexdigest())
assert enter('noe','Trem azul na ponte')[0]==429 and enter('iris',NEW,device)[0]==200;t.sql('delete from login_tries')
# 9 · Regras da instância: só quem administra a instância muda, e valem na chamada seguinte.
o,i=fresh('marta',PASS),fresh('iris');rule=lambda s,**k:t.post('account/regras',dict(dict(inatividade=5,total=1),**k),*s[:2])
assert rule(i)[0]==403 and set(rule(o,inatividade=0,total=99)[1]['detail']['campos'])=={'inatividade','total'} and rule(o)[0]==200
t.sql(f"update sessions set seen=now()-interval '6 minutes' where person='{P['iris']}'");assert use(*i[:2])==401
fresh('iris');assert t.sql('select round(extract(epoch from until-opened)/3600) from sessions order by id desc limit 1')=='1';assert rule(o,inatividade=30,total=12)[0]==200;ok('Tempo de sessão configurável pela instância')
# 10 · Minha conta e encerrar as outras.
i,j=fresh('iris'),fresh('iris');mine=t.post('account/conta',{},*j[:2])[1];assert mine['email']=='iris@example.invalid' and sum(x['atual'] for x in mine['sessoes'])==1 and not any('digest' in x for x in mine['sessoes'])
other=next(x['id'] for x in t.post('account/conta',{},*o[:2])[1]['sessoes']);assert t.post('account/encerrar',dict(id=other),*j[:2])[1]=={'encerradas':0}
assert t.post('account/encerrar',{},*j[:2])[1]['encerradas']>=1 and use(*i[:2])==401 and use(*j[:2])==200;ok('Minha conta mostra e encerra só as próprias sessões')
# Revogar o acesso termina a sessão: trocar de fábrica não a traz de volta.
fresh('iris');i=fresh('iris');o=fresh('marta',PASS);v=t.post('admin/'+A,dict(area='Pessoas e acesso'),*o[:2])[1]['version'];r=t.post('admin/'+A,dict(area='Pessoas e acesso',op='revoke',args=dict(subject=P['iris']),expected=v),*o[:2]);assert r[0]==200,r
assert use(*i[:2])==401 and t.post('account/trocar',dict(fabrica=A),*i[:2])[0]==401 and use(*i[:2])==401;ok('Acesso revogado encerra a sessão, inclusive para trocar de fábrica')
assert t.post('admin/'+A,dict(area='Monitor de agentes',op='historico'),*o[:2])[0]==404 and t.post('admin/'+A,dict(area='Estrutura',op='historico'),*o[:2])[0]==200
# Corpo grande só é lido para quem entrou, e envio de arquivo com estrutura demais é recusado.
def grande(jar,csrf,path='arquivos/'+A,body='['*9000):return t.python("import urllib.request as u,urllib.error,os,json\nq=u.Request('http://127.0.0.1:8000/api/'+os.environ['U'],os.environ['B'].encode()*int(os.environ['N']),{'Content-Type':'application/json','Origin':'https://127.0.0.1:'+os.environ['FORGEIA_PORT'],'X-Lab':'1','X-CSRF':os.environ['X'],'Cookie':os.environ['J']})\ntry:print(u.urlopen(q).status)\nexcept urllib.error.HTTPError as e:print(e.code)",U=path,B=body[:9000],N='3',X=csrf,J=jar)
j=fresh('iris');assert grande('','')=='401'==grande('x=1','') and grande(*j[:2])=='413';ok('Corpo grande: sem sessão nem é lido; com partes demais, recusado antes de abrir')
# 11 · Recuperação do dono: só no terminal, uma vez, sem virar convite.
code,out=t.plain('recuperar',t.name);assert code and 'terminal interativo' in out
code,out=t.typed('recuperar',t.name);key=re.search(r'Código:\s+(\S+)',out)[1];assert not code and 'login marta' in out
R=lambda k,p='Farol aceso na ilha':t.post('account/recuperar',dict(codigo=k,senha=p,confirma=p));wrong=R('x'*20);assert wrong[0]==403
assert 'senha' in R(key,'marta@example.invalid')[1]['detail']['campos'];g=R(key);assert g[0]==200 and g[1]['person']==O and use(*o[:2])==401
assert R(key)[:2]==wrong[:2] and enter('marta',PASS)[:2]==FAIL and enter('marta','Farol aceso na ilha')[0]==200
code,out,again=t.invite();assert code and not again;ok('Recuperação redefiniu a senha uma vez, encerrou as sessões e não abriu convite')
# 12 · Nada em claro.
base=t.docker('exec',t.project+'-db-1','pg_dump','-U','postgres','-d','lab','--data-only');logs=''.join(t.docker('logs',t.project+'-'+n) for n in ('api-1','web-1','db-1'))
for x in (PASS,NEW,'Farol aceso na ilha','Trem azul na ponte',key,sid,device.split('=',1)[1]):assert x not in base and x not in logs
ok('Senha, código e identificador não aparecem em tabela nem em log');print('sessao124 OK ·',t.env)
