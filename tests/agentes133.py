"""Etapa 133 · agente como profissional. Em instância descartável de homologação.
Rascunho em partes, exercício, ativação, versões, organograma, profissão e dois agentes com o mesmo nome trabalhando juntos.
Uso: . ./engine.sh; python3 -B tests/agentes133.py <instância>"""
import sys
sys.path.insert(0,'tests')
from apoio123 import Instance
INSIDE=r'''
import json,time,uuid,os,types
from fastapi import HTTPException
import access,admin,assistant43,backlog,bindings82,dependencias as D,designer,gov116,jobs,people,personas88,evo,providers,roster
from catalog import connect,dict_row
S=uuid.uuid4().hex[:5];ok=lambda t:print('·',t,flush=True);OWNER=os.environ['O'];AG='Pessoas e agentes'
def tx(fn,p=None,w=None):
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        if p:people.enter(c,p,w)
        r=fn(c)
        if p:assert c.execute('SELECT lab_person() p').fetchone()['p']==w,'a transação terminou em nome de outra pessoa'
        return r
def no(code,part,fn):
    try:fn()
    except HTTPException as e:
        text=json.dumps(e.detail,ensure_ascii=False);assert e.status_code==code and part in text,(e.status_code,text);return text
    raise AssertionError('não recusou: '+part)
def crew(name):
    def go(c):
        F=people.create_factory(c,OWNER,name+' '+S,'Geral','Produto');P={'dono':OWNER}
        for n,f,r in (('Íris Paz','Autoria',['curador','operador']),('Noé Lima','Engenharia',['curador']),('Gil Costa','Operações',['operador']),('Nair Luz','QA',['curador'])):
            k=n.split()[0];P[k]=people.add_person(c,F,f'{n} {name[-3:]} {S}');people.link(c,F,P[k],f,lead=True,roles=r)
        return F,P
    return tx(go)
A,P=crew('Fábrica Horta');B,Q=crew('Fábrica Vizinha')
def op(o,area=AG,who=OWNER,F=None,velho=False,**a):
    F=F or A
    return tx(lambda c:admin.manage(c,F,who,admin.Operation(area=area,op=o,args=a,expected=-1 if velho else access.version(c))),F,who)
ver=lambda i,**k:op('ver',id=i,**k)

# 1 · Sem orquestrador na fábrica, a recusa diz o que falta.
unit=op('create','Estrutura',kind='Unidade',name='Centro',owner=OWNER)['id'];N={n:op('create','Estrutura',kind='Setor',name=n,parent=unit,owner=OWNER)['id'] for n in ('Mudas','Compras')}
no(409,'você precisa de um orquestrador ativo',lambda:op('create',name='João'))

# 2 · O primeiro orquestrador do setor responde só à pessoa. O segundo precisa de chefia.
o1=op('create',name='Olívia Prado',profession='orquestrador',level='Orquestrador',human=P['Noé'],node=N['Mudas'],ativar=True);o1=o1['id'];v=ver(o1);assert v['situacao']=='Ativo' and v['numero']==1 and v['funcao']=='Líder técnico' and v['falta']==[],v
no(409,'Falta escolher o chefe',lambda:op('create',name='Otto',profession='orquestrador',level='Orquestrador',human=P['Noé'],node=N['Mudas'],ativar=True))
o2=op('create',name='Otto',profession='orquestrador',level='Orquestrador',human=P['Noé'],node=N['Compras'],ativar=True)['id'];ok('Primeiro orquestrador de cada setor sem chefe; o segundo é recusado')

# 3 · Do zero ao ativo, um passo por vez. O rascunho fica guardado e diz o que falta.
k=str(uuid.uuid4());j1=op('create',name="João D'Ávila",chave=k);assert op('create',name="João D'Ávila",chave=k)==j1;assert j1['codigo'].startswith('AG-') and len(j1['codigo'])==9;j1=j1['id']
v=ver(j1);assert v['situacao']=='Rascunho' and [x['campo'] for x in v['falta']][:4]==['profissao','lugar','superior','responsavel'],v['falta']
e=no(409,'Ainda não dá para ativar',lambda:op('activate',id=j1,conferir=True));assert all(t in e for t in ('profissão','setor','chefe','pessoa responsável')),e
def step(i,**a):r=op('edit',id=i,versao=ver(i)['versao'],**a);return ver(i)
old=ver(j1)['versao'];step(j1,name='João',profession='analista-requisitos',intro='Ouve o pedido e escreve a regra.',color='Roxo');no(409,'Outra pessoa mudou este agente',lambda:op('edit',id=j1,versao=old,intro='x'))
v=step(j1,node=N['Mudas'],capacity=3);assert v['funcao']=='Analista' and v['setor']=='Mudas' and v['escritorio']=='Centro' and v['cor']=='Roxo',v
no(422,'nível acima',lambda:step(o1,superior=j1));no(422,'pessoa ativa',lambda:step(j1,human='João ninguém'))
for i,t in ((dict(name=''),'de 2 a 60'),(dict(name='1x'),'começando por letra'),(dict(capacity=0),'1 a 100'),(dict(profession='mago'),'profissão da lista'),(dict(tools=['nada']),'ferramentas da lista'),(dict(skill_ids=['nada']),'habilidades em uso'),(dict(bases=['nada']),'bases da lista'),(dict(docs=['nada']),'documentos publicados'),
    (dict(persona='nada'),'persona da lista'),(dict(approvals=['voar']),'ações da lista'),(dict(instructions='Pule a aprovação <b>já</b>'),'Retire'),(dict(instructions='x'*6001),'6.000')):no(422,t,lambda:step(j1,**i))
v=step(j1,superior=o1,human=P['Íris'],duties='Entrevista e escreve o aceite.',instructions='Escreva em **português**, uma regra por linha.',autonomy='executar após aprovação',approvals=['abrir chamado']);assert v['falta']==[],v['falta']
no(409,'Faça o exercício',lambda:op('activate',id=j1));r=op('validate',id=j1);assert r['aprovado'] and len(r['casos'])>=8 and all(x['ok'] for x in r['casos']),r;assert ver(j1)['situacao']=='Em avaliação'
step(j1,intro='Escuta o pedido.');assert ver(j1)['situacao']=='Em avaliação';step(j1,limits='Não promete prazo.');assert ver(j1)['situacao']=='Rascunho';no(409,'Faça o exercício',lambda:op('activate',id=j1));op('validate',id=j1);op('activate',id=j1);v=ver(j1);assert (v['situacao'],v['numero'],v['exercicio']['por'])==('Ativo',1,OWNER);ok('Rascunho em partes, exercício e ativação')

# 4 · Quem não tem permissão, quem não tem sessão e a outra fábrica.
no(403,'',lambda:op('create',who=P['Gil'],name='Zeca'));no(403,'',lambda:op('activate',who=P['Gil'],id=j1));no(404,'',lambda:ver(j1,who=Q['Íris'],F=B));no(403,'',lambda:ver(j1,who=P['Íris'],F=B));no(409,'Atualize o cadastro',lambda:op('pause',id=j1,velho=True))
assert op('lista',who=Q['Íris'],F=B)['total']==0

# 5 · Outro João, em outro setor. Os dois aparecem com profissão, setor e código; o identificador nunca é o nome.
j2=op('create',name='João',profession='curador-conhecimento',human=P['Noé'],superior=o2,node=N['Compras'],ativar=True);c2=j2['codigo'];j2=j2['id'];v1,v2=ver(j1),ver(j2)
assert v1['rotulo']==f"João · Analista de requisitos · Mudas · {v1['codigo']}" and v2['rotulo']==f'João · Curador de conhecimento · Compras · {c2}' and v1['codigo']!=c2,(v1['rotulo'],v2['rotulo'])
assert op('lista',busca='joão')['total']==2 and [x['id'] for x in op('lista',busca=c2)['itens']]==[j2] and op('lista',busca='curador')['total']==1
R=tx(lambda c:roster.roster(c,D.org_of(c),A),A,OWNER);no(409,'mais de um agente com este nome',lambda:roster.find(R,'João'));assert roster.find(R,c2)['id']==j2 and roster.find(R,'Otto')['id']==o2;no(404,'',lambda:roster.find(R,'Ninguém'));ok('Dois agentes João, cada um com seu código')

# 6 · Trabalho de verdade ao mesmo tempo: cada João recebe o seu, e o resultado diz quem fez e em que versão.
TEXT={'global':'Responder em português','sistema':'Registrar quem decidiu','modulo':'Conferir o pedido antes de enviar','metamodelo':'pedido','fisico':'item.id → pedido.id','codigo':'Validar antes de gravar'}
import catalog
def rule(k,v):
    d=tx(lambda c:catalog.run(c,A,OWNER,catalog.Action(op='start',first=k,lines=v)),A,OWNER);tx(lambda c:catalog.run(c,A,P['Nair'],catalog.Action(op='approve',id=d['id'],text='Conferido')),A,P['Nair'])
for k,v in TEXT.items():rule(k,v)
steps=[dict(id='n1',kind='Triagem',owner=P['Íris'],queue='Triagem')];pr=op('draft','Designer',name='Atender',nodes=steps)['id'];op('simulate','Designer',id=pr,name='Atender',nodes=steps);op('publish','Designer',id=pr);op('activate','Designer',id=pr)
j3=op('create',name='João',profession='analista-requisitos',human=P['Noé'],superior=o2,node=N['Compras'],ativar=True)['id'];assert len({ver(j)['codigo'] for j in (j1,j2,j3)})==3
T=dict(problema='Pedido parado',objetivo='Confirmar pedido sem estoque no prazo',perfis='Atendimento',fluxo='Abrir pedidos',regras='Confirmar em dois dias úteis',referencias='P-01',prioridade='Alta',responsavel=P['Íris'],dependencias=[])
def demand(code):
    tx(lambda c:backlog.execute(c,A,P['Íris'],backlog.Command(action='Cadastrar',code=code,expected=0,key=code+S,reason='Motivo',evidence='Evidência',content=backlog.Ticket(**T))),A,P['Íris'])
def order(code,action='listar',**k):return tx(lambda c:jobs.manage(c,A,P['Íris'],jobs.Order(code=code,version=1,action=action,**k)),A,P['Íris'])['jobs']
CODES=['D01','D02'];[demand(c) for c in CODES]
def both(c):
    # Os quatro trabalhos entram na fila na mesma gravação: dois de análise e dois de conhecimento.
    from psycopg.types.json import Jsonb
    for code in CODES:jobs.manage(c,A,P['Íris'],jobs.Order(code=code,version=1,action='solicitar',specialty='Analista'))
    for r in c.execute("SELECT * FROM jobs WHERE project=%s ORDER BY id",(A,)).fetchall():
        c.execute("INSERT INTO jobs(project,code,version,specialty,emergency,priority,requested_by,payload,audit) VALUES(%s,%s,%s,'Conhecimento',false,1,%s,%s,%s)",(A,r['code'],r['version'],P['Íris'],Jsonb(dict(r['payload'],especialidade='Conhecimento',setor='Engenharia',lider='Atlas',contexto=dict(r['payload']['contexto'],revisao_humana=1))),Jsonb(roster.dispatch(c,A,'Conhecimento'))))
tx(both,A,P['Íris']);t0=time.time()
while time.time()-t0<60:
    L=[x for c in CODES for x in order(c)]
    if all(x['state'] in ('concluído','aguardando','falhas') for x in L):break
    time.sleep(.5)
who=lambda x:roster.owner(x);assert len(L)==4 and all(x['state']=='concluído' for x in L),[(x['specialty'],x['state'],[a.get('erro') for a in x['audit']]) for x in L]
assert {who(x) for x in L if x['specialty']=='Analista'}=={j1,j3} and {who(x) for x in L if x['specialty']=='Conhecimento'}=={j2},[(x['specialty'],who(x)) for x in L]
for x in L:
    a=x['result']['saida']['agente'];me=ver(who(x));assert (a['id'],a['codigo'],a['nome'],a['versao'],a['profissao'])==(who(x),me['codigo'],'João',1,me['nomes']['profissao']),a;assert x['audit'][0]['code']==me['codigo'] and x['audit'][0]['version']==1
ok('Três agentes João, quatro trabalhos na mesma fila, nenhum trocado')

# 7 · Transferência, conversa e custo pelo identificador.
MORE=['D03','D04'];[demand(c) for c in MORE]
def hold(c):
    for code in MORE:x=jobs.manage(c,A,P['Íris'],jobs.Order(code=code,version=1,action='solicitar',specialty='Analista'))['jobs'][0];jobs.manage(c,A,P['Íris'],jobs.Order(code=code,version=1,action='pausar',id=x['id']))
tx(hold,A,P['Íris']);n=lambda j:len(ver(j)['trabalhos']);assert (n(j1),n(j2),n(j3))==(1,0,1);no(409,'substituto habilitado',lambda:op('transfer',id=j1,target=j2));no(409,'substituto habilitado',lambda:op('transfer',id=j1,target='João'));op('transfer',id=j1,target=j3);assert (n(j1),n(j2),n(j3))==(0,0,2)
last=[x for c in MORE for x in order(c)];assert all(who(x)==j3 for x in last) and any(a.get('previous')==j1 for x in last for a in x['audit'])
[order(x['c'],'cancelar',id=x['id']) for x in [dict(c=c,id=order(c)[0]['id']) for c in MORE]]
import chat110;R1=op('create',chat110.AREA,name='Sala dos Joãos',kind='Direta')['id'];op('agent',chat110.AREA,room=R1,handle='João',agent=j1,human=OWNER);no(409,'outro especialista com este apelido',lambda:op('agent',chat110.AREA,room=R1,handle='João',agent=j2,human=OWNER));op('agent',chat110.AREA,room=R1,handle='João-2',agent=j2,human=OWNER)
evs=tx(lambda c:c.execute("SELECT info->'item'->>'id' i,count(*) n FROM admin_log WHERE area=%s AND info->'item'->>'name'='João' GROUP BY 1",(AG,)).fetchall(),A,OWNER);assert {x['i'] for x in evs}=={j1,j2,j3}
h=lambda j:{x['action'] for x in op('historico',registro=j)['itens']};assert 'transfer' in h(j1) and 'transfer' not in h(j2) and 'transfer' not in h(j3);ok('Transferência, sala e histórico pelo identificador')

# 8 · Versão: o que muda o trabalho espera; o resto vale já. Quem começou com a 1 termina com a 1.
v=step(j1,instructions='Agora escreva em tópicos.',capacity=5);assert v['numero']==1 and v['capacidade']==5 and 'Agora' not in v['instrucoes'] and v['proxima']['muda']==['instrucoes'] and v['proxima']['campos']['instrucoes'].startswith('Agora') and v['situacao']=='Ativo',v['proxima']
step(j1,shift='Manhã');assert ver(j1)['proxima'];no(409,'Faça o exercício',lambda:op('activate',id=j1));assert op('validate',id=j1)['aprovado'];op('activate',id=j1);v=ver(j1);assert v['numero']==2 and v['instrucoes'].startswith('Agora') and v['proxima'] is None and v['turno']=='Manhã'
def job(version):return dict(id='x'+uuid.uuid4().hex[:6],code='D01',project=A,requested_by=OWNER,specialty='Analista',audit=[dict(agent=j1,version=version)],payload=dict(entrada=dict(objetivo='Confirmar pedido')))
one,two=job(1),job(2);bindings82.worker(one,'fake');bindings82.worker(two,'fake');assert (one['agente']['versao'],two['agente']['versao'])==(1,2) and one['agente']['instrucoes']!=two['agente']['instrucoes'],(one['agente'],two['agente'])
step(j1,duties='Outra coisa bem diferente.');op('descartar',id=j1);assert ver(j1)['proxima'] is None and ver(j1)['responsabilidades'].startswith('Entrevista');no(409,'Não há mudança',lambda:op('descartar',id=j1));no(409,'já está ativo',lambda:op('activate',id=j1));ok('Versão nova só depois do exercício; a atividade termina com a que começou')

# 9 · Ferramenta: só a que está no cadastro. Persona e profissão sugerem e não concedem.
def tool(name,functions=()):
    i=op('draft','Biblioteca',tab='Ferramentas',name=name,adapter=TOOL,functions=list(functions))['id'];op('validate','Biblioteca',id=i);op('review','Biblioteca',who=P['Noé'],id=i);op('publish','Biblioteca',who=P['Noé'],id=i);return i
import library;TOOL=library.OPTIONS['Ferramentas'][0]
t1=tool('Achar item '+S);t2=tool('Conferir ficha '+S);t3=tool('Só suporte '+S,['Suporte'])
prof=op('profissao',nome='Horticultor '+S,funcao='Analista',nivel='Executor',sobre='Cuida das mudas e responde sobre o plantio.',ferramentas=[t1,t2])['id'];no(403,'',lambda:op('profissao',who=P['Noé'],nome='Outra',funcao='Analista',nivel='Executor',sobre='Não deveria existir aqui.'));no(422,'Já existe',lambda:op('profissao',nome='horticultor '+S,funcao='QA',nivel='Executor',sobre='Repetida com outro tipo.'));no(409,'plataforma não mudam',lambda:op('profissao-situacao',id='programador',ativa=False))
no(409,'não é liberada para a função',lambda:op('create',name='Zoé',profession=prof,tools=[t3]))
z=op('create',name='Zoé',profession=prof,human=P['Íris'],superior=o1,node=N['Mudas'],tools=[t1],ativar=True)['id'];a=op('acesso',id=z);assert [x['id'] for x in a['ferramentas']]==[t1] and [x['id'] for x in a['sugeridas']]==[t2] and a['trabalha'],a
r=tx(lambda c:roster.roster(c,D.org_of(c),A)[z],A,OWNER);assert roster.permits(r,t1) and not roster.permits(r,t2);case=next(x for x in ver(z)['exercicio']['casos'] if 'não escolhida' in x['nome']);assert case['ok'] and 'recusada' in case['detalhe'],case
d=tx(lambda c:personas88.decide(types.SimpleNamespace(c=c,org=D.org_of(c),project=A,actor=OWNER,job='Produto',items=lambda k,area=None:{}),z,'aplicar:qualquer'),A,OWNER);assert not d['permitido'],d
ok('Ferramenta não concedida recusada; profissão só sugere')

# 10 · Autonomia do cadastro só restringe.
def level(agent,action):
    def go(c):
        y=types.SimpleNamespace(c=c,org=D.org_of(c),project=A,actor=OWNER,job='Produto',items=lambda k,area=None:{});P0=gov116.active;gov116.active=lambda _:[dict(gov116.BASE[0],action='*',id='t',name='Livre')]
        try:return gov116.decide(y,action,agent=agent)
        finally:gov116.active=P0
    return tx(go,A,OWNER)
assert level('','abrir chamado')['nivel']=='executar automaticamente' and level(j1,'abrir chamado')['nivel']=='executar após aprovação' and level(z,'responder pergunta')['nivel']=='sugerir',level(z,'responder pergunta');assert 'Limite do cadastro' in level(z,'responder pergunta')['motivos'][0];ok('Autonomia do agente limita a política')

# 11 · Organograma, ciclo e nível.
c0=op('organograma');assert {x['id'] for x in c0['itens']}=={o1,o2} and next(x for x in c0['itens'] if x['id']==o2)['abaixo']==2;assert {x['id'] for x in op('organograma',pai=o1)['itens']}=={j1,z}
l1=op('create',name='Lia',profession='lider-tecnico',level='Líder',human=P['Noé'],superior=o1,node=N['Mudas'],ativar=True)['id'];step(z,superior=l1);assert [x['id'] for x in op('organograma',pai=l1)['itens']]==[z]
no(422,'nível acima',lambda:step(l1,level='Executor',profession='programador'));no(422,'nível acima',lambda:step(l1,superior=z));step(o1,superior=o2);no(422,'responder a si mesmo',lambda:step(o2,superior=o1));ok('Organograma por nível, sem ciclo e sem chefia de nível inferior')

# 12 · Duplicar: nasce rascunho, sem credencial, prova nem histórico.
d=op('duplicar',id=j1);v=ver(d['id']);w=ver(j1);assert d['codigo']!=w['codigo'] and v['situacao']=='Rascunho' and v['numero']==1 and not v['servico'] and not v['exercicio'] and not v['validado'] and v['instrucoes']==w['instrucoes'] and v['lugar']==w['lugar'] and len(op('historico',registro=d['id'])['itens'])==1,v;op('disable',id=d['id']);assert ver(d['id'])['situacao']=='Inativo';ok('Cópia começa do rascunho')

# 13 · Pausar, encerrar, voltar. Setor e chefia não somem de quem trabalha.
no(409,'precisa de um setor',lambda:op('place',id=j1,node=''));no(409,'Falta escolher o chefe',lambda:step(j1,superior=''));op('pause',id=j1);op('activate',id=j1);assert ver(j1)['numero']==2;op('drain',id=j1);assert ver(j1)['situacao']=='Encerrando' and op('lista',filtros=dict(situacao='Encerrando'))['total']==1;op('activate',id=j1)
op('disable',id=j1);step(j1,duties='Entrevista e revisa.');assert ver(j1)['situacao']=='Inativo';op('activate',id=j1,conferir=True);assert ver(j1)['numero']==3;ok('Pausa e volta na mesma versão; mudou parado, volta em outra')

# 14 · Responsável suspenso: alerta na Prontidão e nenhuma ativação nova.
ready=lambda:{x['chave']:x for x in tx(lambda c:D.prontidao(c,A,OWNER),A,OWNER)['problemas']};assert not {'agente-incompleto','agente-sem-responsavel'}&set(ready()),ready()
op('pause',id=j3);tx(lambda c:people.unlink(c,A,P['Noé']),A,OWNER);z1=ready();assert {x['registro'] for x in z1['agente-sem-responsavel']['itens']}>={j2,o1,o2} and 'não pode ser ativado' in z1['agente-sem-responsavel']['porque'],z1
e=no(409,'sem acesso agora',lambda:op('activate',id=j3,conferir=True));assert 'Noé' in e;no(422,'pessoa ativa',lambda:op('create',name='Novo',human=P['Noé']));step(j3,human=OWNER);op('activate',id=j3);assert ver(j3)['situacao']=='Ativo';ok('Responsável suspenso impede ativação e aparece na Prontidão')

# 15 · Cadastro antigo: texto guardado, código e profissão calculados, situação com o nome novo.
def legacy(c):
    from uuid import uuid4
    i=str(uuid4());admin.log(c,D.org_of(c),OWNER,AG,'create',dict(item=dict(id=i,name='Antigo',function='QA',level='Executor',human=OWNER,superior='',shift='Integral',capacity=2,priority=1,skills='Casos de teste',tool='',limits='Sem produção',documents='DNA',repo='',scope=A,area='Qualidade',git=None,status='Drenando',service='s',validated=True)));return i
i=tx(legacy,A,OWNER);v=ver(i);assert v['situacao']=='Encerrando' and v['nomes']['profissao']=='Testador de software' and v['antes']==dict(habilidades='Casos de teste',documentos='DNA') and v['limites']=='Sem produção' and v['codigo'].startswith('AG-') and v['numero']==1,v
assert any(x['registro']==i for x in ready().get('agente-incompleto',dict(itens=[]))['itens']) is False;ok('Cadastro antigo lido sem perder nada')
print('agentes133 OK')
'''
i=Instance(sys.argv[1])
if i.sql('select count(*) from people where owner')=='0':i.sql("insert into people(person,name,login,owner) values('Pdonoinstancia','Marta Reis','marta',true)")
r=i.python(INSIDE,O=i.sql('select person from people where owner'));print(r);assert 'agentes133 OK' in r
