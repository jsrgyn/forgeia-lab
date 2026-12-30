"""Etapa 130 · mapa de dependências, avisos, prontidão com falhas plantadas, afetados e modelos. Em instância descartável de homologação.
Uma fábrica completa é a base; cada falha é plantada em uma transação desfeita em seguida.
Uso: . ./engine.sh; python3 -B tests/dependencias130.py <instância>"""
import sys
sys.path.insert(0,'tests')
from apoio123 import Instance
INSIDE=r'''
import json,time,uuid
from contextlib import contextmanager
from fastapi import HTTPException
import access,admin,people,roster,designer,structure,dependencias as D
from catalog import connect,dict_row
S=uuid.uuid4().hex[:5];ok=lambda t:print('·',t,flush=True)
import os;OWNER=os.environ['O']
def tx(fn,p=None,w=None,keep=True):
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        if p:people.enter(c,p,w)
        r=fn(c)
        if p:assert c.execute('SELECT lab_person() p').fetchone()['p']==w,'a transação terminou em nome de outra pessoa'
        if not keep:db.rollback()
        return r
def crew(c):
    F=people.create_factory(c,OWNER,'Fábrica do Mapa '+S,'Pedidos','Produto');P={'Produto':OWNER}
    for n,f in (('Íris Paz','Autoria'),('Noé Lima','Engenharia'),('Nair Luz','QA'),('Gil Costa','Operações'),('Zeca Rio',None)):
        P[f or 'livre']=people.add_person(c,F,n+' '+S)
        people.link(c,F,P[f or 'livre'],f,lead=bool(f),roles=['operador'] if f in ('Autoria',None) else ['curador'])
    return F,P
F,P=tx(crew)
def op(c,who,area,op_,**a):return admin.manage(c,F,who,admin.Operation(area=area,op=op_,args=a,expected=access.version(c)))
def no(code,part,fn):
    try:fn()
    except HTTPException as e:assert e.status_code==code and part in str(e.detail),(e.status_code,e.detail);return e.detail
    raise AssertionError('não recusou: '+part)
now=lambda c:{x['chave']:[i['nome'] for i in x['itens']] for x in D.prontidao(c,F,OWNER)['problemas']}
steps=lambda c:{s['chave']:s['situacao'] for s in D.roteiro(c,F,OWNER)['passos']}

# 1 · Fábrica nova: cada cadastro diz o que falta, e a gravação é recusada com a mesma frase.
def fresh(c):
    text=lambda k:' '.join(x['texto'] for x in D.faltas(c,F,k))
    want=dict(escritorio=[],setor=[],regras=[],ferramenta=[],orquestrador=[],base=[],agente=['orquestrador'],processo=['agente'],demanda=['processo'],equipe=['agente'],trabalho=['equipe'])
    for k,v in want.items():assert [x['item'] for x in D.faltas(c,F,k)]==v,(k,D.faltas(c,F,k))
    for area,name,k in (('Pessoas e agentes','create','agente'),('Designer','draft','processo'),('Designer','simulate','processo')):
        assert no(409,'Para ',lambda:op(c,OWNER,area,name))==text(k),k
    assert set(D.MAPA)==set(want) and all(i in D.ITENS for _,_,n in D.MAPA.values() for i,_ in n)
tx(fresh,F,OWNER);ok('Onze cadastros no mapa, faltas certas na fábrica nova')

# 2 · Regras, equipe, base e processo pelas rotas de sempre.
import catalog
def write(who,**a):
    def go(c):
        people.enter(c,F,P[who]);catalog.scope(c,F,P[who]);return catalog.run(c,F,P[who],catalog.Action(**a))
    return tx(go)
TEXT=dict(global_='Responder em português',sistema='Registrar quem decidiu',modulo='Conferir antes de enviar',metamodelo='pedido',fisico='item.id → pedido.id',codigo='Validar antes de gravar')
docs={k.strip('_'):write('Produto',op='start',first=k.strip('_'),lines=v)['id'] for k,v in TEXT.items()}
for k,d in docs.items():
    if k!='codigo':write('QA',op='approve',id=d,text='Conferido')
def team(c):
    place=c.execute("SELECT id FROM nodes WHERE kind='Setor' ORDER BY name LIMIT 1").fetchone()['id']
    a=lambda **k:op(c,OWNER,'Pessoas e agentes','create',shift='Integral',capacity=5,priority=1,skills='Análise',tool='',limits='Sem implantação',documents='DNA',repo='',node=str(place),ativar=True,**k)['id']
    boss=a(name='Orquestrador '+S,function='Líder técnico',level='Orquestrador',human=P['Engenharia'],superior='')
    one=a(name='Analista '+S,function='Analista',level='Executor',human=P['Autoria'],superior=boss)
    base=op(c,OWNER,'Designer','draft',name='Processo '+S,nodes=[dict(id='n1',kind='Triagem',owner=P['Autoria'],queue='Triagem')])['id']
    return place,boss,one,base
place,boss,one,proc=tx(team,F,OWNER)
def rest(c):
    d=next(x for x in designer.rows(c,F).values() if x['id']==proc)
    op(c,OWNER,'Designer','simulate',id=proc,name=d['name'],nodes=d['nodes'])
    op(c,OWNER,'Designer','publish',id=proc);op(c,OWNER,'Designer','activate',id=proc)
tx(rest,F,OWNER)
got=tx(now,F,OWNER);assert set(got)=={'regras','motor'} and len(got['regras'])==1 and got['motor']==['Líder técnico'],got
# Quem cuida de um setor só vê o mesmo andamento: o que existe fora do alcance não é pendência.
def perto(c):
    all_=steps(c);access.confine(c,dict(nodes=[str(place)],agents=[]));assert access.confined(c) and steps(c)==all_ and access.confined(c),(steps(c),all_);assert not any(S in s['detalhe'] or any(ch.isdigit() for ch in s['detalhe']) for s in D.roteiro(c,F,OWNER)['passos'])
tx(perto,F,OWNER,keep=False)
write('QA',op='approve',id=docs['codigo'],text='Conferido');assert set(tx(now,F,OWNER))=={'motor'};ok('Fábrica completa: só o motor que não atende uma função')

# 3 · Uma falha de cada vez: a prontidão mostra essa e nenhuma a mais.
def plant(fn,want,gone=(),deep=None):
    def go(c):
        before=set(now(c));fn(c);after=now(c);assert set(after)==(before-set(gone))|{want},(want,after)
        if deep:assert deep(after[want]),after[want]
    tx(go,F,OWNER,keep=False)
off=lambda c,who:(c.execute("UPDATE people SET status='Inativo' WHERE person=%s",(who,)),people.refresh(c,F))   # a equipe é lida na entrada
# A tela não deixa parar o último sem substituto; o evento entra direto para simular um cadastro que chegou assim.
def halt(c,i):r=roster.roster(c,D.org_of(c),F)[i];admin.log(c,D.org_of(c),OWNER,'Pessoas e agentes','pause',dict(item=dict(r,status='Pausado'),target=''))
plant(lambda c:(off(c,P['livre']),c.execute('UPDATE nodes SET owner_name=%s WHERE id=%s',(P['livre'],place))),'setor-sem-responsavel',deep=lambda x:len(x)==1)
plant(lambda c:c.execute("UPDATE nodes SET archived=true WHERE kind='Setor'"),'sem-setor')
plant(lambda c:halt(c,one),'sem-agente')
plant(lambda c:halt(c,boss),'agente-sem-orquestrador',gone=['motor'],deep=lambda x:x==['Analista '+S])
plant(lambda c:off(c,P['QA']),'funcao-sem-pessoa',deep=lambda x:x==['QA'])
plant(lambda c:op(c,OWNER,'Conhecimento · RAG','wizard',alias='vazia-'+S,name='Base vazia'),'base-sem-documento',deep=lambda x:x==['Base vazia'])
plant(lambda c:op(c,OWNER,'Designer','archive',id=proc),'sem-processo')
def quits(c):
    # Quem responde pelo agente e decide a etapa sai: são três problemas de verdade.
    before=set(now(c));off(c,P['Autoria']);assert set(now(c))-before=={'agente-sem-responsavel','processo-sem-pessoa','funcao-sem-pessoa'},now(c)
tx(quits,F,OWNER,keep=False);tx(lambda c:no(409,'Último responsável',lambda:op(c,OWNER,'Pessoas e agentes','pause',id=one,target='')),F,OWNER,keep=False);ok('Prontidão: nove falhas plantadas, cada uma apontada e nenhuma a mais')

# 4 · Inativo e fora do alcance têm frases próprias.
def states(c):
    c.execute("UPDATE nodes SET archived=true WHERE kind='Setor'");x=D.faltas(c,F,'orquestrador')[0];assert x['situacao']=='inativo' and 'Existe um setor inativo' in x['texto'],x
    assert no(409,'Existe um setor inativo',lambda:op(c,OWNER,'Pessoas e agentes','create',level='Orquestrador'))==x['texto']
    c.execute("UPDATE nodes SET archived=true");assert D.faltas(c,F,'setor')[0]['item']=='escritorio';assert no(409,'Existe um escritório inativo',lambda:op(c,OWNER,'Estrutura','create',kind='Setor'))==D.faltas(c,F,'setor')[0]['texto']
tx(states,F,OWNER,keep=False)
def people_off(c):
    for f in ('Autoria','Engenharia','QA','Operações'):off(c,P[f])
    x=D.faltas(c,F,'regras');assert [i['item'] for i in x]==['revisor'] and x[0]['situacao']=='inativo',x
tx(people_off,F,OWNER,keep=False);ok('Inativo, inexistente e recusa da API com a mesma frase')

# 5 · Quem não pode criar vê quem pode e avisa, uma vez por dia. Quem recebe lê e marca.
def ask(c):
    assert not D.pode(c,F,P['livre'],'orquestrador');who=D.quem(c,F,'orquestrador',P['livre']);assert any(x['id']==OWNER for x in who),who
    assert D.avisar(c,F,P['livre'],'orquestrador',OWNER,'agente')['nome'].startswith('Marta');no(409,'já avisou',lambda:D.avisar(c,F,P['livre'],'orquestrador',OWNER,'agente'))
    no(422,'Item',lambda:D.avisar(c,F,P['livre'],'setor',OWNER,'demanda'));no(403,'não pode criar',lambda:D.avisar(c,F,OWNER,'orquestrador',P['livre'],'agente'))
tx(ask,F,P['livre'])
def read(c):
    a=D.avisos(c,F,OWNER)['avisos'];assert len(a)==1 and 'precisa de um orquestrador ativo para cadastrar um agente' in a[0]['texto'],a
    D.lido(c,F,OWNER,a[0]['id']);assert not D.avisos(c,F,OWNER)['avisos'];no(404,'',lambda:D.lido(c,F,OWNER,a[0]['id']))
tx(read,F,OWNER);assert not tx(lambda c:D.avisos(c,F,P['livre'])['avisos'],F,P['livre']);ok('Aviso interno: um por dia, lido só por quem recebeu')

# 6 · O que depende de cada item, sem gravar nada, e a volta a pendente.
def deps(c):
    n=c.execute('SELECT count(*) n FROM admin_log').fetchone()['n']
    a=D.afetados(c,F,OWNER,'agente',boss);assert a['passos']==['Cadastrar o orquestrador do setor','Cadastrar agentes','Montar o processo'] and a['grupos'][0]['itens']==['Analista '+S],a
    assert D.afetados(c,F,OWNER,'processo',proc)['passos']==['Montar o processo'];l=D.afetados(c,F,OWNER,'lugar',str(place));assert l['passos']==[] and any(g['nome']=='Agentes que trabalham aqui' and g['quantos']==2 for g in l['grupos']),l
    assert c.execute('SELECT count(*) n FROM admin_log').fetchone()['n']==n;no(404,'',lambda:D.afetados(c,F,OWNER,'agente','nada'))
    s=steps(c);assert s['demanda']=='pendente' and s['processo']=='feito',s;halt(c,boss);s=steps(c);assert s['orquestrador']=='pendente' and s['agentes']==s['processo']==s['demanda']=='aguarda',s
tx(deps,F,OWNER,keep=False);ok('Afetados e passos que voltam a pendente')

# 7 · Modelo pronto: prévia igual ao que nasce, tudo rascunho, sem pessoa nova, repetível e com permissão.
def model(c):
    count=lambda:c.execute('SELECT count(*) n FROM people').fetchone()['n'];n=count();v=D.modelo(c,F,'agencia');new=[a['nome'] for a in v['agentes'] if not a['existe']];r=D.aplicar(c,F,OWNER,'agencia')['criados']
    assert r==dict(setores=3,agentes=4,processo=1) and len(new)==4 and count()==n,r;mine=[a for a in roster.roster(c,D.org_of(c),F).values() if a['name'] in new];assert len(mine)==4 and all(a['status']=='Rascunho' and a['human']==OWNER for a in mine),[(a['name'],a['status']) for a in mine]
    assert D.aplicar(c,F,OWNER,'agencia')['criados']==dict(setores=0,agentes=0,processo=0)
tx(model,F,OWNER);no(403,'permissão',lambda:tx(lambda c:D.aplicar(c,F,P['livre'],'software'),F,P['livre']));ok('Modelo cria só rascunhos, uma vez, e pede permissão')
# 8 · Outra fábrica não enxerga nada desta.
def other(c):
    G=people.create_factory(c,OWNER,'Fábrica Vizinha '+S,'Pedidos','Produto');people.enter(c,G,OWNER);r=D.Retrato(c,D.org_of(c),G);assert not r.agentes and not [p for p in r.processos if p['name'].endswith(S)] and len(r.ativas())==1
    # Entrada automática não passa pelo mapa: incidente não se perde por falta de processo.
    assert D.faltas(c,G,'demanda')
tx(other);ok('Isolamento entre fábricas')
print('dependencias130 OK')
'''
i=Instance(sys.argv[1])
if i.sql('select count(*) from people where owner')=='0':i.sql("insert into people(person,name,login,owner) values('Pdonoinstancia','Marta Reis','marta',true)")
r=i.python(INSIDE,O=i.sql('select person from people where owner'));print(r);assert 'dependencias130 OK' in r
