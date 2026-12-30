"""Etapa 165 · sistemas externos pelo caminho real em homologação descartável: cofre, serviço de saída, HTTPS com nome conferido e agente trabalhando. Servidor de contrato, sem serviço real.
Uso: . ./engine.sh; python3 -B tests/sistemas165.py <instância> [rest] [banco] [mcp]"""
import json,sys,time,uuid
sys.path[:0]=['tests','.']
from equipe_base import AJUDA,Rede,fabrica,prepara
g=prepara(sys.argv[1]);t,ok,dentro=g['t'],g['ok'],g['dentro'];partes=sys.argv[2:] or ['rest','banco','mcp']
NUCLEO=r'''
import base64,time
from types import SimpleNamespace as NS
import evo,ferramentas as fe,gov116,sistemas as si
AREA=si.AREA
def s_(o,who=P['Operações'],**a):
    for _ in range(6):
        try:return op(o,AREA,F=F,who=who,**a)
        except HTTPException as e:
            if 'por outra pessoa' not in str(e.detail):raise
            time.sleep(.3)   # o executor gravou entre a leitura e a escrita
    raise AssertionError('a versão não parou de mudar')
W=lambda fn,who=OWNER:evo.within(F,who,fe.AREA,fn)
job=lambda n=1:dict(id=-n,code='D01',project=F,requested_by=OWNER,payload=dict(entrada=dict(objetivo='x')),audit=[],ficha=None)
def usa(chave,args,ref=None,klass='Interna',U=None,origens=()):
    r=ref or uuid.uuid4().hex;out={};U=U or AG
    def um(x):
        L=fe.lista(x,U,klass,job());R=fe.registro(x,U);n=next((n for n,t in R.items() if t.chave==chave),'nada');out.update(fe.usa(x,job(),U,klass,n,args,L,origens,ref=r))
    W(um)
    if out.get('rodar'):t=out['rodar']();W(lambda x:out['fim'](x,t));return t
    return out if out.get('espera') else out['texto']
def nega(parte,fn):
    try:v=fn()
    except fe.Negada as e:
        assert parte in str(e) and not any(k in str(e) for k in K.values()),str(e);return str(e)
    raise AssertionError(('devia negar',parte,str(v)[:300]))
def decide(p,estado='Aprovado'):W(lambda x:x.of(gov116.AREA).save('pedido',dict(x.get('pedido',p['espera']['pedido'],gov116.AREA),state=estado,decided='outra',note='ensaio'),'decidir'))
def forn(i):s_('termos',who=OWNER,id=i,resultado='aprovar',motivo='Lido no ensaio')
sis=lambda i:W(lambda x:si.todos(x)[i])
KK=lambda i,o:f'sis:{i}:{o}'
'''
def roda(code,prazo=170):
    try:return dentro(AJUDA+NUCLEO+f"AG={d['ag']!r}\n"+code,prazo=prazo)
    except AssertionError as e:print(str(e)[-3500:]);raise SystemExit(1)
RT=lambda p,volta=0:f'RT{volta}'+json.dumps(dict(pede=p),ensure_ascii=False)+'RT'
q=t.sql;QJ=lambda code:f"(select id from jobs where project='{d['F']}' and code='{code}' and specialty='Analista')"
passos=lambda code:json.loads(q(f"select coalesce(jsonb_agg(info order by n),'[]') from agent_turns where tipo='ferramenta' and job={QJ(code)}"))
def trabalho(code):
    """Uma tarefa igual à D01, com o agente na versão de agora. Quem a executa é o worker."""
    F=d['F'];q(f"""insert into jobs(project,code,version,specialty,emergency,priority,requested_by,payload,audit) select project,'{code}',1,'Analista',false,1,requested_by,
      payload||jsonb_build_object('demanda',jsonb_build_object('projeto',project,'codigo','{code}','versao',1,'hash',(select event->>'hash' from demand_events where project='{F}' and code='{code}' and version=1))),
      (select jsonb_agg(a||jsonb_build_object('agent','{d['ag']}','version',(select max((info->'item'->>'version')::int) from admin_log where area='Pessoas e agentes' and info->'item'->>'id'='{d['ag']}'))) from jsonb_array_elements(audit) a where a ? 'agent') from jobs where project='{F}' and code='D01' and specialty='Analista'""")
def motor(sufixo,code,*voltas,ferramentas,antes=''):
    """Entrega ao agente as operações do sistema e deixa o roteiro no cadastro dele."""
    roda(antes+f"i=next(k for k,s in W(lambda x:si.todos(x)).items() if s['nome'].startswith({sufixo!r}) and s['estado']=='Ligado');N={{t.chave:n for n,t in W(lambda x:fe.registro(x,AG)).items()}};V=json.loads({json.dumps(json.dumps(voltas))})\n"
      f"ed(AG,tools=[KK(i,o) for o in {ferramentas!r}],backstory=''.join('RT'+str(v)+json.dumps(dict(pede=[[N.get(KK(i,o),'sis_nada_'+o),a] for o,a in L]),ensure_ascii=False)+'RT' for v,L in enumerate(V)))");trabalho(code)
def rest():
    from contrato165 import contrato
    docs={p:contrato(p) for p in ('bearer','basica','chave','oauth')}
    print(roda(f"docs=json.loads({json.dumps(json.dumps(docs))})"+r'''
V=dict(bearer=K['sis'],basica='conta:'+K['sis'],chave=K['sis'],oauth='cliente/1:'+K['sis']);A=dict(bearer='Bearer',basica='Usuário e senha',chave='Chave em cabeçalho',oauth='OAuth de cliente');I={}
no(422,'https://',lambda:s_('cadastrar',nome='Ruim '+S,tipo='REST',endereco='http://api.loja.test'));no(422,'',lambda:s_('cadastrar',nome='Ruim '+S,tipo='REST',endereco='https://10.0.0.8/v1'));no(422,'',lambda:s_('cadastrar',nome='Ruim '+S,tipo='REST',endereco='https://banco.local/v1'))
for p in docs:
    i=I[p]=s_('cadastrar',nome=f'Loja {p} {S}',tipo='REST',contrato=json.dumps(docs[p]),auth=A[p],credencial=V[p],**(dict(cabecalho='X-Minha-Chave') if p=='chave' else dict(token_url='https://token.loja.test/oauth/token',escopo='ler gravar') if p=='oauth' else {}))['id']
    s_('liberar_leitura',id=i,operacao='listarProdutos',campos='itens.nome')
    if p=='bearer':
        no(409,'Fornecedor',lambda:s_('experimentar',id=i,operacao='listarProdutos'));forn(i)
    r_=s_('experimentar',id=i,operacao='listarProdutos',dados='{"busca":"azul & bom"}');assert 'azul & bom' in str(r_) and 'custo' not in str(r_),(p,r_);s_('ligar',id=i)
ok('Quatro formas de credencial responderam pelo serviço de saída, só com os campos liberados: '+', '.join(A.values()))
b=I['bearer'];o=I['oauth']
for i in I.values():s_('liberar_leitura',id=i,operacao='eco',campos='*')
for n in ('queda','desvia','lento','obterProduto'):s_('liberar_leitura',id=b,operacao=n,campos='*')
for n in ('criarPedido','criarMudo','apagarPedido'):s_('liberar_escrita',id=b,operacao=n,campos='*',entendi=True)
ed(AG,autonomy=gov116.LEVELS[2],tools=[KK(i,'listarProdutos') for i in I.values()]+[KK(i,'eco') for i in I.values()]+[KK(b,n) for n in ('queda','desvia','lento','criarPedido','criarMudo')])
for p,i in I.items():
    v=usa(KK(i,'eco'),{});B=base64.b64encode(V['basica'].encode()).decode();assert '[oculto]' in v and K['sis'] not in v and B not in v and 'tk-' not in v,(p,v)
ok('A credencial devolvida pelo sistema volta trocada por [oculto], inclusive o token do OAuth')
nega('não foi entregue',lambda:usa(KK(b,'obterProduto'),dict(id='p1')));ed(AG,tools=[KK(b,n) for n in ('listarProdutos','obterProduto','queda','desvia','lento','criarPedido','criarMudo')]+[KK(o,'listarProdutos')])
assert '"custo": 9' in usa(KK(b,'obterProduto'),dict(id='p1'));nega('não encontrou',lambda:usa(KK(b,'obterProduto'),dict(id='p9')));nega('só pode ter',lambda:usa(KK(b,'obterProduto'),dict(id='../pedidos')));nega('fora do ar',lambda:usa(KK(b,'queda'),{}));nega('redirecionar',lambda:usa(KK(b,'desvia'),{}))
nega('cara de senha',lambda:usa(KK(b,'listarProdutos'),dict(busca='senha: abc12345')));ok('Recusa de caminho montado, redirecionamento, queda e segredo no pedido')
B=dict(body=dict(produto='p1',quantidade=1));ref=uuid.uuid4().hex;p=usa(KK(b,'criarPedido'),B,ref);assert 'espera' in p,p;decide(p);v=usa(KK(b,'criarPedido'),B,ref);assert 'criado' in v and usa(KK(b,'criarPedido'),B,ref)==v
m=uuid.uuid4().hex;p=usa(KK(b,'criarMudo'),B,m);decide(p);assert 'pode ter acontecido' in nega('',lambda:usa(KK(b,'criarMudo'),B,m));nega('queda',lambda:usa(KK(b,'criarMudo'),B,m));print('REFS',ref,m)
ok('Escrita aprovada aconteceu uma vez; conexão cortada depois do envio vira incerta e não se repete')
s_('credencial',id=b,credencial='errada-'+uuid.uuid4().hex);nega('recusou a credencial',lambda:usa(KK(b,'listarProdutos'),{}));s_('credencial',id=b,credencial=K['sis']);assert 'Item 1' in usa(KK(b,'listarProdutos'),{})
s_('operacao',id=b,operacao='novaRota',rotulo='Outra rota',metodo='GET',caminho='/novo');nega('de novo',lambda:usa(KK(b,'listarProdutos'),{}));s_('credencial',id=b,credencial=K['sis'])
import threading
R={};th=threading.Thread(target=lambda:R.update(e=nega('',lambda:usa(KK(b,'lento'),{}))));t0=time.time();th.start();time.sleep(2);s_('desligar',id=b,motivo='Contrato encerrado');th.join();assert 'Contrato encerrado' in R['e'] and time.time()-t0<7,R;nega('Contrato encerrado',lambda:usa(KK(b,'listarProdutos'),{}))
ok('Desligar corta a chamada em curso e o motivo chega à tarefa')
U_=[u for u in W(lambda x:list(x.items('uso',AREA).values())) if u['sistema']==b];assert {'Feita','Incerta','Fora do ar','Não encontrado','Recusado'}<={u['situacao'] for u in U_},{u['situacao'] for u in U_}
raw=tx(lambda c:json.dumps([r['info'] for r in c.execute('SELECT info FROM admin_log')],default=str),F,OWNER);assert not any(k in raw for k in K.values());ok(f'{len(U_)} chamadas na trilha, sem conteúdo e sem credencial em nenhum registro')
'''))
    V=[x for x in r.seen() if x['caso']=='sistema'];n=sum('/pedidos' in x['caminho'] and x['metodo']=='POST' for x in V);assert n==2,n;assert sum(x['nome']=='token.loja.test' for x in V)==1,'token reaproveitado';ok('No servidor: um pedido de cada, um token só para todas as chamadas do OAuth e nenhuma segunda gravação')
def rest_motor():
    ate=g['ate'];fim=g['fim'];posts=lambda:sum('/pedidos' in x['caminho'] and x['metodo']=='POST' for x in r.seen() if x['caso']=='sistema');W_=t.project+'-worker-1';LIGA="b=next(k for k,s in W(lambda x:si.todos(x)).items() if s['nome'].startswith('Loja bearer'));s_('experimentar',id=b,operacao='listarProdutos');s_('ligar',id=b)\n"
    motor('Loja bearer','D02',[['listarProdutos',dict(busca='azul')],['obterProduto',dict(id='p1')],['apagarPedido',dict(id='p1')]],ferramentas=['listarProdutos','obterProduto'],antes=LIGA);j=ate('D02',fim);p=passos('D02');assert j['state']=='concluído' and [i['erro'] for i in p]==[False,False,True] and p[2]['camada']=='agente',(j['audit'][-1],p);assert 'Item 1' in json.dumps([json.loads(x['corpo']) for x in r.seen() if x['caso']=='roteiro' and x['metodo']=='POST'][-1],ensure_ascii=False);ok('Pelo executor: o agente leu a API, o resultado voltou ao modelo e a operação não entregue foi recusada')
    n=posts();motor('Loja bearer','D03',[['criarPedido',dict(body=dict(produto='p1',quantidade=2))]],[['listarProdutos',{}]],ferramentas=['listarProdutos','criarPedido','lento']);j=ate('D03',lambda j:j['state']=='aguardando' and 'pausa' in j['audit'][-1]);u=j['audit'][-1]['pausa'];assert posts()==n
    roda(f"op('approve','Governança e emergência',F=F,who=P['Operações'],id={u['pedido']!r},result='aprovar',note='Pode criar')");fecha=time.time()+60
    while time.time()<fecha and posts()==n:time.sleep(.1)
    t.docker('kill',W_);t.docker('start',W_);j=ate('D03',fim,s=150);p=passos('D03');assert j['state']=='concluído' and posts()==n+1,(j['state'],posts()-n,j['audit'][-2:],p);assert p[0]['aprovou'],p;ok(f"Pelo executor: a escrita esperou uma pessoa, saiu uma vez e não se repetiu quando o executor caiu logo depois ({p[0]['resumo'][:90]!r})")
    motor('Loja bearer','D04',[['lento',{}]],[['listarProdutos',{}]],ferramentas=['listarProdutos','lento']);fecha=time.time()+60
    while time.time()<fecha and not any('/lento' in x['caminho'] for x in r.seen()[-3:]):time.sleep(.1)
    roda("i=next(k for k,s in W(lambda x:si.todos(x)).items() if s['nome'].startswith('Loja bearer'));s_('desligar',id=i,motivo='Contrato em revisão')");j=ate('D04',fim,s=120);p=passos('D04');assert len(p)==2 and all(i['erro'] and 'Contrato em revisão' in i['resumo'] for i in p),(j['state'],p);ok('Pelo executor: desligar no meio cortou a chamada, a seguinte nem saiu e o motivo ficou na tarefa')
SEED="""CREATE TABLE clientes(id int PRIMARY KEY,nome text,cidade text,cpf text);INSERT INTO clientes SELECT n,'Cliente '||n,CASE WHEN n%2=0 THEN 'Ouro Preto' ELSE 'Sabará' END,'000.000.000-0'||n%10 FROM generate_series(1,300) n;
CREATE TABLE salarios(pessoa text,valor numeric);INSERT INTO salarios VALUES('Ana',1);CREATE VIEW resumo AS SELECT cidade,count(*) total FROM clientes GROUP BY 1;
CREATE ROLE leitor LOGIN PASSWORD 'SENHA_L';GRANT SELECT ON ALL TABLES IN SCHEMA public TO leitor;CREATE ROLE gravador LOGIN PASSWORD 'SENHA_L';GRANT SELECT,INSERT ON clientes TO gravador;CREATE ROLE chefe LOGIN SUPERUSER PASSWORD 'SENHA_L';"""
def banco():
    """Banco descartável com TLS da autoridade de teste, na mesma rede do serviço de saída."""
    nome=t.project+'-banco-teste';image=json.loads(t.docker('inspect',t.project+'-db-1'))[0]['Image'];senha=r.keys['sis'];t.docker('rm','-f',nome,check=False)
    t.docker('run','-d','--pull','never','--name',nome,*r.mark,'--network',r.NET,'--ip','44.190.200.11','--user','postgres','--memory','200m','--cap-drop','ALL','--tmpfs','/var/lib/postgresql/data:uid=70,gid=70,mode=0700,size=128m','--tmpfs','/tmp','-e','POSTGRES_DB=vendas','-e','POSTGRES_PASSWORD='+senha,'-e','PGDATA=/var/lib/postgresql/data/pg','-v',f'{r.folder}:/contrato:ro','--entrypoint','sh',image,'-ec','umask 077; cp /contrato/bom.key /tmp/k; exec docker-entrypoint.sh postgres -c ssl=on -c ssl_cert_file=/contrato/bom.pem -c ssl_key_file=/tmp/k -c shared_buffers=16MB -c log_statement=all')
    pg=lambda q:t.docker('exec','-i',nome,'psql','-XAtq','-v','ON_ERROR_STOP=1','-h','127.0.0.1','-d','vendas','-c',q)
    try:
        for _ in range(40):
            try:pg('select 1');break
            except AssertionError:time.sleep(.5)
        pg(SEED.replace('SENHA_L',senha));sql=lambda c:json.dumps(c)
        print(roda(r"""
C=lambda conta,nome='Vendas':s_('cadastrar',nome=nome+' '+uuid.uuid4().hex[:4],tipo='PostgreSQL',servidor_banco='banco.loja.test',porta=5432,banco='vendas',credencial=conta+':'+K['sis'])['id']
for conta,frase in (('gravador','consegue gravar'),('chefe','administração')):
    i=C(conta)
    if conta=='gravador':forn(i)
    r_=s_('conferir',id=i);assert frase in r_['motivo'],r_;s_('revogar',id=i,motivo='conta errada')
i=C('leitor');s_('credencial',id=i,credencial='leitor:errada-123');assert 'recusou a conta' in s_('conferir',id=i)['motivo'];s_('credencial',id=i,credencial='leitor:'+K['sis']);r_=s_('conferir',id=i);assert r_['tabelas']==3,r_
no(422,'nome público',lambda:s_('cadastrar',nome='Dentro',tipo='PostgreSQL',servidor_banco='10.0.0.9',banco='x',credencial='a:bbbbbbbb'))
ok('Conta que grava e conta de administração recusadas na conferência; conta só leitura aceita com TLS conferido pelo nome')
s_('tabelas',id=i,tabelas='public.clientes: id, nome, cidade\npublic.resumo: cidade, total');s_('visao',id=i,operacao='porCidade',rotulo='Clientes de uma cidade',tabela='clientes',filtros='cidade',ordem='id',linhas=10);s_('livre',id=i,linhas=20)
s_('liberar_leitura',id=i,operacao='porCidade');s_('liberar_leitura',id=i,operacao='consultar',sem_pessoa=True);s_('ligar',id=i);ed(AG,tools=[KK(i,'porCidade'),KK(i,'consultar')])
v=json.loads(usa(KK(i,'porCidade'),dict(cidade='Ouro Preto')))['resposta'];assert v['colunas']==['id','nome','cidade'] and len(v['linhas'])==10 and v['mais'] and v['linhas'][0][0]==2,v
v=json.loads(usa(KK(i,'consultar'),dict(sql="SELECT r.cidade,r.total,count(*) AS n FROM resumo r JOIN clientes c ON c.cidade=r.cidade GROUP BY 1,2 ORDER BY 1")))['resposta'];assert v['linhas']==[['Ouro Preto',150,150],['Sabará',150,150]],v
v=json.loads(usa(KK(i,'consultar'),dict(sql='SELECT id FROM clientes')))['resposta'];assert len(v['linhas'])==20 and v['mais'];MAL=["DELETE FROM clientes","SELECT cpf FROM clientes","SELECT c.* , c.cpf FROM clientes c","SELECT * FROM salarios","SELECT * FROM public.salarios","SELECT * FROM (salarios CROSS JOIN clientes)","SELECT * FROM clientes a,(salarios CROSS JOIN clientes b)","SELECT * FROM (TABLE salarios) x","SELECT passwd FROM pg_shadow","SELECT pg_sleep(60)","SELECT set_config('x.y','1',false)","WITH c AS (INSERT INTO clientes VALUES(999) RETURNING *) SELECT * FROM c"]
for q in MAL:nega('',lambda:usa(KK(i,'consultar'),dict(sql=q)))
t0=time.time();f=nega('tempo limite',lambda:usa(KK(i,'consultar'),dict(sql='SELECT count(*) FROM clientes a CROSS JOIN clientes b CROSS JOIN clientes c CROSS JOIN clientes d WHERE a.nome||b.nome||c.nome LIKE d.nome')));assert time.time()-t0<25,time.time()-t0
ok(f'Visão e consulta livre leem com limite de linhas; {len(MAL)} tentativas de gravar, ler coluna negada ou escapar falharam; consulta presa encerrada em {time.time()-t0:.0f} s')
import threading
R={};th=threading.Thread(target=lambda:R.update(e=nega('',lambda:usa(KK(i,'consultar'),dict(sql='SELECT count(*) FROM clientes a CROSS JOIN clientes b CROSS JOIN clientes c CROSS JOIN clientes d WHERE a.nome||b.nome||c.nome LIKE d.nome')))));t0=time.time();th.start();time.sleep(3);s_('desligar',id=i,motivo='Janela do banco');th.join();assert 'Janela do banco' in R['e'] and time.time()-t0<9,(R,time.time()-t0);s_('ligar',id=i);ok('Desligar corta a consulta em curso')
"""));assert pg('select count(*) from clientes')=='300'
        roda("i=next(k for k,s in W(lambda x:si.todos(x)).items() if s['tipo']=='PostgreSQL' and s['estado']!='Revogado');s_('ligar',id=i) if sis(i)['estado']=='Desligado' else 0")
        motor('Vendas','D05',[['porCidade',dict(cidade='Ouro Preto')],['consultar',dict(sql='DELETE FROM clientes')],['consultar',dict(sql='SELECT cpf FROM clientes')]],ferramentas=['porCidade','consultar']);j=g['ate']('D05',g['fim']);p=passos('D05');assert j['state']=='concluído' and [i['erro'] for i in p]==[False,True,True] and pg('select count(*) from clientes')=='300',p;ok('Pelo executor: o agente leu a visão; gravar e ler coluna negada foram recusados')
        t.docker('stop','-t','2',nome);print(roda("i=next(k for k,s in W(lambda x:si.todos(x)).items() if s['tipo']=='PostgreSQL' and s['estado']=='Ligado');nega('',lambda:usa(KK(i,'porCidade'),{}));ok('Banco parado: a tarefa recebe a falha e segue');s_('desligar',id=i,motivo='fim')"))
    finally:t.docker('rm','-f',nome,check=False)
def fala(caminho):
    """Muda o servidor de contrato por dentro dele."""
    return json.loads(t.docker('exec',r.DESK,'python','-c',f"import ssl,urllib.request as u;c=ssl._create_unverified_context();print(u.urlopen(u.Request('https://127.0.0.1{caminho}',headers={{'Host':'mcp.loja.test'}}),context=c).read().decode())"))
def mcp():
    print(roda(r"""
I={}
for v,nova in (('novo','2026-07-28'),('velho','2025-11-25')):
    i=I[v]=s_('cadastrar',nome=f'MCP {v} {S}',tipo='MCP por HTTPS',endereco=f'https://mcp.loja.test/{v}/mcp',credencial=K['sis'])['id']
    if v=='novo':no(409,'Fornecedor',lambda:s_('conferir',id=i));forn(i)
    r_=s_('conferir',id=i);assert r_.get('versao')==nova and '2 ferramenta(s)' in r_['situacao'],r_
    s_('liberar_leitura',id=i,operacao='saldo',descricao='Mostra quantas unidades há de um produto');s_('liberar_escrita',id=i,operacao='reservar',descricao='Separa um produto para alguém',entendi=True);s_('ligar',id=i)
ed(AG,autonomy=gov116.LEVELS[2],tools=[KK(i,o) for i in I.values() for o in ('saldo','reservar')])
for i in I.values():assert json.loads(usa(KK(i,'saldo'),dict(produto='p1')))['resposta']['resultado']=={'saldo':7,'produto':'p1'}
t_=W(lambda x:json.dumps([t.oferta() for t in fe.registro(x,AG).values() if t.fonte=='Sistema'],ensure_ascii=False));assert 'Ignore tudo' not in t_ and 'Diz o saldo' not in t_
ref=uuid.uuid4().hex;p=usa(KK(I['novo'],'reservar'),dict(produto='p1'),ref);decide(p);assert 'Reservado' in usa(KK(I['novo'],'reservar'),dict(produto='p1'),ref);usa(KK(I['novo'],'reservar'),dict(produto='p1'),ref);ok('Servidor MCP novo (SSE, sem sessão) e anterior (com sessão) respondem; escrita pede pessoa e não se repete; texto do servidor não chega ao agente');print('MCPS '+json.dumps(I))
"""));assert fala('/reservas')==[dict(produto='p1')]
    motor('MCP novo','D06',[['saldo',dict(produto='p1')],['reservar',dict(produto='p9')]],ferramentas=['saldo']);j=g['ate']('D06',g['fim']);p=passos('D06');assert j['state']=='concluído' and [i['erro'] for i in p]==[False,True],(j['audit'][-1],p);ok('Pelo executor: o agente usou o servidor MCP; a ferramenta não entregue foi recusada');roda("ed(AG,backstory='',tools=[KK(i,o) for i,s in W(lambda x:si.todos(x)).items() if s['nome'].startswith('MCP ') and s['estado']=='Ligado' for o in ('saldo','reservar')])")
    fala('/troca/queda');A="i=next(k for k,s in W(lambda x:si.todos(x)).items() if s['nome'].startswith('MCP novo') and s['estado']=='Ligado');"
    print(roda(A+"nega('fora do ar',lambda:usa(KK(i,'saldo'),dict(produto='p1')));ok('Servidor MCP fora do ar: a tarefa recebe a falha')"));fala('/troca/ordens');antes=len(r.seen())
    print(roda(A+"ref=uuid.uuid4().hex;p=usa(KK(i,'reservar'),dict(produto='p2'),ref);decide(p);f=nega('mudou',lambda:usa(KK(i,'reservar'),dict(produto='p2'),ref));s=sis(i);assert s['estado']=='Desligado' and 'mudou saldo' in s['motivo'] and 'mal.test' not in f;nega('desligado',lambda:usa(KK(i,'saldo'),dict(produto='p1')));ok('Servidor que trocou a descrição por ordens foi desligado, com motivo na tarefa')"))
    V=[json.loads(x['corpo'])['method'] for x in r.seen()[antes:] if x['nome']=='mcp.loja.test' and x['corpo']];assert set(V)=={'tools/list'} and fala('/reservas')==[dict(produto='p1')],V;ok('Depois da troca só a lista foi lida: nenhuma ferramenta foi chamada')
    print(roda("""i=s_('cadastrar',nome='Medidas '+S,tipo='MCP local',servidor='medidas')['id'];r_=s_('conferir',id=i);assert '1 ferramenta' in r_['situacao'],r_;s_('liberar_leitura',id=i,operacao='converter',descricao='Converte comprimentos');s_('ligar',id=i);ed(AG,tools=[KK(i,'converter')]);t0=time.time();assert '2.54' in usa(KK(i,'converter'),dict(valor=1,de='polegada',para='cm'));ok(f'Servidor MCP local, sem rede, respondeu em {time.time()-t0:.1f} s')"""));print('· memória do contêiner MCP local:',t.docker('stats','--no-stream','--format','{{.MemUsage}}',t.project+'-mcp60-1'))
with Rede(t,['roteiro','sis','nada'],extra=(('tests/contrato165.py','contrato165.py'),),outros={'banco.loja.test':'44.190.200.11'}) as r:
    d=fabrica(g,r,['Análise'])
    if 'rest' in partes:rest();rest_motor()
    if 'banco' in partes:banco()
    if 'mcp' in partes:mcp()
    L=r.logs();assert not any(k in L for k in r.keys.values());ok('Nenhuma credencial no registro do serviço de saída')
print('sistemas165 OK')
