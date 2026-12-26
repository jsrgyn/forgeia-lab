"""Hierarchy, temporary responsibilities and explicit work allocation."""
import hashlib,json
import listas,people as folk
from catalog import require
from datetime import date

TYPES={'Unidade':(), 'Setor':('Unidade','Setor'), 'Área':('Setor','Área'),
       'Equipe':('Área','Setor'), 'Projeto':('Equipe','Unidade')}


def seed(c,org,project,person,name=None):
    def node(key,name,kind,parent=None):
        c.execute("""INSERT INTO nodes(org,seed,name,kind,parent,owner_name)
          VALUES(%s,%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING""",(org,key,name,kind,parent,person))
        return c.execute("SELECT id FROM nodes WHERE seed=%s",(key,)).fetchone()['id']
    unit=node('default','Unidade padrão','Unidade')
    for name in ('Requisitos','Técnico','QA','Implantação','Suporte'):
        node(name,name,'Setor',unit)
    target=node('legacy',name or project,'Projeto',unit)
    c.execute("""INSERT INTO assignments(org,code,node)
        SELECT DISTINCT %s::uuid,code,%s::uuid FROM demand_events ON CONFLICT DO NOTHING""",(org,target))


def snapshot(c):
    nodes=c.execute("SELECT * FROM nodes ORDER BY name,id").fetchall()
    links=c.execute("SELECT * FROM affiliations ORDER BY since").fetchall()
    pending=c.execute("""SELECT a.node,a.code FROM assignments a JOIN
        (SELECT DISTINCT ON(code) code,event FROM demand_events ORDER BY code,version DESC) d USING(code)
        WHERE d.event->>'state' NOT IN ('Cancelada','Rejeitada','Publicada em laboratório')""").fetchall()
    return dict(nodes=nodes,links=links,pending=pending,types=TYPES)


ORDERS=dict(nome=listas.PLAIN.format('nome'),tipo='tipo',superior=listas.PLAIN.format("coalesce(superior,'')"),situacao='situacao',pendencias='pendencias')
STATES=('Ativo','Inativo')
OPEN="""SELECT a.node,a.code FROM assignments a JOIN (SELECT DISTINCT ON(code) code,event FROM demand_events ORDER BY code,version DESC) d USING(code)
    WHERE d.event->>'state' NOT IN ('Cancelada','Rejeitada','Publicada em laboratório')"""


def mark(node):
    """Impressão do registro que a pessoa viu. Só muda quando este registro muda."""
    return hashlib.sha256(json.dumps([str(node[k]) for k in ('kind','name','parent','owner_name','archived')],ensure_ascii=False).encode()).hexdigest()[:20]


def listing(c,project,args):
    p=listas.Pedido(args,ORDERS,dict(tipo=tuple(TYPES),situacao=STATES,responsavel=None),'nome')
    where=[(k+'=%s',[v]) for k,v in p.filters.items()]
    out=listas.consulta(c,p,f"""SELECT n.id::text id,n.name nome,n.kind tipo,u.name superior,n.owner_name responsavel,CASE WHEN n.archived THEN 'Inativo' ELSE 'Ativo' END situacao,
        coalesce(q.n,0) pendencias FROM nodes n LEFT JOIN nodes u ON u.org=n.org AND u.id=n.parent LEFT JOIN (SELECT node,count(*)::int n FROM ({OPEN}) x GROUP BY node) q ON q.node=n.id""",[],'id',ORDERS,('nome',),where)
    for r in out['itens']:r['responsavel_nome']=folk.label(project,r['responsavel'])
    return out


def options(c,project):
    """O que os campos de escolha oferecem: tipos com os superiores aceitos, lugares ativos e pessoas da fábrica."""
    return dict(tipos=[dict(id=k,superiores=list(v)) for k,v in TYPES.items()],
        lugares=[dict(id=str(r['id']),nome=r['name'],tipo=r['kind']) for r in c.execute('SELECT id,name,kind FROM nodes WHERE NOT archived ORDER BY name,id')],
        pessoas=[dict(id=p,nome=folk.label(project,p)) for p in folk.jobs(project)])


def record(c,project,key):
    n=c.execute('SELECT n.*,u.name superior FROM nodes n LEFT JOIN nodes u ON u.org=n.org AND u.id=n.parent WHERE n.id::text=%s',(key,)).fetchone()
    require(n,404,'Item indisponível nesta organização');who=lambda p:folk.label(project,p) if p else None
    return dict(id=key,versao=mark(n),nome=n['name'],tipo=n['kind'],superior=str(n['parent']) if n['parent'] else '',superior_nome=n['superior'],responsavel=n['owner_name'],responsavel_nome=who(n['owner_name']),
        situacao='Inativo' if n['archived'] else 'Ativo',padrao=n['seed']=='legacy',
        abaixo=[dict(id=str(r['id']),nome=r['name'],tipo=r['kind'],responsavel=who(r['owner_name'])) for r in c.execute('SELECT * FROM nodes WHERE parent::text=%s AND NOT archived ORDER BY name,id LIMIT 100',(key,))],
        pendencias=[r['code'] for r in c.execute(f'SELECT code FROM ({OPEN}) x WHERE node::text=%s ORDER BY code LIMIT 100',(key,))],
        vinculos=[dict(id=str(r['id']),funcao=r['duty'],pessoa=who(r['person']),equipe=r['name'],escopo=r['scope'],inicio=r['since'],fim=r['until_day']) for r in
            c.execute('SELECT a.*,t.name FROM affiliations a LEFT JOIN nodes t ON t.org=a.org AND t.id=a.target WHERE a.node::text=%s ORDER BY a.since DESC,a.id LIMIT 100',(key,))])


def filled(cmd,people):
    bad={}
    if not cmd['name'].strip():bad['name']='Escreva o nome'
    if cmd['owner'] not in people:bad['owner']='Escolha uma pessoa ativa da fábrica'
    if bad:listas.wrong(**bad)


def change(c,org,actor,cmd,people):
    seen=cmd.pop('versao','');cmd.pop('chave','')
    s=snapshot(c)
    if seen:
        # A tela diz qual registro viu: mudança em outro item não atrapalha, e mudança neste não se perde.
        now=c.execute('SELECT * FROM nodes WHERE id::text=%s FOR UPDATE',(cmd['id'],)).fetchone()
        require(now and mark(now)==seen,409,'Outra pessoa mudou este item enquanto você editava')
    nodes={str(x['id']):x for x in s['nodes'] if not x['archived']}
    def get(key):
        require(key in nodes,404,'Item indisponível nesta organização')
        return nodes[key]
    op=cmd['op']
    if op=='allocate':
        # Põe a demanda no setor ou projeto que cuida dela. É o que decide quem a vê, para quem tem alcance limitado.
        get(cmd['target']);code=cmd['name'].strip().upper()
        require(c.execute('SELECT 1 FROM demand_events WHERE code=%s LIMIT 1',(code,)).fetchone(),404,'Demanda não encontrada')
        c.execute('INSERT INTO assignments(org,code,node) VALUES(%s,%s,%s) ON CONFLICT(org,code) DO UPDATE SET node=excluded.node',(org,code,cmd['target']))
        return dict(id=cmd['target'],code=code)
    if op=='create':
        import access
        require(cmd['kind']!='Unidade' or not access.confined(c),403,'Só quem cuida da fábrica inteira cria escritório')
        require(cmd['kind'] in TYPES,422,'Escolha um tipo da lista');filled(cmd,people)
        parents=TYPES[cmd['kind']]
        require((get(cmd['parent'])['kind'] in parents) if parents else not cmd['parent'],409,'Chefia incompatível')
        row=c.execute("""INSERT INTO nodes(org,name,kind,parent,owner_name) VALUES(%s,%s,%s,%s,%s)
            RETURNING id""",(org,cmd['name'],cmd['kind'],cmd['parent'] or None,cmd['owner'])).fetchone()
        return dict(id=str(row['id']))
    key=cmd['id']
    if op=='restore':
        old=next((x for x in s['nodes'] if str(x['id'])==key),None)
        require(old,404,'Item indisponível nesta organização');require(old['archived'],409,'Este item já está ativo')
        require(not old['parent'] or str(old['parent']) in nodes,409,'O lugar acima deste está inativo. Reative-o antes')
        c.execute('UPDATE nodes SET archived=false WHERE id=%s',(key,))
        return dict(id=key)
    item=get(key)
    sub={key}
    for _ in nodes:
        sub.update(k for k,v in nodes.items() if str(v['parent']) in sub)
    pending=[x['code'] for x in s['pending'] if str(x['node']) in sub]
    links=[x for x in s['links'] if (str(x['node']) in sub or str(x['target']) in sub)
           and (not x['until_day'] or x['until_day']>=date.today())]
    impact=dict(descendentes=len(sub)-1,pendências=pending,vínculos=len(links))
    if op=='preview':
        return impact
    if op=='edit':
        filled(cmd,people)
        c.execute("UPDATE nodes SET name=%s,owner_name=%s WHERE id=%s",(cmd['name'],cmd['owner'],key))
    elif op=='move':
        require(cmd['parent'] not in sub,409,'Ciclo de chefia')
        require(get(cmd['parent'])['kind'] in TYPES[item['kind']],409,'Destino incompatível')
        c.execute("UPDATE nodes SET parent=%s WHERE id=%s",(cmd['parent'],key))
    elif op=='link':
        target=cmd['target']
        if target:
            require(item['kind']==get(target)['kind']=='Equipe' and key!=target and cmd['duty']=='Delegação',409,'Delegação exige duas equipes')
        else:
            require(cmd['owner'] in people and cmd['duty'] in ('Líder','Orquestrador','Membro'),422,'Vínculo inválido')
        require(cmd['scope'].strip() and cmd['since'] and (not cmd['until'] or cmd['until']>=cmd['since']),422,'Indique escopo e vigência')
        c.execute("""INSERT INTO affiliations(org,node,person,target,duty,scope,since,until_day)
           VALUES(%s,%s,%s,%s,%s,%s,%s,%s)""",(org,key,None if target else cmd['owner'],target or None,
           cmd['duty'],cmd['scope'],cmd['since'],cmd['until']))
    elif op=='archive':
        target=cmd['target']
        require(not item['seed'] or item['seed']!='legacy' or target,409,'Informe o plano de transferência do projeto padrão')
        require(len(sub)==1 and not links,409,'Mova descendentes e encerre vínculos antes de arquivar')
        require(not pending or target,409,'Pendências exigem plano de transferência')
        if target:
            require(get(target)['kind']==item['kind'] and target!=key,409,'Destino incompatível')
            c.execute("UPDATE assignments SET node=%s WHERE node=%s",(target,key))
        c.execute("UPDATE nodes SET archived=true,seed=CASE WHEN seed='legacy' THEN NULL ELSE seed END WHERE id=%s",(key,))
        if item['seed']=='legacy':
            c.execute("UPDATE nodes SET seed='legacy' WHERE id=%s",(target,))
    else:
        require(False,422,'Operação inválida')
    return impact
