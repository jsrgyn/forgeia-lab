"""Etapa 82: contexto autorizado chega à chamada de cada agente.
Dois agentes, mesma pergunta, evidência sanitizada do que foi anexado. Negação, revogação, falha de RAG,
regra obrigatória fixada, orquestrador, etapa, proposta com aprovação independente e isolamento de Boreal.
Roda no contêiner da API (simulação)."""
import uuid
import admin,backlog,bindings82,rag81
from catalog import connect,dict_row,digest
from fastapi import HTTPException
assert rag81.ENV=='simulation'
tag=uuid.uuid4().hex[:6]
Q='Qual o prazo de revisão das mudas?'


def call(area,op='list',actor='Ana',project='Aurora',**args):
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        view=admin.manage(c,project,actor,admin.Operation(area=area))
        if op=='list':return view
        r=admin.manage(c,project,actor,admin.Operation(area=area,op=op,args=args,expected=view['version']))
    if 'ticket' in r:rag81.schedule(project,actor,r).result(25)
    return r


def refused(status,fn,text=''):
    try:fn()
    except HTTPException as e:
        assert e.status_code==status and text in str(e.detail),(e.status_code,e.detail)
        return e.detail
    raise AssertionError('esperava recusa '+text)


def ctx(c):
    backlog.context(c,'Aurora','Ana')
    return c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id']


rag=lambda op='list',**a:call(rag81.AREA,op,**a)
link=lambda op='list',**a:call(bindings82.AREA,op,**a)
def cleanup():
    for b in link()['bases']:
        if not b['alias'].startswith('v82-'):continue
        for x in b['bindings']:
            if x['approved'] and not x.get('revoked'):link('revoke',actor='Davi',alias=b['alias'],id=x['id'])
        if b['active']:rag('disable',alias=b['alias'])


cleanup()
pool=rag()['agents']
rui=next(k for k,v in pool.items() if v=='Rui agente')
teo=next(k for k,v in pool.items() if v=='Téo agente')
# Ligação deixada por roteiro de tela interrompido também conta para o agente.
for agent in (rui,teo):
    for x in link('lista',filtros=dict(agente=agent,situacao='Em vigor'))['itens']:link('revoke',actor='Davi',alias=x['base'],id=x['id'])
bases={}
for name,agent in (('rui',rui),('teo',teo)):
    alias=f'v82-{name}-{tag}'
    rag('wizard',alias=alias,name='Viveiro '+name,agent=agent,dimension=256)
    bases[agent]=alias
    assert next(x for x in rag()['configs'] if x['alias']==alias)['active']
A,T=bases[rui],bases[teo]
rag('ingest',alias=A,title='Regra de irrigação',body='# Regra\nNunca irrigar mudas após as 18h.',category='Regras',format='md',rights=True,license='Própria')
rag('ingest',alias=A,title='Adubação',body='# Adubo\nAdubar mudas a cada quinze dias.',category='Manuais',format='md',rights=True,license='Própria')
rag('reindex',alias=A)


def bind(alias,agent,**a):
    a=dict(dict(scope='Agente',mode='Automático',priority=10,budget=1800,strategy='Híbrida'),**a)
    b=link('bind',alias=alias,agent=agent,**a)['id']
    refused(403,lambda:link('approve',alias=alias,id=b),'')  # autora não aprova
    link('approve',actor='Davi',alias=alias,id=b)
    return b


def invoke(agent,activity,**extra):
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        org=ctx(c)
        return bindings82.invoke(c,org,'Aurora','Ana',agent,Q,activity,extra)


def resolved(agent,activity,**extra):
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        org=ctx(c)
        return bindings82.resolve(c,org,'Aurora','Ana',agent,Q,activity,extra)


# Sem vínculo aprovado nenhum contexto chega à chamada.
assert invoke(rui,'sem-'+tag) is None
# Vínculos: Rui recebe regra obrigatória fixada e busca automática. Téo recebe negação explícita.
br=bind(A,rui,mandatory=['Regra de irrigação'])
bt=bind(T,teo,deny=True)
pr=invoke(rui,'a1-'+tag)
pt=invoke(teo,'a1-'+tag)
r=resolved(rui,'a1-'+tag)
sources=[x['source'] for x in r['parts']]
assert 'Regra de irrigação' in sources and 'Mudas' in sources,sources
assert any('quarenta dias' in x['text'] for x in r['parts']) and r['parts'][0]['required']
assert pr['input']!=pt['input'] and pr['refs'] and not pt['refs'] and 'Acesso negado' in pt['warnings']
assert all(len(x['source'])==64 for x in pr['refs'])  # fonte só por impressão digital no registro
print('Rui',len(pr['refs']),'fontes',pr['bytes'],'bytes · Téo',len(pt['refs']),'fontes',pt['warnings'])
# Negação superior prevalece sobre vínculo inferior permissivo.
bind(T,teo,scope='Agente',priority=50,mode='Automático')
assert not invoke(teo,'a2-'+tag)['refs']
# Regra obrigatória não depende de similaridade nem da busca: provedor indisponível mantém a regra.
rag('provider',alias=A)
pf=resolved(rui,'falha-'+tag)
assert [x['source'] for x in pf['parts']]==['Regra de irrigação'] and 'Recuperação indisponível' in pf['receipt']['warnings']
rag('provider',alias=A)
rag('reindex',alias=A)
# Repetir a mesma atividade com o mesmo contexto é idempotente.
assert invoke(rui,'a1-'+tag)['signature']==pr['signature']
# Worker da fila: mesma resolução antes da chamada; provedor não local pede esclarecimento.
job=dict(id='w82-'+tag,code='D82',project='Aurora',requested_by='Ana',specialty='Analista',
         audit=[dict(agent=rui)],payload=dict(entrada=dict(objetivo=Q)))
wk=bindings82.worker(job,'fake')
assert wk['parts'][0]['source']=='Regra de irrigação' and wk['receipt']['agent']==rui
job['id']='w82b-'+tag
refused(409,lambda:bindings82.worker(job,'local'),'Provedor sem autorização')
print('Worker',len(wk['parts']),'trechos, provedor não local recusado')
# Orquestrador: negação no escopo do orquestrador de Marketing impede a regra obrigatória só nele.
bo=bind(A,rui,scope='Orquestrador',target='Orquestrador de Marketing',deny=True)
refused(409,lambda:resolved(rui,'o1-'+tag,orchestrator='Orquestrador de Marketing'),'Fonte obrigatória negada')
po=resolved(rui,'o2-'+tag,orchestrator='Orquestrador de Produto')
assert po['parts'][0]['source']=='Regra de irrigação'
# Etapa: documentos fixos substituem a busca apenas na etapa vinculada, sem depender de similaridade.
be=bind(A,rui,scope='Etapa',target='Produto',mode='Documentos fixos',optional=['Adubação'])
pe=[x['source'] for x in resolved(rui,'e1-'+tag,stage='Produto')['parts']]
px=[x['source'] for x in resolved(rui,'e2-'+tag,stage='QA')['parts']]
assert pe==['Regra de irrigação','Adubação'] and 'Mudas' in px,(pe,px)
# Regra obrigatória alterada bloqueia até nova aprovação.
rag('ingest',alias=A,title='Regra de irrigação',body='# Regra\nIrrigar mudas somente pela manhã.',category='Regras',format='md',rights=True,license='Própria')
rag('reindex',alias=A)
refused(409,lambda:invoke(rui,'a3-'+tag),'Regra alterada')
# Atividade já executada não aceita contexto diferente do registrado.
refused(409,lambda:invoke(rui,'a1-'+tag),'Regra alterada')
# Revogação: a atividade anterior pede esclarecimento, novas atividades ficam sem contexto.
link('revoke',actor='Davi',alias=A,id=br)
link('revoke',actor='Davi',alias=A,id=bo)
link('revoke',actor='Davi',alias=A,id=be)
refused(409,lambda:invoke(rui,'a1-'+tag),'Vínculo revogado')
assert invoke(rui,'a4-'+tag) is None
# Provedor externo não recebe conteúdo da base local.
bind(A,rui,mode='Obrigatório')
with connect() as db:
    c=db.cursor(row_factory=dict_row)
    org=ctx(c)
    refused(409,lambda:bindings82.resolve(c,org,'Aurora','Ana',rui,Q,'ext-'+tag,{},'local'),'Provedor sem autorização')
# Proposta de conhecimento depende de permissão do vínculo e de outra pessoa para publicar.
refused(403,lambda:link('propose',alias=A,kind='Regra',title='Sugestão',text='Cobrir mudas no inverno.'))
bind(A,rui,suggest=True,priority=70)
pid=link('propose',alias=A,kind='Regra',title='Inverno',text='Cobrir mudas no inverno.')['id']
refused(403,lambda:link('publish',alias=A,id=pid))
link('publish',actor='Davi',alias=A,id=pid)
assert 'Inverno' in next(x for x in link()['bases'] if x['alias']==A)['documents']
# Isolamento: Boreal não enxerga as bases nem os vínculos de Aurora; Carla não pode vincular.
assert not [x for x in link(actor='Bia',project='Boreal')['bases'] if x['alias'] in (A,T)]
refused(403,lambda:link('bind',actor='Carla',alias=A,agent=rui,scope='Agente'))
with connect() as db:
    c=db.cursor(row_factory=dict_row)
    ctx(c)
    rows=c.execute("SELECT info FROM admin_log WHERE area=%s AND action='call' AND info->>'agent' IN (%s,%s)",
                   (bindings82.AREA,rui,teo)).fetchall()
    dump=str([x['info'] for x in rows])
    assert rows and 'quarenta' not in dump and 'irrigar' not in dump.lower()  # sem conteúdo no log
cleanup()
print(A,T,'contexto por agente, negação, falha, regra fixada, orquestrador, revogação, proposta e isolamento OK')
