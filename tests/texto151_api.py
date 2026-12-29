# Parte de tests/texto151.py que roda dentro da API.
from concurrent.futures import ThreadPoolExecutor
ALVOS=[]
for f in op('list')['fichas']:
    if f['capacidades']['texto'] and not f.get('local'):ALVOS.append((f['id'],pronta(f['id'],'ok'),'casa/contrato-1' if f['id']=='OpenRouter' else 'contrato-1'));op('conferir' if f['id']!='Cohere' else 'provar',id=ALVOS[-1][1],**({} if f['id']!='Cohere' else dict(modelo='contrato-1')))
assert len(ALVOS)==10;suite(ALVOS)
P=lambda t='Oi',**k:conversa.Pedido('contrato-1','',[fala(t)],**{'teto':200,**k});res=lambda i:tx(lambda c:[r['info'] for r in c.execute("SELECT DISTINCT ON (registro) info FROM admin_log WHERE area=%s AND tipo='reserva' AND info->'scope'->>'Conexão'=%s ORDER BY registro,seq DESC",(fin112.AREA,i))],A,OWNER)
def falha(tipo,fn):
    try:fn()
    except conversa.Falha as e:assert e.tipo==tipo,(e.tipo,tipo,str(e));return e
    raise AssertionError('não falhou')
def uso(prov,caso):i=pronta(prov,'ok');op('conferir',id=i);op('chave',id=i,valor=K[caso]) if caso!='ok' else 0;marca(i);return i
def marca(i):
    """Conexão tida como verificada antes de o provedor mudar de ideia: é o caso de uso real."""
    def go(c):r=connections.get(c,i);r['situacao']='Verificada';admin.log(c,c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id'],OWNER,CON,'ensaio',dict(item=r))
    tx(go,A,OWNER)
# Parâmetro não aceito: traduzido, avisado ou recusado, nunca calado.
i=uso('Anthropic','ok');r=peca(i,P(temperatura=.3));assert any('Temperatura não enviada' in a for a in r['avisos']),r['avisos'];r=peca(i,P(teto=100000));assert any('Teto de saída reduzido' in a for a in r['avisos'])
from copy import deepcopy
real=fichas.FICHAS['Groq'];fichas.FICHAS['Groq']=g=deepcopy(real);g['parametros']['temperatura']='recusado';j=uso('Groq','ok');e=falha('formato',lambda:peca(j,P(temperatura=.3)));assert 'não aceita' in e.texto;fichas.FICHAS['Groq']=real;ok('Parâmetro não aceito: traduzido, avisado ou recusado, conforme a ficha')
# Formato: o modelo erra uma vez e corrige; cada envio é lançado.
for p in ('OpenAI','Anthropic','Gemini Developer','Mistral'):
    i=uso(p,'json-ruim');r=peca(i,P(esquema=E_),mostra=(lambda t:None) if p=='OpenAI' else None);assert r['correcoes']==1 and r['estruturado']['nota']==1 and r['consumo']['entrada']==200 and len(res(i))==2 and abs(r['valor']['USD']-sum(x['used']['money']['USD'] for x in res(i)))<1e-9,(p,r,len(res(i)))
real=ensaio.responde;assert conversa.conferir('```json\n{"titulo":"a","nota":1}\n```',E_)[0]['nota']==1 and 'nota' in conversa.conferir('{"titulo":"a","nota":0}',E_)[1];ok('Formato fixo: resposta inválida volta com o erro e sai corrigida, com os dois envios lançados')
# Erros: só repete o que pode dar certo, e só a tentativa que respondeu é medida.
i=uso('Groq','passa');naps=[];r=peca(i,P(),dormir=naps.append);assert r['tentativas']==3 and naps==[.5,.5] or r['tentativas']==3,(r['tentativas'],naps);R=res(i);assert sorted(x['state'] for x in R)==['Conciliada','Liberada','Liberada'],[x['state'] for x in R]
for c in ('credencial','saldo'):
    i=uso('OpenAI',c);falha(c,lambda:peca(i,P()));assert [x['state'] for x in res(i)]==['Liberada'] and item(i)['situacao']==('Recusada' if c=='credencial' else 'Sem saldo') and item(i)['impede']
    try:peca(i,P());raise SystemExit('usou conexão recusada')
    except chamada.Recusa:pass
e=falha('contexto',lambda:peca(uso('DeepSeek','contexto'),P()));assert e.tentativas==1;e=falha('indisponivel',lambda:peca(uso('xAI','indisponivel'),P(),dormir=lambda s:None));assert e.tentativas==3;e=falha('limite',lambda:peca(uso('Mistral','limite'),P(),dormir=lambda s:None));assert e.espera==7 and e.tentativas==3
falha('formato',lambda:peca(uso('Groq','formato'),P()));ok('Repetição: três tentativas no que pode dar certo; credencial, saldo e contexto não repetem; recusa em uso tira a conexão de serviço')
# Queda no meio: nada pela metade, consumo lançado como estimado. Antes do primeiro texto, ainda repete.
vistos=[]
for p in ('OpenAI','Anthropic','Gemini Developer','Groq'):
    i=uso(p,'queda');got=[];e=falha('indisponivel',lambda:peca(i,P('Texto comprido para cair no meio da resposta em partes'),mostra=got.append));R=res(i);assert e.parcial and len(R)==(1 if got else 3) and all(x['state']=='Conciliada' and x['measure']=='estimado' and x['used']['money']['USD']>0 for x in R),(p,got,len(R));vistos.append(bool(got))
assert True in vistos and False in vistos,vistos;ok('Queda no meio: falha clara, sem repetir o que já apareceu, e consumo parcial lançado como estimado')
# Cancelar encerra no provedor e lança o parcial.
for p in ('OpenAI','Gemini Developer'):
    i=uso(p,'devagar');stop=chamada.Parada();got=[];end=[]
    def corre():
        try:peca(i,P('Resposta longa o bastante para ser interrompida antes do fim'),mostra=got.append,parada=stop);end.append('inteira')
        except chamada.Cancelado:end.append('cancelada')
        except Exception as e:end.append(repr(e))
    t=threading.Thread(target=corre);t.start()
    while not got:time.sleep(.05)
    t0=time.time();stop();t.join(5);R=res(i);assert end==['cancelada'] and time.time()-t0<3 and [(x['state'],x['measure']) for x in R]==[('Conciliada','estimado')],(p,end,R)
# Provedor mudo: nada chegou, e mesmo assim o corte é na hora. O valor estimado fica reservado, porque ele pode cobrar.
i=uso('Groq','lento');stop=chamada.Parada();end=[]
def mudo():
    try:peca(i,P(),mostra=lambda t:None,parada=stop)
    except chamada.Cancelado:end.append('cancelada')
t=threading.Thread(target=mudo);t.start();time.sleep(1.5);t0=time.time();stop();t.join(6);assert end==['cancelada'] and time.time()-t0<3 and [x['state'] for x in res(i)]==['Sem resposta'],(end,[x['state'] for x in res(i)])
ok('Cancelar: responde em menos de 3 s, também com o provedor em silêncio, e o consumo parcial fica lançado')
# O mesmo pedido não sai nem conta duas vezes.
i=uso('Mistral','ok');peca(i,P(chave='rep-'+S))
try:peca(i,P(chave='rep-'+S));raise SystemExit('repetiu')
except chamada.Recusa as e:assert 'já foi enviado' in str(e)
assert len(res(i))==1;ok('Identificador de repetição: um envio, um lançamento')
# Dez ao mesmo tempo, com teto para menos de dez.
i=pronta('OpenRouter','ok',teto=.002);op('conferir',id=i);one=(chamada.size(P())*1+200*2)/1e6;Q=lambda:conversa.Pedido('casa/contrato-1','',[fala('Oi')],teto=200)
def vai(_):
    try:peca(i,Q());return 'ok'
    except chamada.Recusa as e:return 'teto' if 'teto' in str(e) else str(e)
    except conversa.Falha as e:return e.tipo+' '+e.texto
def reserva(x):fin112.hold(x,'inferência','OpenRouter','casa/contrato-1',0,400,0,dict(conexao=i));return 0
evo.within(A,OWNER,fin112.AREA,reserva)
with ThreadPoolExecutor(10) as pool:out=list(pool.map(vai,range(10)))
gasto=item(i)['gasto'];assert out.count('teto')>0 and out.count('ok')>0 and gasto<=.002 and set(out)<={'ok','teto'},(out,gasto);ok(f"Dez ao mesmo tempo: {out.count('ok')} atendidos, {out.count('teto')} barrados, gasto {gasto:g} de 0.002")
# Consumo medido, cache e desconto visível.
i=uso('OpenAI','ok');r=peca(i,P());assert r['consumo']==dict(entrada=100,saida=20,cache=10,gravado=0,raciocinio=5,medido=True) and r['economia']=='USD 0.000009' and abs(r['valor']['USD']-(90+1+40)/1e6)<1e-9,(r['consumo'],r['economia'],r['valor'])
v=json.dumps(op('list',fin112.AREA),ensure_ascii=False,default=str);assert 'Desconto do cache dos provedores: USD' in v;b=conversa.montar(fichas.FICHAS['Anthropic'],conversa.Pedido('m','regra fixa '*500,[fala('oi')]))[0];assert b['system'][0]['cache_control']['type']=='ephemeral';ok('Consumo medido com cache e raciocínio, e desconto visível em Custos')
print('api OK')
