"""Conta de quem usa a instância: primeiro acesso, entrada por senha, sessões, senha, recuperação do dono e propriedade."""
import hashlib,re,secrets
from contextlib import suppress
from fastapi import HTTPException,Request,Response
from psycopg import errors
from psycopg.types.json import Jsonb
import ambiente,catalog,convite,people,senha,sessao,tentativas
from catalog import router,require,connect,dict_row

FAILED='Login ou senha não conferem.'
LOGIN=re.compile(r'[a-z0-9][a-z0-9._-]{2,39}')
EMAIL=re.compile(r'[^\s@<>"]{1,64}@[^\s@<>"]+\.[^\s@<>".]{2,}')
DEVICE=catalog.cookie_name+'_nav'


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


# ---------- Senha guardada ----------
def store(c,person,secret,provisional=False,hours=None):
    """Grava só o resumo. O contexto `lab.auth` abre apenas a linha desta pessoa."""
    c.execute("SELECT set_config('lab.auth',%s,true)",(person,))
    c.execute("""INSERT INTO credentials(person,secret,provisional,expires) VALUES(%s,%s,%s,now()+make_interval(hours=>%s))
        ON CONFLICT(person) DO UPDATE SET secret=excluded.secret,provisional=excluded.provisional,expires=excluded.expires,changed=now()""",(person,secret,provisional,hours))
    c.execute("SELECT set_config('lab.auth','',true)")


def credential(c,person):
    c.execute("SELECT set_config('lab.auth',%s,true)",(person,))
    row=c.execute('SELECT secret,provisional,known,expires<=now() late FROM credentials WHERE person=%s',(person,)).fetchone()
    c.execute("SELECT set_config('lab.auth','',true)");return row


def proof(person,password):
    """Confere a senha atual de quem já está em sessão, com a mesma contenção da entrada."""
    with connect() as db:pause=tentativas.claim(db.cursor(row_factory=dict_row),'sessao:'+person,known=True)
    tentativas.refuse(pause)
    with connect() as db:row=credential(db.cursor(row_factory=dict_row),person)
    if not senha.verify(password,row and row['secret']):wrong(atual='A senha atual não confere')
    with connect() as db:tentativas.clear(db.cursor(row_factory=dict_row),'sessao:'+person)


# ---------- Entrada ----------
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


def enter(request,response,person,project=None,must=False,entry=True):
    """Abre a sessão e lembra este navegador, por resumo, como já usado pela pessoa."""
    import access
    if must:
        with connect() as db:
            c=db.cursor(row_factory=dict_row);c.execute("SELECT set_config('lab.person',%s,true)",(person,))
            own=c.execute('SELECT name,owner,status FROM people WHERE person=%s',(person,)).fetchone();require(own['status']=='Ativo')
        # Antes da troca, a sessão não abre fábrica nenhuma.
        who=dict(person=person,project=None,generation=0,factories=[],name=own['name'],owner=own['owner'],factory='',job='',module='',editorial='')
    else:who=access.entrance(person,project)
    device=request.cookies.get(DEVICE) or secrets.token_urlsafe(24)
    with connect() as db:
        c=db.cursor(row_factory=dict_row);c.execute("SELECT set_config('lab.auth',%s,true)",(person,));mark=nav(device)
        c.execute("UPDATE credentials SET known=(array_remove(known,%s)||%s::text)[greatest(cardinality(array_remove(known,%s))-8,1):] WHERE person=%s",(mark,mark,mark,person))
    done=catalog.begin(request,response,who,must,entry)
    catalog.put_cookie(response,DEVICE,device,180*86400)
    return done


def nav(device):return hashlib.sha256(f'navegador/{device}'.encode()).hexdigest()


def login(request,response,body):
    f=fields(body,quem=254,senha=400,fabrica=60);who=f['quem'].strip().lower();device=request.cookies.get(DEVICE)
    with connect() as db:
        c=db.cursor(row_factory=dict_row);people.system(c)
        row=c.execute("SELECT person,status FROM people WHERE lower(login)=%s OR lower(email)=%s",(who,who)).fetchone()
        key=credential(c,row['person'] if row else '')
        # Navegador em que a pessoa já entrou conta à parte: errar de fora não a tranca.
        known=bool(key and device and nav(device) in key['known'])
        account='navegador:'+row['person']+nav(device) if known else 'conta:'+who
        pause=tentativas.claim(c,account,known)
    tentativas.refuse(pause)
    ok=senha.verify(f['senha'],key and key['secret']) and row['status']=='Ativo'
    if not ok:
        with connect() as db:
            c=db.cursor(row_factory=dict_row);tentativas.failed(c)
            if row:c.execute('INSERT INTO login_failures(person) VALUES(%s)',(row['person'],))
        raise HTTPException(401,FAILED)
    require(not key['late'],401,'A senha provisória venceu. Peça outra a um administrador')
    with connect() as db:
        c=db.cursor(row_factory=dict_row);tentativas.clear(c,account);sessao.forget(c)
        # Parâmetro reforçado depois: o resumo é refeito na próxima entrada.
        if senha.outdated(key['secret']):store(c,row['person'],senha.make(f['senha']),key['provisional'])
    return enter(request,response,row['person'],f['fabrica'] or None,must=key['provisional'])


def me(request,response,body):
    """Retoma a sessão deste cookie depois de recarregar a página. O CSRF sai do próprio cookie."""
    import access
    catalog.guard(request);sid=request.cookies.get(catalog.cookie_name)
    with connect() as db:row=sessao.find(db.cursor(row_factory=dict_row),sid)
    if not row:return dict(session=None)
    if row['must_change']:
        with connect() as db:
            c=db.cursor(row_factory=dict_row);c.execute("SELECT set_config('lab.person',%s,true)",(row['person'],))
            own=c.execute('SELECT name FROM people WHERE person=%s',(row['person'],)).fetchone()
        return dict(session=dict(catalog.described(dict(person=row['person'],project=None,factories=[],name=own['name'],owner=False),sid),must=True))
    try:who=access.entrance(row['person'],row['project'])
    except HTTPException:who=None
    if not who or who.pop('generation')!=row['generation'] or who['project']!=row['project']:
        with connect() as db:sessao.end(db.cursor(row_factory=dict_row),sid,'Acesso alterado')
        return dict(session=None)
    return dict(session=dict(catalog.described(who,sid),must=False))


def logout(request,response,body):
    row=catalog.session(request)
    with connect() as db:sessao.end(db.cursor(row_factory=dict_row),request.cookies.get(catalog.cookie_name),'Saída')
    response.delete_cookie(catalog.cookie_name,path='/api',secure=catalog.secure,httponly=True,samesite='strict')
    return dict(ok=bool(row))


def ready(request):
    row=catalog.session(request);require(not row['must_change'],403,'Troque a senha provisória antes de continuar')
    with connect() as db:
        c=db.cursor(row_factory=dict_row);c.execute("SELECT set_config('lab.person',%s,true)",(row['person'],))
        own=c.execute('SELECT status FROM people WHERE person=%s',(row['person'],)).fetchone()
    require(own and own['status']=='Ativo',401,'Sua sessão terminou. Entre de novo')
    return row


def switch(request,response,body):
    """Troca a fábrica ativa. O vínculo e o bloqueio são conferidos de novo."""
    import access
    row=ready(request);f=fields(body,fabrica=60);who=access.entrance(row['person'],f['fabrica']);sid=request.cookies.get(catalog.cookie_name);generation=who.pop('generation')
    with connect() as db:
        c=db.cursor(row_factory=dict_row);sessao._own(c,sid)
        c.execute('UPDATE sessions SET project=%s,generation=%s,seen=now() WHERE id=%s',(who['project'],generation,row['id']))
    return dict(catalog.described(who,sid),must=False)


def factory(request,response,body):
    person=ready(request)['person'];f=fields(body,nome=80,modulo=60,funcao=20,sobre=500,ramo=80,fuso=60)
    if not 2<=len(f['nome'].strip()):wrong(nome='Escreva o nome da fábrica')
    if f['funcao'] not in ('',*people.FUNCTIONS):wrong(funcao='Escolha uma função da lista')
    if (f['fuso'] or people.ZONE) not in people.ZONES:wrong(fuso='Escolha um fuso da lista')
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        project=people.create_factory(c,person,f['nome'],f['modulo'].strip() or 'Geral',f['funcao'] or None,f['sobre'].strip(),f['ramo'].strip(),f['fuso'] or people.ZONE)
        convite.log(c,person,'fábrica',person,dict(fabrica=project,nome=f['nome'].strip()))
    return switch(request,response,dict(fabrica=project))


# ---------- Minha conta ----------
def fuso(c,row):
    """Datas da conta saem no fuso da fábrica aberta. O contexto da fábrica não fica na transação."""
    if row['project']:
        with suppress(HTTPException):people.enter(c,row['project'],row['person'])
        c.execute("SELECT set_config('lab.project','',true)")


def account_page(request,response,body):
    row=ready(request);person=row['person']
    with connect() as db:
        c=db.cursor(row_factory=dict_row);fuso(c,row);c.execute("SELECT set_config('lab.person',%s,true)",(person,))
        own=c.execute('SELECT name nome,login,email,owner dono,created criado FROM people WHERE person=%s',(person,)).fetchone()
        key=credential(c,person);limits=sessao.rules(c)
        import scheduler
        return dict(own,vagas=None if scheduler.ambiente_ensaio() else dict(valores=scheduler.vagas(c),limites={k:dict(minimo=a,maximo=b) for k,(a,b,_) in scheduler.VAGAS.items()}),senha=bool(key),sessoes=sessao.listing(c,person,row['id']),uso=sessao.usage(c,person),regras=limits,limites={k:dict(minimo=a,maximo=b) for k,(a,b,_) in sessao.LIMITS.items()},
            herdeiros=[dict(id=p,name=n) for p,n in admins(c,person).items()] if own['dono'] else [])


def password(request,response,body):
    """Troca a própria senha. A provisória dispensa a atual, que acabou de ser conferida; as outras sessões caem."""
    row=catalog.session(request);person=row['person'];f=fields(body,atual=400,senha=400,confirma=400)
    with connect() as db:
        c=db.cursor(row_factory=dict_row);c.execute("SELECT set_config('lab.person',%s,true)",(person,))
        own=c.execute('SELECT name,login,email,status FROM people WHERE person=%s',(person,)).fetchone();key=credential(c,person)
    require(own['status']=='Ativo',401,'Sua sessão terminou. Entre de novo');require(key,409,'Esta pessoa entra sem senha na simulação')
    bad=choose(f['senha'],f['confirma'],login=own['login'] or '',email=own['email'] or '',name=own['name'])
    if bad:wrong(**bad)
    if not row['must_change']:proof(person,f['atual'])
    if senha.verify(f['senha'],key['secret']):wrong(senha='Escolha uma senha diferente da atual')
    change(person,f['senha'],person,'senha')
    return enter(request,response,person,row['project'],entry=False)


def change(person,new,actor,action):
    secret=senha.make(new)
    with connect() as db:
        c=db.cursor(row_factory=dict_row);store(c,person,secret);sessao.end_all(c,person,'Senha trocada')
        c.execute("SELECT set_config('lab.person',%s,true)",(actor,));convite.log(c,actor,action,person)


def close_others(request,response,body):
    row=ready(request);one=body.get('id');require(set(body)<={'id'} and (one is None or type(one) is int),422,'Verifique os campos')
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        if one is None:n=sessao.end_all(c,row['person'],'Encerrada pela pessoa',keep=row['id'])
        else:
            sessao._own(c,'',row['person']);n=c.execute("UPDATE sessions SET ended=now(),reason='Encerrada pela pessoa' WHERE id=%s AND person=%s AND ended IS NULL AND id<>%s",(one,row['person'],row['id'])).rowcount;sessao._own(c,'')
        c.execute("SELECT set_config('lab.person',%s,true)",(row['person'],));convite.log(c,row['person'],'sessões',row['person'],dict(encerradas=n))
    return dict(encerradas=n)


def entry_rules(request,response,body):
    """Tempo de sessão da instância. Vale para todas as sessões na próxima chamada; o total, nas novas."""
    person=ready(request)['person'];bad={}
    require(isinstance(body,dict) and set(body)==set(sessao.LIMITS),422,'Verifique os campos')
    for k,(low,high,_) in sessao.LIMITS.items():
        if not str(body[k]).isdecimal() or not low<=int(body[k])<=high:bad[k]=f'Use um número de {low} a {high}'
    if bad:wrong(**bad)
    new={k:int(body[k]) for k in sessao.LIMITS}
    with connect() as db:
        c=db.cursor(row_factory=dict_row);c.execute("SELECT set_config('lab.person',%s,true)",(person,));require(c.execute('SELECT lab_instance() ok').fetchone()['ok'])
        old=sessao.rules(c)
        c.execute("INSERT INTO instance_settings(key,value,changed_by) VALUES('sessao',%s,%s) ON CONFLICT(key) DO UPDATE SET value=excluded.value,changed=now(),changed_by=excluded.changed_by",(Jsonb(new),person))
        convite.log(c,person,'regras de entrada',None,dict(antes=old,depois=new))
    return new


def slots(request,response,body):
    """Quantos trabalhos de agente correm ao mesmo tempo na instalação. Vale na próxima vaga que abrir."""
    import scheduler
    person=ready(request)['person'];bad={};require(isinstance(body,dict) and set(body)==set(scheduler.VAGAS),422,'Verifique os campos')
    for k,(low,high,_) in scheduler.VAGAS.items():
        if not str(body[k]).isdecimal() or not low<=int(body[k])<=high:bad[k]=f'Use um número de {low} a {high}'
    if bad:wrong(**bad)
    new={k:int(body[k]) for k in scheduler.VAGAS}
    with connect() as db:
        c=db.cursor(row_factory=dict_row);c.execute("SELECT set_config('lab.person',%s,true)",(person,));require(c.execute('SELECT lab_instance() ok').fetchone()['ok'])
        old=scheduler.vagas(c)
        c.execute("INSERT INTO instance_settings(key,value,changed_by) VALUES('vagas',%s,%s) ON CONFLICT(key) DO UPDATE SET value=excluded.value,changed=now(),changed_by=excluded.changed_by",(Jsonb(new),person))
        convite.log(c,person,'vagas dos agentes',None,dict(antes=old,depois=new))
    return new


def ownership(request,response,body):
    """Passa a propriedade a outro administrador ativo. Só o dono, com a própria senha."""
    person=ready(request)['person'];f=fields(body,pessoa=60,atual=400);require(f['pessoa']!=person,422,'Escolha outra pessoa')
    with connect() as db:c=db.cursor(row_factory=dict_row);c.execute("SELECT set_config('lab.person',%s,true)",(person,));require(people.owner(c,person))
    proof(person,f['atual'])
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
    """Administradores ativos das fábricas de quem pergunta, fora ele mesmo: chave e nome."""
    found={}
    for f in people.login(c,person)['factories']:
        people.enter(c,f['project'],person)
        found.update({r['person']:r['name'] for r in c.execute("SELECT u.person,u.name FROM people u JOIN queue_members q ON q.person=u.person AND q.project=%s AND q.active WHERE u.admin AND u.status='Ativo'",(f['project'],))})
    found.pop(person,None);return found


# ---------- Recuperação do dono, com código gerado no terminal ----------
RECOVERY='Código inválido ou vencido. Gere outro no terminal de quem instalou a plataforma.'


def code_digest(code):return hashlib.sha256(f'recuperacao/{convite.target}/{code}'.encode()).hexdigest()


def new_code(c,wanted=''):
    people.system(c);c.execute("SELECT pg_advisory_xact_lock(hashtext('recuperacao'))")
    owners=c.execute("SELECT person,name,login FROM people WHERE owner AND status='Ativo' ORDER BY created").fetchall()
    require(owners,409,'Esta base ainda não tem dono. Use sh lab32 convite')
    chosen=[o for o in owners if not wanted or o['login']==wanted.lower()]
    require(len(chosen)==1,409,'Informe o login de um dono: '+', '.join(o['login'] or o['name'] for o in owners))
    c.execute("UPDATE recovery_codes SET state='trocado' WHERE state='vigente'")
    code='-'.join(secrets.token_hex(4) for _ in range(6))
    c.execute("INSERT INTO recovery_codes(person,digest,expires) VALUES(%s,%s,now()+interval '1 hour')",(chosen[0]['person'],code_digest(code)))
    convite.log(c,'@instalação','código de recuperação',chosen[0]['person'])
    return dict(codigo=code,login=chosen[0]['login'],nome=chosen[0]['name'])


def recover(request,response,body):
    f=fields(body,codigo=200,senha=400,confirma=400);code=f['codigo'].strip().lower()
    with connect() as db:
        c=db.cursor(row_factory=dict_row);people.system(c)
        row=c.execute("SELECT id,person,digest,expires>clock_timestamp() live FROM recovery_codes WHERE state='vigente' FOR UPDATE").fetchone()
        good=row and row['live'] and secrets.compare_digest(row['digest'],code_digest(code))
        if row and not good:c.execute("UPDATE recovery_codes SET tries=tries+1,state=CASE WHEN tries+1>=%s THEN 'esgotado' ELSE state END WHERE id=%s",(convite.TRIES,row['id']))
        own=c.execute('SELECT person,name,login,email FROM people WHERE person=%s',(row['person'],)).fetchone() if good else None
    require(own,403,RECOVERY)
    bad=choose(f['senha'],f['confirma'],login=own['login'] or '',email=own['email'] or '',name=own['name'])
    if bad:wrong(**bad)
    secret=senha.make(f['senha'])
    with connect() as db:
        c=db.cursor(row_factory=dict_row);people.system(c)
        require(c.execute("UPDATE recovery_codes SET state='usado',used=now() WHERE id=%s AND state='vigente' AND expires>clock_timestamp()",(row['id'],)).rowcount,403,RECOVERY)
        store(c,own['person'],secret);sessao.end_all(c,own['person'],'Senha recuperada')
        tentativas.clear(c,'conta:'+(own['login'] or ''),'conta:'+(own['email'] or ''))
        convite.log(c,own['person'],'senha recuperada',own['person'])
    return enter(request,response,own['person'])


OPS=dict(primeiro=first,entrar=login,eu=me,sair=logout,trocar=switch,fabrica=factory,conta=account_page,senha=password,encerrar=close_others,regras=entry_rules,vagas=slots,propriedade=ownership,recuperar=recover)
# Na simulação ninguém tem senha: a entrada é pelo seletor de pessoas de exemplo.
LOCAL={'primeiro','entrar','recuperar'}


@router.post('/account/{op}')
def account(op:str,request:Request,response:Response,body:dict|None=None):
    catalog.guard(request);require(op in OPS,404,'Operação inexistente')
    require(op not in LOCAL or not ambiente.trial(),403,'Na simulação, escolha uma pessoa de exemplo')
    return OPS[op](request,response,body or {})


if __name__=='__main__':
    import json,os,sys
    import ambiente
    if ambiente.trial():sys.exit('A simulação não usa senha')
    try:
        with connect() as db:made=new_code(db.cursor(row_factory=dict_row),(sys.argv[1:] or [''])[0])
    except HTTPException as error:sys.exit(error.detail)
    print(json.dumps(made))
