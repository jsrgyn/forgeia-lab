"""Bases de conhecimento na tela: uma lista, uma ficha, o conteúdo e quem usa. O registro continua o de rag81 e o das ligações, o de bindings82.
A ligação é uma só: a base mostra quem a usa e o agente mostra as bases dele a partir do mesmo registro."""
import re,time,uuid
import access,listas,people
from catalog import digest,require
from retrieval81 import clean

OPS=('lista','ver','opcoes','conteudo','mudar','ajustar','incluir')
LINKS=('lista','ver','opcoes')
SECRECY={'Interna':'Quem trabalha nesta fábrica pode consultar.','Restrita':'Só quem responde pela base ou por um agente ligado a ela.'}
STATES=('Ativa','Indexando','Precisa indexar','Falha ao indexar','Sem documento','Desativada')
LINKED=('Em vigor','Espera aprovação','Encerrada')
WIDE=('Agente','Setor','Processo')
# campo → padrão, de, até, exige refazer o índice
PARAMS=dict(size=(450,120,2000,True),overlap=(40,0,200,True),dimension=(256,128,512,True),limit=(5,1,12,False),minimum=(.18,0,1,False),context=(2000,200,8000,False),retention=(365,1,365,False),rerank=(True,None,None,False),mode=('Híbrida',None,None,False))
NAMES=dict(size='Tamanho do trecho',overlap='Sobreposição',dimension='Dimensão',limit='Trechos por pergunta',minimum='Relevância mínima',context='Texto por pergunta',retention='Validade do documento')


def mark(s):
    """Impressão do que a pessoa viu. O andamento da indexação fica fora: ele muda sozinho."""
    return digest([{k:v for k,v in s.items() if k not in ('docs','versions','generation','previous','job','active','sentido')},s['versions'],sorted(s['docs'])])[:20]
def who(project,p):return people.label(project,p) if p else ''
def alias(name,states):
    """Endereço curto a partir do nome. Repetido ganha número."""
    base=re.sub('[^a-z0-9]+','-',listas.folded(name or '')).strip('-')[:34].strip('-');base=base if re.match('[a-z].{2}',base) else 'base-'+(base or 'nova')
    return next(x for x in (base,*(f'{base}-{n}' for n in range(2,999))) if x not in states)
def lacking(s):
    """Documentos vigentes que ainda não estão no índice em uso."""
    import rag81
    items=(s.get('generation') or {}).get('items',{});return [k for k,d in rag81.current(s).items() if not (k in items and items[k]['hash']==d['hash'] and items[k]['version']==d['version'])]
def state(s):
    import rag81
    if s['job']['status']=='Na fila':return 'Indexando'
    if not rag81.current(s):return 'Sem documento'
    if s['active'] and s['online'] and len(lacking(s))<len(rag81.current(s)):return 'Precisa indexar' if lacking(s) else 'Ativa'
    if s['job']['status']=='Falha':return 'Falha ao indexar'
    return 'Precisa indexar' if lacking(s) or s['generation'].get('dimension')!=s['dimension'] else 'Desativada'


def reads(actor,s,pool):
    """Vê o conteúdo: quem responde pela base, a fábrica inteira quando ela é interna e quem responde por um agente ligado."""
    import rag81
    return actor==s['owner'] or rag81.secrecy(s)!='Restrita' or any(r['human']==actor and rag81.serves(s,k,pool) for k,r in pool.items())
def decides(c,project,actor):
    """Quem aprova ligação e texto proposto: Operações com permissão de aprovar, ou quem revisa documentos e cuida do conhecimento."""
    r=access.row(c,project,actor);return 'Aprovar entrega' in access.effective(c,r,'Restrita','conhecimento') or people.EDITORIAL.get(people.job(project,actor))=='revisor' and 'Gerenciar modelo' in access.effective(c,r,resource='conhecimento')
def keeps(c,project,actor,s):return actor==s['owner'] and 'Gerenciar modelo' in access.effective(c,access.row(c,project,actor),resource='conhecimento')


def titles(c):
    """Título e revisor do documento publicado, pelo nome que ele tem na base."""
    import editor47
    return {editor47.rag_title(x):x for x in editor47.published(c).values()}
def origin(d,docs):
    return d.get('origin') or ('Documento publicado' if d['title'].startswith('md:') else 'Arquivo ou texto enviado')
def document(project,s,d,docs):
    x=docs.get(d['title']);late=d['title'] in lacking(s);job=s['job']['status']
    return dict(id=s['alias']+'/'+d['title'],titulo=d['title'],nome=x['title'] if x else d['title'].removeprefix('md:'),base=s['alias'],base_nome=s['name'],origem=origin(d,docs),versao=d['version'],categoria=d['category'],formato=d['format'],licenca=d['license'],validade=d['expires'],em=d.get('at'),
        aprovacao='Aprovado por '+who(project,x['reviewer']) if x and x.get('reviewer') else 'Aprovado por '+who(project,d['reviewer']) if d.get('reviewer') else 'Sem revisão de outra pessoa',autor=who(project,x['owner'] if x else d.get('by','')),
        so_para=(s.get('acesso') or {}).get(d['title'],[]),indexacao='No índice' if not late else {'Na fila':'Na fila','Falha':'Falhou'}.get(job,'Fora do índice'),documento=x['id'] if x else '')


def targets(c,org,project):
    """Nome de cada agente, setor e processo, para mostrar a ligação sem código interno."""
    import designer,roster
    nodes={str(n['id']):n for n in c.execute('SELECT id,name,kind,archived FROM nodes')}
    return dict(Agente={k:r['label'] for k,r in roster.roster(c,org,project).items()},Setor={k:n['name'] for k,n in nodes.items()},Processo={k:x['name'] for k,x in designer.rows(c,project).items() if 'done' not in x},vivos={k for k,n in nodes.items() if not n['archived'] and n['kind']!='Unidade'})
def link_row(project,s,b,names):
    wide=b.get('wide');situation='Encerrada' if b.get('revoked') else 'Em vigor' if b['approved'] else 'Espera aprovação'
    kind=b['scope'] if wide else 'Agente';ref=b['target'] if wide else s['agent']
    return dict(id=b['id'],base=s['alias'],base_nome=s['name'],tipo=kind,alvo=ref,nome=names.get(kind,{}).get(ref) or 'Fora de uso',restricao='' if wide or b['scope']=='Agente' else b['scope'],uso='Negado' if b['deny'] else 'Só as regras fixas' if b['mode']=='Desativado' else 'Usa a base',
        modo=b['mode'],motivo=b.get('reason') or '',situacao=situation,autor=b['author'],autor_nome=who(project,b['author']),aprovou=who(project,b.get('reviewer','')),encerrou=who(project,b.get('closer','')),fixas=b['mandatory'],prioridade=b['priority'])
def touches(s,b,agent,r):
    """A ligação alcança este agente, mesmo antes de aprovada."""
    if not b.get('wide'):return s['agent']==agent
    return b['target'] in {'Agente':(agent,),'Setor':(r or {}).get('places',()),'Processo':(b['target'],)}[b['scope']]


def listing(c,org,project,actor,args,pool,states):
    rows=[]
    for s in states.values():
        if not reads(actor,s,pool):continue
        import rag81
        live=[b for b in s.get('bindings',[]) if b['approved']]
        rows.append(dict(id=s['alias'],nome=s['name'],descricao=s['description'],responsavel=s['owner'],responsavel_nome=who(project,s['owner']),sensibilidade=rag81.secrecy(s),situacao=state(s),documentos=len(rag81.current(s)),usos=len(live),criada=rag81.created(s)))
    orders=dict(nome='nome',responsavel='responsavel_nome',situacao='situacao',documentos='documentos',criada='criada');same=lambda k:lambda x,v:x[k]==v
    p=listas.Pedido(args,orders,dict(situacao=STATES,sensibilidade=tuple(SECRECY),responsavel=None),'nome');out=listas.recorte(p,rows,'id',orders,('nome','descricao','id'),{k:same(k) for k in ('situacao','sensibilidade','responsavel')})
    return dict(out,opcoes=dict(situacao=list(STATES),sensibilidade=list(SECRECY),responsavel=[dict(id=x,nome=who(project,x)) for x in dict.fromkeys(r['responsavel'] for r in rows)]))


def record(c,org,project,actor,alias,pool,states):
    import rag81
    s=states.get(alias);require(s and reads(actor,s,pool),404,'Base indisponível para você');docs=titles(c);names=targets(c,org,project);mine=keeps(c,project,actor,s);gen=s['generation'] or {}
    return dict(id=alias,versao=mark(s),nome=s['name'],descricao=s['description'],sensibilidade=rag81.secrecy(s),responsavel=s['owner'],responsavel_nome=who(project,s['owner']),autor_nome=who(project,s.get('author') or s['owner']),criada=rag81.created(s),situacao=state(s),
        agente=s['agent'],documentos=[document(project,s,d,docs) for d in rag81.lidos(s,actor,pool).values()],sentido=sentido(c,org,project,actor,s,mine),trechos=sum(len(x['parts']) for x in gen.get('items',{}).values()),indexada=gen.get('at'),andamento=s['job']['status'],erro=s['job'].get('error',''),anterior=bool(s['previous']),
        disponivel=s['online'],ativa=s['active'],cuida=mine,parametros={k:s[k] for k in PARAMS},colecao=s['collection'],tecnico=dict(provedor=s['provider'],modelo=s['model'],privacidade=s['privacy'],tamanho=len(str(s)),identificador=s['id']),
        ligacoes=[link_row(project,s,b,names) for b in s.get('bindings',[])],propostas=[dict(id=x['id'],tipo=x['kind'],titulo=x['title'],endereco=x.get('url',''),texto=x['text'],autor=who(project,x['author']),publicada=x['published'],decide=not x['published'] and x['author']!=actor and decides(c,project,actor)) for x in s.get('proposals',[])][-100:],
        agentes=[dict(id=k,nome=r['label']) for k,r in pool.items() if rag81.allowed(actor,s,k,pool)])


def sentido(c,org,project,actor,s,mine):
    import evo,rag81,significado
    return significado.mostra(evo.Ctx(c,org,project,actor,rag81.AREA,{},0,None),s,mine)


def options(c,org,project,actor,pool,states):
    import rag81,responsaveis
    return dict(pessoas=responsaveis.able(c,project,'Bases'),sensibilidades=[dict(id=k,nome=k,sobre=v) for k,v in SECRECY.items()],categorias=rag81.CATEGORIES,formatos=rag81.FORMATS,modos=rag81.MODES,
        parametros={k:dict(padrao=v[0],de=v[1],ate=v[2],refaz=v[3]) for k,v in PARAMS.items()},publicados=[dict(id=x['slug'],nome=x['title'],classe=x.get('rag',{}).get('classification','Interno')) for x in titles(c).values()],
        bases=[dict(id=s['alias'],nome=s['name'],cuida=keeps(c,project,actor,s)) for s in states.values() if reads(actor,s,pool)],eu=actor)


def content(c,project,actor,args,pool,states):
    docs=titles(c);import rag81
    rows=[document(project,s,d,docs) for s in states.values() if reads(actor,s,pool) for d in rag81.lidos(s,actor,pool).values()]
    orders=dict(nome='nome',base='base_nome',origem='origem',indexacao='indexacao',validade='validade');same=lambda k:lambda x,v:x[k]==v
    p=listas.Pedido(args,orders,dict(base=None,origem=None,indexacao=None),'nome');out=listas.recorte(p,rows,'id',orders,('nome','base_nome','autor'),{k:same(k) for k in ('base','origem','indexacao')});seen=lambda k:list(dict.fromkeys(r[k] for r in rows))
    return dict(out,opcoes=dict(base=[dict(id=s['alias'],nome=s['name']) for s in states.values() if reads(actor,s,pool)],origem=seen('origem'),indexacao=seen('indexacao')))


def into(s,x):
    """Põe a versão publicada do documento na base, no lugar da anterior."""
    import editor47,md84,rag81
    level=x.get('rag',{}).get('classification','Interno');require(level not in ('Restrito','Confidencial') or rag81.secrecy(s)=='Restrita',409,f'O documento é {level.lower()}: só entra em base restrita')
    title=editor47.rag_title(x);editor47.unindex(s,title);s['versions'][title]=x['revision']-1
    rag81.put(s,title,md84.text_for_index(x['slug'],x['revision'],x['markdown'])[:32000],x.get('rag',{}).get('category','Manuais'),'md','Própria',x['owner'],'Documento publicado')
    s['job']=dict(id=uuid.uuid4().hex,status='Na fila',full=False,wizard=False);return dict(alias=s['alias'],ticket=s['job']['id'],runner=s['owner'])


def seen(cmd,version,s=None,free=False):
    """Quem manda a versão da base que viu não depende do que mudou no resto da fábrica. Devolve os argumentos sem ela.
    `free`: consulta, ou envio que só acrescenta e já recusa repetição."""
    a=dict(cmd.args);mine=str(a.pop('versao','') or '')
    if free:return a
    if mine:require(s and mark(s)==mine,409,'Outra pessoa mudou esta base enquanto você olhava. Atualize e repita')
    else:require(cmd.expected==version,409,'Atualize o módulo')
    return a


def manage(c,org,project,actor,op,cmd,version,log,pool,states):
    import editor47,rag81
    a=cmd.args
    if op=='lista':return listing(c,org,project,actor,a,pool,states)
    if op=='conteudo':return content(c,project,actor,a,pool,states)
    if op=='opcoes':return options(c,org,project,actor,pool,states)
    if op=='ver':
        require(set(a)=={'id'},422,'Escolha uma base');return record(c,org,project,actor,str(a['id']),pool,states)
    s=states.get(a.get('alias'));require(s,404,'Base indisponível');access.check(c,project,actor,'Gerenciar modelo');require(actor==s['owner'],403,'Só quem responde pela base muda os dados dela');a=seen(cmd,version,s);a.pop('alias');out=dict(alias=s['alias'])
    if op=='mudar':
        bad={};name=str(a.get('name') or '').strip();about=str(a.get('description') or '').strip()
        if not 2<=len(name)<=75:bad['name']='Escreva de 2 a 75 caracteres'
        if len(about)>200:bad['description']='Use até 200 caracteres'
        if a.get('sensitivity') not in SECRECY:bad['sensitivity']='Escolha uma opção'
        if bad:listas.wrong(**bad)
        if a['sensitivity']!='Restrita':
            closed=[x['title'] for t,x in titles(c).items() if t in s['docs'] and x.get('rag',{}).get('classification') in ('Restrito','Confidencial')];require(not closed,409,'Documento restrito nesta base: '+', '.join(closed[:3])+'. Tire-o antes de abrir a base')
        clean(name);about and clean(about);s.update(name=name,description=about,sensitivity=a['sensitivity'])
    elif op=='ajustar':
        require(set(a)<=set(PARAMS) and a,422,'Verifique os campos');bad={}
        for k,v in a.items():
            _,low,high,_=PARAMS[k]
            if k=='mode':ok=v in rag81.MODES
            elif k=='rerank':ok=type(v) is bool
            elif k=='dimension':ok=v in (128,256,512)
            else:ok=(type(v) is int or k=='minimum' and type(v) is float) and low<=v<=high
            if not ok:bad[k]=f'Use um valor de {low} a {high}' if low is not None and k!='dimension' else 'Escolha uma opção'
        new={**s,**a}
        if not bad and not new['overlap']<new['size']<=new['context']:bad['size']='O trecho precisa ser maior que a sobreposição e caber no texto por pergunta'
        if bad:listas.wrong(**bad)
        redo=[k for k,v in a.items() if PARAMS[k][3] and v!=s[k]];jump='dimension' in redo;s.update(a)
        if jump:s.update(active=False,profile=rag81.profile(c,org,project,actor,s['dimension'],log))
        if redo and rag81.current(s):s['job']=dict(id=uuid.uuid4().hex,status='Na fila',full=True,wizard=False);out['ticket']=s['job']['id']
        out['refaz']=[NAMES[k] for k in redo]
    else:
        x=editor47.published(c).get(a.get('documento'));require(x,404,'Documento publicado não encontrado');out=into(s,x)
    rag81.store(c,org,project,s);log(c,org,actor,rag81.AREA,op,dict(alias=s['alias'],id=s['id'],documento=a.get('documento','')))
    return out


# ---------- Quem usa ----------
def links(c,org,project,actor,op,args,pool,states):
    import rag81
    names=targets(c,org,project);judge=decides(c,project,actor)
    # Quem aprova vê a ligação, o motivo e quem pediu, sem ver o conteúdo da base.
    seen_=[s for s in states.values() if judge or reads(actor,s,pool) or any(r['human']==actor for r in [pool.get(s['agent']) or {'human':''}])]
    if op=='lista':
        rows=[dict(link_row(project,s,b,names),_s=s,_b=b) for s in seen_ for b in s.get('bindings',[])];orders=dict(nome='nome',base='base_nome',tipo='tipo',situacao=lambda x:LINKED.index(x['situacao']))
        p=listas.Pedido(args,orders,dict(base=None,tipo=WIDE,situacao=LINKED,agente=None),'situacao');same=lambda k:lambda x,v:x[k]==v
        out=listas.recorte(p,rows,'id',orders,('nome','base_nome','motivo'),dict({k:same(k) for k in ('base','tipo','situacao')},agente=lambda x,v:touches(x['_s'],x['_b'],v,pool.get(v))))
        import escopos
        for x in out['itens']:
            x.pop('_s');x.pop('_b')
            # Ligação aprovada não atravessa setor: falta o compartilhamento de quem responde pela base.
            x['aviso']='A base é de outro setor. Falta um compartilhamento aprovado.' if x['tipo']=='Agente' and x['situacao']!='Encerrada' and x['uso']!='Negado' and x['alvo'] in pool and not escopos.seen(c,x['alvo'],'base',x['base']) else ''
        return dict(out,opcoes=dict(base=[dict(id=s['alias'],nome=s['name']) for s in seen_],tipo=list(WIDE),situacao=list(LINKED),agente=[dict(id=k,nome=v) for k,v in names['Agente'].items()]))
    if op=='opcoes':
        import designer
        docs=titles(c);called=lambda t:docs[t]['title'] if t in docs else t.removeprefix('md:')
        return dict(tipos=[dict(id='Agente',nome='Um agente'),dict(id='Setor',nome='Um setor',sobre='Vale para todos os agentes que trabalham nele'),dict(id='Processo',nome='Um processo',sobre='Vale para qualquer agente que trabalhe nele')],
            alvos=dict(Agente=[dict(id=k,nome=r['label'],sobre=r['function']) for k,r in pool.items()],Setor=[dict(id=k,nome=names['Setor'][k]) for k in names['vivos']],Processo=[dict(id=k,nome=x['name']) for k,x in designer.rows(c,project).items() if 'done' not in x and x['status']!='Arquivado']),
            bases=[dict(id=s['alias'],nome=s['name'],sobre=state(s),documentos=[dict(id=t,nome=called(t)) for t in rag81.lidos(s,actor,pool)] if reads(actor,s,pool) else []) for s in seen_],modos=rag81.MODES,tipos_texto=['Documento','Correção','Regra','DNA','Skill'])
    docs=titles(c);s,b=next(((s,b) for s in seen_ for b in s.get('bindings',[]) if b['id']==args.get('id')),(None,None));require(b and set(args)=={'id'},404,'Ligação indisponível')
    return dict(link_row(project,s,b,names),versao=mark(s),limite=b['budget'],estrategia=b['strategy'],termo=b['condition'],citar=b['citations'],sugerir=b['suggest'],opcionais=b['optional'],documentos={t:docs[t]['title'] if t in docs else t.removeprefix('md:') for t in s['docs']} if reads(actor,s,pool) else {},
        aprova=not b['approved'] and not b.get('revoked') and can_approve(c,project,actor,s,b),encerra=not b.get('revoked') and can_close(c,project,actor,s,b,pool),espera=who(project,s['owner']) if b.get('wide') and b['author']!=s['owner'] else 'outra pessoa com permissão para aprovar')


def can_approve(c,project,actor,s,b):
    """Quem pediu nunca aprova. Pedido de quem não responde pela base só o responsável dela decide."""
    if actor==b['author']:return False
    if b.get('wide') and b['author']!=s['owner']:return keeps(c,project,actor,s)
    return decides(c,project,actor)
def can_close(c,project,actor,s,b,pool):
    if not b.get('wide'):return actor!=b['author'] and decides(c,project,actor)
    # Tirar acesso é o lado seguro: basta responder pela base ou pelo agente, ou poder aprovar.
    return keeps(c,project,actor,s) or decides(c,project,actor) or b['scope']=='Agente' and (pool.get(b['target']) or {}).get('human')==actor


def link(c,org,project,actor,s,a,log):
    import bindings82,rag81
    access.check(c,project,actor,'Gerenciar modelo');pool=rag81.agents(c,org,project);names=targets(c,org,project);bad={}
    b=bindings82.Binding.model_validate(dict(a,agent='',alias=s['alias'])).model_dump()
    require(b['scope'] in WIDE and b['mode'] in bindings82.MODES[1:] and b['strategy'] in rag81.MODES,422)
    if b['target'] not in {'Agente':pool,'Setor':names['vivos'],'Processo':names['Processo']}[b['scope']]:bad['target']='Escolha uma opção da lista'
    if len(b['reason'].strip())<5:bad['reason']='Escreva por que a ligação é preciso, com pelo menos 5 caracteres'
    if b['mode']=='Condicional' and not b['condition'].strip():bad['condition']='Escreva o termo'
    if b['mode']=='Documentos fixos' and not b['optional'] and not b['mandatory']:bad['optional']='Marque pelo menos um documento'
    if bad:listas.wrong(**bad)
    require(actor==s['owner'] or b['scope']=='Agente' and pool[b['target']]['human']==actor,403,'Só quem responde pela base ou pelo agente pede a ligação')
    require(not any(x.get('wide') and not x.get('revoked') and (x['scope'],x['target'])==(b['scope'],b['target']) for x in s.get('bindings',[])),409,'Esta ligação já existe')
    docs=rag81.current(s);require(set(b['mandatory']+b['optional'])<=set(docs),422,'Documento fora da base')
    b.update(id=uuid.uuid4().hex,author=actor,approved=False,at=time.time(),reason=clean(b['reason'].strip()),fixed={k:[docs[k]['version'],docs[k]['hash']] for k in b['mandatory']})
    s.setdefault('bindings',[]).append(b);rag81.store(c,org,project,s);log(c,org,actor,bindings82.AREA,'bind',dict(alias=s['alias'],id=b['id'],escopo=b['scope'],alvo=b['target']));return dict(id=b['id'])


def decide(c,org,project,actor,s,op,a,log):
    import bindings82,rag81
    b=next(x for x in s['bindings'] if x['id']==a['id']);require(not b.get('revoked'),409,'Esta ligação já foi encerrada')
    if op=='approve':
        require(not b['approved'],409,'Esta ligação já está em vigor');require(can_approve(c,project,actor,s,b),403,'Quem pediu não aprova. A decisão é de outra pessoa');b.update(approved=True,reviewer=actor)
    else:
        require(can_close(c,project,actor,s,b,rag81.agents(c,org,project)),403,'Só quem responde pela base ou pelo agente, ou quem aprova, encerra a ligação');b.update(approved=False,revoked=True,closer=actor)
    rag81.store(c,org,project,s);log(c,org,actor,bindings82.AREA,op,dict(alias=s['alias'],id=b['id'],escopo=b['scope'],alvo=b['target'],motivo=str(a.get('motivo') or '')[:300]));return {}


def show(c,org,project,actor,a,pool):
    """O que o agente receberia para esta pergunta: as mesmas regras do trabalho de verdade, sem abrir atividade."""
    import bindings82,rag81
    require(set(a)<={'agent','question','processo'} and a.get('agent') in pool,422,'Escolha um agente ativo');text=str(a.get('question') or '').strip();require(text,422,'Escreva a pergunta');question=rag81.gateway61.safe(text)
    docs=titles(c);states=rag81.states(c,org,project);got=bindings82.resolve(c,org,project,actor,a['agent'],question,'teste-'+uuid.uuid4().hex,dict(process=str(a.get('processo') or '')))
    name=lambda t:docs[t]['title'] if t in docs else re.sub('^md:','',t)
    if not got:return dict(partes=[],avisos=['Nenhuma ligação em vigor para este agente. Ele trabalha só com as regras da fábrica.'],tamanho=0)
    return dict(partes=[dict(base=states[p['alias']]['name'],fonte=name(p['source']),versao=p['version'],texto=p['text'],obrigatoria=p['required']) for p in got['parts']],avisos=[{'Sem resultado':'Uma base ligada não tem trecho para esta pergunta.','Acesso negado':'Uma base ligada recusou o acesso.','Base desativada':'Uma base ligada está desativada.','Recuperação indisponível':'A busca de uma base não respondeu.'}.get(w,w) for w in got['receipt']['warnings']],tamanho=got['receipt']['bytes'])
