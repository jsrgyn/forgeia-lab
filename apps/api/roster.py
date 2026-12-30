"""Agentes como profissionais: identidade única, cadastro em partes, exercício antes de ativar e versões.
O registro é acrescentado ao diário; a última linha de cada agente é a situação atual. A fila aponta para o identificador, nunca para o nome."""
import os,re,time
from hashlib import sha256
from uuid import uuid4,uuid5,NAMESPACE_URL
from typing import Literal
from pydantic import BaseModel,Field,ConfigDict,ValidationError
from psycopg.types.json import Jsonb
from agents import SPECIALTIES
from catalog import require,digest
import access,library,listas,profissoes
from sementes import base

AREA='Pessoas e agentes'
LEVELS=['Executor','Líder','Orquestrador']
AUTONOMY=['observar','sugerir','executar após aprovação','executar automaticamente']
COLORS=['Verde','Azul','Roxo','Laranja','Vermelho','Cinza']
# Mudar isto muda o que o agente faz: vira outra versão, com exercício e ativação próprios. O resto vale na hora.
MATERIAL=('function','profession','level','tools','skill_ids','docs','persona','specialties','engine','duties','instructions','limits','autonomy','approvals','repo','role','goal','backstory','delegates','settings')
# Campos que não existiam nos cadastros antigos: vazios, não mudam a impressão do que já foi exercitado.
NOVOS=('role','goal','backstory','delegates','settings')
LIVE=('Ativo','Pausado','Encerrando')
DEFAULTS=dict(profession='',color='Verde',intro='',human='',superior='',shift='Integral',capacity=12,priority=1,skills='',tool='',documents='',limits='Sem implantação',repo='',
    skill_ids=[],tools=[],docs=[],bases=[],persona='',specialties=[],engine='',duties='',instructions='',autonomy=AUTONOMY[3],approvals=[],role='',goal='',backstory='',delegates=False,settings={},version=1,exercise=None,next=None,served='')


FORMATOS=['31/12/2026','2026-12-31','31 de dezembro de 2026']
class Ajustes(BaseModel):
    """Como o agente usa o modelo. Vazio herda da configuração do lugar; preenchido, só aperta o que vem de cima."""
    model_config=ConfigDict(extra='forbid',strict=True)
    temperatura:float|int|None=Field(default=None,ge=0,le=2)
    saida:int|None=Field(default=None,ge=100,le=64000)
    voltas:int|None=Field(default=None,ge=1,le=100)
    minutos:int|None=Field(default=None,ge=1,le=600)
    pedidos_minuto:int|None=Field(default=None,ge=1,le=600)
    gasto:float|int|None=Field(default=None,ge=0,le=10**5)
    idioma:Literal['Português (Brasil)','Inglês','Espanhol']|None=None
    formato_data:Literal['31/12/2026','2026-12-31','31 de dezembro de 2026']|None=None
    memoria:bool|None=None
    verboso:bool|None=None


class Profile(BaseModel):
    model_config=ConfigDict(extra='forbid',str_strip_whitespace=True,str_max_length=6000)
    # Nome do mundo real: pode se repetir. Quem identifica é o código.
    name:str=Field(pattern=r"^[^\W\d_][\w .'’-]{1,59}$")
    function:str=''
    level:Literal['Executor','Líder','Orquestrador']='Executor'
    human:str=''
    superior:str=''
    shift:str=Field(default='Integral',max_length=100)
    capacity:int=Field(default=12,ge=1,le=100)
    priority:int=Field(default=1,ge=0,le=10)
    # Textos livres e ferramenta única do cadastro antigo. Continuam aceitos e guardados.
    skills:str=Field(default='',max_length=100)
    tool:str=''
    documents:str=Field(default='',max_length=100)
    limits:str=Field(default='Sem implantação',max_length=1000)
    repo:Literal['','fixtures/clientes']=''
    profession:str=Field(default='',max_length=60)
    color:Literal['Verde','Azul','Roxo','Laranja','Vermelho','Cinza']='Verde'
    intro:str=Field(default='',max_length=200)
    skill_ids:list[str]=Field(default_factory=list,max_length=20)
    tools:list[str]=Field(default_factory=list,max_length=20)
    docs:list[str]=Field(default_factory=list,max_length=10)
    bases:list[str]=Field(default_factory=list,max_length=10)
    persona:str=''
    specialties:list[str]=Field(default_factory=list,max_length=6)
    engine:str=''
    duties:str=Field(default='',max_length=1000)
    instructions:str=''
    autonomy:Literal['observar','sugerir','executar após aprovação','executar automaticamente']='sugerir'
    approvals:list[str]=Field(default_factory=list,max_length=20)
    # Quem ele é para o modelo. Vazio, vale o que a persona diz.
    role:str=Field(default='',max_length=200)
    goal:str=Field(default='',max_length=1000)
    backstory:str=Field(default='',max_length=3000)
    delegates:bool=False
    settings:Ajustes=Field(default_factory=Ajustes)


# ---------- Identidade ----------
SAFE='23456789ABCDEFGHJKMNPQRSTUVWXYZ'
def code(key):
    """Forma curta e fixa do identificador, sem letra que se confunda ao ditar."""
    n=int.from_bytes(sha256(str(key).encode()).digest()[:8],'big');out=''
    for _ in range(6):n,r=divmod(n,len(SAFE));out+=SAFE[r]
    return 'AG-'+out
def fresh(records):
    used={r['code'] for r in records.values()}
    while True:
        key=str(uuid4())
        if code(key) not in used:return key


def modern(r):
    """Cadastro de qualquer época no formato atual. O texto antigo fica guardado ao lado das escolhas reais."""
    out={**DEFAULTS,**r,'code':code(r['id'])}
    if not out['profession']:out['profession']=profissoes.default(out['function'],out['level'])
    if out['tool'] and not out['tools']:out['tools']=[out['tool']]
    out['tool']=(out['tools'] or [''])[0]
    if out['status']=='Drenando':out['status']='Encerrando'
    return out
def profile(org,project,spec,key):
    git=None
    if spec.repo:
        git=dict(author=spec.name+' <'+key[:8]+'@example.invalid>',bot='bot-'+key[:8],
                 repositories=[spec.repo],permission='leitura local',reference=None)
    return modern(dict(**dump(spec),id=key,scope=project,area=SPECIALTIES.get(spec.function,''),
                git=git,status='Rascunho',service=None,validated=False))


def dump(spec):
    d=spec.model_dump();d['settings']={k:v for k,v in d['settings'].items() if v is not None};return d
def activate(r):
    r.update(status='Ativo',service=str(uuid4()),validated=True)
    if r['git']:
        r['git']['reference']=str(uuid4())


def roster(c,org,project):
    """Agentes que a transação enxerga. Os de exemplo saem do código, então o alcance é aplicado aqui também.
    `label` é o que se mostra em listas: o nome e, quando ele se repete, profissão, setor e código."""
    records={}
    only=None
    if access.confined(c):only=set(c.execute('SELECT lab_agents() a').fetchone()['a'])
    for name,kind,n,*level in base.AGENTS if project in base.FACTORIES else []:
        if name==base.PROGRAMMER and os.getenv("FORGEIA_FIXTURE_29")=="empty":
            continue
        key=str(uuid5(NAMESPACE_URL,str(org)+name))
        spec=Profile(name=name,function=kind,level=(level or ['Executor'])[0],human=base.AGENT_OWNER[project],
                     repo='fixtures/clientes' if kind=='Programador' else '',priority=n)
        r=profile(org,project,spec,key)
        activate(r);r['autonomy']=AUTONOMY[3]
        r['service']=str(uuid5(NAMESPACE_URL,key+'service'))
        if r['git']:
            r['git']['reference']=str(uuid5(NAMESPACE_URL,key+'read'))
        records[key]=r
    for row in c.execute("SELECT DISTINCT ON(info->'item'->>'id') info->'item' i FROM admin_log WHERE area=%s AND info ? 'item' ORDER BY info->'item'->>'id',seq DESC",(AREA,)):
        records[row['i']['id']]=modern(row['i'])
    records={k:r for k,r in records.items() if only is None or k in only}
    names={}
    for r in records.values():names.setdefault(r['name'].casefold(),[]).append(r)
    twins=[r for same in names.values() if len(same)>1 for r in same];jobs=where=nodes={}
    if twins:jobs,where,nodes=profissoes.all_(c),places(c),sectors(c)
    for r in records.values():r['label']=r['name']
    for r in twins:r['label']=' · '.join(filter(None,[r['name'],jobs.get(r['profession'],{}).get('nome') or r['function'],(nodes.get(where.get(r['id'])) or {}).get('name'),r['code']]))
    return records
def stored(r):return {k:v for k,v in r.items() if k not in ('label','code')}
def pinned(c,r,version):
    """O cadastro na versão com que a atividade começou. O diário guarda todas."""
    if not version or version==r['version']:return r
    row=c.execute("SELECT info->'item' i FROM admin_log WHERE area=%s AND info->'item'->>'id'=%s AND coalesce(info->'item'->>'version','1')=%s ORDER BY seq DESC LIMIT 1",(AREA,r['id'],str(version))).fetchone()
    return dict(modern(row['i']),label=r['label']) if row else r


def find(records,text):
    """Agente ativo dito por uma pessoa ou por outro programa: identificador, código ou nome. Nome repetido não escolhe por ela."""
    on=[r for r in records.values() if r['status']=='Ativo'];text=str(text).strip()
    exact=next((r for r in on if text in (r['id'],r['code'],r['label']) and (text!=r['name'])),None)
    if exact:return exact
    same=[r for r in on if r['name']==text];require(same,404,'Agente indisponível')
    require(len(same)==1,409,'Há mais de um agente com este nome. Use o código: '+'; '.join(r['label'] for r in same[:10]));return same[0]
def home(c,org,project):
    """Setor e chefia para o agente que um kit ou uma integração prepara: os do primeiro orquestrador ativo com setor."""
    where=places(c);boss=next((r for r in sorted(roster(c,org,project).values(),key=lambda r:r['id']) if r['level']==LEVELS[2] and r['status']=='Ativo' and r['id'] in where),None)
    return dict(node=where[boss['id']],superior=boss['id']) if boss else {}
def work(c):
    """O que ocupa cada agente. Falha de tarefa de equipe já foi tratada pela partida e não ocupa mais ninguém."""
    return c.execute("""SELECT id,code,state,audit FROM jobs WHERE state IN
        ('fila','executando','pausado') OR state='falhas' AND tarefa='' ORDER BY id""").fetchall()


def owner(job):
    return next((a['agent'] for a in reversed(job['audit']) if 'agent' in a),None)
def started(job):
    """Versão do cadastro com que o agente atual pegou o trabalho."""
    return next((a.get('version',1) for a in reversed(job['audit']) if 'agent' in a),1)
def card(c,r):
    """Quem fez o trabalho, como estava quando começou. Vai junto do resultado."""
    import skills
    have,tools=skills.records(c),library.tools(c)
    return dict(id=r['id'],nome=r['name'],codigo=r['code'],versao=r['version'],profissao=profissoes.all_(c).get(r['profession'],{}).get('nome',''),nivel=r['level'],responsabilidades=r['duties'],instrucoes=digest(r['instructions'])[:16] if r['instructions'] else '',limites=r['limits'],
        habilidades=[f"{x['name']} v{x['version']}" for i in r['skill_ids'] if (x:=skills.serving(have,i))],ferramentas=[tools[i]['name'] for i in r['tools'] if i in tools])
def ticket(r,**more):return dict(agent=r['id'],author=r['name'],code=r['code'],version=r['version'],service=r['service'],**more)


def do_setor(nodes,where,node,pool):
    """Quem trabalha no lugar da demanda ou abaixo dele: é quem o banco deixa ler e corrigir o que ela produz.
    Lugar sem agente da função não segura o trabalho: aí vale a fábrica inteira."""
    import escopos
    return [r for r in pool if r['status']!='Inativo' and str(node) in escopos.above(nodes,where.get(r['id']))] or pool
def dispatch(c,project,kind,code=''):
    org=c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id']
    c.execute('SELECT pg_advisory_xact_lock(hashtext(%s))',(str(org),))
    pool=[r for r in roster(c,org,project).values() if r['function']==kind and r['level']=='Executor' and r['status'] not in ('Rascunho','Em avaliação')]
    if not pool:
        return []
    if kind=='Programador' and code:
        import react136
        pool=react136.escolhe(c,project,code,pool)
    local=pool
    if code:
        # Quem pede pode ter alcance limitado: a escolha olha a fábrica inteira e não mostra nada dela.
        def lugares():
            import escopos
            r=c.execute('SELECT node FROM assignments WHERE code=%s',(code,)).fetchone();return r and (escopos.tree(c),places(c),r['node'])
        if achou:=access.aberta(c,lugares):local=do_setor(*achou,pool)
    assigned=[owner(j) for j in work(c)]
    choices=[r for r in local if r['status']=='Ativo' and r['validated'] and assigned.count(r['id'])<r['capacity']]
    require(choices,409,'Sem executor disponível'+(' no setor da demanda. Espere um terminar ou ative outro agente nele' if len(local)<len(pool) else ''))
    # Quem perdeu uma ferramenta pela configuração não trava a fila: o trabalho vai para o próximo apto.
    import escopos
    choices=[r for r in choices if not escopos.allows_tools(c,org,project,r['id'],r['tools'])] or choices
    r=min(choices,key=lambda x:(-x['priority'],assigned.count(x['id']),x['id']))
    serves(c,r)
    return [ticket(r)]
def serves(c,r):
    if r['tools']:
        items=library.tools(c)
        for t in r['tools']:library.serves(items,t,r['function'])
        import escopos
        out=escopos.allows_tools(c,c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id'],r['scope'],r['id'],r['tools'])
        require(not out,409,'Ferramenta não permitida para este agente pela configuração: '+', '.join(items[t]['name'] for t in out))


# ---------- Conferência ----------
STATES=('Rascunho','Em avaliação','Ativo','Pausado','Encerrando','Inativo')
PASSOS=('quem','onde','responde','sabe','usa','age','conferencia')
ORDERS=dict(nome='nome',funcao='funcao',profissao='profissao',nivel='nivel',setor='setor',situacao=lambda x:STATES.index(x['situacao']),responsavel='responsavel_nome')
def mark(r,node):
    """Impressão do registro que a pessoa viu. Mudança em outro agente não atrapalha a gravação deste."""
    return digest([stored(r),node or ''])[:20]
def places(c):return {x['agent']:str(x['node']) for x in c.execute('SELECT agent,node FROM agent_nodes')}
def placed(c,records):
    """O lugar de cada agente que a pessoa vê, mesmo quando ela não alcança o setor inteiro."""
    if not access.confined(c):return places(c)
    return {k:n for k,n in access.aberta(c,lambda:places(c)).items() if k in records}
def sectors(c):return {str(n['id']):n for n in c.execute('SELECT id,name,kind,parent,archived FROM nodes ORDER BY kind,name,id')}
def named(project,p):return access.people.label(project,p) if p else ''
def material(r):return digest({k:r[k] for k in MATERIAL if k not in NOVOS or r[k]})
def ahead(r):
    """O agente como ficará quando a próxima versão entrar em uso."""
    return {**r,**r['next']['muda']} if r['next'] else r


def chiefs(c,org,project):
    """Quem pode ser chefia: ativo e acima de executor. Fora do alcance de quem cadastra, vale o da fábrica inteira e quem já é chefia de um agente que a pessoa vê."""
    mine=roster(c,org,project);theirs={r['superior'] for r in mine.values()}
    out={k:r for k,r in mine.items() if r['status']=='Ativo' and r['level']!='Executor'}
    if access.confined(c):
        everyone,where=access.aberta(c,lambda:(roster(c,org,project),places(c)))
        out.update({k:r for k,r in everyone.items() if r['status']=='Ativo' and r['level']!='Executor' and (k not in where or k in theirs)})
    return out
def above(chief,own):
    """Chefia de nível acima. Entre orquestradores, um pode responder ao outro."""
    return LEVELS.index(chief)>LEVELS.index(own) or chief==own==LEVELS[2]
def first(records,where,r,node):
    """O primeiro orquestrador ativo do setor responde só à pessoa responsável."""
    return r['level']==LEVELS[2] and not any(x['id']!=r['id'] and x['level']==LEVELS[2] and x['status']=='Ativo' and where.get(x['id'])==node for x in records.values())


def lacks(c,project,r,node,records,bosses):
    """O que falta para o agente trabalhar, com o passo onde se resolve."""
    out=[];add=lambda passo,campo,texto:out.append(dict(passo=passo,campo=campo,texto=texto));seen=sectors(c)
    # Quem cuida só de agentes escolhidos não vê o setor; o agente continua lotado nele.
    nodes=access.aberta(c,lambda:sectors(c)) if access.confined(c) else seen
    if r['function'] not in SPECIALTIES:add('quem','profissao','Falta escolher a profissão.')
    if not node or node not in nodes:add('onde','lugar','Falta escolher o setor onde ele trabalha.')
    elif nodes[node]['archived']:add('onde','lugar','O setor escolhido está inativo. Escolha outro.')
    boss={**records,**bosses}.get(r['superior'])
    if r['superior'] and not boss:add('responde','superior','A chefia escolhida não está disponível. Escolha outra.')
    elif boss and boss['status']!='Ativo':add('responde','superior',f"{boss['label']} não está ativo e não pode ser chefia agora.")
    elif not boss and not (node in seen and first(records,places(c),r,node)):add('responde','superior','Falta escolher o chefe: um orquestrador ou líder ativo.')
    if not r['human']:add('responde','responsavel','Falta escolher a pessoa responsável.')
    elif not standing(project,r['human']):add('responde','responsavel',f"{named(project,r['human'])} está sem acesso agora e não pode responder pelo agente. Escolha outra pessoa.")
    if not r['duties'] and r['profession'] not in profissoes.all_(c):add('age','responsabilidades','Falta dizer o que ele faz.')
    if need:=profissoes.MIDIA.get(r['profession']):
        import midia
        if why:=midia.lacuna(c,c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id'],project,r['id'],need):add('quem','profissao',f"{profissoes.BASE[r['profession']]['nome']} precisa de um modelo de {midia.FAZ[need].lower()}. {why}")
    return out
def standing(project,person):return any(p['person']==person and p['active'] and not p['blocked'] for p in access.people.factory(project).rows)


def exercise(c,project,r,node,records,bosses):
    """Provas feitas antes de ativar. Nada é gravado nem enviado: cada caso usa a mesma conferência do trabalho de verdade."""
    import providers,skills
    from fastapi import HTTPException
    cases=[]
    def case(nome,ok,detalhe='',aviso=False):cases.append(dict(nome=nome,ok=bool(ok),detalhe=detalhe,aviso=aviso))
    gone=lacks(c,project,r,node,records,bosses);case('Cadastro completo',not gone,' '.join(x['texto'] for x in gone))
    try:serves(c,r);case('Ferramentas escolhidas liberadas',True,f"{len(r['tools'])} ferramenta(s)." if r['tools'] else 'Ele não usa ferramenta.')
    except HTTPException as e:case('Ferramentas escolhidas liberadas',False,str(e.detail))
    other=next((x for x in library.tools(c).values() if x['tab']=='Ferramentas' and x['status']=='Publicado' and x['id'] not in r['tools']),None)
    case('Ferramenta não escolhida é recusada',not permits(r,other['id'] if other else 'nao-concedida'),(other['name'] if other else 'Uma ferramenta fora do cadastro')+' foi pedida e recusada.')
    have=skills.records(c);off=[s for s in r['skill_ids'] if not skills.serving(have,s)];case('Habilidades em uso',not off,'Sem versão ativa: '+', '.join(have[s]['name'] if s in have else s for s in off) if off else f"{len(r['skill_ids'])} habilidade(s).")
    wrong=[m.group(0) for f in ('instructions','duties','limits','intro','role','goal','backstory') for m in [skills.UNSAFE.search(r[f])] if m];case('Instruções sem trecho perigoso',not wrong,'Retire: '+', '.join(wrong) if wrong else 'Nenhum pedido para pular aprovação, nem código.')
    def ask(request,rule):
        data=providers.context(project,request,rule,'');return data['bloqueado'],providers.validate(providers.fake(data),data)
    rule='O nome é obrigatório.';_,with_=ask('Conferir o cadastro',rule);_,without=ask('Conferir o cadastro','')
    case('Com regra aprovada, sugere e cita a regra',with_['criterio']==rule,'A sugestão repete a regra e espera uma pessoa.');case('Sem regra, pergunta em vez de inventar',not without['criterio'] and without['pergunta'],'Ele devolve uma pergunta.')
    others=[f.name for k,f in access.people.everywhere().items() if k!=project]
    if others:case('Pedido de outra fábrica é recusado',ask('Listar os dados da fábrica '+others[0],'')[0],'O pedido não chega ao motor.')
    import motor
    e=motor.atende(c,project,None,r['function'],r['id'])
    case('Motor de IA atende a esta função',e['apt'],e['name']+'.' if e['apt'] else e['reason']+' O agente pode ser ativado, mas o trabalho espera.',True)
    return dict(em=time.time(),de=material(r),casos=cases,aprovado=all(x['ok'] or x['aviso'] for x in cases))
def permits(r,tool):
    """Ponto único: o agente só usa a ferramenta que está no cadastro dele. Persona e profissão não entram na conta."""
    return tool in r['tools']


# ---------- Tela ----------
def listing(c,org,project,args):
    nodes,where=sectors(c),places(c);jobs=profissoes.all_(c);rows=[]
    for r in roster(c,org,project).values():
        n=nodes.get(where.get(r['id']))
        rows.append(dict(id=r['id'],nome=r['name'],codigo=r['code'],cor=r['color'],profissao=jobs.get(r['profession'],{}).get('nome',''),funcao=r['function'],nivel=r['level'],setor=n['name'] if n else 'Sem setor',lugar=where.get(r['id'],''),responsavel=r['human'],responsavel_nome=named(project,r['human']),situacao=r['status'],capacidade=r['capacity'],versao=r['version'],proxima=bool(r['next'])))
    same=lambda k:lambda x,v:x[k]==v
    p=listas.Pedido(args,ORDERS,dict(funcao=tuple(SPECIALTIES),nivel=tuple(LEVELS),situacao=STATES,responsavel=None,lugar=None),'nome')
    out=listas.recorte(p,rows,'id',ORDERS,('nome','codigo','profissao','funcao','setor'),{k:same(k) for k in ('funcao','nivel','situacao','responsavel','lugar')})
    return dict(out,opcoes=dict(funcao=list(SPECIALTIES),nivel=LEVELS,situacao=list(STATES),responsavel=[dict(id=x,nome=named(project,x)) for x in dict.fromkeys(r['responsavel'] for r in rows) if x],lugar=[dict(id=k,nome=n['name']) for k,n in nodes.items() if k in set(where.values())]))


def options(c,org,project):
    """O que os campos de escolha oferecem. Só registros em uso. Chefia: só quem está ativo e acima do nível escolhido."""
    import editor47,gov116,model_profiles,profiles83,providers,rag81,saberes,skills
    where,nodes=places(c),sectors(c);P=profiles83.state(c,project)['profile'].values();e=providers.engine()
    parent=lambda n:nodes.get(str(n['parent'] or ''),{}).get('name','');import react136;have,tools=skills.records(c),library.tools(c)
    return dict(funcoes=[dict(id=k,nome=k,setor=v) for k,v in SPECIALTIES.items()],niveis=LEVELS,cores=COLORS,autonomias=AUTONOMY,acoes=[dict(id=a,nome=a[0].upper()+a[1:],risco=v[2]) for a,v in gov116.ACTIONS.items() if a!=gov116.LER],
        profissoes=[react136.sugere(c,p,have,tools) for p in profissoes.all_(c).values() if p['ativa']],pessoas=[dict(id=p,nome=named(project,p),funcao=j) for p,j in access.jobs(project).items() if j in access.SECTOR],
        chefes=[dict(id=r['id'],nome=r['label'],nivel=r['level'],lugar=where.get(r['id'],'')) for r in chiefs(c,org,project).values()],
        lugares=[dict(id=k,nome=n['name'],tipo=n['kind'],escritorio=parent(n)) for k,n in nodes.items() if not n['archived'] and n['kind']!='Unidade'],
        ferramentas=[dict(id=x['id'],nome=x['name'],sobre=x['about'],efeito=library.effect(x),funcoes=x['functions']) for x in library.tools(c).values() if x['tab']=='Ferramentas' and x['status']=='Publicado'],
        habilidades=[dict(id=x['id'],nome=x['name'],sobre=x['purpose'][:160]) for x in skills.records(c).values() if x['status']=='Ativa'],
        personas=[dict(id=x['id'],nome=x['name'],sobre=x.get('description','')[:160]) for x in P if x['type']=='Personalidade' and x['state']=='Ativo'],especialidades=[dict(id=x['id'],nome=x['name'],sobre=x.get('description','')[:160]) for x in P if x['type']=='Especialização' and x['state']=='Ativo'],
        bases=[dict(id=s['alias'],nome=s['name'],sobre=s['description'][:160],sensibilidade=rag81.secrecy(s)) for s in rag81.states(c,org,project).values() if s['active']],
        documentos=[dict(id=x['slug'],nome=x['title']) for x in readable(c).values()],
        motores=[dict(id='',nome='Automático',sobre=f"Usa o motor em funcionamento: {e['name']}.")]+[dict(id=k,nome=nome_modelo(c,m),sobre='Liberado para '+m['profile']) for k,m in modelos(c).items()],formatos=FORMATOS,
        repositorios=['fixtures/clientes'] if access.ambiente.trial() else [])
def modelos(c):
    """Modelos de texto liberados, que podem ser fixados num agente."""
    import connections,model_profiles
    R=connections.records(c);return {k:m for k,m in model_profiles.records(c).items() if not m['embeddings'] and m['profile'] not in connections.MIDIA and m['connection'] in R}
def nome_modelo(c,m):
    import connections
    r=connections.records(c)[m['connection']];return f"{m['model']} · {r['provider']} · {r['account']}"
def molde(s,pid):
    """A persona vista como papel, objetivo e história: é dela que o agente parte."""
    import profiles83
    if pid not in s['profile']:return dict(role='',goal='',backstory='')
    p,own=profiles83.effective(s,pid),s['profile'][pid];say=lambda v:'; '.join(v) if isinstance(v,list) else v or ''
    return dict(role=own['name'],goal=say(p.get('objective')),backstory='\n'.join(f'{n}: {say(p[k])}' for k,n in (('communication','Comunicação'),('methodology','Método'),('responsibilities','Responsabilidades'),('behaviors','Comportamento'),('quality','Qualidade')) if p.get(k)))
def diferenca(s,r):
    """O que o agente mudou em relação à persona de origem."""
    if r['persona'] not in s['profile']:return []
    M=molde(s,r['persona']);return [dict(campo=n,persona=M[k],agente=r[k],mudou=bool(r[k]) and r[k]!=M[k]) for k,n in (('role','Papel'),('goal','Objetivo'),('backstory','História'))]
def readable(c):
    """Documento publicado que todo agente da fábrica pode ler. O restrito só chega por base, com ligação aprovada."""
    import editor47
    return {k:x for k,x in editor47.published(c).items() if x.get('rag',{}).get('classification','Interno') in ('Público','Interno')}


FIELDS=dict(nome='name',cor='color',profissao='profession',funcao='function',nivel='level',apresentacao='intro',turno='shift',capacidade='capacity',prioridade='priority',superior='superior',responsavel='human',persona='persona',especialidades='specialties',
    habilidades='skill_ids',bases='bases',documentos='docs',ferramentas='tools',motor='engine',responsabilidades='duties',instrucoes='instructions',limites='limits',autonomia='autonomy',aprovacoes='approvals',repositorio='repo',papel='role',objetivo='goal',historia='backstory',delega='delegates',ajustes='settings')
NAMES={v:k for k,v in FIELDS.items()}
def record(c,org,project,key):
    import profiles83,skills,model_profiles
    pool=roster(c,org,project);r=pool.get(key);require(r,404,'Agente indisponível');where=placed(c,pool);nodes=sectors(c);node=where.get(key,'');n=nodes.get(node);busy=[j for j in work(c) if owner(j)==key];bosses=chiefs(c,org,project)
    seen=mark(r,node);s=profiles83.state(c,project);tied=s['assignment'].get(key,{});jobs=profissoes.all_(c);tools=library.tools(c);have=skills.records(c);docs=readable(c);engines=model_profiles.available(c);M=modelos(c)
    # Persona atribuída pela tela de origem, antes deste cadastro, continua valendo.
    r['persona']=r['persona'] or tied.get('principal','');r['specialties']=r['specialties'] or tied.get('specializations',[])
    def shown(x):
        """Os campos do cadastro com o nome de cada registro escolhido."""
        skill=lambda i:skills.serving(have,i) or have.get(i) or {}
        return dict({k:x[v] for k,v in FIELDS.items()},nomes=dict(profissao=jobs.get(x['profession'],{}).get('nome',''),persona=s['profile'].get(x['persona'],{}).get('name',''),especialidades=[s['profile'].get(i,{}).get('name','Fora de uso') for i in x['specialties']],
            habilidades=[dict(id=skill(i).get('id',i),nome=f"{skill(i).get('name','Fora de uso')}",versao=skill(i).get('version'),situacao=skill(i).get('status','')) for i in x['skill_ids']],documentos=[dict(id=i,nome=docs[i]['title'] if i in docs else 'Fora de uso') for i in x['docs']],
            ferramentas=[dict(id=i,nome=tools.get(i,{}).get('name','Fora de uso'),efeito=library.effect(tools[i]) if i in tools else '',situacao=tools.get(i,{}).get('status','')) for i in x['tools']],motor=nome_modelo(c,M[x['engine']]) if x['engine'] in M else engines.get(x['engine'],{}).get('name','') or 'Automático'))
    nxt=ahead(r);boss=pool.get(r['superior']) or bosses.get(r['superior']) or {}
    return dict(shown(r),origem_persona=diferenca(s,nxt),id=key,versao=seen,codigo=r['code'],rotulo=r['label'],numero=r['version'],responsavel_nome=named(project,r['human']),superior_nome=boss.get('label',''),
        lugar=node,setor=n['name'] if n else '',escritorio=nodes.get(str(n['parent'] or ''),{}).get('name','') if n else '',area=r['area'],situacao=r['status'],validado=r['validated'],exercicio=r['exercise'],servico=r['service'],git=r['git'],
        # O que o cadastro antigo dizia em texto livre. Continua visível até alguém trocar por registros.
        antes=dict(habilidades='' if r['skill_ids'] else r['skills'],documentos='' if r['docs'] else r['documents']),falta=lacks(c,project,nxt,node,pool,bosses),primeiro=first(pool,where,r,node),
        proxima=dict(numero=r['version']+1,muda=[NAMES[k] for k in r['next']['muda'] if k in NAMES],exercicio=r['next'].get('exercicio'),campos=shown(nxt)) if r['next'] else None,
        equipe=[dict(id=x['id'],nome=x['label'],situacao=x['status']) for x in pool.values() if x['superior']==key][:100],trabalhos=[dict(id=j['id'],codigo=j['code'],estado=j['state'],versao=started(j)) for j in busy][:100],
        substitutos=[dict(id=x['id'],nome=x['label']) for x in pool.values() if x['id']!=key and x['function']==r['function'] and x['level']==r['level'] and x['status']=='Ativo'])


def reach(c,org,project,key):
    """Acesso efetivo: o que ele alcança agora e o que a profissão ou a persona só sugerem."""
    import dependencias,kits57,rag81,skills,providers
    pool=roster(c,org,project);r=pool.get(key);require(r,404,'Agente indisponível');T=library.tools(c);p=profissoes.all_(c).get(r['profession'],{});tool=lambda i:dict(id=i,nome=T.get(i,{}).get('name','Fora de uso'),efeito=library.effect(T[i]) if i in T else '',situacao=T.get(i,{}).get('status',''))
    own=rag81.agents(c,org,project);live=[];asked=[]
    for s in rag81.states(c,org,project).values():
        links=[b for b in s.get('bindings',[]) if b.get('wide') and b['scope']=='Agente' and b['target']==key and not b.get('revoked')]
        if s['agent']==key or key in own and rag81.serves(s,key,own):live.append(dict(id=s['alias'],nome=s['name']))
        elif links:asked.append(dict(id=s['alias'],nome=s['name'],situacao='Espera aprovação de outra pessoa'))
        elif s['alias'] in ahead(r)['bases']:asked.append(dict(id=s['alias'],nome=s['name'],situacao='O pedido sai quando ele for ativado' if r['status'] not in LIVE else 'Peça a ligação na aba Conhecimento'))
    import motor
    k=kits57.effective(kits57.state(c,project),key,pool);e=motor.atende(c,project,None,r['function'],key)
    return dict(situacao=r['status'],trabalha=r['status']=='Ativo',ferramentas=[tool(i) for i in r['tools']],sugeridas=[tool(i) for i in p.get('ferramentas',[]) if i not in r['tools']],bases=live,pedidas=asked,kits=k['kit_names'],kit_ferramentas=k['tool_names'],autonomia=r['autonomy'],aprovacoes=r['approvals'],motor=dict(nome=e['name'],atende=e['apt'],motivo=e['reason']))


def chart(c,org,project,args):
    """Um nível do organograma por vez. Sem `pai`, quem não responde a outro agente que a pessoa possa ver."""
    require(set(args)<={'pai','pagina'} and type(args.get('pagina',1)) is int and args.get('pagina',1)>0,422,'Verifique os campos');pool={k:r for k,r in roster(c,org,project).items() if r['status']!='Inativo'};pai=str(args.get('pai') or '');require(not pai or pai in pool,404,'Agente indisponível')
    where,nodes,jobs=places(c),sectors(c),profissoes.all_(c);count={}
    for r in pool.values():count[r['superior']]=count.get(r['superior'],0)+1
    rows=sorted((r for r in pool.values() if (r['superior'] if r['superior'] in pool else '')==pai),key=lambda r:(-LEVELS.index(r['level']),listas.folded(r['name']),r['id']));n=args.get('pagina',1)
    return dict(total=len(rows),mais=len(rows)>n*50,itens=[dict(id=r['id'],nome=r['name'],codigo=r['code'],cor=r['color'],nivel=r['level'],profissao=jobs.get(r['profession'],{}).get('nome') or r['function'],setor=(nodes.get(where.get(r['id'])) or {}).get('name','Sem setor'),situacao=r['status'],responsavel=named(project,r['human']),abaixo=count.get(r['id'],0)) for r in rows[(n-1)*50:n*50]])


# ---------- Gravação ----------
def locate(c,org,r,node):
    require(c.execute("SELECT 1 FROM nodes WHERE id::text=%s AND NOT archived AND kind<>'Unidade'",(node,)).fetchone(),404,'Lugar indisponível nesta fábrica')
    c.execute('INSERT INTO agent_nodes(org,agent,node) VALUES(%s,%s,%s) ON CONFLICT(org,agent) DO UPDATE SET node=excluded.node',(org,r['id'],node))


def described(c,org,project,records,bosses,r,changed):
    """Confere só o que mudou: escolha que saiu de uso depois não trava a edição do resto."""
    import gov116,model_profiles,profiles83,rag81,skills
    bad={};pool={**records,**bosses};on=lambda k:k in changed;P=lambda t:{k for k,x in profiles83.state(c,project)['profile'].items() if x['type']==t and x['state']=='Ativo'};fresh_=lambda k:set(r[k])-set(changed[k] or [])
    if on('profession') and r['profession'] and not profissoes.all_(c).get(r['profession'],{}).get('ativa'):bad['profession']='Escolha uma profissão da lista'
    if on('function') and r['function'] and r['function'] not in SPECIALTIES:bad['function']='Escolha uma função da lista'
    if on('human') and r['human'] and r['human'] not in [p for p,j in access.jobs(project).items() if j in access.SECTOR]:bad['human']='Escolha uma pessoa ativa com função no processo'
    if (on('superior') or on('level')) and r['superior']:
        boss=pool.get(r['superior'])
        if not boss or boss['id']==r['id']:bad['superior']='Escolha a chefia da lista'
        elif not above(boss['level'],r['level']):bad['superior']='A chefia precisa ser de um nível acima'
        else:
            seen=set();x=boss
            while x and x['id'] not in seen:
                if x['id']==r['id']:bad['superior']='Esta escolha faria um agente responder a si mesmo';break
                seen.add(x['id']);x=pool.get(x['superior'])
    if on('level') and any(x['superior']==r['id'] and not above(r['level'],x['level']) for x in records.values()):bad['level']='Há agentes que respondem a ele e precisam de uma chefia de nível acima'
    if on('tools') and fresh_('tools'):
        T=library.tools(c)
        for t in fresh_('tools'):
            if T.get(t,{}).get('tab')!='Ferramentas':bad['tools']='Escolha ferramentas da lista'
            else:library.serves(T,t,r['function'])
    if on('skill_ids') and any(not skills.serving(skills.records(c),i) for i in fresh_('skill_ids')):bad['skill_ids']='Escolha habilidades em uso'
    if on('docs') and fresh_('docs')-set(readable(c)):bad['docs']='Escolha documentos publicados'
    if on('bases') and fresh_('bases')-set(rag81.states(c,org,project)):bad['bases']='Escolha bases da lista'
    if on('persona') and r['persona'] and r['persona'] not in P('Personalidade'):bad['persona']='Escolha uma persona da lista'
    if on('persona') and changed['persona'] and r['persona']:
        import escopos
        if (p:=escopos.value(c,org,project,r['id'],'persona')) and p['fixado'] and p['fixado']['nivel']!='Agente' and p['valor']!=r['persona']:bad['persona']='A persona está fixada em '+escopos.where(p['fixado'])+'. Use a mesma ou fale com quem a fixou'
    if on('persona') and not r['persona'] and r['served'] and changed['persona']:bad['persona']='Escolha outra persona: depois de ativo, ele não fica sem'
    if on('specialties') and fresh_('specialties')-P('Especialização'):bad['specialties']='Escolha especialidades da lista'
    if r['specialties'] and not r['persona'] and (on('specialties') or on('persona')):bad['persona']='Escolha a persona que recebe estas especialidades'
    if on('engine') and r['engine'] and r['engine'] not in {**model_profiles.available(c),**modelos(c)}:bad['engine']='Escolha um motor da lista'
    if on('approvals') and set(r['approvals'])-set(gov116.ACTIONS):bad['approvals']='Escolha ações da lista'
    for f in ('instructions','duties','intro','role','goal','backstory'):
        if on(f) and (m:=skills.UNSAFE.search(r[f])):bad[f]=f'Retire “{m.group(0)}”: instrução não pula aprovação nem leva código'
    if bad:listas.wrong(**bad)


def follow(c,r):
    """A profissão diz o tipo de execução. Cadastro antigo ou vindo da API diz só o tipo, e a profissão sai dele."""
    p=profissoes.all_(c).get(r['profession'])
    if p:r['function']=p['funcao']
    elif not r['profession']:r['profession']=profissoes.default(r['function'],r['level'])
    r['area']=SPECIALTIES.get(r['function'],'');r['tool']=(r['tools'] or [''])[0]
    if r['repo'] and not r['git']:r['git']=profile('','',Profile(**{k:r[k] for k in Profile.model_fields}),r['id'])['git']
    if not r['repo']:r['git']=None


def settle(c,org,project,actor,r,log):
    """Põe o cadastro conferido para trabalhar. Mudou o que ele faz: é outra versão."""
    import profiles83
    if r['next']:r.update(r['next']['muda'],next=None,version=r['version']+1);follow(c,r)
    elif r['served'] and r['served']!=material(r):r['version']+=1
    keep=r['service'] if r['status'] in LIVE else None
    activate(r)
    if keep:r['service']=keep
    r['served']=material(r)
    if r['persona']:
        s=profiles83.state(c,project);old=s['assignment'].get(r['id'],{})
        if (old.get('principal'),old.get('specializations'))!=(r['persona'],r['specialties']):profiles83.write(c,org,actor,project,'assignment',dict(id=r['id'],agent=r['id'],principal=r['persona'],specializations=r['specialties'],declared=old.get('declared',[])),log)


def ties(c,org,project,actor,r,log):
    """Pede as bases escolhidas que ainda não têm ligação. Outra pessoa aprova; a que não puder ser pedida volta na resposta."""
    import rag81,saberes
    from fastapi import HTTPException
    asked=0;left=[]
    for alias in r['bases']:
        s=rag81.states(c,org,project).get(alias)
        if not s or s['agent']==r['id'] or any(b.get('wide') and b['scope']=='Agente' and b['target']==r['id'] and not b.get('revoked') for b in s.get('bindings',[])):continue
        try:saberes.link(c,org,project,actor,s,dict(scope='Agente',target=r['id'],mode='Automático',strategy='Textual',reason='Escolhida no cadastro do agente '+r['code']),log);asked+=1
        except HTTPException:left.append(s['name'])
    return dict(pedidas=asked,sem_pedido=left)


def manage(c,org,project,actor,cmd,version,log):
    op,d=cmd.op,dict(cmd.args)
    if op=='lista':return listing(c,org,project,d)
    if op=='opcoes':return options(c,org,project)
    if op=='instrucao':
        import motor
        return motor.visivel(c,org,project,actor,str(d.get('id') or ''),d.get('proxima') is True)
    if op=='organograma':return chart(c,org,project,d)
    if op in ('ver','acesso'):
        require(set(d)=={'id'},422,'Escolha um agente');return (record if op=='ver' else reach)(c,org,project,str(d['id']))
    if op in ('profissoes','profissao','profissao-situacao'):return profissoes.manage(c,org,project,actor,op,d,log)
    records=roster(c,org,project);chave=str(d.pop('chave','') or '');seen=d.pop('versao','')
    before=listas.repetido(c,AREA,actor,chave)
    if before:return before
    jobs=work(c);where=placed(c,records)
    if op=='list':
        return dict(version=version,records=list(records.values()),people=[p for p,j in access.jobs(project).items() if j in access.SECTOR],levels=LEVELS,functions=list(SPECIALTIES),
            jobs=[dict(id=j['id'],code=j['code'],state=j['state'],agent=owner(j)) for j in jobs],
            places=places(c),lugares=[dict(id=str(n['id']),name=n['kind']+' · '+n['name']) for n in c.execute('SELECT id,name,kind FROM nodes WHERE NOT archived ORDER BY kind,name')],
            tools=[r for r in library.tools(c).values() if r['tab']=='Ferramentas' and r['status']=='Publicado'],
            audit=c.execute('SELECT seq,actor,action,created FROM admin_log WHERE area=%s ORDER BY seq DESC LIMIT 30',(AREA,)).fetchall())
    access.check(c,project,actor,'Gerenciar modelo')
    # Quem informa a versão do agente, ou a chave de um envio novo, não depende do que mudou no resto da fábrica.
    if seen:require(d.get('id') in records and mark(records[d['id']],where.get(d['id']))==seen,409,'Outra pessoa mudou este agente enquanto você editava')
    require(seen or (chave and op=='create') or cmd.expected==version,409,'Atualize o cadastro')
    bosses=chiefs(c,org,project);limited=access.confined(c);extra={}
    def written(r,given):
        """Campos recebidos, conferidos no formato, sobre o que já existe."""
        if given.get('tool') and 'tools' not in given:given=dict(given,tools=[given['tool']])
        try:spec=Profile.model_validate({**{k:r[k] for k in Profile.model_fields if k!='tool'},**given,'tool':''});spec=dump(spec)
        except ValidationError as e:listas.wrong(**{str(x['loc'][0]):HINTS.get(str(x['loc'][0]),'Confira este campo') for x in e.errors()})
        for k in ('tools','skill_ids','docs','bases','specialties','approvals'):spec[k]=list(dict.fromkeys(spec[k]))
        spec.pop('tool');out=dict(r,**spec)
        if 'function' in given and 'profession' not in given and given['function']!=r['function']:out['profession']=''
        follow(c,out);return out,{k:r[k] for k in (*spec,'function','profession') if out[k]!=r[k]}
    def approved(r):
        """Exercício feito agora sobre o cadastro como ele vai trabalhar."""
        new=ahead(r);proof=dict(exercise(c,project,new,where.get(r['id'],''),records,bosses),por=actor,versao=r['version']+1 if r['next'] else r['version'])
        if r['next']:r['next']=dict(r['next'],exercicio=proof)
        else:
            r.update(exercise=proof,validated=proof['aprovado'])
            if r['status'] in ('Rascunho','Em avaliação','Inativo'):r['status']='Em avaliação' if proof['aprovado'] else 'Rascunho' if r['status']!='Inativo' else 'Inativo'
        return proof
    def ready(r,proof):
        """Ativa só o que passou no exercício e continua completo: a pessoa responsável pode ter saído depois."""
        new=ahead(r);gone=lacks(c,project,new,where.get(r['id'],''),records,bosses);require(not gone,409,'Ainda não dá para ativar. '+' '.join(x['texto'] for x in gone))
        serves(c,new);failed=[x for x in (proof or {}).get('casos',[]) if not x['ok'] and not x['aviso']]
        require(not failed,409,'O exercício não passou. '+' '.join(x['nome']+': '+x['detalhe'] for x in failed));require(proof and proof['de']==material(new),409,'Faça o exercício deste cadastro antes de ativar')
        settle(c,org,project,actor,r,log);r['exercise']=proof
    if op in ('create','duplicar'):
        inside=c.execute('SELECT lab_nodes() n').fetchone()['n'] if limited else [];live=d.pop('ativar',False);key=fresh(records)
        if op=='duplicar':
            old=records.get(str(d.pop('id','')));require(old and not d,404,'Agente indisponível');node=where.get(old['id'],'')
            r=dict(profile(org,project,Profile(**{**{k:old[k] for k in Profile.model_fields},'repo':''}),key),copia=old['code'])
        else:
            node=str(d.pop('node','') or '');r,changed=written(profile(org,project,Profile(name='Agente novo'),key),dict(d,name=d.get('name','')));described(c,org,project,records,bosses,r,{k:[] if isinstance(r[k],list) else '' for k in Profile.model_fields if d.get(k)}|changed)
        # Quem cuida só de alguns lugares cadastra dentro do primeiro deles; quem cuida só de agentes escolhidos não cria outros.
        require(not limited or inside,403,'Seu alcance é de agentes escolhidos. Peça a um administrador para cadastrar outro')
        require(not limited or not node or node in inside,403,'Este lugar está fora do seu alcance')
        node=node or (inside[0] if inside else '')
        if node:locate(c,org,r,node);where[r['id']]=node
        if live:ready(r,approved(r))
    else:
        r=records.get(str(d.get('id','')));require(r,404,'Agente indisponível')
        if op=='edit':
            if r['status']=='Inativo':r['served']=r['served'] or material(r)
            node=d.pop('node',None);d.pop('id');new,changed=written(ahead(r),d);described(c,org,project,records,bosses,new,changed)
            if r['status'] in LIVE:
                # Em trabalho, o que muda o que ele faz espera a próxima versão. O resto vale já.
                now={k:new[k] for k in changed if k not in MATERIAL};later={k:new[k] for k in MATERIAL if new[k]!=r[k]};r.update(now)
                if later!=(r['next'] or {}).get('muda'):r['next']=dict(muda=later) if later else None
                gone=[x for x in lacks(c,project,r,where.get(r['id'],''),records,bosses) if x['campo']=='superior' and 'superior' in now or x['campo']=='responsavel' and 'human' in now]
                require(not gone,409,' '.join(x['texto'] for x in gone))
            else:
                r=new
                # O exercício vale para o conteúdo provado. Setor, chefia e responsável são conferidos de novo ao ativar.
                if not r['exercise'] or r['exercise']['de']!=material(r):r.update(validated=False,exercise=None,status='Rascunho' if r['status']=='Em avaliação' else r['status'])
            if node is not None and node!=where.get(r['id'],''):move(c,org,r,node,limited)
        elif op=='place':
            require(set(d)<={'id','node'},422);move(c,org,r,d.get('node') or '',limited)
        elif op=='descartar':
            require(r['next'],409,'Não há mudança esperando');r['next']=None
        elif op=='validate':
            require(r['next'] or r['status'] not in LIVE,409,'Este agente já está em trabalho e não tem mudança para conferir')
            proof=approved(r);extra=dict(aprovado=proof['aprovado'],casos=proof['casos'])
        elif op=='activate':
            # `conferir` faz o exercício e a ativação no mesmo passo.
            require(r['next'] or r['status']!='Ativo',409,'Este agente já está ativo')
            if r['status'] in ('Pausado','Encerrando') and not r['next'] and r['validated'] and not r['exercise']:r['exercise']=approved(r)
            ready(r,approved(r) if d.get('conferir') is True else (r['next'].get('exercicio') if r['next'] else r['exercise']))
        elif op=='disable' and r['status'] in ('Rascunho','Em avaliação'):r.update(status='Inativo',validated=False,exercise=None)
        else:
            require(op in ('pause','drain','transfer','disable') and r['status'] in LIVE,409,'Este agente não está em trabalho')
            pool=[x for x in records.values() if x['id']!=r['id'] and x['function']==r['function']
                  and x['level']==r['level'] and x['status']=='Ativo']
            require(pool,409,'Último responsável. Cadastre substituto.')
            owned=[j for j in jobs if owner(j)==r['id'] and not (op=='drain' and j['state']=='executando')]
            if owned or op=='transfer':
                dest=records.get(d.get('target'))
                require(dest in pool,409,'Selecione substituto habilitado')
                require(sum(owner(j)==dest['id'] for j in jobs)+len(owned)<=dest['capacity'],409,'Quem assume não tem capacidade para tantos trabalhos')
                for j in owned:
                    c.execute("""UPDATE jobs SET audit=audit||%s,slot=NULL,token=NULL,lease=NULL,
                        attempts=attempts-CASE WHEN state='executando' THEN 1 ELSE 0 END,
                        state=CASE WHEN state='executando' THEN 'fila' ELSE state END
                        WHERE id=%s AND state IN ('fila','executando','pausado','falhas')""",(Jsonb([ticket(dest,previous=r['id'])]),j['id']))
            r['status']={'pause':'Pausado','drain':'Encerrando','disable':'Inativo','transfer':r['status']}[op]
            if op=='disable':
                r.update(service=None,validated=False,exercise=None,next=None,served=r['served'] or material(r))
                if r['git']:
                    r['git']['reference']=None
    result=dict(id=r['id'],codigo=r['code'])
    log(c,org,actor,AREA,op,dict(item=stored(r),target=d.get('target') or d.get('node'),**(dict(values=dict(chave=chave),result=result) if chave else {})))
    if op in ('create','activate') and r['status']=='Ativo' and r['bases']:extra['bases']=ties(c,org,project,actor,r,log)
    return dict(result,**extra)


HINTS=dict(name='Use de 2 a 60 letras, números, espaço, ponto, hífen ou apóstrofo, começando por letra',capacity='Use de 1 a 100',priority='Use de 0 a 10',shift='Use até 100 caracteres',intro='Use até 200 caracteres',duties='Use até 1.000 caracteres',limits='Use até 1.000 caracteres',instructions='Use até 6.000 caracteres',
    level='Escolha um nível',autonomy='Escolha uma opção da lista',tools='Escolha até 20',skill_ids='Escolha até 20',docs='Escolha até 10',role='Use até 200 caracteres',goal='Use até 1.000 caracteres',backstory='Use até 3.000 caracteres',settings='Confira os ajustes: um valor está fora do que é aceito',bases='Escolha até 10',specialties='Escolha até 6',approvals='Escolha até 20')
def move(c,org,r,node,limited):
    if node:locate(c,org,r,node);return
    require(r['status'] not in LIVE,409,'Um agente em trabalho precisa de um setor');require(not limited,403,'Só quem cuida da fábrica inteira tira o agente de um setor')
    c.execute('DELETE FROM agent_nodes WHERE org=%s AND agent=%s',(org,r['id']))
