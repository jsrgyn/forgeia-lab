"""O que está sob a responsabilidade de uma pessoa em uma fábrica, e a passagem para outra.
Cadastro operacional (setor, agente, base, chamado) muda no próprio registro. Onde o registro guarda autoria ou versão conferida
(documento, skill, ferramenta, demanda), ele fica intacto e `stewards` diz quem responde agora."""
from datetime import date
import people
from evo import ENV

CLOSED=('Cancelada','Rejeitada','Publicada em laboratório')
DONE=('Resolvido','Fechado','Encerrado','Cancelado')
KEPT={'Documentos','Skills','Ferramentas','Demandas','Regras','Memórias','Personas'}
# O que tem autor e responsável: onde se abre e qual permissão mostra.
SABERES={'Bases':('Conhecimento · RAG','Base de conhecimento','conhecimento'),'Documentos':('Biblioteca editorial','Documento','conhecimento'),'Regras':('Regras','Regra','conhecimento'),'Memórias':('Memória','Memória','conhecimento'),
    'Skills':('Skills','Habilidade','conhecimento'),'Ferramentas':('Biblioteca','Ferramenta','conhecimento'),'Personas':('Personalidades e especializações','Persona','agentes')}

SLUG={'Bases':'base','Documentos':'documento','Regras':'regra','Memórias':'memoria','Skills':'habilidade','Ferramentas':'ferramenta','Personas':'persona'}


def _latest(c,org,area,shape,where='',args=()):
    """Última versão de cada item de uma área do diário."""
    return [r['i'] for r in c.execute(f"SELECT DISTINCT ON({shape}->>'id') {shape} i FROM admin_log WHERE org=%s AND area=%s AND {shape} ? 'id' {where} ORDER BY {shape}->>'id',seq DESC",(org,area,*args))]


def _all(c,org,project):
    """(grupo, referência, nome, responsável de origem) de tudo o que está vivo na fábrica."""
    import roster
    for x in _saberes(c,org,project):yield x[:4]
    for r in c.execute('SELECT id,name,kind,owner_name FROM nodes WHERE org=%s AND NOT archived ORDER BY name',(org,)):yield 'Setores',str(r['id']),r['kind']+' · '+r['name'],r['owner_name']
    for r in c.execute('SELECT a.id,a.person,a.duty,n.name FROM affiliations a JOIN nodes n ON n.id=a.node AND n.org=a.org WHERE a.org=%s AND a.person IS NOT NULL AND (a.until_day IS NULL OR a.until_day>=%s)',(org,date.today())):yield 'Equipes',str(r['id']),r['duty']+' · '+r['name'],r['person']
    for r in roster.roster(c,org,project).values():yield 'Agentes',r['id'],r['label'],r['human']
    for r in c.execute("SELECT DISTINCT ON(code) code,event FROM demand_events WHERE project=%s ORDER BY code,version DESC",(project,)):
        if r['event'].get('state') not in CLOSED:yield 'Demandas',r['code'],r['code']+' · '+str((r['event'].get('content') or {}).get('problema') or '')[:80],(r['event'].get('content') or {}).get('responsavel')
    for r in _latest(c,org,'Central de atendimento','info',"AND info->>'kind'='chamado' AND info->>'project'=%s AND info->>'env'=%s",(project,ENV)):
        if r.get('status') not in DONE:yield 'Chamados',r['id'],r['number']+' · '+r['title'][:80],r['owner']


def _saberes(c,org,project):
    """O que os agentes sabem e usam: (tipo, referência, nome, responsável de origem, autor)."""
    import catalog,kits57,mem107,people as folk,profiles83,rag81
    for r in rag81.states(c,org,project).values():yield 'Bases',r['alias'],r.get('name') or r['alias'],r['owner'],r.get('author') or r['owner']
    docs,first={},{}
    for r in c.execute("SELECT info->>'slug' slug,info->>'title' title,info->>'owner' who FROM admin_log WHERE org=%s AND area='Biblioteca editorial' AND info ? 'owner' ORDER BY seq",(org,)):docs[r['slug']]=r;first.setdefault(r['slug'],r['who'])
    for r in docs.values():yield 'Documentos',r['slug'],r['title'] or r['slug'],r['who'],first[r['slug']]
    rules,start={},{}
    for r in c.execute("SELECT data->>'key' k,actor FROM ledger WHERE project=%s AND module=%s AND kind='document' ORDER BY id",(project,folk.module(project))):rules[r['k']]=r['actor'];start.setdefault(r['k'],r['actor'])
    for k,who in rules.items():yield 'Regras',k,catalog.NOMES.get(k,k),who,start[k]
    for r in _latest(c,org,mem107.AREA,'info',"AND info->>'kind'='memoria' AND info->>'project'=%s AND info->>'env'=%s",(project,ENV)):
        if r['state'] in ('Aprovada',*mem107.OPEN) and r['scope']!='Pessoal':yield 'Memórias',r['id'],r['subject'],r['holder'],r['author']
    for r in _latest(c,org,'Skills',"(info->'item')"):
        if r.get('status')!='Inativa':yield 'Skills',r['id'],r['name'],r.get('author'),r.get('author')
    for r in _latest(c,org,'Biblioteca',"(info->'item')"):
        if r.get('status')!='Revogado':yield 'Ferramentas',r['id'],r['name'],r.get('owner'),r.get('owner')
    s=profiles83.state(c,project)
    for r in s['profile'].values():
        if r.get('state')!='Arquivado':yield 'Personas',r['id'],r['name'],r.get('owner'),s['history'][r['id']][0].get('actor') or r.get('owner')
    for r in kits57.state(c,project)['items']['persona'].values():
        if r['status']!='Revogado':yield 'Personas',r['id'],r['name'],r['human'],r['author']


def key(project,value):
    """Chave do usuário para o que foi gravado como nome. Só vale quando o nome é de uma pessoa só; o evento antigo não muda."""
    rows=people.factory(project).rows
    if not value or any(r['person']==value for r in rows):return value or ''
    same=[r['person'] for r in rows if r['name'].casefold()==str(value).casefold()];return same[0] if len(same)==1 else value
def current(c,org,project,kind):
    """Responsável escolhido depois do cadastro, por item."""
    return {r['ref']:r['person'] for r in c.execute('SELECT ref,person FROM stewards WHERE org=%s AND kind=%s',(org,kind))}
def able(c,project,kind):
    """Quem pode ser responsável: acesso ativo, função no processo e permissão para abrir o assunto. Base pede também poder indexar."""
    import access
    need='Gerenciar modelo' if kind=='Bases' else 'Ler';out=[];me=c.execute('SELECT lab_person() p').fetchone()['p']
    for r in people.factory(project).rows:
        if not r['active'] or r['blocked'] or not r['responsibility'] or r['person']=='Agente':continue
        if need in access.effective(c,access.row(c,project,r['person']),resource=SABERES[kind][2]):out.append(dict(id=r['person'],nome=r['name'],funcao=r['responsibility']))
    # A conta é feita como cada pessoa; quem pediu volta antes de qualquer gravação.
    c.execute("SELECT set_config('lab.person',%s,true)",(me or '',))
    return out
def keep(c,org,actor,kind,ref,to):
    c.execute('INSERT INTO stewards(org,kind,ref,person,changed_by) VALUES(%s,%s,%s,%s,%s) ON CONFLICT(org,kind,ref) DO UPDATE SET person=excluded.person,since=now(),changed_by=excluded.changed_by',(org,kind,ref,to,actor))
def assign(c,org,project,actor,kind,ref,to):
    """Responsável escolhido no cadastro. O autor não muda."""
    if not any(p['id']==to for p in able(c,project,kind)):
        import listas
        listas.wrong(responsavel='Escolha uma pessoa ativa, com função e acesso a este assunto')
    if to!=actor:
        import admin
        keep(c,org,actor,kind,ref,to);admin.log(c,org,actor,'Pessoas e acesso','transferir responsável',dict(grupo=kind,id=ref,de=actor,para=to))
def carry(c,org,actor,kind,old,new):
    """Versão nova continua com quem responde pela anterior."""
    r=c.execute('SELECT person FROM stewards WHERE org=%s AND kind=%s AND ref=%s',(org,kind,old)).fetchone()
    if r:keep(c,org,actor,kind,new,r['person'])
def saberes(c,org,project):
    """Tudo o que os agentes sabem e usam, com autor e quem responde agora."""
    now={(r['kind'],r['ref']):r['person'] for r in c.execute('SELECT kind,ref,person FROM stewards WHERE org=%s',(org,))}
    return [dict(tipo=k,id=ref,nome=n,responsavel=now.get((k,ref)) or key(project,who),autor=key(project,made)) for k,ref,n,who,made in _saberes(c,org,project)]


def autoria(c,org,project,person,kind,ref):
    """Autor, responsável e quem pode assumir. O autor não se edita."""
    import access
    from catalog import require
    x=next((x for x in saberes(c,org,project) if x['tipo']==kind and x['id']==ref),None);require(x,404,'Este item não tem responsável próprio')
    if kind=='Bases':
        import rag81,saberes as bases
        require(bases.reads(person,rag81.states(c,org,project)[ref],rag81.agents(c,org,project)) or access.row(c,project,person)['admin'],404,'Este item não tem responsável próprio')
    on={r['person'] for r in people.factory(project).rows if r['active'] and not r['blocked']};may=person==x['responsavel'] or bool(access.row(c,project,person)['admin'])
    return dict(autor=people.label(project,x['autor']),responsavel=x['responsavel'],responsavel_nome=people.label(project,x['responsavel']),ativo=x['responsavel'] in on,pode=may,pessoas=[p for p in able(c,project,kind) if p['id']!=x['responsavel']] if may else [])
def trocar(c,org,project,person,kind,ref,to):
    from catalog import require
    now=autoria(c,org,project,person,kind,ref);require(now['pode'],403,'Só o responsável atual ou um administrador passa a responsabilidade');require(any(p['id']==to for p in now['pessoas']),409,'Escolha uma pessoa ativa, com função e acesso a este assunto')
    hand(c,org,project,person,now['responsavel'],to,[dict(grupo=kind,id=ref)]);return dict(ok=True)


def of(c,org,project,person):
    """Itens em aberto da pessoa. Vale o responsável atual e, sem ele, o do registro."""
    now={(r['kind'],r['ref']):r['person'] for r in c.execute('SELECT kind,ref,person FROM stewards WHERE org=%s',(org,))}
    mine={person,people.label(project,person)};out=[]
    for kind,ref,name,who in _all(c,org,project):
        if (now.get((kind,ref)) or who) in ({person} if (kind,ref) in now else mine):out.append(dict(grupo=kind,id=ref,nome=name))
    lead=next((r for r in people.factory(project).rows if r['person']==person and r['lead'] and r['responsibility']),None)
    if lead:out.append(dict(grupo='Função no processo',id=lead['responsibility'],nome='Responde por '+lead['responsibility']))
    return out


def hand(c,org,project,actor,person,to,items):
    """Passa os itens. Decisão, autoria e histórico continuam com quem os fez. Devolve o que não pôde passar."""
    import admin,rag81,roster
    left=[]
    for item in items:
        kind,ref=item['grupo'],item['id']
        if kind=='Setores':c.execute('UPDATE nodes SET owner_name=%s WHERE org=%s AND id=%s',(to,org,ref));area,info='Estrutura',dict(id=ref,de=person,para=to)
        elif kind=='Equipes':
            c.execute('UPDATE affiliations SET person=%s WHERE org=%s AND id=%s',(to,org,ref));area,info='Estrutura',dict(id=ref,de=person,para=to)
        elif kind=='Agentes':area,info=roster.AREA,dict(item=dict(roster.stored(roster.roster(c,org,project)[ref]),human=to))
        elif kind=='Bases':rag81.store(c,org,project,dict(rag81.states(c,org,project)[ref],owner=to));area,info=rag81.AREA,dict(alias=ref,de=person,para=to)
        elif kind=='Chamados':
            old=next(r for r in _latest(c,org,'Central de atendimento','info',"AND info->>'kind'='chamado' AND info->>'id'=%s",(ref,)));area,info='Central de atendimento',dict(old,owner=to)
        elif kind=='Função no processo':
            if people.job(project,to)!=ref:left.append(item);continue
            c.execute('UPDATE queue_members SET lead=false WHERE project=%s AND responsibility=%s AND lead',(project,ref));c.execute('UPDATE queue_members SET lead=true WHERE project=%s AND person=%s',(project,to));people.refresh(c,project);area,info='Pessoas e acesso',dict(funcao=ref,de=person,para=to)
        else:
            assert kind in KEPT
            keep(c,org,actor,kind,ref,to);area,info='Pessoas e acesso',dict(grupo=kind,id=ref,de=person,para=to)
        admin.log(c,org,actor,area,'transferir responsável',info)
    return left
