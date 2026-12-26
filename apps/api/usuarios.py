"""Usuários da instância: cadastro, acesso por fábrica, situação, uso e responsabilidades. Só o administrador; a escolha de pessoa é de quem está na fábrica."""
import hashlib,json,re,secrets,unicodedata
from datetime import date
from fastapi import Request
from psycopg import errors
import access,ambiente,conta,convite,matriz,people,perfis,responsaveis,sessao
from catalog import router,require,connect,dict_row

PAGE=25
HOURS=72
STATUS={'Ativo':'Ativo','Bloqueado':'Suspenso','Inativo':'Inativo','Pendente':'Pendente'}
CODES={v:k for k,v in STATUS.items()}
PLAIN="translate(lower({}),'áàâãäéèêëíìîïóòôõöúùûüçñ','aaaaaeeeeiiiiooooouuuucn')"
# Letras e números que não se confundem ao ditar.
SAFE='abcdefghjkmnpqrstuvwxyz23456789'


def folded(text):return ''.join(ch for ch in unicodedata.normalize('NFKD',text.casefold()) if not unicodedata.combining(ch)).strip()
def everywhere(c,only=''):c.execute("SELECT set_config('lab.all','1',true),set_config('lab.only',%s,true),set_config('lab.project',%s,true)",(only,only))
def back_home(c):c.execute("SELECT set_config('lab.all','',true),set_config('lab.only','',true),set_config('lab.project','',true)")


class inside:
    """Trabalha em uma fábrica por vez, como administrador da instância, mesmo sem participar dela."""
    def __init__(s,c,project):s.c,s.project=c,project
    def __enter__(s):
        everywhere(s.c,s.project);row=s.c.execute('SELECT org_id FROM lab_orgs').fetchone();require(row,404,'Fábrica não encontrada')
        people.refresh(s.c,s.project);return row['org_id']
    def __exit__(s,*a):
        if not a[0]:back_home(s.c)


def factories(c):
    everywhere(c);out=c.execute('SELECT project id,name nome FROM factories ORDER BY created,project').fetchall();back_home(c);return out


def one(c,person):
    require(isinstance(person,str) and 0<len(person)<=60,422,'Escolha uma pessoa')
    everywhere(c);row=c.execute('SELECT * FROM people WHERE person=%s FOR UPDATE',(person,)).fetchone();back_home(c)
    require(row,404,'Usuário não encontrado');return row


def links(c,person):
    """Vínculos da pessoa: fábrica, função, perfis e alcance."""
    everywhere(c)
    rows=c.execute("""SELECT q.project fabrica,f.name nome,coalesce(q.responsibility,'') funcao,q.lead responde,a.roles perfis,a.scopes alcance,a.blocked bloqueado
        FROM queue_members q JOIN factories f ON f.project=q.project JOIN lab_orgs o ON o.project=q.project LEFT JOIN principals a ON a.org=o.org_id AND a.person=q.person
        WHERE q.person=%s AND q.active ORDER BY f.created,f.project""",(person,)).fetchall()
    back_home(c);return rows


def mark(own,linked):
    """Impressão do que a tela viu. Se mudou, a gravação é recusada."""
    seen=[own[k] for k in ('name','login','email','status','admin','owner')]+[[r[k] for k in ('fabrica','funcao','perfis','alcance')] for r in linked]
    return hashlib.sha256(json.dumps(seen,ensure_ascii=False,sort_keys=True,default=str).encode()).hexdigest()[:20]


def fresh(c,body):
    own=one(c,body.get('id'));linked=links(c,own['person']);require(body.get('versao')==mark(own,linked),409,'Outra pessoa mudou este cadastro. Atualize e confira antes de salvar');return own,linked


def only(body,*names):require(set(body)<=set(names),422,'Verifique os campos')
def text(body,name,limit,least=0):
    v=' '.join(str(body.get(name) or '').split())
    if not least<=len(v)<=limit:conta.wrong(**{name:f'Use de {least} a {limit} caracteres' if least else f'Use até {limit} caracteres'})
    return v


# ---------- Lista ----------
def listing(c,actor,body):
    only(body,'busca','situacao','perfil','fabrica','pagina');q=folded(text(body,'busca',80));page=body.get('pagina',1);require(type(page) is int and 1<=page<=100000,422,'Página inválida')
    state,profile,factory=(str(body.get(k) or '') for k in ('situacao','perfil','fabrica'));require(state in ('',*CODES),422,'Situação inválida')
    like='%'+re.sub(r'([%_\\])',r'\\\1',q)+'%';where=['true'];args=[]
    if q:where.append(f"({PLAIN.format('u.name')} LIKE %s OR lower(u.login) LIKE %s OR lower(u.email) LIKE %s)");args+=[like]*3
    if state:where.append('u.status=%s');args.append(CODES[state])
    everywhere(c)
    if profile==matriz.ADMIN:where.append('(u.owner OR u.admin)')
    elif profile:where.append('u.person=ANY(%s)');args.append([r['person'] for r in c.execute('SELECT DISTINCT a.person FROM principals a JOIN lab_orgs o ON o.org_id=a.org JOIN queue_members q ON q.project=o.project AND q.person=a.person AND q.active WHERE %s=ANY(a.roles)',(profile,))])
    if factory:where.append('u.person=ANY(%s)');args.append([r['person'] for r in c.execute('SELECT person FROM queue_members WHERE project=%s AND active',(factory,))])
    rows=c.execute(f"""SELECT u.person id,u.name nome,u.login,u.email,u.status,u.owner dono,u.admin,u.back volta,u.unattended soltas,count(*) OVER() total
        FROM people u WHERE {' AND '.join(where)} ORDER BY lower(u.name),u.person LIMIT %s OFFSET %s""",(*args,PAGE,(page-1)*PAGE)).fetchall()
    total=rows[0]['total'] if rows else c.execute(f"SELECT count(*) n FROM people u WHERE {' AND '.join(where)}",args).fetchone()['n']
    ids=[r['id'] for r in rows];names={p.id:p.name for p in perfis.available(c)}
    used={r['person']:r for r in c.execute('SELECT * FROM last_use WHERE person=ANY(%s)',(ids,))};held={}
    for r in c.execute("""SELECT q.person,f.name,a.roles FROM queue_members q JOIN factories f ON f.project=q.project JOIN lab_orgs o ON o.project=q.project
        LEFT JOIN principals a ON a.org=o.org_id AND a.person=q.person WHERE q.active AND q.person=ANY(%s) ORDER BY f.created""",(ids,)):held.setdefault(r['person'],[]).append(r)
    alert=c.execute("SELECT person id,name nome,status,back volta,unattended soltas FROM people WHERE status<>'Ativo' AND (unattended>0 OR back<=current_date) ORDER BY lower(name) LIMIT 20").fetchall()
    back_home(c)
    for r in rows:
        mine=held.get(r['id'],[]);r.pop('total');r['situacao']=STATUS[r.pop('status')];use=used.get(r['id'],{})
        r.update(fabricas=[x['name'] for x in mine],perfis=[*(['Administrador'] if r['dono'] or r['admin'] else []),*sorted({names[i] for x in mine for i in x['roles'] or [] if i in names})],ultimo_acesso=use.get('entered'),ultima_atividade=use.get('seen'))
    return dict(usuarios=rows,total=total,pagina=page,por_pagina=PAGE,avisos=[dict(a,situacao=STATUS[a.pop('status')]) for a in alert],
        fabricas=factories(c),perfis=[dict(id=i,nome=n) for i,n in names.items()],situacoes=list(CODES))


def options(c,actor,body):
    """O que pode ser escolhido no cadastro: fábricas, com os lugares de cada uma, perfis e funções."""
    only(body);out=[]
    for f in factories(c):
        with inside(c,f['id']) as org:out.append(dict(f,lugares=perfis.places(c,org,f['id'])))
    return dict(fabricas=out,perfis=[dict(id=p.id,name=p.name,scope=p.scope,summary=p.summary) for p in perfis.available(c) if p.id!=matriz.ADMIN],funcoes=people.FUNCTIONS)


def suggest(c,actor,body):
    """Login a partir do nome: primeiro.último, com número se já existir."""
    only(body,'nome');words=re.findall('[a-z0-9]+',folded(text(body,'nome',120)))
    if not words:return dict(login='')
    base='.'.join(dict.fromkeys([words[0],words[-1]]))[:36]
    if len(base)<3:base=(base+'.usuario')[:36]
    everywhere(c);taken={r['login'] for r in c.execute("SELECT lower(login) login FROM people WHERE lower(login) LIKE %s",(base.replace('_','\\_')+'%',))};back_home(c)
    return dict(login=next(x for x in (base,*(base+str(n) for n in range(2,1000))) if x not in taken))


# ---------- Cadastro ----------
def provisional(c,person):
    if ambiente.trial():return None
    made='-'.join(''.join(secrets.choice(SAFE) for _ in range(5)) for _ in range(4))
    import senha
    conta.store(c,person,senha.make(made),provisional=True,hours=HOURS);return made


def wanted(value):
    """Vínculos pedidos, conferidos na forma. O conteúdo é conferido dentro de cada fábrica."""
    require(isinstance(value,list) and len(value)<=50 and all(isinstance(x,dict) and set(x)=={'fabrica','funcao','perfis','alcance'} and isinstance(x['fabrica'],str) and isinstance(x['perfis'],list) and isinstance(x['alcance'],dict) for x in value),422,'Verifique as fábricas')
    require(len({x['fabrica'] for x in value})==len(value),422,'Fábrica repetida')
    for x in value:require(x['funcao'] in ('',*people.FUNCTIONS),422,'Escolha uma função da lista')
    return value


def apply(c,person,before,after,boss):
    """Deixa os vínculos como pedido. Devolve a diferença, para o histórico."""
    old={r['fabrica']:r for r in before};new={r['fabrica']:r for r in after};known={f['id']:f['nome'] for f in factories(c)};require(set(new)<=set(known),422,'Escolha as fábricas da lista')
    changes=[]
    for key in [*old,*[k for k in new if k not in old]]:
        a,b=old.get(key),new.get(key)
        with inside(c,key) as org:
            if not b:people.unlink(c,key,person);changes.append(dict(fabrica=known[key],antes=describe(a),depois='sem vínculo'));continue
            require(b['perfis'] or boss,422,f'Escolha ao menos um perfil em {known[key]}')
            if not a:people.link(c,key,person,b['funcao'] or None,roles=[])
            elif a['funcao']!=b['funcao']:people.link(c,key,person,b['funcao'] or None,keep=True)
            if not a or (a['perfis'],a['alcance'])!=(b['perfis'],b['alcance']):perfis.assign(c,org,key,person,b['perfis'],b['alcance'])
        if not a or describe(a)!=describe(b):changes.append(dict(fabrica=known[key],antes=describe(a) if a else 'sem vínculo',depois=describe(b)))
    return changes


def describe(r):return dict(funcao=r['funcao'],perfis=r['perfis'],alcance=r['alcance'])


def clash(c,who,person=''):
    """Aponta o campo repetido. A corrida entre dois cadastros é resolvida pelo índice único do banco."""
    everywhere(c);bad={}
    for k,label in (('login','login'),('email','e-mail')):
        if c.execute(f'SELECT 1 FROM people WHERE lower({k})=%s AND person<>%s',(who[k],person)).fetchone():bad[k]=f'Este {label} já é de outro usuário'
    back_home(c)
    if bad:conta.wrong(**bad)


def create(c,actor,body):
    only(body,'nome','email','login','administrador','fabricas');require(type(body.get('administrador',False)) is bool,422,'Verifique os campos');boss=body.get('administrador',False)
    who,bad=conta.identity_errors({k:str(body.get(k) or '')[:400] for k in ('nome','email','login')})
    if bad:conta.wrong(**bad)
    after=wanted(body.get('fabricas',[]));require(after,422,'Escolha ao menos uma fábrica');clash(c,who)
    person=people.new_key('P')
    try:c.execute('INSERT INTO people(person,name,login,email,admin) VALUES(%s,%s,%s,%s,%s)',(person,who['nome'],who['login'],who['email'],boss))
    except errors.UniqueViolation:require(False,409,'Este login ou e-mail acabou de ser cadastrado')
    changes=apply(c,person,[],after,boss);made=provisional(c,person)
    convite.log(c,actor,'usuário criado',person,dict(administrador=boss,acesso=changes));return dict(id=person,login=who['login'],senha=made,horas=HOURS)


def save(c,actor,body):
    only(body,'id','versao','nome','email','login');own,_=fresh(c,body)
    who,bad=conta.identity_errors({k:str(body.get(k) or '')[:400] for k in ('nome','email','login')})
    if bad:conta.wrong(**bad)
    clash(c,who,own['person']);old=dict(nome=own['name'],login=own['login'],email=own['email'])
    if who==old:return dict(ok=True)
    try:c.execute('UPDATE people SET name=%s,login=%s,email=%s WHERE person=%s',(who['nome'],who['login'],who['email'],own['person']))
    except errors.UniqueViolation:require(False,409,'Este login ou e-mail acabou de ser cadastrado')
    convite.log(c,actor,'dados alterados',own['person'],dict(antes={k:v for k,v in old.items() if v!=who[k]},depois={k:who[k] for k in old if old[k]!=who[k]}));return dict(ok=True)


def reach(c,actor,body):
    only(body,'id','versao','administrador','fabricas');own,before=fresh(c,body);person=own['person'];require(person!=actor,403,'Ninguém muda o próprio acesso. Peça a outro administrador')
    boss=body.get('administrador');require(type(boss) is bool,422,'Verifique os campos');require(own['status']!='Inativo',409,'Reative o usuário antes de mudar o acesso')
    after=wanted(body.get('fabricas',[]))
    if boss!=own['admin'] and not own['owner']:c.execute('UPDATE people SET admin=%s WHERE person=%s',(boss,person))
    changes=apply(c,person,before,after,boss or own['owner'])
    if changes or boss!=own['admin']:convite.log(c,actor,'acesso alterado',person,dict(administrador=boss,acesso=changes))
    return dict(ok=True)


# ---------- Ficha ----------
def record(c,actor,body):
    only(body,'id');own=one(c,body.get('id'));person=own['person'];linked=links(c,person);names={p.id:p for p in perfis.available(c)}
    for r in linked:
        with inside(c,r['fabrica']) as org:
            line=c.execute('SELECT %s::text person,roles,scopes,blocked,%s::boolean admin FROM principals WHERE org=%s AND person=%s',(person,own['owner'] or own['admin'],org,person)).fetchone()
            places=perfis.places(c,org,r['fabrica']);label={x['id']:x['name'] for v in places.values() for x in v};line.update(unit='Unidade padrão',sector=access.SECTOR.get(r['funcao'],'Sem setor'),project=r['fabrica'])
            profiles=access.held(c,line);r['efetivo']=sentences(c,line,profiles);r['nomes']=[p.name for p,_ in profiles]
            r['alcance_nomes']={names[i].name:[label.get(x,'item retirado') for x in v] for i,v in (r['alcance'] or {}).items() if i in names}
    use=sessao.usage(c,person);everywhere(c)
    use['por_modulo']=[dict(modulo=r['area'],acoes=r['n']) for r in c.execute("SELECT area,count(*) n FROM admin_log WHERE actor=%s AND created>now()-interval '30 days' GROUP BY area ORDER BY n DESC,area LIMIT 30",(person,))]
    who={r['person']:r['name'] for r in c.execute('SELECT person,name FROM people')}
    history=[dict(quando=r['created'],quem=who.get(r['actor'],r['actor']),acao=r['action'],info=told(r['info'],names,who)) for r in c.execute('SELECT * FROM instance_log WHERE subject=%s ORDER BY seq DESC LIMIT 100',(person,))];back_home(c)
    return dict(id=person,nome=own['name'],login=own['login'],email=own['email'],situacao=STATUS[own['status']],dono=own['owner'],administrador=own['admin'] or own['owner'],volta=own['back'],soltas=own['unattended'],criado=own['created'],
        eu=person==actor,versao=mark(own,links(c,person)),vinculos=linked,uso=dict(use,sessoes=sessao.listing(c,person)),historico=history,responsabilidades=duties(c,person,linked))


VERB={'Ler':'ver','Exportar':'exportar','Ver custo':'ver custos','Editar':'criar e alterar','Executar':'executar','Usar conexão':'usar conexões','Editar skill':'editar skills','Gerenciar modelo':'configurar modelos e agentes','Autorizar ferramenta':'autorizar ferramentas','Aprovar entrega':'aprovar entrega','Estrutura':'mudar a estrutura','Acesso':'cuidar de usuários e perfis'}
def sentences(c,line,profiles):
    """Acesso efetivo em frases, já com regras de negação e função."""
    out=[]
    for k in matriz.RESOURCES:
        acts=[a for a in matriz.ACTIONS if a in access.effective(c,line,access.strict(a),k,profiles)]
        if acts:out.append(matriz.label(k)+': '+', '.join(VERB.get(a,a.lower()) for a in acts))
    return out


def told(info,names,who):
    """Detalhe do histórico em pares curtos, sem chave técnica."""
    def say(v):
        if isinstance(v,dict):
            if 'perfis' in v:return ' · '.join(x for x in [v.get('funcao') and 'função '+v['funcao'],'perfis '+(', '.join(names[i].name if i in names else i for i in v['perfis'] or []) or 'nenhum')] if x)
            return ', '.join(f'{k}: {say(x)}' for k,x in v.items())
        if isinstance(v,list):return '; '.join(say(x) for x in v)
        return 'sim' if v is True else 'não' if v is False else who.get(v,str(v)) if v is not None else '—'
    label=dict(administrador='Administrador',acesso='Acesso',antes='Antes',depois='Depois',motivo='Motivo',volta='Volta prevista',substituto='Substituto',passadas='Responsabilidades passadas',soltas='Ficaram sem responsável',encerradas='Sessões encerradas',fabrica='Fábrica',nome='Nome',de='De',para='Para')
    out=[]
    for k,v in (info or {}).items():
        if k=='acesso':out+= [dict(nome=x['fabrica'],valor=f"{say(x['antes'])} → {say(x['depois'])}") for x in v]
        elif k in label:out.append(dict(nome=label[k],valor=say(v)))
    return out


def duties(c,person,linked):
    out=[]
    for r in linked:
        with inside(c,r['fabrica']) as org:out+=[dict(x,fabrica=r['fabrica'],fabrica_nome=r['nome']) for x in responsaveis.of(c,org,r['fabrica'],person)]
    return out


# ---------- Situação ----------
def candidates(c,actor,body):
    """Quem pode receber as responsabilidades: ativo e em todas as fábricas em que há algo aberto."""
    only(body,'id','busca');own=one(c,body.get('id'));places={d['fabrica'] for d in duties(c,own['person'],links(c,own['person']))};q=folded(text(body,'busca',80));everywhere(c)
    rows=c.execute("""SELECT u.person id,u.name nome,string_agg(DISTINCT nullif(q.responsibility,''),', ') funcao FROM people u JOIN queue_members q ON q.person=u.person AND q.active
        WHERE u.status='Ativo' AND u.person<>%s AND q.project=ANY(%s) GROUP BY u.person,u.name HAVING count(DISTINCT q.project)=%s ORDER BY lower(u.name)""",(own['person'],list(places),len(places))).fetchall();back_home(c)
    return dict(pessoas=[dict(r,funcao=r['funcao'] or 'Sem função') for r in rows if q in folded(r['nome'])][:20])


def move(c,actor,person,linked,to):
    """Passa tudo ou explica quem não participa. Devolve quantas passaram e o que ficou."""
    open_=duties(c,person,linked);done=0;left=[]
    everywhere(c);good=c.execute("SELECT name FROM people WHERE person=%s AND status='Ativo'",(to,)).fetchone();there={r['project'] for r in c.execute('SELECT project FROM queue_members WHERE person=%s AND active',(to,))};back_home(c)
    require(good and to!=person,422,'Escolha uma pessoa ativa');missing=sorted({d['fabrica_nome'] for d in open_ if d['fabrica'] not in there});require(not missing,409,f"{good['name']} não participa de {', '.join(missing)}. Escolha outra pessoa")
    for r in linked:
        items=[d for d in open_ if d['fabrica']==r['fabrica']]
        if not items:continue
        with inside(c,r['fabrica']) as org:
            c.execute('SELECT pg_advisory_xact_lock(hashtext(%s))',(str(org),));rest=responsaveis.hand(c,org,r['fabrica'],actor,person,to,items);left+=rest;done+=len(items)-len(rest)
    return done,left


def stop(c,actor,body,status,action,**extra):
    own,linked=fresh(c,body);person=own['person'];require(person!=actor,403,'Ninguém suspende ou inativa a si mesmo. Peça a outro administrador');require(not own['owner'],409,'O dono da instância não pode ser suspenso. Passe a propriedade antes')
    require(own['status']!=status,409,f'O usuário já está {STATUS[status].lower()}');reason=text(body,'motivo',300,3);open_=duties(c,person,linked);choice=body.get('destino');done,left=0,open_
    if open_:
        require(choice in ('substituto','ninguem'),422,f'Há {len(open_)} responsabilidade(s) em aberto. Escolha um substituto ou confirme que ficam sem responsável')
        if choice=='substituto':done,left=move(c,actor,person,linked,body.get('substituto'))
    c.execute('UPDATE people SET status=%s,back=%s,unattended=%s WHERE person=%s',(status,extra.get('back'),len(left),person));n=sessao.end_all(c,person,'Acesso suspenso')
    convite.log(c,actor,action,person,dict(motivo=reason,**({'volta':str(extra['back'])} if extra.get('back') else {}),**({'substituto':body['substituto'],'passadas':done} if done else {}),soltas=len(left),encerradas=n))
    return dict(passadas=done,soltas=[dict(grupo=x['grupo'],nome=x['nome']) for x in left],encerradas=n)


def suspend(c,actor,body):
    only(body,'id','versao','motivo','volta','destino','substituto');back=None
    if body.get('volta'):
        try:back=date.fromisoformat(body['volta'])
        except (TypeError,ValueError):conta.wrong(volta='Use uma data válida')
        if back<=date.today():conta.wrong(volta='Escolha uma data depois de hoje')
    return stop(c,actor,body,'Bloqueado','suspensão',back=back)


def retire(c,actor,body):only(body,'id','versao','motivo','destino','substituto');return stop(c,actor,body,'Inativo','inativação')


def resume(c,actor,body):
    only(body,'id','versao');own,_=fresh(c,body);require(own['person']!=actor,403,'Ninguém muda a própria situação');require(own['status']!='Ativo',409,'O usuário já está ativo')
    c.execute("UPDATE people SET status='Ativo',back=NULL,unattended=0 WHERE person=%s",(own['person'],));sessao.end_all(c,own['person'],'Reativação');convite.log(c,actor,'reativação',own['person']);return dict(ok=True)


def reset(c,actor,body):
    """Senha provisória nova. A antiga deixa de valer e as sessões caem."""
    only(body,'id');own=one(c,body.get('id'));require(own['person']!=actor,403,'Troque a própria senha em Minha conta');require(own['status']=='Ativo',409,'Reative o usuário antes');require(own['login'],409,'Cadastre um login antes');require(not ambiente.trial(),409,'Na simulação não há senha')
    import tentativas
    made=provisional(c,own['person']);n=sessao.end_all(c,own['person'],'Senha redefinida');convite.log(c,actor,'senha redefinida',own['person'],dict(encerradas=n))
    with connect() as db:tentativas.clear(db.cursor(row_factory=dict_row),'conta:'+own['login'].lower(),'conta:'+(own['email'] or '').lower())
    return dict(id=own['person'],login=own['login'],senha=made,horas=HOURS)


def finish(c,actor,body):
    only(body,'id');own=one(c,body.get('id'));require(own['person']!=actor,403,'Encerre as próprias sessões em Minha conta');n=sessao.end_all(c,own['person'],'Encerrada por um administrador')
    convite.log(c,actor,'sessões encerradas',own['person'],dict(encerradas=n));return dict(encerradas=n)


def transfer(c,actor,body):
    """Passa as responsabilidades depois da suspensão ou de quem continua ativo."""
    only(body,'id','substituto');own=one(c,body.get('id'));done,left=move(c,actor,own['person'],links(c,own['person']),body.get('substituto'))
    require(done,409,'Nada pôde ser passado a esta pessoa');c.execute('UPDATE people SET unattended=%s WHERE person=%s',(len(left) if own['status']!='Ativo' else 0,own['person']))
    convite.log(c,actor,'responsabilidades passadas',own['person'],dict(substituto=body['substituto'],passadas=done,soltas=len(left)));return dict(passadas=done,soltas=[dict(grupo=x['grupo'],nome=x['nome']) for x in left])


def release(c,actor,body):
    """Tira o bloqueio antigo, que valia só em uma fábrica."""
    only(body,'id','fabrica');own=one(c,body.get('id'));require(own['person']!=actor,403,'Ninguém muda o próprio acesso')
    with inside(c,str(body.get('fabrica'))) as org:require(c.execute('UPDATE principals SET blocked=false WHERE org=%s AND person=%s AND blocked',(org,own['person'])).rowcount,409,'Não há bloqueio nesta fábrica')
    convite.log(c,actor,'desbloqueio na fábrica',own['person'],dict(fabrica=body['fabrica']));return dict(ok=True)


# ---------- Escolha de pessoa ----------
def choose(c,project,person,body):
    """Pessoas ativas da fábrica, para campos de responsável. Só nome e função."""
    only(body,'busca');q=folded(text(body,'busca',80));people.enter(c,project,person);own=access.row(c,project,person);require(access.held(c,own),403,'Seu perfil não abre a lista de pessoas')
    rows=[r for r in people.factory(project).rows if r['active'] and not r['blocked'] and q in folded(r['name'])]
    return dict(pessoas=[dict(id=r['person'],nome=r['name'],funcao=r['responsibility'] or 'Sem função') for r in sorted(rows,key=lambda r:folded(r['name']))][:20])


READS=dict(lista=listing,opcoes=options,sugerir=suggest,ver=record,candidatos=candidates)
WRITES=dict(criar=create,salvar=save,acesso=reach,suspender=suspend,inativar=retire,reativar=resume,senha=reset,encerrar=finish,transferir=transfer,desbloquear=release)


@router.post('/users/{op}')
def users(op:str,request:Request,body:dict|None=None):
    row=conta.ready(request);body=body or {};require(op=='escolher' or op in READS or op in WRITES,404,'Operação inexistente');person=row['person']
    with connect() as db:
        c=db.cursor(row_factory=dict_row);c.execute("SELECT set_config('lab.person',%s,true)",(person,))
        if op=='escolher':require(row['project'],409,'Escolha uma fábrica');return choose(c,row['project'],person,body)
        require(c.execute('SELECT lab_instance() ok').fetchone()['ok'],403,'Só o administrador cuida dos usuários')
        # Mudanças de cadastro entram uma de cada vez.
        if op in WRITES:c.execute("SELECT pg_advisory_xact_lock(hashtext('usuarios'))")
        return {**READS,**WRITES}[op](c,person,body)
