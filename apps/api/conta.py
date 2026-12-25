"""Conta de quem usa a instância: primeiro acesso, entrada por senha, saída, primeira fábrica e propriedade."""
import re,time
from fastapi import HTTPException,Request,Response
from psycopg import errors
import catalog,convite,people,senha
from catalog import router,require,connect,dict_row

FAILED='Login ou senha não conferem.'
LOGIN=re.compile(r'[a-z0-9][a-z0-9._-]{2,39}')
EMAIL=re.compile(r'[^\s@<>"]{1,64}@[^\s@<>"]+\.[^\s@<>".]{2,}')


def wrong(**fields):raise HTTPException(422,dict(campos=fields))


def fields(body,**limits):
    """Só os campos esperados, em texto e com tamanho limitado. Nada do que foi enviado volta na resposta."""
    require(isinstance(body,dict) and set(body)<=set(limits) and all(isinstance(v,str) for v in body.values()),422,'Verifique os campos')
    return {k:body.get(k,'') for k in limits if len(body.get(k,''))<=limits[k] or wrong(**{k:f'Use no máximo {limits[k]} caracteres'})}


def identity_errors(f):
    """Nome, login e e-mail, iguais no primeiro acesso e no cadastro de usuário. Devolve os valores já normalizados."""
    out,bad={},{}
    out['nome']=' '.join(f['nome'].split());out['login']=f['login'].strip().lower();out['email']=f['email'].strip().lower()
    if not 3<=len(out['nome'])<=120 or not any(ch.isalpha() for ch in out['nome']):bad['nome']='Escreva o nome completo'
    if not LOGIN.fullmatch(out['login']):bad['login']='Use de 3 a 40 letras sem acento, números, ponto, hífen ou sublinhado'
    if not EMAIL.fullmatch(out['email']):bad['email']='Escreva um e-mail completo, como nome@exemplo.org'
    return out,bad


def choose(password,again,**who):
    bad={}
    reason=senha.refuse(password,**who)
    if reason:bad['senha']=reason
    if password!=again:bad['confirma']='As duas senhas são diferentes'
    return bad


def store(c,person,secret,provisional=False,hours=None):
    """Grava só o resumo. O contexto `lab.auth` abre apenas a linha desta pessoa."""
    c.execute("SELECT set_config('lab.auth',%s,true)",(person,))
    c.execute("""INSERT INTO credentials(person,secret,provisional,expires) VALUES(%s,%s,%s,now()+make_interval(hours=>%s))
        ON CONFLICT(person) DO UPDATE SET secret=excluded.secret,provisional=excluded.provisional,expires=excluded.expires,changed=now()""",(person,secret,provisional,hours))
    c.execute("SELECT set_config('lab.auth','',true)")


def proof(person,password):
    """Confere a senha atual de quem já está em sessão."""
    with connect() as db:
        c=db.cursor(row_factory=dict_row);c.execute("SELECT set_config('lab.auth',%s,true)",(person,))
        row=c.execute('SELECT secret FROM credentials WHERE person=%s',(person,)).fetchone()
    require(senha.verify(password,row and row['secret']),403,'A senha atual não confere')


def first(request,response,body):
    f=fields(body,convite=200,nome=120,email=254,login=40,senha=400,confirma=400)
    who,bad=identity_errors(f);bad.update(choose(f['senha'],f['confirma'],login=who['login'],email=who['email'],name=who['nome']))
    if bad:wrong(**bad)
    with connect() as db:good=convite.valid(db.cursor(row_factory=dict_row),f['convite'])
    require(good,403,convite.REFUSED)
    secret=senha.make(f['senha']);person=people.new_key('P')
    try:
        with connect() as db:
            c=db.cursor(row_factory=dict_row);people.system(c)
            # A linha do convite serializa envios simultâneos: só um passa de vigente a usado.
            won=c.execute("UPDATE invites SET state='usado',used=now(),used_by=%s WHERE id=%s AND state='vigente' AND expires>clock_timestamp() RETURNING id",(person,good)).fetchone()
            require(won and not convite.owned(c),403,convite.REFUSED)
            c.execute('INSERT INTO people(person,name,login,email,owner) VALUES(%s,%s,%s,%s,true)',(person,who['nome'],who['login'],who['email']))
            store(c,person,secret)
            convite.log(c,person,'dono',person,dict(convite=good,perfil='Administrador'))
    except errors.UniqueViolation:raise HTTPException(409,'Este login ou e-mail já está cadastrado')
    return enter(request,response,person)


def enter(request,response,person,project=None):
    import access
    return catalog.begin(request,response,access.entrance(person,project))


def login(request,response,body):
    f=fields(body,quem=254,senha=400,fabrica=60);who=f['quem'].strip().lower()
    with connect() as db:
        c=db.cursor(row_factory=dict_row);people.system(c)
        row=c.execute("SELECT person,status FROM people WHERE lower(login)=%s OR lower(email)=%s",(who,who)).fetchone()
        c.execute("SELECT set_config('lab.auth',%s,true)",(row['person'] if row else '',))
        key=c.execute('SELECT secret FROM credentials WHERE person=%s',(row['person'] if row else '',)).fetchone()
    ok=senha.verify(f['senha'],key and key['secret'])
    require(ok and row['status']=='Ativo',401,FAILED)
    return enter(request,response,row['person'],f['fabrica'] or None)


def current(request):
    """Quem está em sessão, com ou sem fábrica."""
    entry=catalog.sessions.get(request.cookies.get(catalog.cookie_name))
    require(entry and entry[2]>time.monotonic(),401,'Entre de novo')
    return catalog.identity(request,entry[4]),entry[4]


def logout(request,response,body):
    current(request);catalog.sessions.pop(request.cookies.get(catalog.cookie_name),None)
    response.delete_cookie(catalog.cookie_name,path='/api',secure=catalog.secure,httponly=True,samesite='strict')
    return dict(ok=True)


def factory(request,response,body):
    person,_=current(request);f=fields(body,nome=80,modulo=60,funcao=20)
    if not 2<=len(f['nome'].strip()):wrong(nome='Escreva o nome da fábrica')
    if f['funcao'] not in ('',*people.FUNCTIONS):wrong(funcao='Escolha uma função da lista')
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        project=people.create_factory(c,person,f['nome'],f['modulo'].strip() or 'Geral',f['funcao'] or None)
        convite.log(c,person,'fábrica',person,dict(fabrica=project,nome=f['nome'].strip()))
    return enter(request,response,person,project)


def ownership(request,response,body):
    """Passa a propriedade a outro administrador ativo. Só o dono, com a própria senha."""
    person,_=current(request);f=fields(body,pessoa=60,senha=400);require(f['pessoa']!=person,422,'Escolha outra pessoa');proof(person,f['senha'])
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        c.execute("SELECT pg_advisory_xact_lock(hashtext('propriedade')),set_config('lab.person',%s,true)",(person,))
        require(people.owner(c,person))
        require(f['pessoa'] in admins(c,person),409,'A propriedade só passa para um administrador ativo')
        c.execute('UPDATE people SET owner=true WHERE person=%s',(f['pessoa'],))
        c.execute('UPDATE people SET owner=false WHERE person=%s',(person,))
        convite.log(c,person,'propriedade',f['pessoa'],dict(de=person,para=f['pessoa']))
    return dict(ok=True)


def admins(c,person):
    """Administradores ativos das fábricas de quem pergunta, fora ele mesmo."""
    found=set()
    for f in people.login(c,person)['factories']:
        people.enter(c,f['project'],person)
        found|={r['person'] for r in c.execute("SELECT a.person FROM principals a JOIN people u ON u.person=a.person JOIN queue_members q ON q.person=a.person AND q.project=%s AND q.active WHERE 'Administrador'=ANY(a.roles) AND NOT a.blocked AND u.status='Ativo'",(f['project'],)).fetchall()}
    return found-{person}


OPS=dict(primeiro=first,entrar=login,sair=logout,fabrica=factory,propriedade=ownership)


@router.post('/account/{op}')
def account(op:str,request:Request,response:Response,body:dict|None=None):
    catalog.guard(request);require(op in OPS,404,'Operação inexistente')
    return OPS[op](request,response,body or {})
