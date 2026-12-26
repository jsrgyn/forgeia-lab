"""Sessão no banco: abre, confere, renova e encerra. O cookie leva o identificador; a tabela, só o resumo."""
import hashlib,hmac,re,secrets
from db import target
from psycopg.rows import dict_row

IDLE,TOTAL=30,12
LIMITS={'inatividade':(5,240,IDLE),'total':(1,24,TOTAL)}
KEEP=20
# Dias em que cada acesso fica registrado. Depois resta só a data do último.
RETENTION=90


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


def start(c,person,project,generation,agent,old=None,kind='portal',must=False,minutes=None,entry=True):
    """Identificador sempre novo. O anterior deste navegador termina junto."""
    sid=secrets.token_urlsafe(32)
    if old:end(c,old,'Nova entrada')
    _own(c,sid,person)
    c.execute("""UPDATE sessions SET ended=now(),reason='Limite de sessões abertas' WHERE id IN
        (SELECT id FROM sessions WHERE person=%s AND ended IS NULL ORDER BY seen DESC OFFSET %s)""",(person,KEEP-1))
    c.execute("""INSERT INTO sessions(digest,person,project,kind,generation,must_change,place,entry,until)
        VALUES(%s,%s,%s,%s,%s,%s,%s,%s,now()+make_interval(mins=>%s))""",(_digest(sid),person,project,kind,generation,must,place(agent),entry and kind=='portal',minutes or rules(c)['total']*60))
    if kind=='portal':_used(c,person,entry)
    _own(c,'')
    return sid


def _used(c,person,entry=False):
    c.execute('INSERT INTO last_use VALUES(%s,CASE WHEN %s THEN now() END,now()) ON CONFLICT(person) DO UPDATE SET seen=now(),entered=coalesce(excluded.entered,last_use.entered)',(person,entry))


def forget(c):
    """Apaga acessos e falhas além da retenção. Roda a cada entrada, com o contexto da instância."""
    c.execute("DELETE FROM sessions WHERE opened<now()-make_interval(days=>%s) AND (ended IS NOT NULL OR until<now())",(RETENTION,))
    c.execute("DELETE FROM login_failures WHERE at<now()-make_interval(days=>%s)",(RETENTION,))


def usage(c,person):
    """Uso da pessoa, contado direto das tabelas, no fuso da fábrica aberta. O mesmo resultado vai para Minha conta e para a ficha."""
    import people
    z=people.zone()
    _own(c,'',person);last=c.execute('SELECT entered,seen FROM last_use WHERE person=%s',(person,)).fetchone() or {}
    days=c.execute("""SELECT to_char(d,'YYYY-MM-DD') dia,(SELECT count(*) FROM sessions WHERE person=%s AND entry AND (opened AT TIME ZONE %s)::date=d::date) acessos
        FROM generate_series((now() AT TIME ZONE %s)::date-29,(now() AT TIME ZONE %s)::date,interval '1 day') d ORDER BY d""",(person,z,z,z)).fetchall()
    more=c.execute("""SELECT (SELECT count(*) FROM login_failures WHERE person=%s AND at>now()-interval '30 days') falhas,
        (SELECT count(*) FROM sessions WHERE person=%s AND reason='Saída' AND ended>now()-interval '30 days') saidas""",(person,person)).fetchone()
    _own(c,'');return dict(ultimo_login=last.get('entered'),ultima_atividade=last.get('seen'),por_dia=days,retencao=RETENTION,**more)


def find(c,sid,active=True,kinds=('portal',)):
    """Linha válida ou None. `active` renova a inatividade, no máximo uma vez por minuto."""
    if not sid or len(sid)>200:return None
    _own(c,sid)
    row=c.execute("""SELECT *,seen<now()-interval '1 minute' stale FROM sessions WHERE digest=%s AND kind=ANY(%s) AND ended IS NULL AND until>now()
        AND (kind<>'portal' OR seen>now()-make_interval(mins=>%s))""",(_digest(sid),list(kinds),rules(c)['inatividade'])).fetchone()
    if row and active and row['stale']:
        c.execute('UPDATE sessions SET seen=now() WHERE id=%s',(row['id'],))
        if row['kind']=='portal':_own(c,sid,row['person']);_used(c,row['person'])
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
