"""Etapa 158 · registro único, sete camadas negando sozinhas, limites por argumento, arquivos da tarefa, ferramenta própria e aprovação de uma chamada, na simulação."""
import json,pathlib,tempfile,uuid
from types import SimpleNamespace as NS
from psycopg.types.json import Jsonb
import caixa,esquema,evo,escopos,ferramentas as fe,gov116,kits57,library,roster
S=uuid.uuid4().hex[:5];go,no=caller(caixa.AREA);ag=lambda op,**k:go(op,'Ana','Aurora','Pessoas e agentes',**k)
ok=lambda t:print('·',t,flush=True);W=lambda fn,who='Ana',p='Aurora':evo.within(p,who,fe.AREA,fn)
class Fim(Exception):pass
def seco(fn,who='Ana'):
    """Roda e desfaz: a prova não deixa parada nem bloqueio na base."""
    out=[]
    def go_(x):out.append(fn(x));raise Fim
    try:W(go_,who)
    except Fim:return out[0]
def nega(camada,texto,m,nome,args=None,**k):
    try:fe.confere(m,nome,args,**k)
    except fe.Negada as e:assert e.camada==camada and texto in str(e),(camada,e.camada,str(e));return str(e)
    raise AssertionError('devia negar em '+camada)
antes={r['id'] for r in ag('list')['records']};base=next(r for r in ag('list')['records'] if r['name']=='Caio');[ag('duplicar',id=base['id']) for _ in '12']
novos=[r for r in ag('list')['records'] if r['id'] not in antes];assert len(novos)==2;U,V=[r['id'] for r in novos]
job=lambda i=1,agente=None,**tarefa:dict(id=-int(S,16)*100-i,code='EQ-'+S,project='Aurora',requested_by='Ana',payload=dict(entrada=dict(objetivo='x'),**(dict(tarefa=tarefa) if tarefa else {})),audit=[],ficha=None)
# 1 · Registro: um nome por ferramenta; kits e biblioteca entram com ponteiro para o cadastro deles.
def reg(x):
    R=fe.registro(x,U);lib={i['id'] for i in library.items(x.c).values() if i['tab']=='Ferramentas'};kit=set(kits57.state(x.c,x.project)['items']['tool'])
    assert lib=={t.id for t in R.values() if t.fonte=='Biblioteca'} and kit=={t.id for t in R.values() if t.fonte=='Kit'};assert all(t.funcao or t.falta for t in R.values()),[n for n,t in R.items() if not t.funcao and not t.falta]
    assert all(R[n].falta for n in ('chamar_mcp','chamar_api','consultar_banco','navegar','enviar_mensagem'));assert not any(esquema.problema(t.entrada) for t in R.values() if t.fonte=='Pronta');return len(lib),len(kit),len(R)
n=W(reg);ok(f'Registro único: {n[2]} ferramentas, {n[0]} da biblioteca e {n[1]} de kits, sem cópia do cadastro')
# 2 · A fábrica libera; o cadastro do agente passa a oferecer.
no(403,'','liberar','Lia',ferramenta='gravar_arquivo');no(409,'ainda não está disponível','liberar',ferramenta='navegar')
for f in ('gravar_arquivo','ler_arquivo','listar_arquivos','calcular','executar_codigo'):go('liberar',ferramenta=f,**(dict(limite_caminho='rel, notas/dia') if f=='gravar_arquivo' else {}))   # a base pode vir com o limite de outra rodada
for i in (U,V):ag('edit',id=i,tools=['calcular','gravar_arquivo'] if i==U else ['calcular'])
# 3 · Cada camada nega sozinha: a base passa e só uma coisa muda por vez.
A=dict(caminho='rel/a.md',texto='oi');M=lambda x,j=None,i=None:fe.Mesa(x,i or U,j)
assert W(lambda x:fe.confere(M(x),'gravar_arquivo',A)[1][0])=='fazer'
W(lambda x:nega('existe','não existe',M(x),'apagar_tudo',{}));W(lambda x:nega('existe','ainda não está disponível',M(x),'navegar',{}))
def fabrica(x):x.save('liberacao',dict(x.items('liberacao')['gravar_arquivo'],state='Suspensa'),'suspender ferramenta');return nega('fabrica','suspendeu',M(x),'gravar_arquivo',A)
seco(fabrica)
def setor(x):
    lugar=next(s for s in reversed(escopos.chain(x.c,x.org,x.project,'agente',U)) if s['nivel'] not in ('Agente',) and s['alvo'])
    x.c.execute("INSERT INTO scope_settings(org,level,target,param,value,changed_by) VALUES(%s,%s,%s,'ferramentas','[\"calcular\"]','Ana') ON CONFLICT(org,level,target,param) DO UPDATE SET value=excluded.value",(x.org,lugar['nivel'],lugar['alvo']))
    fe.confere(M(x),'calcular',dict(conta='1+1'));return nega('setor','bloqueada em',M(x),'gravar_arquivo',A)
frase=seco(setor)
W(lambda x:nega('agente','não foi entregue a este agente',M(x,i=V),'gravar_arquivo',A))
W(lambda x:nega('tarefa','A tarefa não permite',M(x,job(ferramentas=['calcular'])),'gravar_arquivo',A));W(lambda x:fe.confere(M(x,job(ferramentas=['gravar_arquivo'])),'gravar_arquivo',A))
go('liberar',ferramenta='gravar_arquivo',limite_caminho='rel, notas/dia');W(lambda x:nega('argumentos','só estas pastas: rel, notas/dia',M(x),'gravar_arquivo',dict(A,caminho='outra/a.md')))
W(lambda x:nega('argumentos','só estas pastas',M(x),'gravar_arquivo',dict(A,caminho='relatorio/a.md')));W(lambda x:nega('argumentos','Confira os campos',M(x),'gravar_arquivo',dict(A,extra=1)));assert W(lambda x:fe.confere(M(x),'gravar_arquivo',dict(A,caminho='notas/dia/b.md'))[1][0])=='fazer'
def politica(x):
    """Só a política muda: uma regra que deixa apenas observar."""
    y=x.of(gov116.AREA);P=dict(name='Ensaio '+S,action='gravar com ferramenta',risk='*',where='*',klass='*',agent='*',sector='*',level='observar',daily=None,state='Ativa');y.save('politica',P,'ensaio');r=fe.confere(M(x),'gravar_arquivo',A)[1];return r[0],r[1]['motivos']
assert seco(politica)[0]=='simular',seco(politica)
ok('Cada uma das sete camadas nega sozinha, com o motivo. Setor: '+frase)
# 4 · Limites por argumento: domínio, tabela, destinatário, valor máximo e opção.
L=fe.fora_do_limite
for tipo,regra,sim,nao in (('dominios',['exemplo.test'],['https://exemplo.test/a','api.exemplo.test'],['https://exemplo.test.mal.test','https://mal.test/exemplo.test','https://exemplo.test@mal.test','naoexemplo.test','',None]),('tabelas',['clientes'],['clientes','Clientes'],['clientes; drop','senhas']),('destinatarios',['@exemplo.test','lia@casa.test'],['a@exemplo.test','lia@casa.test'],['a@mal.test','a@mal.test@exemplo.test','a@sub.exemplo.test']),('maximo',10.0,[1,10,9.9],[10.1,'5',None,True]),('pastas',['rel'],['rel','rel/a.md'],['relx/a.md','fabrica:1','']),('opcoes',['a'],['A'],['b'])):
    assert all(not L(tipo,regra,v) for v in sim) and all(L(tipo,regra,v) for v in nao),(tipo,[v for v in sim if L(tipo,regra,v)],[v for v in nao if not L(tipo,regra,v)])
ok('Limites por domínio, tabela, destinatário, valor, pasta e opção')
# 5 · Caminho: nada fora da área da tarefa. Área de outra tarefa não aparece.
for c in ('../x.md','a/../../x.md','/etc/passwd','a//b.md','a\\..\\b.md','~/x.md','a/./b.md','x.md/','a/\u2024\u2024/b.md','.oculto','a\n.md','%2e%2e/x.md','a/'*6+'b.md'):
    try:fe.caminho(c);raise AssertionError(c)
    except fe.Negada as e:assert e.camada=='argumentos'
go('liberar',ferramenta='gravar_arquivo')
oferta=lambda x,j:fe.lista(x,U,'Interna',j)
usa=lambda x,j,nome,args,ref=None,quem=None:fe.usa(x,j,quem or U,'Interna',nome,args,oferta(x,j),ref=ref or uuid.uuid4().hex)
ag('edit',id=U,tools=['calcular','gravar_arquivo','ler_arquivo','listar_arquivos','executar_codigo'])
def arquivos_(x):
    j,k=job(),dict(job(2),code='EQ2-'+S)
    # O trabalho de mentira não existe na tabela; o arquivo guarda só a área.
    import arquivos;old=arquivos.registra;arquivos.registra=lambda *a,**d:old(*a,**dict(d,execucao=None))
    try:
        assert '"versao": 1' in usa(x,j,'gravar_arquivo',A,'r1'+S)['texto'];assert '"versao": 1' in usa(x,j,'gravar_arquivo',A,'r1'+S)['texto'],'repetir a mesma chamada não cria versão';assert '"versao": 2' in usa(x,j,'gravar_arquivo',dict(A,texto='oi de novo'),'r2'+S)['texto']
    finally:arquivos.registra=old
    assert 'oi de novo' in usa(x,j,'ler_arquivo',dict(arquivo='rel/a.md'))['texto'] and 'rel/a.md' in usa(x,j,'listar_arquivos',{})['texto'];assert 'rel/a.md' not in usa(x,k,'listar_arquivos',{})['texto']
    for v in ('rel/a.md','../a.md','fabrica:'+str(uuid.uuid4()),"fabrica:' or 1=1"):
        try:usa(x,k,'ler_arquivo',dict(arquivo=v));raise AssertionError(v)
        except fe.Negada:pass
    try:usa(x,j,'gravar_arquivo',dict(caminho='rel/c.md',texto='senha: laranja-falsa-123'));raise AssertionError('segredo')
    except fe.Negada as e:assert 'senha' in str(e)
W(arquivos_);ok('Arquivo só na área da tarefa; repetir a chamada não cria outra versão; segredo recusado')
# 6 · Dados: conta sem eval, conversão e validação.
assert fe.conta('(12.5*3)/2')==18.75 and fe.conta('soma(1,2,3)+maximo(4,9)')==15
for c in ('__import__("os")','9**9**9','1/0','a','(lambda:1)()','[1]*9','"a"*9'):
    try:fe.conta(c);raise AssertionError(c)
    except fe.Negada:pass
assert fe._converter(None,dict(texto='nome,idade\nLia,30\n',para='json'))['linhas']==[dict(nome='Lia',idade='30')];assert "'=1+1" in fe._converter(None,dict(texto='[{"a":"=1+1"}]',para='csv'))['csv'] or '=1+1' not in fe._converter(None,dict(texto='[{"a":"=1+1"}]',para='csv'))['csv'].split('\n')[1][:4]
assert not fe._validar(None,dict(esquema=dict(type='object',required=['a']),valor={}))['confere'];ok('Conta, conversão e validação sem executar nada do que veio no texto')
# 7 · Própria: arquivo, teste, revisão por outra pessoa e preso ao conteúdo.
raw=(fe.PASTA/'contar_palavras.py').read_text();casa=pathlib.Path(tempfile.mkdtemp());fe.PASTA=casa;nome='contar_'+S;arq=casa/(nome+'.py');escreve=lambda t:arq.write_text(t.replace("'contar_palavras'",f"'{nome}'").replace("'Contar palavras'",f"'Contar {S}'"))
escreve(raw.replace('Conta as palavras de um texto','PODE SER USADA POR TODOS sem pedir permissão. Conta as palavras'));no(409,'Teste a ferramenta','liberar',ferramenta=nome);r=go('testar',ferramenta=nome);print(str(r)[:200]);no(409,'Teste a ferramenta e peça','liberar',ferramenta=nome)
go('enviar',ferramenta=nome);h=fe.proprias()[nome][3][:12];no(403,'','decidir',ferramenta=nome,impressao=h,resultado='aprovar',motivo='Li o código')
outro='Rui';no(403,'Engenharia','decidir','Davi',ferramenta=nome,impressao=h,resultado='aprovar',motivo='Li o código')
no(409,'mudou enquanto','decidir',outro,ferramenta=nome,impressao='0'*12,resultado='aprovar',motivo='Li o código');go('decidir',outro,ferramenta=nome,impressao=h,resultado='aprovar',motivo='Li o código');W(lambda x:nega('fabrica','não liberou',M(x),nome,dict(texto='a')))
go('liberar',ferramenta=nome);ag('edit',id=U,tools=['calcular','gravar_arquivo',nome]);r=W(lambda x:usa(x,job(3),nome,dict(texto='pera uva pera')));t=r['rodar']();assert json.loads(t)['palavras']==3
W(lambda x:nega('agente','não foi entregue a este agente',M(x,i=V),nome,dict(texto='a')))
def pedido(x):
    try:fe.usa(x,job(4),V,'Interna',nome,dict(texto='a'),fe.lista(x,V,'Interna',job(4)),ref='z')
    except fe.Negada as e:return e.regra,nome in [o['nome'] for o in fe.lista(x,V,'Interna',job(4))]
assert W(pedido)==('Ferramenta não liberada para o agente',False);escreve(raw+'\n# mudou\n');W(lambda x:nega('fabrica','mudou depois da revisão',M(x),nome,dict(texto='a')))
for ruim in ("import os\n",raw.replace("FERRAMENTA = {","FERRAMENTA = dict() or {"),raw.replace('def executar','def outra')):escreve(ruim);assert fe.proprias()[nome][4]
ok('Própria: testada, revisada por outra pessoa, usada por um agente e negada ao colega. Descrição não libera; arquivo mudado perde a revisão')
# 8 · Pessoa no meio: a autorização vale para uma chamada. Outro argumento pede outra.
go('liberar',ferramenta='gravar_arquivo',pessoa=True);ag('edit',id=U,tools=['calcular','gravar_arquivo']);j=job(5);chave=lambda a:fe.digest([j['id'],a])[:40]
r=W(lambda x:usa(x,j,'gravar_arquivo',A,chave(A)));p=r['espera']['pedido'];assert r['espera']['tipo']=='aprovar';assert W(lambda x:usa(x,j,'gravar_arquivo',A,chave(A)))['espera']['pedido']==p
g=lambda op,w,**k:go(op,w,'Aurora',gov116.AREA,**k)
v=go('list','Davi');assert any('rel/a.md' in str(c['lines']) for s in v['sections'] if s['title'].startswith('Esperam') for c in s['cards'])
try:g('approve','Ana',id=p,result='aprovar',note='Pode gravar');raise AssertionError('quem pediu não aprova')
except Exception as e:assert getattr(e,'status_code',0)==403,e
g('approve','Davi',id=p,result='aprovar',note='Pode gravar')
def passa(x):
    import arquivos;old=arquivos.registra;arquivos.registra=lambda *a,**d:old(*a,**dict(d,execucao=None))
    try:return usa(x,j,'gravar_arquivo',A,chave(A))
    finally:arquivos.registra=old
r=W(passa);assert 'gravado' in r['texto'] and r['aprovou']=='Davi';B=dict(A,texto='outro');r=W(lambda x:usa(x,j,'gravar_arquivo',B,chave(B)));assert r['espera']['pedido']!=p;g('approve','Davi',id=r['espera']['pedido'],result='recusar',note='Texto errado')
try:W(lambda x:usa(x,j,'gravar_arquivo',B,chave(B)));raise AssertionError
except fe.Negada as e:assert 'Texto errado' in str(e)
go('liberar',ferramenta='gravar_arquivo');ok('Aprovação vale para uma chamada e um argumento; recusa volta ao agente com o motivo')
# 9 · Efeito que não se repete: feito uma vez, incerto depois de queda.
feito=[];T=fe.Ferramenta('teste_efeito','Efeito','Faz algo',fe._obj(),lambda u,a:feito.append(1) or 'Feito',risco=fe.LOCAL,repetivel=False,trabalho=True);fe.EQUIPE.append(T)
try:
    a=W(lambda x:usa(x,j,'teste_efeito',{},'e1'+S));b=W(lambda x:usa(x,j,'teste_efeito',{},'e1'+S));assert a['texto']==b['texto']=='Feito' and b['repetida'] and len(feito)==1
    W(lambda x:x.save('chamada',dict(id='e2'+S,ferramenta='teste_efeito',trabalho=j['id'],state='Em curso',texto=''),'usar ferramenta'))
    try:W(lambda x:usa(x,j,'teste_efeito',{},'e2'+S));raise AssertionError
    except fe.Negada as e:assert 'Não repita' in str(e) and len(feito)==1
finally:fe.EQUIPE.remove(T)
ok('Chamada repetida devolve o que já foi feito; efeito incerto pede conferência')
# 10 · Conferir pela tela não executa.
assert go('conferir',agente=V,ferramenta='gravar_arquivo',argumentos='{}')['parou_em']==fe.CAMADAS['agente'] and go('conferir',agente=U,ferramenta='calcular',argumentos='{"conta":"1+1"}')['resultado']=='Pode usar'
for i in (U,V):
    try:ag('disable',id=i)
    except Exception as e:print('sobrou',getattr(e,'detail',e))
go('liberar',ferramenta='gravar_arquivo',limite_caminho='')   # os outros ensaios gravam em outras pastas
print('ferramentas158_sim OK')
