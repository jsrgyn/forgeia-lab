"""Etapa 122 · trabalho de ponta a ponta fora da simulação, em instância descartável vazia (homologação ou produção).
Cadastra regras, agente, base, documento, vínculo e demanda pelas rotas; o worker conclui citando a fonte ou aguarda com motivo.
Uso: . ./engine.sh; python3 -B tests/essencial122.py <instância>"""
import json,subprocess,sys
name=sys.argv[1];project='forgeia121-'+name
def docker(*a):
    r=subprocess.run(['docker',*a],capture_output=True,text=True,timeout=170)
    if r.returncode:raise SystemExit(r.stdout[-1500:]+r.stderr[-1500:])
    return r.stdout.strip()
assert docker('inspect',project+'-api-1','--format','{{index .Config.Labels "forgeia.instancia"}}')==name,'não é instância descartável'
sql=lambda t:docker('exec',project+'-db-1','psql','-XAtq','-U','postgres','-d','lab','-c',t)
if sql("select count(*) from people where person='Pdonoinstancia'")=='0':sql("insert into people(person,name,login,owner) values('Pdonoinstancia','Marta Reis','marta',true)")
INSIDE=r'''
import json,os,time,urllib.request,urllib.error,uuid
import access,people
from catalog import connect,dict_row
S=uuid.uuid4().hex[:5];OWNER=os.environ.get('O') or 'Pdonoinstancia';BASE='http://127.0.0.1:8000';origin='https://127.0.0.1:'+os.environ['FORGEIA_PORT'];ENV=os.environ['FORGEIA_ENV'];ok=lambda t:print('·',t,flush=True)
def tx(fn,p=None,w=None):
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        if p:people.enter(c,p,w)
        return fn(c)
def crew(c):
    F=people.create_factory(c,OWNER,'Fábrica Água Viva '+S,'Pedidos','Produto');P={'Produto':OWNER}
    for n,f in (('Íris Paz','Autoria'),('Noé Lima','Engenharia'),('Nair Luz','QA'),('Gil Sá','Operações')):
        P[f]=people.add_person(c,F,n+' '+S);people.link(c,F,P[f],f,lead=True,roles=['operador','curador'] if f=='QA' else None)
        if f=='Operações':c.execute('UPDATE people SET admin=true WHERE person=%s',(P[f],)) # a recusa testada é a da simulação, não a do perfil
    return F,P
F,P=tx(crew)
def key(who):
    def give(c):
        import conta,senha
        c.execute('UPDATE people SET login=%s WHERE person=%s AND login IS NULL',(who.lower(),who));conta.store(c,who,senha.make('Vento leve na varanda'))
        return c.execute('SELECT login FROM people WHERE person=%s',(who,)).fetchone()['login']
    return dict(quem=tx(give,F,OWNER),senha='Vento leve na varanda')
def post(path,body,who=None,status=200):
    h={'Content-Type':'application/json','Origin':origin,'X-Lab':'1',**(HEAD[who] if who else {})}
    try:
        with urllib.request.urlopen(urllib.request.Request(BASE+'/api/'+path,json.dumps(body).encode(),h),timeout=30) as r:code,data,cookie=r.status,json.loads(r.read()),r.headers.get('set-cookie')
    except urllib.error.HTTPError as e:code,data,cookie=e.code,json.loads(e.read()),None
    assert code==status,(path,'' if 'senha' in body else body,code,data);return (data,cookie) if path.startswith('account/') else data
HEAD={}
for job,who in P.items():
    me,cookie=post('account/entrar',dict(key(who),fabrica=F));HEAD[job]={'Cookie':cookie.split(';')[0],'X-CSRF':me['csrf']};assert me['trial'] is False
ROUTE={'Conhecimento · RAG':'rag/','Documentos locais':'documents/','Biblioteca editorial':'editor/'}
def area(who,module,op='list',status=200,**args):
    path=ROUTE.get(module,'admin/')+F;v=0 if op=='list' else post(path,dict(area=module,op='list',args={},expected=0),who).get('version',0)
    return post(path,dict(area=module,op=op,args=args,expected=v),who,status)
def demand(who,action,n,code='D01',content=None):return post('backlog/'+F,dict(action=action,code=code,expected=n,key=f'{code}-{n}-{action}',reason='Motivo',evidence='Evidência',**({'content':content} if content else {})),who)
def job(who,action='listar',status=200,**k):return post('jobs/'+F,dict(dict(code='D01',version=1,action=action),**k),who,status)

# 1 · Regras da fábrica: Produto escreve, QA aprova; quem escreveu não aprova.
TEXT={'global':'Responder em português','sistema':'Registrar quem decidiu','modulo':'Conferir o pedido antes de enviar','metamodelo':'pedido','fisico':'item.id → pedido.id','codigo':'Validar antes de gravar'}
state=post('catalog/'+F,dict(op='state'),'Produto');assert {m['id'] for m in state['missing']}==set(TEXT)
for k,v in TEXT.items():
    d=post('catalog/'+F,dict(op='start',first=k,lines=v),'Produto');post('catalog/'+F,dict(op='approve',id=d['id'],text='x'),'Produto',403);post('catalog/'+F,dict(op='approve',id=d['id'],text='Conferido'),'QA')
post('catalog/'+F,dict(op='start',first='global',lines='x'),'Produto',409);assert not post('catalog/'+F,dict(op='state'),'Produto')['missing'];ok('Seis regras escritas e aprovadas por outra pessoa')
# 2 · Agente.
area('Produto','Pessoas e agentes','create',name='Orquestrador da casa',function='Líder técnico',level='Orquestrador',human=P['Engenharia'],node=(lugar:=area('Produto','Pessoas e agentes','opcoes')['lugares'][0]['id']),ativar=True)
ag=area('Produto','Pessoas e agentes','create',name='Analista da casa',function='Analista',human=P['Autoria'],node=lugar,superior=area('Produto','Pessoas e agentes','opcoes')['chefes'][0]['id'])['id'];area('Produto','Pessoas e agentes','validate',id=ag);area('Produto','Pessoas e agentes','activate',id=ag);ok('Agente criado, validado e ativo')
# 3 · Base sem documento de exemplo; ativa com o primeiro documento próprio.
alias='manual-'+S;R='Conhecimento · RAG';area('Produto',R,'wizard',alias=alias,name='Manual de pedidos',agent=ag);b=area('Produto',R)['configs'][0];assert b['docs']==[] and not b['active'] and b['job']['status']=='Aguardando documento',b
area('Produto',R,'ingest',alias=alias,title='Prazo de pedidos',body='O pedido sem estoque deve ser confirmado em dois dias úteis.',format='md',category='Regras',license='Própria',rights=True)
for _ in range(40):
    b=area('Produto',R)['configs'][0]
    if b['job']['status']!='Na fila':break
    time.sleep(.3)
assert b['active'] and [d['title'] for d in b['docs']]==['Prazo de pedidos'],b['job']
hit=area('Produto',R,'search',alias=alias,agent=ag,question='prazo do pedido sem estoque')['hits'][0];assert hit['source']=='Prazo de pedidos'
V='Conhecimento e RAG';i=area('Produto',V,'bind',alias=alias,agent=ag,scope='Agente',mode='Obrigatório',mandatory=['Prazo de pedidos'])['id'];area('Produto',V,'approve',403,alias=alias,id=i)
area('Operações',V,'approve',alias=alias,id=i);ok('Base ativa, documento indexado e vínculo aprovado por outra pessoa')
# 4 · Demanda e trabalho com citação.
T=dict(problema='Pedido parado',objetivo='Confirmar pedido sem estoque no prazo',perfis='Atendimento',fluxo='Abrir pedidos',regras='Confirmar em dois dias úteis',referencias='P-01',prioridade='Alta',responsavel=P['Autoria'],dependencias=[])
assert 'você precisa de um processo ativo' in post('backlog/'+F,dict(action='Cadastrar',code='D01',expected=0,key='cedo',reason='Motivo',evidence='Evidência',content=T),'Autoria',409)['detail']
etapas=[dict(id='n1',kind='Triagem',owner=P['Autoria'],queue='Triagem')];pr=area('Produto','Designer','draft',name='Atender pedido',nodes=etapas)['id']
area('Produto','Designer','simulate',id=pr,name='Atender pedido',nodes=etapas);area('Produto','Designer','publish',id=pr);area('Produto','Designer','activate',id=pr);ok('Processo ativo; antes dele a demanda é recusada com o motivo')
demand('Autoria','Cadastrar',0,content=T);v=job('Autoria');assert v['engines']['Analista']['name']=='Motor local por regras' and v['engines']['Analista']['apt'] and not v['engines']['Suporte']['apt'],v['engines']
def wait(kind,states):
    t=time.time()
    while time.time()-t<30:
        j=next(x for x in job('Autoria')['jobs'] if x['specialty']==kind)
        if j['state'] in states:return j,time.time()-t
        time.sleep(.3)
    raise AssertionError((kind,j['state'],j['audit']))
job('Autoria','solicitar',specialty='Analista');j,s=wait('Analista',('concluído','falhas','aguardando'));f=(j['result'] or {}).get('saida',{}).get('fontes',[{}])[0]
assert j['state']=='concluído' and f.get('fonte')=='Prazo de pedidos' and f['versao']==1 and f['obrigatoria'] and 'dois dias úteis' in f['trecho'],j;assert j['result']['saida']['recuperacao']['refs'];ok(f'Analista concluiu em {s:.1f} s citando {f["fonte"]} v{f["versao"]}')
# 5 · Sem provedor apto: aguarda com motivo, não gasta tentativa, não inventa; retomar explica.
job('Autoria','solicitar',specialty='Suporte');j,_=wait('Suporte',('concluído','aguardando','falhas'));assert j['state']=='aguardando' and j['result'] is None and j['attempts']==0 and 'Nenhum provedor apto para Suporte' in j['waits'],j
assert 'Nenhum provedor apto' in job('Autoria','retomar',409,id=j['id'])['detail'];job('Autoria','cancelar',id=j['id']);ok('Suporte aguardou com motivo; retomar sem provedor é recusado')
# Fica uma segunda demanda aguardando, para a conferência de tela (tests/trabalho122.mjs).
demand('Autoria','Cadastrar',0,code='D02',content=T);job('Autoria','solicitar',code='D02',specialty='Suporte')
# 6 · Ensaio recusado, módulo fechado explica, serviço à parte responde.
for who,a,op,args in (('Operações','Ambientes temporários','expire',dict(id='x')),('Operações','Publicações','traffic',dict(id='x')),('QA','Integração e entrega contínuas','fixture',dict(scope='x')),('Operações','Comparação e roteamento','outage',dict(model='x')),('Operações','Observabilidade de IA','collector',dict(mode='recusa')),
        ('Operações','Suporte e logs','inject',{}),('Operações','IA · Conexões','ensaio',dict(id='x',caso='ok')),('Produto','Conhecimento · RAG','provider',dict(alias=alias)),('Operações','Observabilidade de IA','watch',dict(ahead=60)),('Autoria','Orquestração','request',dict(simulate=dict(fail={})) | dict(simulate=dict(fail=dict(a=1))))):
    assert 'só existe na simulação' in area(who,a,op,403,**args)['detail'],(a,op)
shut=post('admin/'+F,dict(area='Estrutura',op='modules'),'Autoria')['modules'];assert shut['Kit de Marketing']['reason'] and shut['Kit de Marketing']['needs']
closed=area('Operações','Kit de Marketing')['unavailable'];assert closed==shut['Kit de Marketing'];assert closed['needs'] in area('Operações','Kit de Marketing','setup',409)['detail'];ok(f'{len(shut)} módulos fechados com motivo: '+', '.join(shut))
for a in ('Documentos locais','Ferramentas técnicas'):
    if a in shut:ok(f'{a}: {shut[a]["reason"]}')
    else:assert 'unavailable' not in area('Autoria',a);ok(a+': serviço no ar')
print('essencial122 OK ·',ENV)
import sys;sys.stdout.flush();os._exit(0)
'''
r=subprocess.run(['docker','exec','-i',project+'-api-1','python','-B','-c',INSIDE],capture_output=True,text=True,timeout=170)
print(r.stdout.strip())
if r.returncode or 'essencial122 OK' not in r.stdout:raise SystemExit(r.stderr[-2500:] or 'essencial122 FALHA')
