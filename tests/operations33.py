"""Dentro da API da simulação: sessão guardada, projeto, inatividade, prazo e limite. As sessões criadas aqui são encerradas no fim."""
from types import SimpleNamespace
from collections import deque
from fastapi import HTTPException
import sessao
from catalog import identity,cookie_name,origin,connect,dict_row
from operations33 import allowed

def tx(fn):
    with connect() as db:return fn(db.cursor(row_factory=dict_row))
def start(**k):return tx(lambda c:sessao.start(c,'Ana','Aurora',0,'Teste',**k))
def age(sid,text):
    def go(c):sessao._own(c,sid);c.execute('UPDATE sessions SET '+text+' WHERE digest=%s',(sessao._digest(sid),))
    tx(go)
def request(sid,**h):return SimpleNamespace(headers={'origin':origin,'x-lab':'1','x-csrf':sessao.csrf(sid),**h},cookies={cookie_name:sid},state=SimpleNamespace())
def status(r,project='Aurora'):
    try:return identity(r,project)
    except HTTPException as e:return e.status_code
made=[start() for _ in range(5)]
try:
    a,b,c_,d,e=made
    assert status(request(a))=='Ana' and status(request(a),'Boreal')==403 and status(request(a,**{'x-csrf':'outro'}))==403 and status(request(a,origin='https://fora.example.invalid'))==403
    age(b,"until=now()-interval '1 second'");assert status(request(b))==401
    age(c_,"seen=now()-interval '31 minutes'");assert status(request(c_))==401
    # Chamada automática não renova; uso de verdade renova.
    seen=lambda s:tx(lambda c:(sessao._own(c,s),c.execute("SELECT now()-seen<interval '1 minute' ok FROM sessions WHERE digest=%s",(sessao._digest(s),)).fetchone())[1]['ok'])
    age(d,"seen=now()-interval '20 minutes'");assert status(request(d,**{'x-idle':'1'}))=='Ana' and not seen(d);assert status(request(d))=='Ana' and seen(d)
    # O resumo guardado não serve de cookie, e a exibição de TV não abre o portal.
    assert status(request(sessao._digest(a)))==401
    made.append(start(kind='tv',minutes=15));assert status(request(made[-1]))==401
    tx(lambda c:sessao.end(c,e,'Teste'));assert status(request(e))==401
finally:
    for s in made:tx(lambda c:sessao.end(c,s,'Teste'))
q=deque()
assert all(allowed(q,30) for _ in range(30)) and not allowed(q,30)
# O limite é de cada sessão: quem abusa para, os outros seguem.
import operations33 as o
pede=lambda sid,path='/api/filas/x':o.excess(SimpleNamespace(cookies={cookie_name:sid} if sid else {},url=SimpleNamespace(path=path)));old=o.traffic,o.sessions,o.TOTAL;o.traffic,o.sessions=deque(),{}
try:
    assert not any(pede('um') for _ in range(o.POR_SESSAO)) and pede('um') and not pede('dois')
    # Integração em excesso não impede ninguém de entrar.
    assert not any(pede('','/api/v1/x') for _ in range(o.POR_SESSAO)) and pede('','/api/v1/x') and not pede('','/api/account/entrar')
    o.TOTAL=len(o.traffic);assert pede('tres')
finally:o.traffic,o.sessions,o.TOTAL=old
print('Expiração, inatividade, projeto, CSRF, resumo e limite OK')
