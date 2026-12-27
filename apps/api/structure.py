"""Hierarchy, temporary responsibilities and explicit work allocation."""
import hashlib,json,re
import listas,people as folk
from catalog import require
from datetime import date
from psycopg.types.json import Jsonb

TYPES={'Unidade':(), 'Setor':('Unidade','Setor'), 'Área':('Setor','Área'),
       'Equipe':('Área','Setor'), 'Projeto':('Equipe','Unidade')}


def seed(c,org,project,person,name=None):
    def node(key,name,kind,parent=None):
        c.execute("""INSERT INTO nodes(org,seed,name,kind,parent,owner_name)
          VALUES(%s,%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING""",(org,key,name,kind,parent,person))
        return c.execute("SELECT id FROM nodes WHERE seed=%s",(key,)).fetchone()['id']
    unit=node('default','Escritório principal','Unidade')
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


# O tipo gravado continua 'Unidade'. As telas e as mensagens dizem Escritório.
def shown(kind):return 'Escritório' if kind=='Unidade' else kind
FICHA=('about','place','substitute','hours','orchestrator')


def mark(node):
    """Impressão do registro que a pessoa viu. Só muda quando este registro muda."""
    return hashlib.sha256(json.dumps([str(node[k]) for k in ('kind','name','parent','owner_name','archived',*FICHA)],ensure_ascii=False).encode()).hexdigest()[:20]


def listing(c,project,args):
    p=listas.Pedido(args,ORDERS,dict(tipo=tuple(TYPES),situacao=STATES,responsavel=None),'nome')
    where=[(k+'=%s',[v]) for k,v in p.filters.items()]
    out=listas.consulta(c,p,f"""SELECT n.id::text id,n.name nome,n.kind tipo,u.name superior,n.owner_name responsavel,CASE WHEN n.archived THEN 'Inativo' ELSE 'Ativo' END situacao,
        coalesce(q.n,0) pendencias FROM nodes n LEFT JOIN nodes u ON u.org=n.org AND u.id=n.parent LEFT JOIN (SELECT node,count(*)::int n FROM ({OPEN}) x GROUP BY node) q ON q.node=n.id""",[],'id',ORDERS,('nome',),where)
    on=folk.jobs(project)
    for r in out['itens']:r['responsavel_nome']=folk.label(project,r['responsavel']);r['tipo_nome']=shown(r['tipo']);r['sem_acesso']=r['responsavel'] not in on and r['tipo']!='Projeto'
    return dict(out,avisos=orphans(c,project))


def orphans(c,project,limit=20):
    """Lugares ativos cujo responsável não entra mais: suspenso, inativo ou fora da fábrica."""
    rows=c.execute("SELECT id::text id,name nome,kind tipo,owner_name FROM nodes WHERE NOT archived AND kind<>'Projeto' AND owner_name<>ALL(%s) ORDER BY name,id LIMIT %s",(list(folk.jobs(project)),limit)).fetchall()
    return [dict(id=r['id'],nome=r['nome'],tipo=shown(r['tipo']),responsavel=folk.label(project,r['owner_name'])) for r in rows]


def tree(c,project,args):
    """Um nível por vez: a raiz traz os escritórios. Quem tem alcance limitado começa pelo lugar mais alto que enxerga."""
    require(set(args)<={'pai','pagina'} and isinstance(args.get('pai',''),str) and type(args.get('pagina',1)) is int and args.get('pagina',1)>0,422,'Verifique os campos')
    up,page=args.get('pai',''),args.get('pagina',1);size=50;on=folk.jobs(project)
    rows=c.execute("""SELECT n.id::text id,n.name nome,n.kind tipo,n.owner_name,(SELECT count(*)::int FROM nodes f WHERE f.parent=n.id AND NOT f.archived) abaixo,(SELECT count(*)::int FROM agent_nodes a WHERE a.node=n.id) agentes,count(*) OVER() total
        FROM nodes n WHERE NOT n.archived AND CASE WHEN %s='' THEN n.parent IS NULL OR NOT EXISTS(SELECT 1 FROM nodes u WHERE u.id=n.parent AND NOT u.archived) ELSE n.parent::text=%s END
        ORDER BY n.kind='Projeto',lower(n.name),n.id LIMIT %s OFFSET %s""",(up,up,size,(page-1)*size)).fetchall()
    total=rows[0]['total'] if rows else 0
    return dict(itens=[dict(id=r['id'],nome=r['nome'],tipo=shown(r['tipo']),responsavel=folk.label(project,r['owner_name']),sem_acesso=r['owner_name'] not in on and r['tipo']!='Projeto',abaixo=r['abaixo'],agentes=r['agentes']) for r in rows],total=total,pagina=page,mais=total>page*size)


def options(c,project):
    """O que os campos de escolha oferecem: tipos com os superiores aceitos, lugares ativos e pessoas da fábrica."""
    return dict(tipos=[dict(id=k,nome=shown(k),superiores=list(v)) for k,v in TYPES.items()],
        lugares=[dict(id=str(r['id']),nome=r['name'],tipo=r['kind']) for r in c.execute('SELECT id,name,kind FROM nodes WHERE NOT archived ORDER BY name,id')],
        pessoas=[dict(id=p,nome=folk.label(project,p)) for p in folk.jobs(project)],orquestradores=chiefs(c,project))


def chiefs(c,project):
    import roster
    org=c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id']
    return [dict(id=k,nome=r['label']) for k,r in roster.chiefs(c,org,project).items() if r['level']=='Orquestrador']


def record(c,project,key):
    n=c.execute('SELECT n.*,u.name superior FROM nodes n LEFT JOIN nodes u ON u.org=n.org AND u.id=n.parent WHERE n.id::text=%s',(key,)).fetchone()
    require(n,404,'Item indisponível nesta organização');who=lambda p:folk.label(project,p) if p else None
    import roster
    pool=roster.roster(c,n['org'],project);boss=n['orchestrator'];lead=pool.get(boss) or (roster.chiefs(c,n['org'],project).get(boss) if boss else None)
    team=[pool[a] for r in c.execute('SELECT agent FROM agent_nodes WHERE node::text=%s ORDER BY agent',(key,)) if (a:=str(r['agent'])) in pool];on=folk.jobs(project)
    return dict(id=key,versao=mark(n),nome=n['name'],tipo=n['kind'],tipo_nome=shown(n['kind']),sobre=n['about'],local=n['place'],substituto=n['substitute'] or '',substituto_nome=who(n['substitute']),horario=n['hours'],orquestrador=boss or '',orquestrador_nome=lead['label'] if lead else '',
        agentes=[dict(id=a['id'],nome=a['label'],funcao=a['function'],situacao=a['status']) for a in team[:100]],falta=[] if n['archived'] else missing(c,n,on,lead,team,who),superior=str(n['parent']) if n['parent'] else '',superior_nome=n['superior'],responsavel=n['owner_name'],responsavel_nome=who(n['owner_name']),
        situacao='Inativo' if n['archived'] else 'Ativo',padrao=n['seed']=='legacy',
        abaixo=[dict(id=str(r['id']),nome=r['name'],tipo=shown(r['kind']),responsavel=who(r['owner_name'])) for r in c.execute('SELECT * FROM nodes WHERE parent::text=%s AND NOT archived ORDER BY name,id LIMIT 100',(key,))],
        pendencias=[r['code'] for r in c.execute(f'SELECT code FROM ({OPEN}) x WHERE node::text=%s ORDER BY code LIMIT 100',(key,))],
        vinculos=[dict(id=str(r['id']),funcao=r['duty'],pessoa=who(r['person']),equipe=r['name'],escopo=r['scope'],inicio=r['since'],fim=r['until_day']) for r in
            c.execute('SELECT a.*,t.name FROM affiliations a LEFT JOIN nodes t ON t.org=a.org AND t.id=a.target WHERE a.node::text=%s ORDER BY a.since DESC,a.id LIMIT 100',(key,))])


def missing(c,n,on,lead,team,who):
    """O que falta neste lugar, em frases. Vazio quer dizer completo."""
    out=[];kind=n['kind']
    if n['owner_name'] not in on and kind!='Projeto':out.append(f"{who(n['owner_name']) or 'O responsável'} está sem acesso. Escolha outro responsável ou registre um afastamento.")
    if n['substitute'] and n['substitute'] not in on:out.append(f"{who(n['substitute'])}, que substitui, está sem acesso.")
    if kind=='Unidade' and not c.execute("SELECT 1 FROM nodes WHERE parent=%s AND NOT archived AND kind='Setor' LIMIT 1",(n['id'],)).fetchone():out.append('Nenhum setor neste escritório.')
    if kind in ('Setor','Equipe'):
        if not n['about']:out.append('Falta escrever a finalidade.')
        if not n['substitute']:out.append('Sem substituto para férias e ausências.')
        if not n['orchestrator'] and not any(a['level']=='Orquestrador' and a['status']=='Ativo' for a in team):out.append('Sem orquestrador. Pode ser definido depois.')
        elif n['orchestrator'] and not (lead and lead['status']=='Ativo'):out.append('O orquestrador escolhido não está ativo.')
        if not any(a['status']=='Ativo' for a in team):out.append('Nenhum agente ativo trabalha aqui.')
    return out


HOUR=re.compile(r'([01]\d|2[0-3]):[0-5]\d')
def ficha(c,cmd,people,item=None):
    """Campos da ficha que vieram no pedido. O que não veio fica como está."""
    out={};bad={}
    for k in ('about','place'):
        if cmd.get(k) is not None:out[k]=cmd[k].strip()
    if (v:=cmd.get('substitute')) is not None:
        if v and v not in people:bad['substitute']='Escolha uma pessoa ativa da fábrica'
        elif v and v==cmd['owner']:bad['substitute']='O substituto precisa ser outra pessoa'
        out['substitute']=v or None
    elif item and item['substitute']==cmd['owner']:bad['substitute']='O substituto precisa ser outra pessoa'
    if (v:=cmd.get('hours')) is not None:
        good=v=={} or set(v)=={'dias','inicio','fim'} and isinstance(v['dias'],list) and v['dias'] and all(type(d) is int and 0<=d<=6 for d in v['dias']) and all(isinstance(v[k],str) and HOUR.fullmatch(v[k]) for k in ('inicio','fim'))
        if not good:bad['hours']='Marque os dias e informe início e fim'
        elif v and v['inicio']>=v['fim']:bad['hours']='O fim vem depois do início'
        else:out['hours']=Jsonb(dict(v,dias=sorted(set(v['dias'])))) if v else None
    if (v:=cmd.get('orchestrator')) is not None:
        if v and (not item or v!=item['orchestrator']) and v not in {x['id'] for x in chiefs(c,c.execute('SELECT project FROM lab_orgs').fetchone()['project'])}:bad['orchestrator']='Escolha um orquestrador ativo da lista'
        out['orchestrator']=v or None
    if bad:listas.wrong(**bad)
    return out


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
        more=ficha(c,cmd,people)
        row=c.execute(f"""INSERT INTO nodes(org,name,kind,parent,owner_name{''.join(','+k for k in more)}) VALUES(%s,%s,%s,%s,%s{',%s'*len(more)})
            RETURNING id""",(org,cmd['name'],cmd['kind'],cmd['parent'] or None,cmd['owner'],*more.values())).fetchone()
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
    here=[x for x in s['pending'] if str(x['node'])==key];under=[k for k,v in nodes.items() if str(v['parent'])==key];team=[str(r['agent']) for r in c.execute('SELECT agent FROM agent_nodes WHERE node=%s',(key,))]
    impact=dict(descendentes=len(sub)-1,pendências=pending,vínculos=len(links),agentes=len(team))
    if op=='preview':
        return impact
    if op=='edit':
        filled(cmd,people)
        more=ficha(c,cmd,people,item)
        c.execute(f"UPDATE nodes SET name=%s,owner_name=%s{''.join(','+k+'=%s' for k in more)} WHERE id=%s",(cmd['name'],cmd['owner'],*more.values(),key))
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
        mine=[x for x in links if key in (str(x['node']),str(x['target']))]
        left=[t for t in (f'{len(under)} lugar(es) logo abaixo' if under else '',f'{len(here)} demanda(s) aberta(s)' if here else '',f'{len(team)} agente(s)' if team else '',f'{len(mine)} vínculo(s) em vigor' if mine else '') if t]
        require(not left or target,409,'Escolha para onde vai o que está aqui: '+', '.join(left))
        if target=='fabrica':
            # Agente pode trabalhar para a fábrica inteira, sem setor. Demanda, lugar e vínculo não.
            require(not under and not here and not mine and item['seed']!='legacy',409,'Destino incompatível')
            c.execute('DELETE FROM agent_nodes WHERE node=%s',(key,));impact.update(destino='Fábrica inteira')
        elif target:
            # Vai para um lugar do mesmo tipo e fora do que está abaixo: tudo o que cabia aqui cabe lá.
            require(get(target)['kind']==item['kind'] and target not in sub,409,'Destino incompatível')
            c.execute("UPDATE assignments SET node=%s WHERE node=%s",(target,key))
            c.execute('UPDATE agent_nodes SET node=%s WHERE node=%s',(target,key))
            c.execute('UPDATE nodes SET parent=%s WHERE parent=%s AND NOT archived',(target,key))
            for x in mine:
                a,b=(target if str(x[k])==key else x[k] and str(x[k]) for k in ('node','target'))
                # Delegação entre os dois lugares deixa de fazer sentido: termina hoje.
                if a==b:c.execute('UPDATE affiliations SET until_day=greatest(since,%s) WHERE id=%s',(date.today(),x['id']))
                else:c.execute('UPDATE affiliations SET node=%s,target=%s WHERE id=%s',(a,b,x['id']))
            impact.update(destino=get(target)['name'])
        c.execute("UPDATE nodes SET archived=true,seed=CASE WHEN seed='legacy' THEN NULL ELSE seed END WHERE id=%s",(key,))
        if item['seed']=='legacy':
            c.execute("UPDATE nodes SET seed='legacy' WHERE id=%s",(target,))
    else:
        require(False,422,'Operação inválida')
    return impact


# ---------- Alcance de quem responde ----------
def grant(c,org,project,actor,key,give=False):
    """Responder pelo lugar não abre telas: o alcance vem do perfil. Diz se falta e, a pedido de um administrador, concede."""
    import access,matriz,perfis
    n=c.execute('SELECT * FROM nodes WHERE id::text=%s AND NOT archived',(key,)).fetchone();require(n,404,'Item indisponível nesta organização')
    who=n['owner_name'];profile={'Unidade':'resp-escritorio','Setor':'resp-setor'}.get(n['kind']);can=bool(c.execute('SELECT lab_instance() ok').fetchone()['ok'])
    if not profile or who not in folk.jobs(project):return dict(tem=True,pode=False)
    # A conta é feita como a pessoa; quem age volta a ser quem pediu antes de qualquer gravação.
    row=access.row(c,project,who);held=access.held(c,row);limit=access.reach(c,held,'estrutura',('Ler',));has='Ler' in access.effective(c,row,resource='estrutura',profiles=held) and (limit is None or key in limit['nodes']);folk.enter(c,project,actor)
    out=dict(tem=has,pode=can and who!=actor,pessoa=folk.label(project,who),perfil=matriz.READY[profile].name)
    if not give:return out
    require(can,403,f'Só um administrador concede perfil. Quem pode: {access.givers(c)}');require(who!=actor,403,'Ninguém muda o próprio acesso. Peça a outro administrador');require(not has,409,'Esta pessoa já tem acesso a este lugar')
    import convite
    roles=[*row['roles'],*([] if profile in row['roles'] else [profile])];scopes=dict(row['scopes'],**{profile:sorted({*row['scopes'].get(profile,[]),key})})
    perfis.assign(c,org,project,who,roles,scopes);convite.log(c,actor,'acesso alterado',who,dict(acesso=[dict(fabrica=folk.factory(project).name,antes=dict(funcao=folk.job(project,who),perfis=row['roles'],alcance=row['scopes']),depois=dict(funcao=folk.job(project,who),perfis=roles,alcance=scopes))]))
    return dict(out,tem=True)
