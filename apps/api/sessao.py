"""Sessão no banco: abre, confere, renova e encerra. O cookie leva o identificador; a tabela, só o resumo."""
import hashlib,hmac,re,secrets
from db import target
from psycopg.rows import dict_row

IDLE,TOTAL=30,12
LIMITS={'inatividade':(5,240,IDLE),'total':(1,24,TOTAL)}
KEEP=20


def _digest(sid):return hashlib.sha256(f'sessao/{target}/{sid}'.encode()).hexdigest()
def csrf(sid):return hashlib.sha256(f'csrf/{sid}'.encode()).hexdigest()


def rules(c):
    """Minutos sem uso e horas no total. Valor ausente usa o padrão."""
    row=c.execute("SELECT value FROM instance_settings WHERE key='sessao'").fetchone()
    return {k:(row['value'] if row else {}).get(k,d) for k,(_,_,d) in LIMITS.items()}


def place(agent):
    """Navegador e sistema em palavras. O texto completo do navegador não é guardado."""
    agent=agent or '';find=lambda names:next((label for mark,label in names if mark in agent),'')
    browser=find([('Edg/','Edge'),('OPR/','Opera'),('Firefox/','Firefox'),('Chrome/','Chrome'),('Safari/','Safari')])
    system=find([('iPhone','iPhone'),('iPad','iPad'),('Android','Android'),('Mac OS X','macOS'),('Windows','Windows'),('Linux','Linux')])
    return ' · '.join(x for x in (browser,system) if x) or 'Navegador não identificado'


def _own(c,sid,person=''):c.execute("SELECT set_config('lab.sid',%s,true),set_config('lab.auth',%s,true)",(_digest(sid) if sid else '',person))


def start(c,person,project,generation,agent,old=None,kind='portal',must=False,minutes=None):
    """Identificador sempre novo. O anterior deste navegador termina junto."""
    sid=secrets.token_urlsafe(32)
    if old:end(c,old,'Nova entrada')
    _own(c,sid,person)
    c.execute("""UPDATE sessions SET ended=now(),reason='Limite de sessões abertas' WHERE id IN
        (SELECT id FROM sessions WHERE person=%s AND ended IS NULL ORDER BY seen DESC OFFSET %s)""",(person,KEEP-1))
    c.execute("""INSERT INTO sessions(digest,person,project,kind,generation,must_change,place,until)
        VALUES(%s,%s,%s,%s,%s,%s,%s,now()+make_interval(mins=>%s))""",(_digest(sid),person,project,kind,generation,must,place(agent),minutes or rules(c)['total']*60))
    _own(c,'')
    return sid


def find(c,sid,active=True,kinds=('portal',)):
    """Linha válida ou None. `active` renova a inatividade, no máximo uma vez por minuto."""
    if not sid or len(sid)>200:return None
    _own(c,sid)
    row=c.execute("""SELECT *,seen<now()-interval '1 minute' stale FROM sessions WHERE digest=%s AND kind=ANY(%s) AND ended IS NULL AND until>now()
        AND (kind<>'portal' OR seen>now()-make_interval(mins=>%s))""",(_digest(sid),list(kinds),rules(c)['inatividade'])).fetchone()
    if row and active and row['stale']:c.execute('UPDATE sessions SET seen=now() WHERE id=%s',(row['id'],))
    _own(c,'')
    return row


def end(c,sid,reason):
    _own(c,sid);n=c.execute("UPDATE sessions SET ended=now(),reason=%s WHERE digest=%s AND ended IS NULL",(reason,_digest(sid))).rowcount;_own(c,'')
    return n


def end_all(c,person,reason,keep=None):
    """Encerra as sessões da pessoa, menos a informada."""
    _own(c,'',person)
    n=c.execute("UPDATE sessions SET ended=now(),reason=%s WHERE person=%s AND ended IS NULL AND id<>coalesce(%s,0)",(reason,person,keep)).rowcount
    _own(c,'');return n


def listing(c,person,current=None):
    _own(c,'',person);limit=rules(c)
    rows=c.execute("""SELECT id,place,kind,opened,seen,until FROM sessions WHERE person=%s AND ended IS NULL AND until>now()
        AND (kind<>'portal' OR seen>now()-make_interval(mins=>%s)) ORDER BY seen DESC""",(person,limit['inatividade'])).fetchall()
    _own(c,'');return [dict(r,atual=r['id']==current) for r in rows]
