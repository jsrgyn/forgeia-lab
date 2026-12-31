"""Etapa 137 · atividades. Em instância descartável de homologação.
Equivalência, contagem contra as fontes, cada decisão por quem pode e por quem não pode, alcance por chamada direta, corrida, repetição, lote, dúvida, planos, delegação, prazo, avisos, afastamento e 5.000 atividades.
As 4.000 demandas do fim entram direto no banco: depois deste teste a instância não atualiza mais, remova-a.
Uso: . ./engine.sh; python3 -B tests/atividades137.py <instância>"""
import sys
sys.path.insert(0,'tests')
from apoio123 import Instance
INSIDE=r'''
import json,time,uuid,os,urllib.request,urllib.error
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timedelta,timezone
from psycopg.types.json import Jsonb
import access,admin,atividades as T,ausencias,backlog,catalog,delegation,dependencias as D,jobs,orch58,people,perfis,roster,sessao
from catalog import connect,dict_row
S=uuid.uuid4().hex[:5];ok=lambda t:print('·',t,flush=True);OWNER=os.environ['O'];AG='Pessoas e agentes'
def tx(fn,p=None,w=None):
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        if p:people.enter(c,p,w)
        return fn(c)
def crew(c):
    F=people.create_factory(c,OWNER,'Fábrica Pomar '+S,'Geral','Produto');P={'dono':OWNER};org=D.org_of(c)
    for n,f in (('Íris Paz','Autoria'),('Noé Lima','Engenharia'),('Nair Luz','QA'),('Gil Costa','Operações'),('Ada Reis','Produto'),('Beto Dias','Produto'),('Caio Melo','Autoria'),('Tina Rosa','QA'),('Mila Sol','')):
        k=n.split()[0];P[k]=people.add_person(c,F,f'{n} {S}');people.link(c,F,P[k],f or None,lead=k in('Íris','Noé','Nair','Gil'),roles=['operador'] if k not in ('Ada','Beto','Mila') else [])
    return F,P
A,P=tx(crew);B,Q=tx(lambda c:(people.create_factory(c,OWNER,'Fábrica Vizinha '+S,'Geral','Produto'),{}))
def op(o,area='Estrutura',who=OWNER,**a):return tx(lambda c:admin.manage(c,A,who,admin.Operation(area=area,op=o,args=a,expected=access.version(c))),A,who)
unit=op('create',kind='Unidade',name='Centro',owner=OWNER)['id'];N={n:op('create',kind='Setor',name=n,parent=unit,owner=P[w])['id'] for n,w in (('Mudas','Ada'),('Compras','Beto'))}
def roles(c):
    org=D.org_of(c)
    for w,n in (('Ada','Mudas'),('Beto','Compras')):perfis.assign(c,org,A,P[w],['resp-setor'],{'resp-setor':[N[n]]})
    perfis.assign(c,org,A,P['Mila'],['monitor-fabrica'],{})
tx(roles,A,OWNER)
G={}
for n in N:
    G[n+'0']=op('create',AG,name='Orquestra '+n,profession='orquestrador',level='Orquestrador',human=P['Noé'],node=N[n],ativar=True)['id'];G[n]=op('create',AG,name='Analista '+n,profession='analista-requisitos',human=P['Íris'],superior=G[n+'0'],node=N[n],ativar=True)['id']
TEXT={'global':'Responder em português','sistema':'Registrar quem decidiu','modulo':'Conferir o pedido antes de enviar','metamodelo':'pedido','fisico':'item.id → pedido.id','codigo':'Validar antes de gravar'}
for k,v in TEXT.items():
    d=tx(lambda c:catalog.run(c,A,OWNER,catalog.Action(op='start',first=k,lines=v)),A,OWNER);tx(lambda c:catalog.run(c,A,P['Nair'],catalog.Action(op='approve',id=d['id'],text='Conferido')),A,P['Nair'])

# A porta de verdade: sessão, cookie e CSRF de cada pessoa.
def enter(c):
    people.system(c);out={}
    for w,p in P.items():sid=sessao.start(c,p,A,c.execute('SELECT p.generation g FROM principals p JOIN lab_orgs o ON o.org_id=p.org WHERE o.project=%s AND p.person=%s',(A,p)).fetchone()['g'],'teste');out[w]=(sid,sessao.csrf(sid))
    return out
J=tx(enter);ORIGIN='https://127.0.0.1:'+os.environ['FORGEIA_PORT']
def http(who,body,F=None,path='atividades'):
    sid,csrf=J.get(who,('x','x'));q=urllib.request.Request(f'http://127.0.0.1:8000/api/{path}/{F or A}',json.dumps(body).encode(),{'Content-Type':'application/json','Origin':ORIGIN,'X-Lab':'1','X-CSRF':csrf,'Cookie':f'{catalog.cookie_name}={sid}'})
    for _ in range(40):
        try:
            with urllib.request.urlopen(q,timeout=30) as r:return r.status,json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code==429:time.sleep(2);continue
            t=e.read();return (e.code,json.loads(t or b'{}').get('detail')) if e.code!=500 else (500,t[:300].decode())
def get(who,o='lista',**k):
    s,b=http(who,dict(op=o,**k));assert s==200,(who,o,s,b);return b
def no(code,part,got):
    s,b=got;t=json.dumps(b,ensure_ascii=False);assert s==code and part in t,(s,t);return t
def see(who,i):return get(who,'ver',id=i)
def decide(who,i,k,text='Conferido por mim',v=None,key=None):return http(who,dict(op='decidir',id=i,decisao=k,versao=v or see(who,i)['versao'],texto=text,chave=key or uuid.uuid4().hex))
def do(who,i,k,text='Conferido por mim'):
    s,b=decide(who,i,k,text);assert s==200,(who,i,k,s,b);return b
can=lambda who,i:[x['id'] for x in see(who,i)['decisoes']]
T0=dict(problema='Pedido parado',objetivo='Confirmar pedido no prazo',perfis='Atendimento',fluxo='Abrir pedidos',regras='Confirmar em dois dias úteis',referencias='P-01',prioridade='Média',responsavel=P['Íris'],dependencias=[])
def demand(code,node='Mudas',who='Íris',**k):
    tx(lambda c:backlog.execute(c,A,P[who],backlog.Command(action='Cadastrar',code=code,key=code+S,reason='Motivo',evidence='Evidência',content=backlog.Ticket(**{**T0,**k}))),A,P[who])
    op('allocate',name=code,target=N[node])
def run(code,kind,version):tx(lambda c:jobs.manage(c,A,P['Íris'],jobs.Order(code=code,version=version,action='solicitar',specialty=kind)),A,P['Íris'])
def job(code):return tx(lambda c:c.execute('SELECT id,state,version,result,audit FROM jobs WHERE code=%s ORDER BY id DESC LIMIT 1',(code,)).fetchone(),A,OWNER)
def until(code,*states):
    for _ in range(80):
        j=job(code)
        if j and j['state'] in states:return j
        time.sleep(.25)
    raise AssertionError((code,j['state'],states,j['audit']))

# 1 · Equivalência, escrita aqui à parte do código.
for args,want in (((backlog.A,'Cadastrar'),'Na fila'),((backlog.A,'x',['executando']),'Em andamento'),((backlog.A,'x',['pergunta']),'Com dúvida'),(('Bloqueada','Cadastrar',['pergunta']),'Com dúvida'),((backlog.D,'x',['concluído']),'Aguardando aprovação'),((backlog.S,'x'),'Aguardando aprovação'),((backlog.P,'x'),'Aguardando aprovação'),((backlog.R,'x'),'Aguardando aprovação'),((backlog.Q,'x'),'Aguardando aprovação'),((backlog.E,'x'),'Aguardando aprovação'),((backlog.F,'x'),'Aguardando aprovação'),((backlog.L,'x'),'Aguardando aprovação'),((backlog.U,'x'),'Aguardando aprovação'),
    (('Devolvida','Devolver'),'Devolvida'),(('Bloqueada','Bloquear'),'Pausada'),(('Bloqueada','Cadastrar'),'Bloqueada'),(('Falha','Falhar'),'Bloqueada'),(('Cancelada','Cancelar'),'Cancelada'),(('Rejeitada','Rejeitar'),'Cancelada'),((backlog.Z,'Aprovar'),'Finalizada')):assert T.de_demanda(*args)==want,(args,T.de_demanda(*args))
for args,want in ((('fila',),'Na fila'),(('executando',),'Em andamento'),(('aguardando',True),'Com dúvida'),(('aguardando',False),'Bloqueada'),(('pausado',),'Pausada'),(('pausado',False,True),'Bloqueada'),(('falhas',),'Bloqueada'),(('concluído',),'Finalizada'),(('respondido',),'Finalizada'),(('cancelado',),'Cancelada')):assert T.de_execucao(*args)==want,args
for s,w in {'Aguardando aprovação':'Aguardando aprovação','Aguardando aprovação final':'Aguardando aprovação','Aprovado':'Na fila','Executando':'Em andamento','Pausado':'Pausada','Limite atingido':'Bloqueada','Intervenção humana':'Bloqueada','Devolvido':'Devolvida','Entregue':'Finalizada','Cancelado':'Cancelada'}.items():assert T.de_plano(s)==w
for a,w in ((('fila',),'Na fila'),(('fila','corrija'),'Devolvida'),(('fila','','Pausado'),'Pausada'),(('executando',),'Em andamento'),(('revisão',),'Aguardando aprovação'),(('aprovada',),'Finalizada'),(('falhas',),'Bloqueada'),(('bloqueada',),'Bloqueada'),(('laço detectado',),'Bloqueada'),(('cancelada',),'Cancelada')):assert T.de_tarefa(*a)==w,a
for a,w in ((('Fila',),'Na fila'),(('Executando',),'Em andamento'),(('Pausada',),'Pausada'),(('Intervenção humana','doubt'),'Com dúvida'),(('Intervenção humana','escalate'),'Bloqueada'),(('Falha',),'Bloqueada'),(('Limite atingido',),'Bloqueada'),(('Ciclo interrompido',),'Bloqueada'),(('Entregue',),'Finalizada'),(('Cancelada',),'Cancelada')):assert T.de_delegacao(*a)==w,a
ok('Situações comuns: 20 casos de demanda, 10 de execução, 10 de plano, 10 de tarefa e 10 de delegação')

# 2 · Aprovar, com motivo, e só por quem tem a função e não escreveu.
demand('D01');demand('D02','Compras');i='demanda-D01'
assert see('Íris',i)['situacao']=='Na fila' and can('Íris',i)==['avancar','pausar'] and see('Íris',i)['decide'],can('Íris',i)
assert do('Íris',i,'avancar')['situacao']=='Aguardando aprovação';assert can('Ada',i)==['aprovar','reprovar','devolver','cancelar'];no(403,'função Produto',decide('Íris',i,'aprovar'));no(422,'o que você conferiu',decide('Ada',i,'aprovar',''))
assert [x['id'] for x in get('Ada',visao='decidir')['itens']]==[i] and get('Ada','contagem')['decidir']==1 and get('Beto','contagem')['decidir']==0
# Outro setor: nem lista, nem ficha, nem decisão, por chamada direta.
v=see('Ada',i)['versao'];no(404,'não encontrada',http('Beto',dict(op='ver',id=i)));no(404,'não encontrada',http('Beto',dict(op='decidir',id=i,decisao='aprovar',versao=v,texto='x y z',chave='a'*12)));assert {x['id'] for x in get('Beto',visao='tudo')['itens']}=={'demanda-D02'} and 'D01' not in json.dumps(get('Beto',visao='tudo'))
no(403,'só consulta',http('Mila',dict(op='decidir',id=i,decisao='aprovar',versao=v,texto='x y z',chave='a'*12)));assert see('Mila',i)['decisoes']==[];assert http('ninguem',dict(op='lista'))[0]==401;assert http('Ada',dict(op='lista'),B)[0] in (401,403,404)
no(422,'visões',http('Ada',dict(op='lista',visao='outra')));no(404,'',http('Ada',dict(op='nada')));no(422,'',http('Ada',dict(op='decidir',id=i,decisao='explodir',versao=v,texto='',chave='a'*12)));no(422,'chave de envio',http('Ada',dict(op='decidir',id=i,decisao='aprovar',versao=v,texto='x y z',chave='')))
ok('Cada etapa exige a função; outro setor, monitor, sem sessão e outra fábrica recusados')

# 3 · Duas pessoas ao mesmo tempo: uma vence, a outra lê o que aconteceu.
key=uuid.uuid4().hex
with ThreadPoolExecutor(2) as pool:R=list(pool.map(lambda w:decide(w,i,'aprovar' if w=='Ada' else 'devolver','Decisão de '+w,v),('Ada','dono')))
assert sorted(s for s,_ in R)==[200,409],R;t=no(409,'O que você escreveu não foi gravado',next(r for r in R if r[0]==409));assert 'registrou' in t and 'Agora está em' in t,t
if R[1][0]==200:do('Íris',i,'retomar');do('Íris',i,'avancar');do('Ada',i,'aprovar')
v=see('Íris',i)['versao'];a=decide('Íris',i,'avancar','Dá para fazer',v,key);b=decide('Íris',i,'avancar','Dá para fazer',v,key);assert a[0]==b[0]==200 and b[1]['repetida'] and a[1]['versao']==b[1]['versao'];no(409,'já foi usada',decide('Íris',i,'avancar','Outro texto',v,key));no(409,'não foi gravado',decide('Íris',i,'avancar','Dá',v))
ok('Corrida com um vencedor; repetição não duplica; versão antiga recusada')

# 4 · Devolver invalida, reprovar encerra, pausar e retomar.
assert do('Noé',i,'devolver','Falta dizer quem usa')['situacao']=='Devolvida';x=see('Íris',i);assert x['decide'] and x['decisoes'][0]['id']=='retomar' and any(l.get('vencida') for l in x['linha']),x['linha'];assert not see('Caio',i)['decide'];no(403,'',decide('Nair',i,'retomar'))
assert do('Íris',i,'retomar')['situacao']=='Na fila';assert do('Íris',i,'pausar','Espera o contrato')['situacao']=='Pausada';assert do('Íris',i,'retomar')['situacao']=='Na fila'
demand('D03');do('Íris','demanda-D03','avancar');assert do('Ada','demanda-D03','reprovar','Não vamos fazer')['situacao']=='Cancelada';assert can('Ada','demanda-D03')==[];no(403,'já terminou',decide('Ada','demanda-D03','cancelar'));ok('Devolver, retomar, pausar e reprovar com motivo e histórico')

# 5 · Dúvida do agente: aparece uma vez, a resposta entra nas regras e o agente recebe de novo.
demand('D04',regras='');run('D04','Analista',1);j=until('D04','aguardando');q=f"execucao-{j['id']}";x=see('Íris',q);assert x['situacao']=='Com dúvida' and x['pergunta'] and x['decide'] and x['decisoes'][0]['id']=='responder',x['decisoes'];assert see('Íris','demanda-D04')['situacao']=='Com dúvida'
mine=[y['id'] for y in get('Íris',visao='decidir')['itens']];assert q in mine and 'demanda-D04' not in mine,mine;assert 'responder' not in can('Gil',q);no(422,'350',decide('Íris',q,'responder','x'*351));no(422,'sua resposta',decide('Íris',q,'responder',''))
r=do('Íris',q,'responder','Avisar o cliente em um dia útil.');assert r['situacao']=='Finalizada' and 'recebeu o trabalho de novo' in r['frase'],r;j=until('D04','concluído');assert j['version']==2;x=see('Íris','demanda-D04');assert x['criterios'][0].endswith('Avisar o cliente em um dia útil.') and x['situacao']=='Aguardando aprovação' and x['resultados'] and not {'agente','metricas','recuperacao','sugestao'}&set(x['resultados'][0]['conteudo']) and x['quem'][0]['nome']=='Analista Mudas' or x['quem'],x
assert x['anterior']['mudou'][0]['campo']=='regras';ok('Dúvida respondida, versão nova e agente de volta ao trabalho')

# 6 · Execução: pausar, retomar e cancelar com motivo; o que é de versão antiga não se decide.
def held(c):
    x=jobs.manage(c,A,P['Íris'],jobs.Order(code='D01',version=int(V),action='solicitar',specialty='Analista'))['jobs'][0]
    c.execute("UPDATE jobs SET available=now()+interval '1 hour' WHERE id=%s",(x['id'],));return x['id']
V=see('Íris',i)['versao'];e='execucao-'+str(tx(held,A,P['Íris']));assert see('Gil',e)['situacao']=='Na fila';assert can('Nair',e)==[];assert do('Gil',e,'pausar','Conferir a regra')['situacao']=='Pausada';x=see('Gil',e);assert any(l['detalhe']=='Conferir a regra' for l in x['linha']);no(422,'motivo',decide('Gil',e,'cancelar',''))
# O trabalho pode ter ido para o agente de Compras. Aí Beto acompanha o próprio agente, sem ler a demanda e sem decidir.
s_,b_=http('Beto',dict(op='ver',id=e));mine=see('Gil',e)['agente']==G['Compras'];assert (s_==200 and not b_['decisoes'] and not b_['pedido'] and 'Pedido parado' not in json.dumps(b_)) if mine else s_==404,(s_,b_)
assert decide('Beto',e,'cancelar','Tentativa',v='x'*8)[0] in (403,404,409) and see('Gil',e)['situacao']=='Pausada';assert do('Gil',e,'cancelar','Não precisa mais')['situacao']=='Cancelada';j=job('D01');assert j['state']=='cancelado' and j['audit'][-1]['motivo']=='Não precisa mais' and not j['result'];ok('Execução pausada e cancelada com motivo na trilha')

# 7 · Lote: mesmo tipo e baixo risco, com resultado de cada uma.
for c_ in ('D05','D06','D07'):demand(c_,prioridade='Alta' if c_=='D07' else 'Baixa');do('Íris','demanda-'+c_,'avancar')
L=get('Ada',visao='decidir')['itens'];by={x['id']:x for x in L};assert by['demanda-D05']['lote']==['aprovar'] and by['demanda-D07']['lote']==[]
items=[dict(id=k,versao=by[k]['versao']) for k in ('demanda-D05','demanda-D06','demanda-D07')];items[1]['versao']='1';k=uuid.uuid4().hex;body=dict(op='lote',itens=items,decisao='aprovar',texto='Conferidas uma a uma',chave=k);s,r=http('Ada',body);assert s==200 and r['feitas']==1 and [y['ok'] for y in r['itens']]==[True,False,False] and 'baixo risco' in r['itens'][2]['frase'],r
assert see('Ada','demanda-D05')['etapa']==backlog.V and see('Ada','demanda-D06')['etapa']==backlog.S;s,r=http('Ada',body);assert r['itens'][0]['repetida'] and see('Ada','demanda-D05')['versao']=='3'
no(422,'Em lote',http('Ada',dict(body,decisao='cancelar')));no(422,'mesmo tipo',http('dono',dict(body,itens=[items[0],dict(id=e,versao='1')])));no(422,'1 a 20',http('Ada',dict(body,itens=[])));ok('Lote com conferência individual')

# 8 · Planos: ler do diário de verdade, decidir pela função e pelo alcance.
def plan(title,agents,status='Aguardando aprovação',who='Íris',**k):
    now=time.time();tasks=[dict(id=str(uuid.uuid4()),title='Parte '+str(n),area='Mudas',orchestrator='Orquestrador Mudas',author='pers'+str(n),persona='pers'+str(n),persona_name='Persona '+str(n),agent=G[g],agent_name='Analista '+g,kit='k',kit_name='Kit',verifier='não vazio',tool='t',tool_name='Ferramenta',reviewer='rev',reviewer_name='Revisora',reviewer_human=P['Nair'],depends=[],criteria=['Critério um'],tests=[],fail=0,status='planejada',attempts=0,cycle=1,rework=0,reprocess=0,available=0,chain=[],feedback='',output=None,runs=[]) for n,g in enumerate(agents)]
    p=dict(id=str(uuid.uuid4()),title=title,request='Pedido inventado para o ensaio '+title,areas=['Mudas'],requester=P[who],status=status,plan_version=1,limits=orch58.limits({}),used=dict(steps=0,credits=0,ms=0),deadline=None,tasks=tasks,effects={},detections=[],approvals=[],tree=dict(root='',children=[]),kind='plan',env=orch58.ENV,project=A,actor=P[who],at=now,created=now,events=[]);p.update(k)
    tx(lambda c:admin.log(c,D.org_of(c),P[who],orch58.AREA,'request',p),A,P[who]);return p
p1=plan('Só mudas',['Mudas']);p2=plan('Segredo de compras',['Mudas','Compras']);a1,a2='plano-'+p1['id'],'plano-'+p2['id'];assert can('Noé',a1)==['aprovar','reprovar','devolver'];assert can('Íris',a1)==['cancelar'];no(403,'',decide('Íris',a1,'aprovar'));assert not see('Gil',a1)['decide']
t=json.dumps(see('Ada',a2),ensure_ascii=False)+json.dumps(get('Ada',visao='tudo'),ensure_ascii=False);assert 'Segredo de compras' not in t and 'setores fora do seu alcance' in t;assert can('Ada',a2)==[]
assert do('Noé',a1,'devolver','Faltou o prazo')['situacao']=='Devolvida';x=see('Íris',a1);assert x['motivo']=='Faltou o prazo' and x['decide'] and x['decisoes'][0]['id']=='reenviar';no(403,'',decide('Noé',a1,'reenviar','Texto corrigido aqui'));assert do('Íris',a1,'reenviar','Pedido corrigido, com prazo de dois dias.')['situacao']=='Aguardando aprovação';assert see('Noé',a1)['pedido'][0][1].startswith('Pedido corrigido')
assert do('Noé',a1,'aprovar','')['situacao']=='Na fila';ts=[x for x in get('Nair',visao='tudo',filtros=dict(tipo='Tarefa de plano'))['itens']];assert len(ts)==1
assert do('Gil',a1,'pausar','')['situacao']=='Pausada' and see('Gil',ts[0]['id'])['situacao']=='Pausada';assert do('Gil',a1,'retomar','')['situacao']=='Em andamento'
x=do('Gil',a1,'cancelar','O pedido mudou');assert x['situacao']=='Cancelada' and see('Gil',ts[0]['id'])['situacao']=='Cancelada' and any('aprovado' in f for f in see('Gil',a1)['feito']);s,b=http('Gil',dict(area=orch58.AREA,op='tick',args=dict(plan=p1['id']),expected=tx(access.version,A,OWNER)),path='admin');assert s==409 and 'não está em execução' in b,(s,b)
assert do('Noé',a2,'reprovar','Não cabe agora')['situacao']=='Cancelada' and tx(lambda c:next(p for p in T.planos(c,A) if p['id']==p2['id']),A,OWNER)['approvals'][-1]['decision']=='reprovado'
# Tarefa em revisão: só a pessoa revisora; devolver volta para o agente.
p3=plan('Revisar',['Mudas'],'Executando',deadline=time.time()+3600);tk=p3['tasks'][0];tk.update(status='revisão',output=dict(texto='Entrega de teste'));tx(lambda c:admin.log(c,D.org_of(c),P['Gil'],orch58.AREA,'tick',p3),A,P['Gil']);k3=f"tarefa-{p3['id']}.{tk['id']}";assert see('Nair',k3)['decide'] and can('Tina',k3)==[];no(403,'Quem revisa é Nair',decide('Tina',k3,'aprovar'));assert do('Nair',k3,'devolver','Falta a fonte')['situacao']=='Devolvida';ok('Plano devolvido, corrigido, aprovado, pausado, cancelado e reprovado; tarefa só por quem revisa')

# 9 · Delegação: dúvida respondida e cancelamento.
def deleg(status,last,agent='Mudas',steps=1):
    r=dict(code='D05',function='Analista',priority=3,minutes=60,policy='pol',dependency='',emergency=False,id=str(uuid.uuid4()),name='D05 · Analista',created=time.time(),deadline=time.time()+3600,status=status,owner=G[agent],chain=[G[agent]],messages=[dict(type=last,summary=delegation.TEXT[last],recipient='',activity='',context='',utc=time.time())],tokens=0,context='x',source='x',steps=steps,credits=0)
    tx(lambda c:admin.log(c,D.org_of(c),P['Íris'],delegation.AREA,last,dict(item=r)),A,P['Íris']);return 'delegacao-'+r['id']
d1=deleg('Intervenção humana','doubt');x=see('Íris',d1);assert x['situacao']=='Com dúvida' and x['decide'] and x['decisoes'][0]['id']=='responder';assert can('Nair',d1)==[] and can('Gil',d1)==['cancelar'];no(422,'motivo',decide('Gil',d1,'cancelar',''));assert do('Gil',d1,'cancelar','Não precisa')['situacao']=='Cancelada';assert can('Gil',d1)==[]
no(404,'',http('Beto',dict(op='ver',id=deleg('Executando','claim'))));ok('Delegação com dúvida, alcance e cancelamento')

# 10 · Prazo combinado: vale para a demanda e para as execuções; filtro e aviso.
day=lambda n:(datetime.now(T.people.ZoneInfo('America/Sao_Paulo')).date()+timedelta(days=n)).isoformat();i5='demanda-D05';v=see('Íris',i5)['versao'];no(403,'Produto ou Autoria',http('Noé',dict(op='prazo',id=i5,versao=v,prazo=day(0))));no(422,'uma data depois',http('Íris',dict(op='prazo',id=i5,versao=v,prazo=day(-1))));no(422,'data válida',http('Íris',dict(op='prazo',id=i5,versao=v,prazo='amanhã')))
assert http('Íris',dict(op='prazo',id=i5,versao=v,prazo=day(0)))[0]==200;assert [x['id'] for x in get('Íris',visao='tudo',filtros=dict(prazo='proximo',tipo='Demanda'))['itens']]==[i5];no(404,'',http('Beto',dict(op='prazo',id=i5,versao=v,prazo=day(3))))

# 11 · Avisos internos: um por momento, só para quem decide, sem o conteúdo do pedido. Decidir limpa.
def tell(now=None):
    def go(c):return T.avisa(c,A,now)
    access._reads.set(True)
    try:return tx(go,A,OWNER)
    finally:access._reads.set(False)
tell();n=lambda w:{(a['tipo'],a['atividade']) for a in get(w,'avisos')['itens']};assert ('Decisão','demanda-D06') in n('Ada') and ('Prazo',i5) in n('Íris') and not n('Beto') and not n('Mila'),(n('Ada'),n('Íris'),n('Beto'));assert tell()==0
assert 'Pedido parado' not in json.dumps(get('Ada','avisos'),ensure_ascii=False);do('Ada','demanda-D06','aprovar');assert ('Decisão','demanda-D06') not in n('Ada');one=get('Íris','avisos')['itens'][0]['id'];assert http('Ada',dict(op='avisos',ler=[one]))[1]['lidos']==0 and http('Íris',dict(op='avisos',ler=[one]))[1]['lidos']==1
tell(datetime.now(timezone.utc)+timedelta(hours=30));ok('Prazo e avisos: sem repetir, sem conteúdo e só da própria pessoa')

# 12 · Afastamento: o substituto recebe no período, com a função dele, e depois não decide o que ele mesmo mudou.
demand('D08',regras='');run('D08','Analista',1);j=until('D08','aguardando');q=f"execucao-{j['id']}";assert not see('Caio',q)['decide'];p4=plan('Do afastado',['Mudas'],'Devolvido',approvals=[dict(actor=P['Noé'],decision='devolvido',reason='Rever',at=time.time())])
tx(lambda c:ausencias.register(c,D.org_of(c),A,OWNER,dict(owner=P['Íris'],substitute=P['Caio'],scope='Férias',since=ausencias.today(A),until=ausencias.today(A)+timedelta(days=5))),A,OWNER)
tx(lambda c:ausencias.register(c,D.org_of(c),A,OWNER,dict(owner=P['Nair'],substitute=P['Tina'],scope='Férias',since=ausencias.today(A),until=ausencias.today(A)+timedelta(days=5))),A,OWNER)
# Receber a liderança renova a sessão de quem substitui: entra de novo.
J.update(tx(enter));assert see('Caio',q)['decide'];w=get('Caio',visao='decidir');assert w['substitui'][0]['pessoa']==P['Íris'] and {q,'plano-'+p4['id']}<={x['id'] for x in w['itens']},[x['id'] for x in w['itens']];do('Caio',q,'responder','Avisar em um dia.');do('Caio','plano-'+p4['id'],'reenviar','Pedido revisto por quem substitui.')
last=lambda c:c.execute("SELECT event FROM demand_events WHERE code='D08' ORDER BY version DESC LIMIT 1").fetchone()['event'];ev=tx(last,A,OWNER);assert ev['author']==P['Íris'] and ev['actor']==P['Caio'] and ev['editors']==[P['Caio']];info=tx(lambda c:c.execute("SELECT info FROM admin_log WHERE area='Atividades' AND info->>'atividade'=%s ORDER BY seq DESC LIMIT 1",(q,)).fetchone()['info'],A,OWNER);assert info['lugar']==P['Íris']
p5=plan('Revisão da ausente',['Mudas'],'Executando',deadline=time.time()+3600);p5['tasks'][0]['status']='revisão';tx(lambda c:admin.log(c,D.org_of(c),P['Gil'],orch58.AREA,'tick',p5),A,P['Gil']);k5=f"tarefa-{p5['id']}.{p5['tasks'][0]['id']}";assert see('Tina',k5)['decide'] and do('Tina',k5,'aprovar','')['situacao']=='Finalizada'
# Quem editou no lugar de outra pessoa troca de função e ainda assim não aprova.
tx(lambda c:people.link(c,A,P['Caio'],'Produto',roles=['operador']),A,OWNER);J.update(tx(enter));do('Íris','demanda-D08','avancar');assert can('Caio','demanda-D08')==['cancelar'],can('Caio','demanda-D08');no(403,'',decide('Caio','demanda-D08','aprovar'));ok('Substituto recebe as pendências e não aprova o que mudou')

# 13 · A lista bate com as fontes, por tipo e por situação.
def sources(c):
    n=lambda q,*a:c.execute(q,a).fetchone()['n'];ps=T.planos(c,A);return {'Demanda':n('SELECT count(DISTINCT code) n FROM demand_events'),'Execução':n('SELECT count(*) n FROM jobs'),'Plano':len(ps),'Tarefa de plano':sum(t['status']!='planejada' for p in ps for t in p['tasks']),'Delegação':n("SELECT count(DISTINCT info->'item'->>'id') n FROM admin_log WHERE area=%s",delegation.AREA)}
def compare():
    want=dict.fromkeys(T.TIPOS,0)|tx(sources,A,OWNER);got={k:get('dono',visao='tudo',filtros=dict(tipo=k),tamanho=10) for k in T.TIPOS};assert {k:v['total'] for k,v in got.items()}==want,(want,{k:v['total'] for k,v in got.items()});a=get('dono',visao='tudo');assert sum(a['contagem'].values())==a['total']==sum(want.values())
    q=get('dono',visao='tudo',modo='quadro');assert {k['situacao']:k['total'] for k in q['colunas']}==a['contagem'];return want
want=compare();ok('Contagem igual às fontes: '+json.dumps(want,ensure_ascii=False))

# 14 · Muitas atividades.
def many(c):
    c.execute("SET LOCAL statement_timeout='60s'");rows=[];ev=tx(last,A,OWNER)
    for n in range(4000):
        code=f'D{10000+n}';e=dict(ev,code=code,version=1,state=backlog.STATES[n%5] if hasattr(backlog,'STATES') else [backlog.A,backlog.S,backlog.P,backlog.D,backlog.Z][n%5],action='Cadastrar',editors=[]);rows.append((A,code,1,P['Íris'],code+S,'x'*64,Jsonb(e)))
    c.executemany('INSERT INTO demand_events VALUES (%s,%s,%s,%s,%s,%s,%s)',rows)
    pay=c.execute('SELECT payload,audit,result FROM jobs WHERE result IS NOT NULL LIMIT 1').fetchone()
    c.executemany("INSERT INTO jobs(project,code,version,specialty,emergency,priority,requested_by,payload,state,result,audit) VALUES(%s,%s,1,'Analista',false,1,%s,%s,'concluído',%s,%s)",[(A,f'D{10000+n}',P['Íris'],Jsonb(pay['payload']),Jsonb(pay['result']),Jsonb(pay['audit'])) for n in range(1200)])
# O banco mede as tabelas ainda pequenas: a lista não pode depender de ele medir de novo depois da carga.
tx(lambda c:c.execute('ANALYZE demand_events,assignments,jobs'))
tx(many,A,P['Íris'])
T1=[]
for w,k in (('dono',dict(visao='tudo')),('dono',dict(visao='tudo',modo='quadro')),('dono',dict(visao='tudo',busca='pedido',ordem='prazo',pagina=40)),('Ada',dict(visao='decidir')),('Íris',dict(visao='meus')),('Beto',dict(visao='tudo'))):
    best=[]
    for _ in range(4):s=time.time();r=get(w,**k);best.append(time.time()-s)
    T1.append((w,k.get('visao'),k.get('modo','lista'),r['total'],round(sorted(best)[1],3),round(max(best),3)))
print(T1);assert max(x[-2] for x in T1)<=1 and T1[0][3]>=5000,T1;s=time.time();get('dono','contagem');print('contagem',round(time.time()-s,3));s=time.time();tell();print('avisos',round(time.time()-s,2));compare();ok('Mais de 5.000 atividades em até um segundo')
# 15 · Quem grava pode demorar, por exemplo com o disco parado. A leitura espera a vez, com limite.
import threading
def segura(s):
    pronto=threading.Event()
    def go():
        def f(c):access.lock(c,D.org_of(c));pronto.set();time.sleep(s)
        tx(f,A,OWNER)
    t=threading.Thread(target=go);t.start();assert pronto.wait(10);return t
t=segura(4.5);s=time.time();get('Ada',visao='decidir');assert time.time()-s>3;t.join()
t=segura(11);s=time.time();no(503,'ocupada agora',http('Ada',dict(op='lista',visao='decidir')));assert time.time()-s<10;t.join();get('Ada',visao='decidir');ok('Leitura espera uma gravação lenta, com limite')
print('atividades137 OK')
'''
i=Instance(sys.argv[1])
if i.sql('select count(*) from people where owner')=='0':i.sql("insert into people(person,name,login,owner) values('Pdonoinstancia','Marta Reis','marta',true)")
r=i.python(INSIDE,O=i.sql('select person from people where owner'));print(r);assert 'atividades137 OK' in r
