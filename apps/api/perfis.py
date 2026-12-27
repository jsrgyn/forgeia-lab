"""Perfis da instância: os prontos, só para leitura, e as cópias ajustadas. Também responde o que a pessoa da sessão pode abrir."""
import re
from fastapi import Request
from psycopg import errors
from psycopg.types.json import Jsonb
import access,ambiente,catalog,convite,matriz,people
from catalog import router,require,connect,dict_row

# Páginas do portal e o recurso de cada uma. "Administração" aparece quando há algum outro módulo legível.
PAGES={'Visão geral':'demandas','Demandas':'demandas','Minha fila':'demandas','Arquivos':'demandas','Agentes':'demandas','Conhecimento':'conhecimento','Versões':'demandas','Suporte':'demandas','Processos':'demandas','Operação':'paineis','Pedidos':'pedidos'}


def shown(grants,job=None):
    """Menus e botões que resultam de um conjunto de ações por recurso. A tela e a prévia usam a mesma conta."""
    reads={r for r,a in grants.items() if 'Ler' in a}
    areas={a:dict(gravar=bool(set(grants[r])&set(matriz.WRITES.get(a,matriz.WRITE))),recurso=matriz.label(r)) for a,r in matriz.AREA.items() if r in reads and a in ambiente.MODULES}
    needs={a:n for a in areas if (n:=matriz.lacks(a,grants,job))};areas={a:v for a,v in areas.items() if a not in needs}
    pages=[p for p,r in PAGES.items() if r in reads and (p!='Pedidos' or 'demandas' not in reads)]
    if any(matriz.AREA[a]!='pedidos' for a in areas):pages.append('Administração')
    # Painel e monitor só mostram, seja qual for o perfil.
    writes=[p for p in pages if p in ('Demandas','Minha fila','Arquivos','Versões','Suporte','Conhecimento','Pedidos') and set(grants[PAGES[p]])&set(matriz.WRITE)]
    return dict(paginas=pages,gravam=writes,modulos=areas,exige=needs,recursos={r:dict(nome=matriz.label(r),acoes=[a for a in matriz.ACTIONS if a in grants.get(r,())]) for r in matriz.RESOURCES})


def mine(c,project,person):
    r=access.row(c,project,person);profiles=access.held(c,r);grants={}
    for k in matriz.RESOURCES:
        got={a for a in access.effective(c,r,'Interna',k,profiles) if access.strict(a)=='Interna'}|{a for a in access.effective(c,r,'Restrita',k,profiles) if access.strict(a)=='Restrita'}
        if got:grants[k]=got
    work=people.job(project,person);return dict(shown(grants,work or ''),perfis=[p.name for p,_ in profiles],limitado=[matriz.label(k) for k in grants if access.reach(c,profiles,k,('Ler',)) is not None],
        administrador=r['admin'],quem=access.givers(c),funcao=work)


def available(c):return [*matriz.READY.values(),*[matriz.custom(r) for r in c.execute('SELECT * FROM profiles WHERE NOT archived ORDER BY name')]]


def places(c,org,project):
    """O que pode ser escolhido como alcance nesta fábrica."""
    import roster
    nodes=[dict(id=str(n['id']),name=n['name'],kind=n['kind']) for n in c.execute("SELECT id,name,kind FROM nodes WHERE NOT archived AND kind IN ('Unidade','Setor') ORDER BY name")]
    return dict(escritorios=[n for n in nodes if n['kind']=='Unidade'],setores=[n for n in nodes if n['kind']=='Setor'],
        agentes=[dict(id=r['id'],name=r['label']) for r in sorted(roster.roster(c,org,project).values(),key=lambda r:r['name'].casefold())])


def checked(c,org,project,ids,scopes):
    """Perfis e alcances conferidos contra o cadastro. Perfil com alcance exige pelo menos um item."""
    require(isinstance(ids,list) and len(ids)<=12 and all(isinstance(i,str) for i in ids) and len(set(ids))==len(ids),422,'Escolha os perfis da lista')
    require(isinstance(scopes,dict),422,'Alcance inválido')
    known={p.id:p for p in available(c) if p.id!=matriz.ADMIN};require(set(ids)<=set(known),422,'Escolha os perfis da lista')
    options=places(c,org,project);out={}
    for i in ids:
        p=known[i]
        if p.scope not in matriz.LIMITED:continue
        chosen=scopes.get(i);valid={x['id'] for x in options[p.scope]}
        require(isinstance(chosen,list) and chosen and all(isinstance(x,str) for x in chosen) and set(chosen)<=valid,422,f'Escolha o alcance de {p.name}: {matriz.SCOPES[p.scope].lower()}')
        out[i]=sorted(set(chosen))
    require(set(scopes)<=set(ids),422,'Alcance sem perfil correspondente')
    return ids,out


def assign(c,org,project,person,ids,scopes):
    ids,out=checked(c,org,project,ids,scopes)
    require(c.execute('UPDATE principals SET roles=%s,scopes=%s WHERE org=%s AND person=%s',(ids,Jsonb(out),org,person)).rowcount,404,'Pessoa sem vínculo nesta fábrica')


# ---------- Cadastro de perfis ----------
def plain(p,uses=0):
    return dict(id=p.id,nome=p.name,resumo=p.summary,nao=p.cannot,alcance=p.scope,alcance_nome=matriz.SCOPES[p.scope],pronto=p.ready,base=p.base,versao=p.version,pessoas=uses,matriz={r:[a for a in matriz.ACTIONS if a in p.grants.get(r,())] for r in matriz.RESOURCES})


def used(c):
    c.execute("SELECT set_config('lab.all','1',true)")
    out={r['id']:r['n'] for r in c.execute("""SELECT x id,count(DISTINCT a.person) n FROM queue_members q JOIN lab_orgs o ON o.project=q.project
        JOIN principals a ON a.org=o.org_id AND a.person=q.person,unnest(a.roles) x WHERE q.active GROUP BY x""")}
    out[matriz.ADMIN]=c.execute("SELECT count(*) n FROM people WHERE (owner OR admin) AND status='Ativo'").fetchone()['n']
    c.execute("SELECT set_config('lab.all','',true)");return out


def catalogue(c,person,body):
    require(not body,422,'Verifique os campos');uses=used(c)
    return dict(perfis=[plain(p,uses.get(p.id,0)) for p in available(c)],recursos=[dict(id=k,nome=n,sobre=t) for k,(n,t) in matriz.RESOURCES.items() if k!='acesso'],
        acoes=[a for a in matriz.ACTIONS if a!='Acesso'],leitura=list(matriz.READ),alcances=[dict(id=k,nome=v) for k,v in matriz.SCOPES.items() if k!='instancia'])


def seen(c,person,body):
    """Ver como este perfil: só a conta de menus e ações. Não abre sessão nem assume a identidade de ninguém."""
    require(set(body)=={'id'} and isinstance(body['id'],str),422,'Escolha um perfil');p=matriz.find(c,[body['id']]).get(body['id']);require(p,404,'Perfil não encontrado')
    return dict(shown(p.grants),perfil=plain(p))


def grid(value):
    require(isinstance(value,dict),422,'Matriz inválida');value={k:v for k,v in value.items() if v!=[]}
    require(set(value)<=set(matriz.RESOURCES)-{'acesso'} and all(isinstance(v,list) and set(map(str,v))<=set(matriz.ACTIONS)-{'Acesso'} for v in value.values()),422,'Matriz inválida')
    out={k:[a for a in matriz.ACTIONS if a in v] for k,v in value.items() if v}
    bad=[matriz.label(k) for k,v in out.items() if 'Ler' not in v]
    if bad:catalog_wrong(matriz='Marque Ler em: '+', '.join(bad))
    if not out:catalog_wrong(matriz='Marque pelo menos uma ação')
    return out


def catalog_wrong(**fields):
    from fastapi import HTTPException
    raise HTTPException(422,dict(campos=fields))


def words(body):
    name=' '.join(str(body.get('nome','')).split());text=' '.join(str(body.get('resumo','')).split());bad={}
    if not 3<=len(name)<=60:bad['nome']='Use de 3 a 60 caracteres'
    if len(text)>300:bad['resumo']='Use até 300 caracteres'
    if bad:catalog_wrong(**bad)
    require(name.casefold() not in {p.name.casefold() for p in matriz.READY.values()},409,'Já existe um perfil pronto com este nome')
    return name,text


def copy(c,person,body):
    require(set(body)=={'base','nome','resumo'},422,'Verifique os campos');name,text=words(body)
    base=matriz.find(c,[body['base']]).get(body['base']);require(base and base.id!=matriz.ADMIN,409,'O Administrador não é copiado: ele vale para a instância inteira')
    import unicodedata,secrets
    slug=re.sub('[^a-z0-9]+','-',unicodedata.normalize('NFKD',name).encode('ascii','ignore').decode().lower()).strip('-')[:40] or 'perfil'
    ident='p-'+slug+'-'+secrets.token_hex(2)
    try:c.execute('INSERT INTO profiles(id,name,summary,scope,grants,base,created_by,changed_by) VALUES(%s,%s,%s,%s,%s,%s,%s,%s)',(ident,name,text,base.scope,Jsonb({k:list(v) for k,v in base.grants.items()}),base.id,person,person))
    except errors.UniqueViolation:require(False,409,'Já existe um perfil com este nome')
    convite.log(c,person,'perfil criado',None,dict(perfil=ident,nome=name,base=base.id));return dict(id=ident)


def adjust(c,person,body):
    require(set(body)=={'id','nome','resumo','alcance','matriz','versao'},422,'Verifique os campos');require(body['id'] not in matriz.READY,409,'Perfil pronto não muda. Copie e ajuste a cópia')
    name,text=words(body);table=grid(body['matriz']);old=c.execute('SELECT * FROM profiles WHERE id=%s AND NOT archived FOR UPDATE',(body['id'],)).fetchone()
    require(old,404,'Perfil não encontrado');require(old['version']==body['versao'],409,'Outra pessoa mudou este perfil. Atualize e confira antes de salvar')
    require(body['alcance'] in matriz.SCOPES and body['alcance']!='instancia',422,'Escolha o alcance')
    require(body['alcance']==old['scope'] or not used(c).get(old['id']),409,'O alcance só muda enquanto ninguém usa o perfil')
    try:c.execute('UPDATE profiles SET name=%s,summary=%s,scope=%s,grants=%s,version=version+1,changed=now(),changed_by=%s WHERE id=%s',(name,text,body['alcance'],Jsonb(table),person,old['id']))
    except errors.UniqueViolation:require(False,409,'Já existe um perfil com este nome')
    convite.log(c,person,'perfil ajustado',None,dict(perfil=old['id'],antes=dict(nome=old['name'],alcance=old['scope'],matriz=old['grants']),depois=dict(nome=name,alcance=body['alcance'],matriz=table)));return dict(id=old['id'],versao=old['version']+1)


def archive(c,person,body):
    require(set(body)=={'id'},422,'Escolha um perfil');require(body['id'] not in matriz.READY,409,'Perfil pronto não é arquivado');n=used(c).get(body['id'],0)
    require(not n,409,f'{n} pessoa(s) usam este perfil. Troque o perfil delas antes de arquivar')
    require(c.execute('UPDATE profiles SET archived=true,version=version+1,changed=now(),changed_by=%s WHERE id=%s AND NOT archived',(person,body['id'])).rowcount,404,'Perfil não encontrado')
    convite.log(c,person,'perfil arquivado',None,dict(perfil=body['id']));return dict(ok=True)


def standards(c,person,body):
    """O que a plataforma traz pronto. Sai das mesmas constantes que as regras usam, para a tela não prometer outra coisa."""
    import backlog,designer,roster,skills,structure
    flow={};[flow.setdefault(s,[]).append(f'{a}: {r}, vai para {d}') for (s,a),(r,d,_) in backlog.MATRIX.items() if a not in ('Editar','Cancelar','Bloquear','Falhar')]
    ends=[s for s in dict.fromkeys(d for _,d,_ in backlog.MATRIX.values()) if s not in flow]
    decides={j:[s for (s,a),(r,_,_) in backlog.MATRIX.items() if r==j and a=='Aprovar'] for j in people.FUNCTIONS}
    G=lambda nome,sobre,itens:dict(nome=nome,sobre=sobre,itens=[dict(nome=n,sobre=t) for n,t in itens])
    return dict(grupos=[
        G('Perfis prontos','Não mudam. Para ajustar um, copie em Perfis e permissões.',[(p.name,f'{p.summary} Alcance: {matriz.SCOPES[p.scope].lower()}.') for p in matriz.READY.values()]),
        G('Recursos e ações',f"Cada perfil combina um recurso com ações: {', '.join(matriz.ACTIONS)}.",matriz.RESOURCES.values()),
        G('Funções no processo','Dizem em que etapa a pessoa decide. Não abrem telas.',[(j,'Aprova em: '+', '.join(decides[j]) if decides[j] else 'Abre a demanda e conduz as etapas de preparo.' if j=='Autoria' else '') for j in people.FUNCTIONS]),
        G('Etapas de uma demanda','A ordem é fixa. Os agentes sugerem, e uma pessoa com a função certa decide.',[*[(s,'; '.join(x)) for s,x in flow.items()],*[(s,'Fim do caminho.') for s in ends]]),
        G('Tipos de lugar','O que cabe dentro de quê na estrutura da fábrica.',[(structure.shown(k),'Fica em '+' ou '.join(map(structure.shown,v)) if v else 'É o escritório. Não fica dentro de outro.') for k,v in structure.TYPES.items()]),
        G('Níveis de agente','O papel de um agente na equipe.',[('Executor','Faz o trabalho e entrega ao líder.'),('Líder','Revisa e distribui o trabalho dos executores.'),('Orquestrador','Divide o trabalho entre setores e líderes.')]),
        G('Etapas de processo','O que pode ser usado ao desenhar um modelo de processo.',[(k,f'Quem libera: {designer.ROLES[k]}.' if k in designer.ROLES else '') for k in designer.TYPES]),
        G('Onde uma habilidade vale','Do mais geral ao mais específico. O mais específico prevalece.',[(k,'') for k in skills.SCOPES]),
    ])


OPS=dict(lista=catalogue,padroes=standards,ver=seen,copiar=copy,ajustar=adjust,arquivar=archive)


@router.post('/profiles/{op}')
def profiles(op:str,request:Request,body:dict|None=None):
    import conta
    row=conta.ready(request);body=body or {};require(op=='meu' or op in OPS,404,'Operação inexistente')
    with connect() as db:
        c=db.cursor(row_factory=dict_row);person=row['person'];c.execute("SELECT set_config('lab.person',%s,true)",(person,))
        if op=='meu':
            require(row['project'],409,'Escolha uma fábrica');access.reading(True);return mine(c,row['project'],person)
        require(c.execute('SELECT lab_instance() ok').fetchone()['ok'],403,'Só o administrador cuida dos perfis')
        if op not in ('lista','ver','padroes'):c.execute("SELECT pg_advisory_xact_lock(hashtext('perfis'))")
        return OPS[op](c,person,body)
