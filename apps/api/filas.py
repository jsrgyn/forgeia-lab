"""Fila de demandas em páginas: lista, ficha e números do painel, calculados no servidor sobre a última versão de cada uma."""
from datetime import date
from fastapi import Request
import access,backlog,listas,people,selection
from backlog import MATRIX,Z,E,F,L,U
from catalog import authorize,connect,dict_row,identity,require,router

# Fuso da fábrica em vigor na transação, posto por `people.enter`.
ZONE="coalesce(nullif(current_setting('lab.zone',true),''),'America/Sao_Paulo')"
READY=(E,F,L,U,Z)
STOPPED=('Falha','Devolvida','Bloqueada')
# Ações de contenção existem em quase toda etapa e não significam que a demanda espera pela pessoa.
ASIDE=('Bloquear','Falhar','Editar','Cancelar')
STATES=[*dict.fromkeys([dst for _,dst,_ in MATRIX.values()])]
VIEWS=('minhas','versoes','suporte')
CUTS={'na-minha-fila':'Na minha fila','bloqueadas':'Bloqueadas','com-alertas':'Com alertas','publicadas':'Publicadas','com-decisao':'Com decisão','avaliadas':'Avaliadas por QA','devolvidas':'Devolvidas por QA','com-defeito':'Defeitos pós-versão'}
FIELDS=('problema','objetivo','perfis','fluxo','regras','referencias','prioridade','responsavel')
LAST="SELECT DISTINCT ON(code) code,version,event FROM demand_events ORDER BY code,version DESC"
BASE=f"""SELECT code,version,event,event->>'state' estado,event->>'utc' movimento,event->'content'->>'problema' problema,event->'content'->>'prioridade' prioridade,event->'content'->>'responsavel' responsavel,
    CASE event->'content'->>'prioridade' WHEN 'Alta' THEN 1 WHEN 'Média' THEN 2 ELSE 3 END peso,{' '.join(f"coalesce(event->'content'->>'{k}','')||' '||" for k in FIELDS)} code||' '||(event->>'state') texto FROM ({LAST}) ultimo"""
ORDERS=dict(codigo='length(code),code',problema=listas.PLAIN.format('problema'),estado='estado',prioridade='peso',responsavel=listas.PLAIN.format('responsavel'),movimento='movimento')
DAY=f"((d.event->>'utc')::timestamptz AT TIME ZONE {ZONE})::date"
DEFECT=f"(x.utc AT TIME ZONE {ZONE})::date"
WAITING="EXISTS(SELECT 1 FROM jsonb_array_elements_text(event->'content'->'dependencias') k WHERE k<>ALL(%s))"
FAILED="(code,version) IN (SELECT code,version FROM jobs WHERE state='falhas')"
DEFECTIVE='code IN (SELECT code FROM defects)'
# Lista lida uma vez e consultada por linha: sem "IS TRUE" o banco pode cruzar cada demanda com o histórico inteiro.
def happened(more):return f"(base.code IN (SELECT d.code FROM demand_events d WHERE {more})) IS TRUE"
def decided(more=''):return happened("d.event->>'action' IN ('Aprovar','Devolver','Rejeitar')"+more)


def mine(role,view):
    """Etapas em que a função da pessoa tem algo a fazer agora."""
    states=sorted({src for (src,act),(who,_,_) in MATRIX.items() if who==role and act not in ASIDE and src!='Início'})
    if role=='Operações' and view and view['enabled']:return "estado=ANY(%s) AND (estado<>%s OR code=ANY(%s))",[states,E,view['codes']]
    return 'estado=ANY(%s)',[states]


def cut(c,name,role,view,can,span=None):
    # Com período, os cortes de publicação e de decisão contam o que aconteceu dentro dele.
    when=f' AND {DAY} BETWEEN %s AND %s' if span else '';span=span or []
    if name=='na-minha-fila':return mine(role,view) if can else ('false',[])
    if name=='bloqueadas':return "estado='Bloqueada'",[]
    if name=='com-alertas':
        done=[r['code'] for r in c.execute(f"SELECT code FROM ({LAST}) u WHERE event->>'state'=%s",(Z,))]
        return f"estado=ANY(%s) OR event->'content'->>'regras'='' OR {WAITING} OR {FAILED} OR {DEFECTIVE}",[list(STOPPED),done]
    if name=='publicadas':return happened("d.event->>'state'=%s"+when),[Z,*span]
    if name=='com-decisao':return decided(when),span
    if name=='avaliadas':return decided(" AND d.event->>'role'='QA'"+when),span
    if name=='devolvidas':return happened("d.event->>'action'='Devolver' AND d.event->>'role'='QA'"+when),span
    return DEFECTIVE,[]


def options(role,person,last,view,can):
    """Ações possíveis agora para esta pessoa. A gravação confere de novo."""
    if not can:return {}
    out={act:proof for (src,act),(who,_,proof) in MATRIX.items() if src==last['state'] and who==role and not (act=='Aprovar' and person in (last['author'],*last.get('editors',[])))}
    if view and view['enabled'] and last['code'] not in view['codes']:out.pop('Congelar',None)
    return out


def chosen(c):
    """Seleção por organização. Só lê o histórico inteiro quando ela está ligada."""
    row=c.execute('SELECT enabled FROM selection_flags ORDER BY revision DESC LIMIT 1').fetchone()
    return selection.read(c,backlog.history(c)) if row and row['enabled'] else dict(enabled=False,codes=[])


def warnings(c,rows):
    """Motivo de atenção de cada linha, em palavras."""
    codes=[r['code'] for r in rows];wait={x for r in rows for x in r['event']['content']['dependencias']}
    state={r['code']:r['s'] for r in c.execute(f"SELECT code,event->>'state' s FROM ({LAST}) u WHERE code=ANY(%s)",(list(wait),))} if wait else {}
    failed={(r['code'],r['version']) for r in c.execute("SELECT code,version FROM jobs WHERE state='falhas' AND code=ANY(%s)",(codes,))};bad={r['code'] for r in c.execute('SELECT DISTINCT code FROM defects WHERE code=ANY(%s)',(codes,))}
    since={r['code']:r['utc'] for r in c.execute("""SELECT d.code,min(d.event->>'utc') utc FROM demand_events d WHERE d.code=ANY(%s) AND d.version>coalesce((SELECT max(p.version) FROM demand_events p WHERE p.code=d.code
        AND p.event->>'state'<>(SELECT u.event->>'state' FROM demand_events u WHERE u.code=d.code ORDER BY u.version DESC LIMIT 1)),0) GROUP BY d.code""",(codes,))}
    for r in rows:
        e=r['event'];open_=[x for x in e['content']['dependencias'] if state.get(x)!=Z];out=[]
        if open_:out.append('Aguarda '+', '.join(open_))
        if not e['content']['regras']:out.append('Regra ausente')
        if e['state'] in STOPPED:out.append(e['reason'])
        if (r['code'],r['version']) in failed:out.append('Agente com falha')
        if r['code'] in bad:out.append('Defeito pós-versão')
        r['avisos']=out;r['desde']=since.get(r['code'],e['utc'])


def owners(c,project):
    return sorted((dict(id=r['v'],nome=people.label(project,r['v'])) for r in c.execute(f"SELECT DISTINCT event->'content'->>'responsavel' v FROM ({LAST}) u ORDER BY v LIMIT 200") if r['v']),key=lambda x:listas.folded(x['nome']))


def listing(c,project,person,role,can,args):
    args=dict(args);visao=args.pop('visao','');require(visao in ('',*VIEWS),422,'Lista inexistente')
    p=listas.Pedido(args,ORDERS,dict(estado=STATES,prioridade=('Alta','Média','Baixa'),responsavel=None,de=date,ate=date,corte=(*CUTS,)),'-movimento')
    require(not (p.filters.get('de') and p.filters.get('ate')) or p.filters['de']<=p.filters['ate'],422,'A data inicial deve vir antes da final')
    view=chosen(c);where=[(k+'=%s',[p.filters[k]]) for k in ('estado','prioridade','responsavel') if k in p.filters]
    if visao=='minhas':where.append(cut(c,'na-minha-fila',role,view,can))
    elif visao=='versoes':where.append(('code=ANY(%s)',[view['codes']]) if view['enabled'] else ('estado=ANY(%s)',[list(READY)]))
    elif visao=='suporte':where.append(("event->'content'->>'perfis'='Suporte' OR estado=%s OR EXISTS(SELECT 1 FROM jobs j WHERE j.code=base.code AND j.specialty='Suporte')",[Z]))
    between=[p.filters.get('de','0001-01-01'),p.filters.get('ate','9999-12-31')] if {'de','ate'}&set(p.filters) else None
    if 'corte' in p.filters:where.append(cut(c,p.filters['corte'],role,view,can,between))
    if between:
        where.append((f"EXISTS(SELECT 1 FROM demand_events d WHERE d.code=base.code AND {DAY} BETWEEN %s AND %s) OR EXISTS(SELECT 1 FROM defects x WHERE x.code=base.code AND {DEFECT} BETWEEN %s AND %s)",between*2))
    out=listas.consulta(c,p,BASE,[],'code',ORDERS,('texto',),where)
    if out['itens']:warnings(c,out['itens'])
    out['itens']=[dict(id=r['code'],versao=r['version'],problema=r['problema'],estado=r['estado'],prioridade=r['prioridade'],responsavel=r['responsavel'],quem=people.label(project,r['responsavel']),autor=people.label(project,r['event']['author']),
        movimento=r['movimento'],desde=r['desde'],avisos=r['avisos']) for r in out['itens']]
    out.update(funcao=role,opcoes=dict(estado=STATES,prioridade=['Alta','Média','Baixa'],responsavel=owners(c,project),corte=[dict(id=k,nome=v) for k,v in CUTS.items()]),
        pode=dict(criar=can and role=='Autoria'))
    if visao=='versoes':
        full=selection.read(c,backlog.history(c))
        if full:out['selecao']=dict({k:v for k,v in full.items() if k!='codes'},quem=people.label(project,full['actor']) if full.get('actor') else None)
    return out


def record(c,project,person,role,can,defect,args):
    require(set(args)=={'codigo'} and isinstance(args['codigo'],str),422,'Escolha uma demanda');code=args['codigo']
    events=[r['event'] for r in c.execute('SELECT event FROM demand_events WHERE code=%s ORDER BY version',(code,))];require(events,404,'Demanda não encontrada')
    last=events[-1];view=chosen(c);row=dict(code=code,version=last['version'],event=last);warnings(c,[row]);names={p:people.label(project,p) for p in {e['actor'] for e in events}|{last['author']}|{e['content']['responsavel'] for e in events if e['content'].get('responsavel')}}
    targets={act:dst for (src,act),(_,dst,_) in MATRIX.items() if src==last['state']}
    return dict(codigo=code,versao=last['version'],estado=last['state'],conteudo=last['content'],autor=names[last['author']],eventos=events,nomes=names,avisos=row['avisos'],desde=row['desde'],
        acoes=options(role,person,last,view,can),destinos=targets,falta=backlog.short(project,person,{code:events}).get(code) if can else None,
        defeitos=[dict(r,quem=people.label(project,r['actor'])) for r in c.execute('SELECT version,actor,symptom,utc FROM defects WHERE code=%s ORDER BY utc DESC LIMIT 100',(code,))],
        dependentes=[r['code'] for r in c.execute(f"SELECT code FROM ({LAST}) u WHERE event->'content'->'dependencias' ? %s ORDER BY code LIMIT 100",(code,))],pode=dict(defeito=defect and last['state']==Z))


def fresh(c,args):
    """Próximo código livre, como sugestão. A gravação continua conferindo."""
    require(not args,422,'Verifique os campos');n=c.execute("SELECT max(substr(code,2)::int) n FROM demand_events").fetchone()['n'] or 0
    return dict(codigo=f'D{n+1:02d}')


@router.post('/filas/{project}')
def queue(project:str,request:Request,body:dict|None=None):
    person=identity(request,project);body=dict(body or {});op=body.pop('op','lista');require(op in ('lista','ver','novo','inicio','agora','painel','execucoes'),404,'Consulta inexistente')
    with access.vez(),connect() as db:
        c=db.cursor(row_factory=dict_row);access.reading(True);authorize(c,request,project,person,'Ler','demandas');role=backlog.context(c,project,person);r=access.row(c,project,person) if access.ACTIVE else None
        can=not r or 'Editar' in access.effective(c,r,resource='demandas')
        if op=='novo':return fresh(c,body)
        import painel
        if op=='painel':return painel.painel(c,project,person,role,can,body)
        if op=='execucoes':return painel.execucoes(c,body)
        if op=='agora':
            import inicio
            return inicio.agora(c,project,person,body)
        if op=='inicio':
            require(not body,422,'Verifique os campos')
            espera,parado=(listing(c,project,person,role,can,dict(tamanho=10,filtros=dict(corte=k),ordem=o)) for k,o in (('na-minha-fila','prioridade'),('com-alertas','-movimento')))
            return dict(funcao=role,minhas=dict(total=espera['total'],itens=espera['itens'][:6]),paradas=dict(total=parado['total'],itens=parado['itens'][:6]))
        if op=='ver':return record(c,project,person,role,can,not r or 'Editar' in access.effective(c,r,resource='atendimento'),body)
        return listing(c,project,person,role,can,body)
