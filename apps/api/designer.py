"""Versioned local DAGs. No graph can execute deployment or mutate the backlog."""
from typing import Literal
from uuid import uuid4
from datetime import datetime,timezone,timedelta
from pydantic import BaseModel,Field,ConfigDict
import access,library,skills,routing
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
                    require(access.ROLES[project][p]==ROLES[n['kind']])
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


import telemetry
@telemetry.span("approval")
def manage(c,org,project,actor,cmd,version,log):
    rows={r['info']['item']['id']:r['info']['item'] for r in c.execute(
        'SELECT info FROM admin_log WHERE area=%s ORDER BY seq',(AREA,))}
    people=[p for p in access.ROLES[project] if p!='Agente']
    op,d=cmd.op,cmd.args
    if op=='list':
        return dict(version=version,records=list(rows.values()),people=people,types=TYPES,actor=actor,
            audit=c.execute('SELECT seq,actor,action,created FROM admin_log WHERE area=%s ORDER BY seq DESC LIMIT 30',(AREA,)).fetchall())
    require(version==cmd.expected,409,'Atualize a fila')
    if op in ('simulate','publish','activate'):
        access.check(c,project,actor,'Gerenciar modelo')
    else:
        access.check(c,project,actor,'Editar')
    if op=='simulate':
        require(isinstance(d['name'],str) and 0<len(d['name'].strip())<=80,422)
        nodes=[Node.model_validate(x).model_dump() for x in d['nodes']]
        validate(nodes,people,project)
        r=dict(id=str(uuid4()),name=d['name'],nodes=nodes,status='Simulado',hash=digest(nodes),
               version=1+sum(x['name']==d['name'] and 'done' not in x for x in rows.values()))
        test=dict(nodes=nodes,status='Aberta',done=[])
        r['waves']=[]
        while batch:=ready(test):
            wave=[n['id'] for n in batch]
            r['waves'].append(wave)
            test['done']+=wave
        require(len(test['done'])==len(nodes),409)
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
    log(c,org,actor,AREA,op,dict(item=r))
    return r
