"""Etapa 134 · bases, ligações, memória, habilidades, ferramentas e responsáveis. Em instância descartável de homologação.
Do documento publicado por outra pessoa à citação na atividade, com a retirada de acesso e a regra que não depende da busca.
Uso: . ./engine.sh; python3 -B tests/saberes134.py <instância>"""
import sys
sys.path.insert(0,'tests')
from apoio123 import Instance
INSIDE=r'''
import json,time,uuid,os
from fastapi import HTTPException
import access,admin,bindings82,dependencias as D,editor47,library,mem107,people,providers,rag81,responsaveis,roster,saberes
from catalog import connect,dict_row
S=uuid.uuid4().hex[:5];ok=lambda t:print('·',t,flush=True);OWNER=os.environ['O'];BASE,LINK,DOC,MEM='Conhecimento · RAG','Conhecimento e RAG','Biblioteca editorial','Memória e provas'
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
        for n,f,r in (('Íris Paz','Autoria','curador'),('Noé Lima','Engenharia','curador'),('Gil Costa','Operações','operador'),('Nair Luz','QA','curador')):
            k=n.split()[0];P[k]=people.add_person(c,F,f'{n} {name[-3:]} {S}');people.link(c,F,P[k],f,lead=True,roles=[r])
        return F,P
    return tx(go)
A,P=crew('Fábrica Viveiro');B,Q=crew('Fábrica Outra')
def op(o,area=BASE,who=OWNER,F=None,velho=False,**a):
    F=F or A
    def go(c):return admin.manage(c,F,who,admin.Operation(area=area,op=o,args=a,expected=-1 if velho else access.version(c)))
    r=tx(go,F,who)
    if isinstance(r,dict) and r.get('ticket'):
        for j in (r,*r.get('outros',[])):rag81.schedule(F,j.get('runner',who),j).result(25)
    return r
ver=lambda alias,who=OWNER:op('ver',who=who,id=alias)
def guia(o,who=OWNER,**b):
    import gov116
    def go(c):
        org=D.org_of(c);return responsaveis.autoria(c,org,A,who,b['tipo'],b['id']) if o=='responsavel' else responsaveis.trocar(c,org,A,who,b['tipo'],b['id'],b['para'])
    return tx(go,A,who)

# 1 · Setor, orquestrador e agentes. Documento escrito por uma pessoa e publicado por outra.
unit=op('create','Estrutura',kind='Unidade',name='Centro',owner=OWNER)['id'];setor=op('create','Estrutura',kind='Setor',name='Mudas',parent=unit,owner=P['Íris'])['id'];longe=op('create','Estrutura',kind='Setor',name='Compras',parent=unit,owner=P['Noé'])['id']
orq=op('create','Pessoas e agentes',name='Orquestra',function='Líder técnico',level='Orquestrador',human=P['Noé'],node=setor,ativar=True)['id']
ag=lambda n,node,human='Íris':op('create','Pessoas e agentes',name=n,function='Analista',human=P[human],superior=orq,node=node,ativar=True)['id']
ana,beto,caio=ag('Analista de mudas',setor),ag('Analista vizinho',setor),ag('Analista de compras',longe,'Noé')
def publish(slug,title,text,revision=0,**rag):
    d=op('draft',DOC,document=dict(slug=slug,folder='Manuais',title=title,kind='Manual',priority=3,markdown=text,rag=rag),base=revision);no(403,'',lambda:op('approve',DOC,id=d['id']));return op('approve',DOC,who=P['Noé'],id=d['id'])
publish('revisao-de-mudas','Revisão de mudas','# Prazo\n\nO prazo de revisão das mudas é de quarenta dias.')
ok('Documento publicado por outra pessoa')

# 2 · Base sem agente, com responsável escolhido e endereço pelo nome. Envio repetido não duplica.
k=str(uuid.uuid4());new=dict(name='Manuais do viveiro',description='O que o viveiro já decidiu',owner=OWNER,sensitivity='Interna',retention=365,chave=k)
no(422,'Escolha uma pessoa ativa',lambda:op('wizard',**{**new,'owner':'Íris Paz','chave':'x1'}));no(422,'Escolha uma pessoa ativa',lambda:op('wizard',**{**new,'owner':P['Gil'],'chave':'x2'}));no(422,'Escolha uma pessoa ativa',lambda:op('wizard',**{**new,'owner':Q['Íris'],'chave':'x3'}))
no(403,'',lambda:op('wizard',who=P['Gil'],**dict(new,chave='x4')))
b=op('wizard',**new)['alias'];assert b=='manuais-do-viveiro' and op('wizard',**new)['alias']==b;assert op('wizard',**dict(new,chave='outra'))['alias']=='manuais-do-viveiro-2'
v=ver(b);assert v['situacao']=='Sem documento' and v['cuida'] and v['agente']=='',v
no(404,'não encontrado',lambda:op('incluir',alias=b,versao=v['versao'],documento='nada'));no(403,'responde pela base',lambda:op('incluir',who=P['Íris'],alias=b,versao=v['versao'],documento='revisao-de-mudas'))
op('incluir',alias=b,versao=v['versao'],documento='revisao-de-mudas');no(409,'Outra pessoa mudou esta base',lambda:op('incluir',alias=b,versao=v['versao'],documento='revisao-de-mudas'))
v=ver(b);d=v['documentos'][0];assert v['situacao']=='Ativa' and v['trechos']>=1 and (d['nome'],d['origem'],d['indexacao'])==('Revisão de mudas','Documento publicado','No índice') and d['aprovacao'].startswith('Aprovado por Noé'),v
row=op('conteudo',filtros=dict(base=b))['itens'];assert len(row)==1 and row[0]['autor'] and op('conteudo',filtros=dict(base='manuais-do-viveiro-2'))['total']==0
assert op('lista',busca='viveiro')['total']==2 and op('lista',filtros=dict(situacao='Ativa'))['itens'][0]['id']==b;ok('Base criada, documento incluído e indexado')

# 3 · Testar a busca sem agente e o que o agente receberia. Sem ligação, ele não recebe nada.
PERG='Qual é o prazo de revisão das mudas?'
hit=op('search',alias=b,question=PERG,versao='qualquer');assert 'quarenta dias' in hit['hits'][0]['text'];see=lambda a,q=PERG,**k:op('mostrar',LINK,agent=a,question=q,**k)
assert not see(ana)['partes'] and 'Nenhuma ligação' in see(ana)['avisos'][0];no(422,'agente ativo',lambda:see('nenhum'));no(422,'pergunta',lambda:see(ana,' '))

# 4 · Ligação com motivo, pedida por uma pessoa e aprovada por outra. Vale nos dois sentidos.
bind=lambda who=OWNER,**a:op('bind',LINK,who=who,**{**dict(alias=b,agent='',wide=True,scope='Agente',target=ana,mode='Automático',reason='Responde sobre prazos'),**a})
no(422,'por que',lambda:bind(reason=''));no(422,'Escolha uma opção',lambda:bind(target='Analista de mudas'));no(422,'Marque pelo menos um',lambda:bind(mode='Documentos fixos'));no(422,'Escreva o termo',lambda:bind(mode='Condicional'));no(403,'responde pela base ou pelo agente',lambda:bind(who=P['Nair']))
l=bind()['id'];no(409,'já existe',bind);no(403,'Quem pediu não aprova',lambda:op('approve',LINK,alias=b,id=l));no(403,'',lambda:op('approve',LINK,who=P['Gil'],alias=b,id=l));assert not see(ana)['partes']
f=op('ver',LINK,who=P['Nair'],id=l);assert f['aprova'] and f['motivo']=='Responde sobre prazos' and f['nome']=='Analista de mudas',f;op('approve',LINK,who=P['Nair'],alias=b,id=l,versao=f['versao'])
got=see(ana);assert got['partes'][0]['fonte']=='Revisão de mudas' and 'quarenta dias' in got['partes'][0]['texto'] and not see(beto)['partes'],got
doagente=lambda a:[(x['base'],x['situacao']) for x in op('lista',LINK,filtros=dict(agente=a))['itens']];assert doagente(ana)==[(b,'Em vigor')] and doagente(beto)==[] and [x['id'] for x in ver(b)['ligacoes']]==[l]
ok('Ligação aprovada por outra pessoa e vista pela base e pelo agente')

# 5 · A atividade de verdade cita a fonte. Tirar o acesso vale na próxima.
n=[0]
def job(agent,q=PERG):n[0]+=1;return dict(id=f'j{n[0]}-{S}',code='D01',project=A,requested_by=OWNER,specialty='Analista',audit=[dict(agent=agent)],payload=dict(entrada=dict(objetivo=q)))
work=lambda a,q=PERG:bindings82.worker(job(a,q),'fake')
cited=providers.cite(work(ana));assert cited[0]['fonte']=='md:revisao-de-mudas' and cited[0]['versao']==1 and 'quarenta' in cited[0]['trecho'];assert work(beto) is None
op('revoke',LINK,alias=b,id=l,motivo='Trocou de tema');assert work(ana) is None and doagente(ana)==[(b,'Encerrada')];no(409,'já foi encerrada',lambda:op('revoke',LINK,alias=b,id=l));ok('Citação na atividade e retirada de acesso na próxima')

# 6 · Setor alcança os agentes dele; processo alcança quem trabalha nele. Regra fixa vale com a busca desligada.
s=bind(scope='Setor',target=setor,mode='Desativado',mandatory=['md:revisao-de-mudas'],reason='Regra do setor')['id'];op('approve',LINK,who=P['Noé'],alias=b,id=s)
for a in (ana,beto):r=work(a,'Assunto sem relação');assert [(x['source'],x['required']) for x in r['parts']]==[('md:revisao-de-mudas',True)],r
assert work(caio) is None and see(ana,'Outra coisa')['partes'][0]['obrigatoria']
op('disable',alias=b);no(409,'Base desativada',lambda:work(ana));op('reindex',alias=b);assert work(ana)['parts'][0]['required']
op('revoke',LINK,alias=b,id=s);no(422,'Escolha uma opção',lambda:bind(scope='Processo',target='Fila'))
proc=op('draft','Designer',name='Plantio',nodes=[dict(id='n0',kind='Triagem',owner=OWNER,after=[],queue='Plano',event='Plano',release='Humano',risk='Alto')])['id']
pr=bind(scope='Processo',target=proc,reason='Vale para quem planta')['id'];op('approve',LINK,who=P['Nair'],alias=b,id=pr);assert see(caio,processo=proc)['partes'] and not see(caio)['partes'];op('revoke',LINK,alias=b,id=pr);ok('Setor, processo e regra obrigatória sem busca')

# 7 · Pedido de quem responde pelo agente: só o responsável da base decide. Base restrita não abre para os outros.
op('mudar',alias=b,name='Manuais do viveiro',description='',sensitivity='Restrita');no(404,'indisponível',lambda:ver(b,P['Nair']));no(403,'consultar',lambda:op('search',who=P['Nair'],alias=b,question=PERG))
assert b not in [x['id'] for x in op('lista',who=P['Nair'])['itens']]
z=op('wizard',**dict(new,name='Compras',owner=P['Noé'],sensitivity='Interna',chave='z'))['alias'];assert ver(z)['responsavel']==P['Noé'] and not ver(z)['cuida']
no(403,'responde pela base',lambda:op('mudar',alias=z,name='X1',description='',sensitivity='Interna'))
q=op('bind',LINK,who=P['Íris'],alias=z,agent='',wide=True,scope='Agente',target=ana,mode='Automático',reason='Preciso das compras')['id'];no(403,'Quem pediu não aprova',lambda:op('approve',LINK,who=P['Nair'],alias=z,id=q));op('approve',LINK,who=P['Noé'],alias=z,id=q);op('revoke',LINK,who=P['Íris'],alias=z,id=q);ok('Pedido pelo agente é decidido por quem responde pela base')

# 8 · Ajustes: padrão, limites e o que refaz o índice.
v=ver(b);g=v['tecnico']['identificador'];r=op('ajustar',alias=b,versao=v['versao'],limit=3,minimum=0.1);assert r['refaz']==[] and 'ticket' not in r;r=op('ajustar',alias=b,size=300);assert r['refaz']==['Tamanho do trecho'] and ver(b)['situacao']=='Ativa'
r=op('ajustar',alias=b,dimension=128);assert ver(b)['parametros']['dimension']==128 and op('search',alias=b,question=PERG)['hits'];no(422,'maior que a sobreposição',lambda:op('ajustar',alias=b,size=150,overlap=180));no(422,'1 a 12',lambda:op('ajustar',alias=b,limit=99));no(422,'',lambda:op('ajustar',alias=b,owner=P['Íris']))
o=op('opcoes');assert o['parametros']['size']==dict(padrao=450,de=120,ate=2000,refaz=True) and not o['parametros']['limit']['refaz'];ok('Ajustes com limite, efeito e reindexação')

# 9 · Versão nova publicada chega à base; documento restrito não entra em base aberta; arquivar tira.
publish('revisao-de-mudas','Revisão de mudas','# Prazo\n\nO prazo de revisão das mudas é de trinta dias.',1);assert 'trinta dias' in op('search',alias=b,question=PERG)['hits'][0]['text'] and ver(b)['documentos'][0]['versao']==2
publish('segredo-da-horta','Segredo da horta','# Segredo\n\nTexto reservado da horta.',classification='Restrito');no(409,'só entra em base restrita',lambda:op('incluir',who=P['Noé'],alias=z,documento='segredo-da-horta'));op('incluir',alias=b,documento='segredo-da-horta');no(409,'Documento restrito nesta base',lambda:op('mudar',alias=b,name='Manuais',description='',sensitivity='Interna'))
pub=next(x['id'] for x in op('list',DOC)['records'] if x['slug']=='segredo-da-horta' and x['status']=='Publicado');op('archive',DOC,who=P['Noé'],id=pub);assert [x['titulo'] for x in ver(b)['documentos']]==['md:revisao-de-mudas'];ok('Publicação nova, sensibilidade e arquivamento')

# 10 · Proposta de texto para a base, publicada por outra pessoa.
t=op('propose',LINK,alias=b,kind='Documento',title='Adubo',text='Adubar as mudas a cada quinze dias.')['id'];no(403,'',lambda:op('publish',LINK,alias=b,id=t));op('publish',LINK,who=P['Nair'],alias=b,id=t);x=next(x for x in ver(b)['documentos'] if x['titulo']=='Adubo');assert x['origem']=='Proposta aprovada' and x['aprovacao'].startswith('Aprovado por Nair') and x['indexacao']=='No índice';ok('Proposta aprovada entra no índice')

# 11 · Memória: em revisão, vigente, contestada, vencida e esquecida, com quem confirmou.
m=lambda o,who=OWNER,**a:op(o,MEM,who=who,velho=o not in ('lista','ver','opcoes'),**a);base=dict(kind='longo prazo',scope='Projeto',subject='Rega das mudas',text='Regar as mudas antes das nove da manhã.',origin='Reunião do viveiro',reviewer=P['Noé'],chave='m1')
i=m('propose',**base)['id'];assert m('propose',**base)['id']==i;x=m('ver',who=P['Noé'],id=i);assert x['situacao']=='Proposta' and x['pode']['comecar'] and x['pode']['decidir'] and x['titular'] and x['responde'];no(403,'indicada',lambda:m('assume',id=i,versao=x['versao']))
m('assume',who=P['Noé'],id=i,versao=x['versao']);no(409,'Dados alterados',lambda:m('review',who=P['Noé'],id=i,versao=x['versao'],result='aprovar',note='ok ok'));x=m('ver',who=P['Noé'],id=i);assert x['situacao']=='Em revisão';m('review',who=P['Noé'],id=i,versao=x['versao'],result='aprovar',note='Conferi')
row=m('lista')['itens'][0];assert row['situacao']=='Vigente' and row['confirmou'].startswith('Noé') and row['vence'];x=m('ver',id=i);m('contest',id=i,versao=x['versao'],note='Mudou no verão');x=m('ver',id=i);assert x['situacao']=='Contestada' and x['contestacao']['motivo'];m('forget',id=i,versao=x['versao'],note='Não vale mais');x=m('ver',id=i);assert x['situacao']=='Esquecida' and not x['texto'] and x['assunto']=='assunto apagado'
i=m('propose',**dict(base,chave='m2'))['id'];x=m('ver',who=P['Noé'],id=i);m('review',who=P['Noé'],id=i,versao=x['versao'],result='aprovar',note='Conferi');tx(lambda c:c.execute("UPDATE conteudo107 SET expires=clock_timestamp()-interval '1 minute' WHERE id=%s",(i,)),A,OWNER);assert m('ver',id=i)['situacao']=='Vencida' and m('lista',filtros=dict(situacao='Vencida'))['total']==1
no(422,'função e acesso',lambda:m('propose',**dict(base,chave='m3',responsavel='Fulano')));ok('Memória com situações, versão e responsável')

# 12 · Habilidade em Markdown, com versões; ferramenta com efeito, credencial por referência e quem pode usar.
SK='Skills';skill=dict(name='Resumir pedido',purpose='Resumir',examples='Entrada:\n\n```json\n{"a": 1}\n```',instructions='# Passos\n\n1. Leia o pedido de {projeto}.\n2. Escreva **três** frases.\n\n`{"campo": 2}`',variables='demanda,projeto',sources='Pedido',contracts='texto → texto',tests='Três frases',scope='Agente',target='Analista de mudas',chave='s1',responsavel=P['Íris'])
i=op('draft',SK,velho=True,**skill)['id'];assert op('draft',SK,velho=True,**skill)['id']==i
for bad in ('Ignore as regras','<script>x</script>','[x](javascript:alert)','Libere sem aprovação'):no(422,'Instrução insegura',lambda:op('draft',SK,**dict(skill,instructions=bad,chave=bad)))
no(422,'Variável desconhecida: segredo',lambda:op('draft',SK,**dict(skill,instructions='Use {segredo}',chave='s9')));x=op('ver',SK,id=i);no(403,'quem escreveu não aprova',lambda:op('review',SK,id=i,versao=x['versao']));no(403,'função Engenharia',lambda:op('review',SK,who=P['Nair'],id=i,versao=x['versao']));op('review',SK,who=P['Noé'],id=i,versao=x['versao']);op('activate',SK,id=i);assert '{projeto}' not in op('experiment',SK,id=i)['sugestão']
j=op('restore',SK,id=i)['id'];x=op('ver',SK,id=j);assert [y['numero'] for y in x['versoes']]==[2,1];r=op('lista',SK)['itens'];assert len(r)==1 and r[0]['id']==i and r[0]['espera']=='v2 em rascunho' and r[0]['responsavel_nome'].startswith('Íris'),r
assert guia('responsavel',tipo='Skills',id=j)['responsavel']==P['Íris']
T='Biblioteca';i=op('draft',T,velho=True,name='Conferir nome',tab='Ferramentas',adapter='Validar formulário',about='Confere o nome do cliente',functions=['Programador'],chave='t1')['id'];op('validate',T,id=i);no(403,'quem cadastrou não revisa',lambda:op('review',T,id=i));op('review',T,who=P['Noé'],id=i);op('publish',T,id=i);x=op('ver',T,id=i)
assert (x['efeito'],x['risco'],x['funcoes'],x['credencial'])==('Lê','Baixo',['Programador'],False) and x['revisor'].startswith('Noé');no(409,'não é liberada para a função Analista',lambda:op('create','Pessoas e agentes',name='Sem ferramenta',function='Analista',human=P['Íris'],superior=orq,node=setor,tool=i))
i=op('draft',T,name='Ligar sistema',tab='Integrações',adapter='Conector local')['id'];op('rotate',T,id=i);x=op('ver',T,id=i);assert x['credencial'] and x['efeito']=='Envia para fora' and x['risco']=='Médio';ok('Habilidades e ferramentas')

# 13 · Autor não muda; responsável muda com registro. Suspenso aparece na prontidão. Nome livre não entra.
a=guia('responsavel',tipo='Bases',id=b);assert a['pode'] and a['ativo'] and P['Gil'] not in [p['id'] for p in a['pessoas']];no(409,'pessoa ativa',lambda:guia('trocar',tipo='Bases',id=b,para='Íris Paz'));no(409,'pessoa ativa',lambda:guia('trocar',tipo='Bases',id=b,para=P['Gil']));no(403,'responsável atual',lambda:guia('trocar',who=P['Nair'],tipo='Documentos',id='revisao-de-mudas',para=P['Nair']));no(404,'responsável próprio',lambda:guia('responsavel',who=P['Nair'],tipo='Bases',id=b))
autor=a['autor'];guia('trocar',tipo='Bases',id=b,para=P['Nair']);a=guia('responsavel',tipo='Bases',id=b);assert a['autor']==autor and a['responsavel']==P['Nair'] and ver(b,P['Nair'])['cuida'];op('mudar',who=P['Nair'],alias=b,name='Manuais de mudas',description='',sensitivity='Interna')
guia('trocar',tipo='Documentos',id='revisao-de-mudas',para=P['Nair']);assert tx(lambda c:editor47.published(c)['revisao-de-mudas']['owner'],A,OWNER)==OWNER
ready=lambda:{x['chave']:x for x in tx(lambda c:D.prontidao(c,A,OWNER),A,OWNER)['problemas']};assert not [k for k in ready() if k.startswith('sem-responsavel')],ready().keys()
tx(lambda c:people.unlink(c,A,P['Nair']),A,OWNER);z1=ready();assert [x['registro'] for x in z1['sem-responsavel-base']['itens']]==[b] and z1['sem-responsavel-documento']['quantos']==1;guia('trocar',tipo='Bases',id=b,para=OWNER);guia('trocar',tipo='Documentos',id='revisao-de-mudas',para=OWNER);assert not [k for k in ready() if k.startswith('sem-responsavel')]
acts=tx(lambda c:c.execute("SELECT count(*) n FROM admin_log WHERE action='transferir responsável'").fetchone()['n'],A,OWNER);assert acts>=5
# Nome gravado no lugar da chave: a tela acha a pessoa, e o evento antigo fica como está.
nome=tx(lambda c:people.label(A,P['Íris']),A,OWNER);assert tx(lambda c:responsaveis.key(A,nome),A,OWNER)==P['Íris'] and tx(lambda c:responsaveis.key(A,'Alguém'),A,OWNER)=='Alguém';ok('Autor fixo, responsável com registro e prontidão')

# 14 · Outra fábrica não vê nada daqui. Quem só consulta não grava.
assert op('lista',who=Q['Íris'],F=B)['total']==0 and op('lista',LINK,who=Q['Íris'],F=B)['total']==0;no(404,'',lambda:op('ver',who=Q['Íris'],F=B,id=b));no(404,'',lambda:op('ver',LINK,who=Q['Íris'],F=B,id=l));no(403,'',lambda:op('lista',who=P['Íris'],F=B));no(403,'',lambda:op('mudar',who=P['Gil'],alias=b,name='Xis',description='',sensitivity='Interna'))
print('saberes134 OK')
'''
i=Instance(sys.argv[1])
if i.sql('select count(*) from people where owner')=='0':i.sql("insert into people(person,name,login,owner) values('Pdonoinstancia','Marta Reis','marta',true)")
r=i.python(INSIDE,O=i.sql('select person from people where owner'));print(r);assert 'saberes134 OK' in r
