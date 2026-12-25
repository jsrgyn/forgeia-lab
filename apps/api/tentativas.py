"""Contenção de senha errada. A tentativa é contada antes do cálculo, então uma rajada simultânea também para."""
import hashlib
from fastapi import HTTPException
import people

FREE,CAP=5,300
# Erros somados na instância em um minuto. Navegador conhecido não entra nessa espera.
WORLD=100


def _key(text):return hashlib.sha256(text.encode()).hexdigest()
def _wait(seconds):
    seconds=max(1,int(seconds)+1)
    raise HTTPException(429,f'Muitas tentativas. Espere {seconds} segundos e tente de novo.',headers={'Retry-After':str(seconds)})


def claim(c,account,known=False):
    """Reserva a vez. `account` é o que a pessoa digitou ou o navegador conhecido; exista ou não a conta, o caminho é o mesmo."""
    people.system(c);key=_key(account);world=_key('@todos')
    c.execute("DELETE FROM login_tries WHERE last<now()-interval '1 day'")
    c.execute('INSERT INTO login_tries(key) VALUES(%s) ON CONFLICT DO NOTHING',(key,))
    row=c.execute("SELECT fails,extract(epoch from wait-clock_timestamp())::float left_over FROM login_tries WHERE key=%s FOR UPDATE",(key,)).fetchone()
    if row['left_over']>0 and row['fails']>=FREE:return row['left_over']
    if not known:
        everyone=c.execute("SELECT fails,60-extract(epoch from now()-last)::float left_over FROM login_tries WHERE key=%s",(world,)).fetchone()
        if everyone and everyone['fails']>=WORLD and everyone['left_over']>0:return everyone['left_over']
    fails=row['fails']+1
    # Do quinto erro em diante: 5, 10, 20… até 5 minutos.
    pause=min(CAP,5*2**(fails-FREE)) if fails>=FREE else 0
    c.execute("UPDATE login_tries SET fails=%s,last=now(),wait=clock_timestamp()+make_interval(secs=>%s) WHERE key=%s",(min(fails,40),pause,key))
    return 0


def failed(c):
    """Soma o erro à janela de um minuto da instância."""
    people.system(c)
    c.execute("""INSERT INTO login_tries(key,fails) VALUES(%s,1) ON CONFLICT(key) DO UPDATE SET
        fails=CASE WHEN login_tries.last<now()-interval '1 minute' THEN 1 ELSE least(login_tries.fails+1,1000) END,
        last=CASE WHEN login_tries.last<now()-interval '1 minute' THEN now() ELSE login_tries.last END""",(_key('@todos'),))


def clear(c,*accounts):
    people.system(c)
    c.execute('DELETE FROM login_tries WHERE key=ANY(%s)',([_key(a) for a in accounts],))


def refuse(seconds):
    if seconds:_wait(seconds)
