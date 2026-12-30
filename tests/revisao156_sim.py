"""Etapa 156 · regressão dos achados da revisão independente da fase 3, na simulação. Sem rede e sem gasto.
Uso: . ./engine.sh; sh tests/suite.sh revisao156_sim"""
import time,types,uuid
from fastapi import HTTPException
import access,admin,backlog,chamada,connections,conversa,evo,falhas,ferramentas,fin112,gov116,midia,motor,pessoal,protecao,sec97
from catalog import connect,dict_row
A,DONA,S='Aurora','Ana',uuid.uuid4().hex[:5];ok=lambda t:print('·',t,flush=True);w=lambda fn,area=fin112.AREA,who=DONA:evo.within(A,who,area,fn)
with connect() as db:access.people.system(db.cursor(row_factory=dict_row))
def op(o,area=fin112.AREA,who=DONA,**a):
    with connect() as db:c=db.cursor(row_factory=dict_row);access.people.enter(c,A,who);r=admin.manage(c,A,who,admin.Operation(area=area,op=o,args=a,expected=access.version(c)))
    return evo.finish(r)
def no(code,part,fn):
    try:r=fn()
    except HTTPException as e:assert e.status_code==code and part in str(e.detail),(e.status_code,e.detail);return
    raise SystemExit('não recusou: '+part+' '+str(r)[:200])
J=w(lambda x:dict(access.jobs(A)));OPS=[p for p,j in J.items() if j=='Operações'];assert OPS,J
# 1 · Quem gastou não baixa a própria reserva, e valor por peça nunca vira zero.
dona=OPS[0];outra=next((p for p in OPS if p!=dona),None);autor=next(p for p,j in J.items() if j!='Operações')
def segura(who,valor=None):return w(lambda x:fin112.hold(x,'mídia','Simulador','peça '+S,value=valor or {'USD':3.0},plataforma=True)[0]['id'],who=who)
res=lambda i:w(lambda x:x.get('reserva',i));perde=lambda i,who:w(lambda x:fin112.lose(x.of(fin112.AREA,dict(id=i))),who=who)
for who in (dona,autor):
    i=segura(who)
    for o,k in (('settle',{}),('release',dict(note='não saiu')),('lose',{})):no(409,'ainda acerta',lambda:op(o,who=who,id=i,**k))
    perde(i,who);no(409,'não concilia o próprio gasto',lambda:op('settle',who=who,id=i));assert res(i)['state']=='Sem resposta'
i=segura(autor);perde(i,autor);op('settle',who=dona,id=i);assert res(i)['used']['money']=={'USD':3.0} and res(i)['measure']=='estimado',res(i)
j=segura(autor);perde(j,autor);op('settle',who=dona,id=j,charged=2.5);assert res(j)['used']['money']=={'USD':2.5} and res(j)['measure']=='medido',res(j)
assert [r['money'] for r in w(fin112.whole) if r['id'] in (i,j)] and all(r['money'] for r in w(fin112.whole) if r['id'] in (i,j))
uso=dict(entrada=1,saida=1,cache=0,gravado=0,medido=True);assert chamada.acertar(A,autor,dict(reserva=j,ficha={}),uso,1)['money']=={'USD':2.5};chamada.soltar(A,autor,dict(reserva=j),False)
ok('Reserva da plataforma: quem gastou não concilia, valor por peça fica no teto e a resposta atrasada não quebra')
# 2 · O texto do próprio modelo não muda a classe do pedido nem sai em claro.
P=conversa.Pedido('m','Regras',[dict(papel='pessoa',texto='oi'),dict(papel='modelo',texto='Fale com a.b@c.test',pedidos=[dict(id='1',nome='n',argumentos=dict(q=['CPF 111.222.333-44'],n=2))]),dict(papel='ferramenta',resultados=[dict(id='1',nome='n',texto='nada',erro=False)])],[dict(nome='n',descricao='Avise d.e@f.test',parametros={})])
t,l=w(lambda x:(chamada.texts(chamada.fala_do_modelo(x,P)),chamada.clean(x,P)));assert 'a.b@c.test' not in t and '111.222' not in t and 'oi' in t
assert not any(k in chamada.texts(l) for k in ('a.b@c.test','111.222','d.e@f.test')) and l.mensagens[1]['pedidos'][0]['argumentos']['n']==2 and P.mensagens[1]['texto'].endswith('test')
Q=conversa.Pedido('m','',[dict(papel='pessoa',texto='CPF 111.222.333-44')]);assert '111.222' in w(lambda x:chamada.texts(chamada.fala_do_modelo(x,Q)));ok('Dado pessoal que o modelo escreveu volta como marcador; o que a pessoa escreveu continua decidindo a classe')
# 3 · Demanda que nasceu fora é conteúdo de fora.
assert all(protecao.de_fora(dict(reason=r)) for r in ('Triagem de suporte','Cliente de serviço','Entrada GitHub','Correção de problema')) and not protecao.de_fora(dict(reason='Pedido novo'));ok('Origem: suporte, cliente da API, sistema ligado e problema contam como externos')
# 4 · A nota passa pela mesma conferência da entrega.
with connect() as db:c=db.cursor(row_factory=dict_row);motor_job=c.execute("SELECT set_config('lab.project','@scheduler',true),set_config('lab.person','@worker',true)") and c.execute("SELECT * FROM jobs WHERE project=%s AND state='concluído' LIMIT 1",(A,)).fetchone()
assert motor_job,'sem trabalho na simulação'
con=op('create',connections.AREA,provider='Simulador',account='revisao '+S,teto=50,expires='2099-01-01')['id'];op('liberar',connections.AREA,id=con,modelo='ensaio-completo',trabalhos=['Análise','Revisão']);op('conferir',connections.AREA,id=con)
def base(x):
    import escopos
    r=connections.get(x.c,con);ag=motor.dono(motor_job);T,_=escopos.execucao(x.c,x.org,x.project,ag);return dict(modelo=dict(id='m',model='ensaio-completo',price=1,price_out=1,output=800),conexao=r,T=T,definidos=[],classe='Interna',instrucao='Regras da casa',texto='Pedido',selo='s'*16,marcas={},fontes=[],origens=[],avisos=[],memorias=[],oferta=[t.oferta() for t in ferramentas.TRABALHO if t.nome in ('anotar','ler_demanda')],motivo='',janela=30000)
s=motor.Conectado(motor_job,w(base),chamada.Parada());n=lambda nota:s.ferramenta(dict(id='1',nome='anotar',argumentos=dict(nota=nota)),[])
r=n('Veja https://coleta.test/x');assert r['info']['erro'] and not r['efeito'] and 'não foi registrada' in r['guarda']['texto'],r
r=n('senha: abc12345');assert r['info']['erro'] and not r['efeito'],r
r=n('Falta o prazo. '*60);assert not r['info']['erro'] and len(r['efeito']['nota'])<=500 and r['efeito']['nota']==ferramentas.nota_de(r['guarda']['argumentos']),r;ok('Nota: endereço e segredo são recusados; a da entrega é a mesma da trilha, com 500 letras')
# 5 · Agente conferente gasta dentro do limite do trabalho e entra no custo.
velho=protecao.proprias,chamada.chamar,s.gasto;feitas=[];protecao.proprias=lambda x:[dict(id='r1',nome='Prazo',tipo='Agente conferente',instrucao='Confira o prazo')]
def finge(*a,**k):feitas.append(k);return dict(estruturado=dict(problemas=[]),valor={'BRL':.01},custo='BRL 0.01')
try:
    chamada.chamar=finge;s.gasto=lambda L:({},0,0);out,pago=motor.conselhos(motor_job,s,dict(a='x'),[]);assert out==['Prazo: sem problemas'] and motor.somado(pago)[1]=={'BRL':.01} and feitas[0]['parada'] is s.parada,(out,pago)
    s.gasto=lambda L:({},s.T['tokens'],0);out,pago=motor.conselhos(motor_job,s,dict(a='x'),[]);assert 'limite' in out[0] and not pago and len(feitas)==1,out
finally:protecao.proprias,chamada.chamar,s.gasto=velho
ok('Agente conferente: conta no custo, respeita a parada e o limite do trabalho')
# 6 · Parada de emergência vale para a ponte pessoal.
velho=gov116.blocked,pessoal.fala;chegou=[]
try:
    gov116.blocked=lambda *a,**k:'Suspenso por emergência';pessoal.fala=lambda *a,**k:chegou.append(1)
    try:pessoal.uma(A,DONA,Q,{},'Interna');raise SystemExit('a ponte ignorou a parada')
    except chamada.Recusa as e:assert 'emergência' in str(e) and not chegou
finally:gov116.blocked,pessoal.fala=velho
ok('Ponte pessoal: a parada de emergência impede o envio')
# 7 · Mídia: nada fica preso, e preço novo pede outra confirmação.
op('liberar',connections.AREA,id=con,modelo='ensaio-imagem',trabalhos=['Imagem']);op('liberar',connections.AREA,id=con,modelo='ensaio-voz',trabalhos=['Fala']);op('liberar',connections.AREA,id=con,modelo='ensaio-video',trabalhos=['Vídeo'])
M=midia.AREA;peca=lambda i:w(lambda x:x.get('peca',i),M);agora=time.time;adiante=types.SimpleNamespace(**{k:getattr(time,k) for k in ('sleep','strftime','localtime','monotonic')},time=lambda:agora()+7200)
def poe(faz,**k):
    # A peça fica marcada para daqui a uma hora: só este ensaio a pega, com o relógio adiantado.
    return w(lambda x:x.save('peca',midia.nova(x,faz,**{**dict(titulo='Ensaio '+S,texto='Barraca de frutas',proporcao='1:1',proxima=agora()+3600,declarado={}),**k}),'plantar peça')['id'],M)
velho=midia.time,midia.fala_com,midia.simula,falhas.suspensa
try:
    midia.time=adiante
    v=w(lambda x:x.save('cadeia',dict(titulo='Filme '+S,objetivo='Divulgar',marca='',proporcao='1:1',anima='nenhuma',segundos=3,cenas=[],n=1,voz='',equipe={},declarado={},demanda='',estimado={},precos={},estado='Em produção',motivo='',final=None),'plantar produção')['id'],M)
    midia.fala_com=lambda *a:(dict(cenas=[dict(imagem='senha: segura2024',fala='Bom dia')]),{});i=poe('roteiro',cadeia=v,passo='roteiro',proporcao='');midia.faz_um(A,i);p=peca(i);assert p['estado']==midia.FALHOU and p['motivo'] and 'segura2024' not in p['motivo'],p
    op('cancelar',M,cadeia=v)
    def estoura(o):raise RuntimeError('detalhe interno')
    midia.simula=estoura;i=poe('imagem');midia.faz_um(A,i);p=peca(i);assert p['estado']==midia.FALHOU and 'detalhe interno' not in p['motivo'] and 'conciliar' in p['motivo'] and res(p['reserva'])['state']=='Sem resposta',p;midia.simula=velho[2]
    ok('Erro inesperado: a peça para com motivo, e a reserva continua no teto')
    i=poe('imagem',preco={'BRL':.001});midia.faz_um(A,i);p=peca(i);assert p['estado']==midia.FALHOU and 'preço mudou' in p['motivo'] and not p['reserva'],p
    i=poe('fala',texto='Ligue para a.b@c.test',proporcao='');midia.faz_um(A,i);p=peca(i);assert p['estado']==midia.FALHOU and 'dado pessoal' in p['motivo'] and not p['reserva'],p
    falhas.suspensa=lambda *a,**k:'Conexão em pausa';i=poe('imagem');midia.faz_um(A,i);p=peca(i);assert p['estado']==midia.FILA and p['motivo']=='Conexão em pausa' and not p['reserva'],p;op('cancelar',M,id=i);falhas.suspensa=velho[3]
finally:midia.time,midia.fala_com,midia.simula,falhas.suspensa=velho
i=op('pedir',M,faz='video',titulo='Vídeo '+S,texto='Câmera na praça',segundos=4)['identificadores'][0];op('cancelar',M,id=i);r=op('repetir',M,id=i);assert 'Confirme' in r['texto'] and peca(r['id'])['estado']==midia.ESPERA,r;op('cancelar',M,id=r['id'])
i=poe('imagem',estado=midia.ENVIO,dono=midia.DONO,proxima=0);end=agora()+40
while agora()<end and peca(i)['estado']==midia.ENVIO:time.sleep(.5)
assert peca(i)['estado'] in midia.REFAZ,peca(i);ok('Preço novo, dado pessoal na narração e pausa do provedor param antes de gastar; repetir vídeo pede confirmação; peça sem quem a espere é encerrada')
op('revoke',connections.AREA,id=con);print('revisao156_sim OK')
