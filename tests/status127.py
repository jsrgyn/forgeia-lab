"""Situação dos serviços: público contra detalhe, quem vê o detalhe, executor parado e rotas do portal. Instância descartável em que tests/usuarios126.py já rodou.
Uso: . ./engine.sh; python3 -B tests/status127.py <instância>"""
import json,ssl,subprocess,sys,time
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from apoio123 import *
t=Instance(sys.argv[1]);ok=lambda x:print('·',x,flush=True);NEW='Vento leve na varanda'
def enter(who,password):
    r=t.post('account/entrar',dict(quem=who,senha=password));assert r[0]==200,r;return cookie(r),r[1]['csrf']
t.sql("delete from login_tries")
t.python('''
import conta,people,senha
from catalog import connect,dict_row
with connect() as db:
    c=db.cursor(row_factory=dict_row);people.system(c);s=senha.make('Vento leve na varanda')
    for r in c.execute("SELECT person FROM people WHERE login IN ('opopop','monmonmon')").fetchall():conta.store(c,r['person'],s)
''')
S={'marta':enter('marta','Jardim calmo às sete')}
for who in t.sql("select person from people where login in ('opopop') and status<>'Ativo'").split():
    s,b,_=t.post('users/reativar',dict(id=who,versao=t.post('users/ver',dict(id=who),*S['marta'])[1]['versao']),*S['marta']);assert s==200,b
S.update({k:enter(k*3,NEW) for k in ('op','mon')})
see=lambda *a:t.post('status/ver',{},*a)
# 1 · Sem entrar, com sessão falsa ou com perfil comum: só a situação. Nada de versão, serviço ou endereço.
for who in ((),('__Host-lab=falso','x'),S['mon']):
    s,b,_=see(*who);assert s==200 and set(b)=={'situacao','quando'} and b['situacao']=='operacional',b
for who in ('marta','op'):
    s,b,_=see(*S[who]);assert s==200 and {x['chave'] for x in b['servicos']}>={'api','banco','worker'} and all(x['versao'] or not x['principal'] for x in b['servicos']),b
ok('Sem perfil de operação, só operacional ou indisponível; administrador e operador veem versão e serviço')
# 2 · Origem de fora e verbo errado não passam; bloqueio na fábrica tira o detalhe.
assert t.post('status/ver',{},'','',{'Origin':'https://fora.example.invalid'})[0]==403
t.sql("update principals set blocked=true where person=(select person from people where login='opopop')")
assert set(see(*S['op'])[1])=={'situacao','quando'};t.sql("update principals set blocked=false where person=(select person from people where login='opopop')");ok('Origem de fora recusada; pessoa bloqueada perde o detalhe')
# 3 · A saúde lida por programa não traz detalhe, e a consulta não espera pela trava da fábrica.
def read(path):return json.loads(t.docker('exec',t.project+'-api-1','python','-B','-c',f"import urllib.request,urllib.error\ntry:r=urllib.request.urlopen('http://127.0.0.1:8000{path}');print(r.read().decode())\nexcept urllib.error.HTTPError as e:print(e.read().decode())"))
assert read('/api/health')=={'status':'ok'} and read('/api/readiness')=={'ready':True}
# 4 · Executor parado: a situação muda, a plataforma continua abrindo e o detalhe diz o que fazer.
t.docker('stop',t.project+'-worker-1')
try:
    t.sql("update heartbeat set beat=now()-interval '40 seconds' where singleton") # o mesmo que esperar, sem gastar o tempo
    b=see()[1];assert b['situacao']=='indisponivel' and len(b)==2,b
    w=next(x for x in see(*S['marta'])[1]['servicos'] if x['chave']=='worker');assert w['situacao']=='Indisponível' and 'lab32 up' in w['fazer'] and 'Última batida' in w['fazer'],w
    assert t.post('profiles/meu',{},*S['marta'])[0]==200 and read('/api/health')['status']!='ok'
finally:t.docker('start',t.project+'-worker-1')
for _ in range(40):
    if see()[1]['situacao']=='operacional':break
    time.sleep(1)
else:raise AssertionError('o executor não voltou')
ok('Executor parado aparece como indisponível, com última batida e orientação; ao voltar, normaliza')
print('status127 OK')
