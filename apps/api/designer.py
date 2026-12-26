"""Versioned local DAGs. No graph can execute deployment or mutate the backlog."""
from typing import Literal
from uuid import uuid4,uuid5,NAMESPACE_URL
from fastapi import HTTPException
from datetime import datetime,timezone,timedelta
from pydantic import BaseModel,Field,ConfigDict
import access,library,listas,skills,routing
from catalog import require,digest

AREA='Designer'
GATES=['Especificação','Viabilidade','Plano','Código','Revisão técnica','QA','Documentação','Implantação']
TYPES=['Triagem','Distribuir','Evento','Junção','Decisão',*GATES,'Autorizar suporte','Correção']
ROLES={'Especificação':'Produto','Plano':'Engenharia','Revisão técnica':'Engenharia','QA':'QA','Implantação':'Operações','Autorizar suporte':'Operações'}


class Node(BaseModel):
    model_config=ConfigDict(extra='forbid',str_strip_whitespace=True,str_max_length=120)
    id:str=Field(pattern=r'^[a-zA-Z0-9_-]{1,32}$')
    kind:str
    after:list[str]=Field(default_factory=list,max_length=32)
    release:Literal['Humano','Líder','Orquestrador']='Humano'
    risk:Literal['Baixo','Alto']='Alto'
    owner:str
    substitute:str=''
    quorum:int=Field(default=1,ge=1,le=2)
    deadline:int=Field(default=24,ge=1,le=720)
    calendar:Literal['Úteis','Corridos']='Corridos'
    queue:str='Principal'
    priority:int=Field(default=1,ge=1,le=5)
    minimum:int=Field(default=1,ge=1,le=5)
    event:str='Entrada'
    returns:int=Field(default=1,ge=0,le=3)
    skill:str=''
    tool:str=''
    documents:str='DNA'
    policy:str=''
    memory:str='Textual'


def validate(nodes,people,project):
    require(0<len(nodes)<=32,422)
    lookup={n['id']:n for n in nodes}
    require(len(lookup)==len(nodes),409)
    ancestors={}
    for _ in nodes:
        for k,n in lookup.items():
            if k in ancestors or not set(n['after'])<=ancestors.keys():
                continue
            require(n['kind'] in TYPES and n['priority']>=n['minimum'],409,'Etapa inalcançável')
            require(n['owner'] in people and (not n['substitute'] or n['substitute'] in people and n['substitute']!=n['owner']))
            require(n['quorum']==1 or n['substitute'])
            if n['release']!='Humano':
                require(n['risk']=='Baixo' and n['kind'] in ('Triagem','Distribuir') and n['quorum']==1)
            for p in filter(None,[n['owner'],n['substitute']]):
                if n['kind'] in ROLES:
                    require(access.jobs(project)[p]==ROLES[n['kind']])
            ancestors[k]=set(n['after']).union(*(ancestors[x] for x in n['after']))
    require(len(ancestors)==len(nodes),409,'Ciclo ou dependência ausente')
    sequence=[n['kind'] for n in nodes]
    for chain in (GATES,['Autorizar suporte','Correção']):
        if not set(sequence).intersection(chain):
            continue
        require(all(sequence.count(kind)==1 for kind in chain),409,'Falta porta obrigatória')
        for a,b in zip(chain,chain[1:]):
            require(nodes[sequence.index(a)]['id'] in ancestors[nodes[sequence.index(b)]['id']],409,'Desvio de aprovação')
    return ancestors


def ready(instance):
    if instance['status']!='Aberta':
        return []
    return sorted([n for n in instance['nodes'] if n['id'] not in instance['done'] and
                   set(n['after'])<=set(instance['done'])],key=lambda n:-n['priority'])


def due(n):
    when=datetime.now(timezone.utc)+timedelta(hours=n['deadline'])
    while n['calendar']=='Úteis' and when.weekday()>4:
        when+=timedelta(days=1)
    return when.isoformat()


def sample(project):
    """Processo de exemplo das fábricas fictícias. Sai do código, como os agentes de exemplo."""
    from sementes import base
    if project not in base.FACTORIES:return {}
    import software
    try:nodes=[Node.model_validate(x).model_dump() for x in software.graph(project)]
    except HTTPException:return {}
    key=str(uuid5(NAMESPACE_URL,project+base.PROCESS))
    return {key:dict(id=key,name=base.PROCESS,nodes=nodes,status='Ativo',hash=digest(nodes),version=1,waves=[[n['id']] for n in nodes])}


def rows(c,project):
    """Situação atual de cada processo e de cada trabalho aberto a partir dele."""
    return {**sample(project),**{r['info']['item']['id']:r['info']['item'] for r in c.execute('SELECT info FROM admin_log WHERE area=%s ORDER BY seq',(AREA,))}}


# ---------- Tela ----------
STATES=('Rascunho','Simulado','Publicado','Ativo','Arquivado','Aberta','Concluída','Rejeitada','Cancelada')
KINDS=('Modelo','Trabalho')
ORDERS=dict(nome='nome',situacao='situacao',versao='numero',etapas='etapas',movimento='movimento')
def mark(r):
    """Impressão do registro que a pessoa viu."""
    return digest(r)[:20]
def named(project,p):return access.people.label(project,p) if p else ''


def listing(c,project,args):
    p=listas.Pedido(args,ORDERS,dict(tipo=KINDS,situacao=STATES,responsavel=None),'nome')
    when={r['id']:r['created'].isoformat() for r in c.execute("SELECT DISTINCT ON(info->'item'->>'id') info->'item'->>'id' id,created FROM admin_log WHERE area=%s ORDER BY info->'item'->>'id',seq DESC",(AREA,))}
    items=[dict(id=k,nome=r['name'],tipo='Trabalho' if 'done' in r else 'Modelo',situacao=r['status'],numero=r['version'],etapas=len(r['nodes']),entrega=r.get('delivery',''),movimento=when.get(k),pessoas=sorted({n['owner'] for n in r['nodes']}),
        espera=', '.join(dict.fromkeys(named(project,n['owner']) for n in r.get('queue',[]))) if r['status']=='Aberta' else '') for k,r in rows(c,project).items()]
    out=listas.recorte(p,items,'id',ORDERS,('nome','entrega'),dict(tipo=lambda x,v:x['tipo']==v,situacao=lambda x,v:x['situacao']==v,responsavel=lambda x,v:v in x['pessoas']))
    for x in out['itens']:del x['pessoas']
    return dict(out,opcoes=dict(tipo=list(KINDS),situacao=list(STATES),responsavel=[dict(id=x,nome=named(project,x)) for x in access.jobs(project) if x!='Agente']))


def options(c,project):
    """O que cada etapa oferece. `funcoes` diz quem pode decidir cada tipo de etapa."""
    live=lambda area,status:[dict(id=x['id'],nome=x['name']) for x in ({r['info']['item']['id']:r['info']['item'] for r in c.execute("SELECT info FROM admin_log WHERE area=%s AND info ? 'item' ORDER BY seq",(area,))}).values() if status is None or x.get('status')==status]
    return dict(tipos=TYPES,funcoes=ROLES,pessoas=[dict(id=x,nome=named(project,x),funcao=j) for x,j in access.jobs(project).items() if x!='Agente'],ordem=GATES,habilidades=live(skills.AREA,'Ativa'),
        ferramentas=[dict(id=x['id'],nome=x['name']) for x in library.items(c).values() if x['status']=='Publicado'],politicas=[dict(id=x['id'],nome=x.get('name') or x['id'][:8]) for x in ({r['info']['item']['id']:r['info']['item'] for r in c.execute("SELECT info FROM admin_log WHERE area=%s AND info ? 'item' ORDER BY seq",(routing.AREA,))}).values()])


def record(c,project,actor,key):
    r=rows(c,project).get(key);require(r,404,'Processo indisponível');names={n['id']:n['queue'] if n['queue']!='Principal' else n['kind'] for n in r['nodes']};open_=r['status']=='Aberta'
    out=dict(id=key,versao=mark(r),nome=r['name'],tipo='Trabalho' if 'done' in r else 'Modelo',situacao=r['status'],numero=r['version'],impressao=r['hash'],ondas=[[names.get(i,i) for i in w] for w in r.get('waves',[])],
        etapas=[dict(n,nome=names[n['id']],responsavel=named(project,n['owner']),substituto=named(project,n['substitute']),depois_de=[names.get(a,a) for a in n['after']]) for n in r['nodes']])
    if 'done' in r:
        out.update(entrega=r['delivery'],anterior=r.get('previous',''),digital=r['fingerprint'],autor=named(project,r['author']),meu=r['author']==actor and open_,concluidas=[names.get(k,k) for k in r['done']],modelo=r['template'],
            fila=[dict(id=n['id'],nome=names[n['id']],tipo=n['kind'],responsavel=named(project,n['owner']),substituto=named(project,n['substitute']),prazo=r['deadlines'].get(n['id']),distribui=n['kind']=='Distribuir' or n['release']!='Humano',votos=len(r['votes'].get(n['id'],[])),quorum=n['quorum'],minha=actor in (n['owner'],n['substitute'])) for n in r.get('queue',[])] if open_ else [],
            passado=[dict(o,quem=named(project,o['actor']),etapa=names.get(o['node'],'')) for o in r['past']][-100:])
    else:out['abertos']=sum(x.get('template')==key and x['status']=='Aberta' for x in rows(c,project).values())
    return out


def sketch(nodes):
    """Rascunho aceita etapa sem pessoa. Só recusa o que não daria para desenhar."""
    require(isinstance(nodes,list) and 0<len(nodes)<=32,422,'Inclua de 1 a 32 etapas')
    out=[Node.model_validate(x).model_dump() for x in nodes];ids={n['id'] for n in out}
    require(len(ids)==len(out) and all(n['kind'] in TYPES and set(n['after'])<=ids-{n['id']} for n in out),422,'Confira o tipo e a ordem das etapas')
    return out


import telemetry
@telemetry.span("approval")
def manage(c,org,project,actor,cmd,version,log):
    rows=globals()['rows'](c,project)
    people=[p for p in access.jobs(project) if p!='Agente']
    op,d=cmd.op,dict(cmd.args)
    if op=='lista':return listing(c,project,d)
    if op=='opcoes':return options(c,project)
    if op=='ver':
        require(set(d)=={'id'},422,'Escolha um processo');return record(c,project,actor,str(d['id']))
    if op=='list':
        return dict(version=version,records=list(rows.values()),people=people,types=TYPES,actor=actor,
            audit=c.execute('SELECT seq,actor,action,created FROM admin_log WHERE area=%s ORDER BY seq DESC LIMIT 30',(AREA,)).fetchall())
    seen,chave=d.pop('versao',''),str(d.pop('chave','') or '')
    before=listas.repetido(c,AREA,actor,chave)
    if before:return before
    if seen:require(d.get('id') in rows and mark(rows[d['id']])==seen,409,'Outra pessoa mudou este processo enquanto você olhava')
    require(seen or (chave and not d.get('id')) or version==cmd.expected,409,'Atualize a fila')
    if op in ('simulate','publish','activate','draft','archive'):
        access.check(c,project,actor,'Gerenciar modelo')
    else:
        access.check(c,project,actor,'Editar')
    if op=='simulate':
        require(isinstance(d['name'],str) and 0<len(d['name'].strip())<=80,422)
        nodes=[Node.model_validate(x).model_dump() for x in d['nodes']]
        validate(nodes,people,project)
        old=rows.get(d.get('id'));require(not d.get('id') or old and old['status'] in ('Rascunho','Simulado') and 'done' not in old,409,'Só um rascunho pode ser conferido de novo')
        r=dict(id=old['id'] if old else str(uuid4()),name=d['name'],nodes=nodes,status='Simulado',hash=digest(nodes),
               version=1+sum(x['name']==d['name'] and 'done' not in x and x is not old for x in rows.values()))
        test=dict(nodes=nodes,status='Aberta',done=[])
        r['waves']=[]
        while batch:=ready(test):
            wave=[n['id'] for n in batch]
            r['waves'].append(wave)
            test['done']+=wave
        require(len(test['done'])==len(nodes),409)
    elif op=='draft':
        old=rows.get(d.get('id'));require(not d.get('id') or old and old['status'] in ('Rascunho','Simulado') and 'done' not in old,409,'Só um rascunho pode ser editado. Crie uma nova versão')
        require(isinstance(d.get('name'),str) and 0<len(d['name'].strip())<=80,422,'Escreva o nome do processo');nodes=sketch(d.get('nodes'))
        r=dict(id=old['id'] if old else str(uuid4()),name=d['name'].strip(),nodes=nodes,status='Rascunho',hash=digest(nodes),waves=[],version=1+sum(x['name']==d['name'].strip() and 'done' not in x and x is not old for x in rows.values()))
    elif op=='archive':
        r=rows.get(d['id']);require(r and 'done' not in r and r['status']!='Arquivado',404,'Processo indisponível')
        require(not any(x.get('template')==r['id'] and x['status']=='Aberta' for x in rows.values()),409,'Há trabalho aberto neste processo. Conclua ou cancele antes de arquivar')
        r['status']='Arquivado'
    else:
        r=rows.get(d['id'])
        require(r,404)
        ancestors=validate(r['nodes'],people,project)
        require(r['hash']==digest(r['nodes']),409)
        if op in ('publish','activate','start'):
            require(r['status']=={'publish':'Simulado','activate':'Publicado','start':'Ativo'}[op],409)
            for node in r['nodes']:
                if node['tool']:
                    library.available(library.items(c),node['tool'])
                for field,area in [('skill',skills.AREA),('policy',routing.AREA)]:
                    if node[field]:
                        item=c.execute("""SELECT info->'item' AS item FROM admin_log WHERE area=%s
                            AND info->'item'->>'id'=%s ORDER BY seq DESC LIMIT 1""",(area,node[field])).fetchone()
                        require(item and (field!='skill' or item['item']['status']=='Ativa'),409)
            if op=='start':
                import cat115
                cat115.may_start(c,project,actor,r['id'])
                require(isinstance(d['delivery'],str) and d['delivery'].strip(),422)
                r=dict(**{**r,'id':str(uuid4()),'status':'Aberta'},template=r['id'],author=actor,done=[],votes={},
                       delivery=d['delivery'],fingerprint=digest(d['delivery']),past=[],returns={},deadlines={})
            else:
                r['status']='Publicado' if op=='publish' else 'Ativo'
        else:
            require(r['status']=='Aberta' and d['fingerprint']==r['fingerprint'],409,'Entrega obsoleta')
            require(isinstance(d['evidence'],str) and d['evidence'].strip(),422,'Evidência ou motivo obrigatório')
            if op in ('change','cancel'):
                require(actor==r['author'])
                if op=='change':
                    require(d['evidence']!=r['delivery'],409)
                    r.update(previous=r['delivery'],delivery=d['evidence'],fingerprint=digest(d['evidence']),votes={},done=[],deadlines={})
                else:
                    r['status']='Cancelada'
            else:
                n=next((x for x in ready(r) if x['id']==d['node']),None)
                require(n,409,'Porta indisponível')
                k=n['id']
                require(actor in (n['owner'],n['substitute']))
                if n['kind'] in ROLES or n['kind']=='Documentação':
                    require(actor!=r['author'])
                if n['kind']=='Implantação':
                    access.check(c,project,actor,'Aprovar entrega')
                if op in ('approve','distribute'):
                    require(datetime.now(timezone.utc)<datetime.fromisoformat(r['deadlines'][k]),409,'Prazo expirado')
                if op=='reject':
                    r['status']='Rejeitada'
                elif op=='return':
                    count=r['returns'].get(k,0)
                    require(count<n['returns'],409)
                    r['returns'][k]=count+1
                    r.update(votes={},done=[],deadlines={})
                elif op=='escalate':
                    require(datetime.now(timezone.utc)>=datetime.fromisoformat(r['deadlines'][k]),409)
                    r['escalated']=k
                else:
                    require(op==('distribute' if n['kind']=='Distribuir' or n['release']!='Humano' else 'approve'))
                    votes=r['votes'].setdefault(k,[])
                    require(actor not in votes,409)
                    if n['release']!='Humano':
                        r['past'].append(dict(op='Liberação simulada',actor=n['release'],node=k,hash=r['fingerprint'],evidence=n['event']))
                    votes.append(actor)
                    if len(votes)>=n['quorum']:
                        r['done'].append(k)
            r['past'].append(dict(op=op,actor=actor,node=d.get('node'),hash=d['fingerprint'],evidence=d['evidence']))
            if len(r['done'])==len(r['nodes']):
                r['status']='Concluída'
    if r['status']=='Aberta':
        r['queue']=ready(r)
        for n in r['queue']:
            r['deadlines'].setdefault(n['id'],due(n))
    log(c,org,actor,AREA,op,dict(item=r,**(dict(values=dict(chave=chave),result=dict(id=r['id'])) if chave else {})))
    return r
