# Parte de tests/cofre145.py que roda dentro da API da instância descartável.
import hashlib,json,os,threading,time,uuid
from datetime import date,timedelta
from fastapi import HTTPException
import psycopg
import access,admin,cofre,connections,destinos,evo,gov116,people,sec97,sessao
from catalog import connect,dict_row
S=uuid.uuid4().hex[:5];ok=lambda t:print('·',t,flush=True);OWNER=os.environ['O'];K1,K2,K3=json.loads(os.environ['K']);CON,SEC,GOV=connections.AREA,sec97.AREA,gov116.AREA
def tx(fn,p=None,w=None):
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        if p:people.enter(c,p,w)
        return fn(c)
def no(code,part,fn):
    try:fn()
    except HTTPException as e:
        text=json.dumps(e.detail,ensure_ascii=False);assert e.status_code==code and part in text and not any(k in text for k in (K1,K2,K3)),(e.status_code,text);return
    raise AssertionError('não recusou: '+part)
def refused(part,fn):
    try:r=fn()
    except cofre.Refused as e:assert part in str(e) and not any(k in str(e) for k in (K1,K2,K3)),str(e);return
    raise AssertionError('não recusou: '+part+' '+str(r))
def crew(name):
    def go(c):
        F=people.create_factory(c,OWNER,name+' '+S,'Geral','Produto');P=people.add_person(c,F,f'Rui Sá {name[-3:]} {S}');people.link(c,F,P,'Produto',lead=False);c.execute('UPDATE people SET admin=true WHERE person=%s',(P,));return F,P
    return tx(go)
A,PA=crew('Fábrica Farol');B,PB=crew('Fábrica Barco')
def op(area,o,F=None,who=OWNER,**a):return evo.finish(tx(lambda c:admin.manage(c,F or A,who,admin.Operation(area=area,op=o,args=a,expected=access.version(c))),F or A,who))
org=lambda F:tx(lambda c:str(c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id']),F,OWNER)
OA,OB=org(A),org(B);assert cofre.absent()=='' and cofre.master()
new=lambda F=None,prov='Compatível',**k:op(CON,'create',F,**{**dict(provider=prov,account='conta-teste',model='modelo-contrato',region='br',quota=200,expires='2030-01-01'),**k})['id']
AT=dict(onde='internet',nome='bom.contrato.test',porta='8443');con=new();key=lambda i,v,F=None,**k:op(CON,'chave',F,id=i,valor=v,**{**AT,**k})
item=lambda i,F=None:next(r for r in op(CON,'list',F)['records'] if r['id']==i)

# Cadastro: destino e chave conferidos antes de gravar. Nada com endereço por número, http, nome interno ou caminho estranho.
for a,t in ((dict(nome='10.0.0.1'),'nome público'),(dict(nome='44.190.200.10'),'nome público'),(dict(nome='[::1]'),'nome público'),(dict(nome='2130706433'),'nome público'),(dict(nome='localhost'),'nome público'),(dict(nome='db'),'nome público'),(dict(nome='host.lima.internal'),'nome público'),
    (dict(nome='https://bom.contrato.test'),'nome público'),(dict(nome='bom.contrato.test@mal.test'),'nome público'),(dict(porta='22'),'Porta fora'),(dict(porta='x'),'Porta inválida'),(dict(base='/v1?x=1'),'Caminho inválido'),(dict(base='/../x'),'Caminho inválido'),(dict(onde='mac',servidor='5432'),'servidor de modelos')):no(422,t,lambda:key(con,K1,**a))
for v in ('curta','com espaço aqui','linha\nquebrada1',None,'acentuação-longa',['x'*20]):no(422,'chave precisa',lambda:key(con,v))
no(422,'provedor OpenAI',lambda:key(con,K1,nome='api.openai.com',porta='443'));no(422,'destino deste provedor é fixo',lambda:key(new(prov='OpenAI'),K1));assert 'credencial' in item(con) and not item(con)['credencial'] and not item(con).get('destino');no(409,'Cadastre o destino',lambda:op(CON,'conferir',id=con))
pess=op(CON,'create',provider='Claude Code',account='pessoal',model='x',region='br',quota=3,expires='2030-01-01')['id'];no(403,'próprio login',lambda:key(pess,K1))
r=key(con,K1);assert K1 not in json.dumps(r,default=str);v=item(con);assert v['credencial']['final']==K1[-4:] and v['credencial']['situacao']=='Credencial guardada' and v['onde']=='bom.contrato.test:8443' and K1 not in json.dumps(v,default=str)
ok('Destino e chave conferidos no cadastro; a tela recebe só os quatro últimos caracteres')

# Porta de saída: sem fornecedor aprovado, nada sai.
r=op(CON,'conferir',id=con);assert not r['ok'] and 'sem cadastro de fornecedor' in r['texto'],r
def approve(name,F,other):
    i=op(SEC,'vendor',F,name=name,purposes=['modelo'],max_class='Interna',terms='Termos de ensaio lidos',training='não usa',retention='30 dias',suboperators='nenhum',region='Brasil',safeguards='Contrato de ensaio',valid_until='2030-01-01',owner='Marta',evidence='Documento de ensaio')['id'];op(SEC,'vendor_decide',F,other,id=i,result='aprovar',note='Conferido no ensaio');return i
V=approve('bom.contrato.test',A,PA);approve('bom.contrato.test',B,PB)
r=op(CON,'conferir',id=con);assert r['ok'] and r['codigo']==200 and 'não apareceu' not in r['texto'],r;v=item(con);assert v['real'].startswith('Conferido em') and v['credencial']['usada'];ok('Com fornecedor aprovado, a conferência chega ao servidor de contrato')

# Envio direto, com conteúdo, pelo caminho completo: decisão, recibo, credencial e resposta.
D=lambda **k:dict(dict(esquema='https',nome='bom.contrato.test',porta=8443,caminhos=['/v1/models','/v1/chat/completions'],cabecalho='bearer'),**k)
def pair(i,d,path,F=None,body='',method='POST',vendor='bom.contrato.test',**k):
    def go(c):
        o=c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id'];x=evo.Ctx(c,o,F or A,OWNER,SEC,{},0,admin.log);e=sec97.egress(x,vendor,'modelo','Interna',body,envio=dict(destino=d,caminho=path,item=i,metodo=method,ferramenta=CON,**k));assert e['ok'],e['motivo'];return e['envio']
    return tx(go,F or A,OWNER)
try:pair(con,D(),'/v1/chat/completions',body='{"pergunta":"ligue para 11 98888-7777"}');raise SystemExit('dado pessoal saiu')
except AssertionError as x:assert 'Classe Pessoal acima' in str(x)
a=cofre.send(pair(con,D(),'/v1/chat/completions',body='{"pergunta":"quanto dura a colheita"}'));raw=a.read();assert a.status==200 and K1.encode() not in raw and b'[oculto]' in raw and '[oculto]' in a.headers['x-request-id'] and a.end['hash']==hashlib.sha256(raw).hexdigest(),(raw,a.headers)
# Cada caminho de falha do destino tem uma conexão própria, porque a credencial só vale para o destino em que foi cadastrada.
def at(base,F=None,k=K1,**a):i=new(F);key(i,k,F,base='/'+base,**a);return i,D(**{**dict(caminhos=[f'/{base}/models',f'/{base}/chat/completions']),**({'porta':int(a['porta'])} if 'porta' in a else {}),**({'nome':a['nome']} if 'nome' in a else {})})
go=lambda base,read=True,**a:(lambda i,d:(lambda x:x.read(2**26) if read else x)(cofre.send(pair(i,d,d['caminhos'][0],vendor=d['nome'] if d['nome'] in OKV else 'bom.contrato.test',method='GET'))))(*at(base,**a));OKV={'bom.contrato.test'}
raw=go('eco');assert raw==b'antes [oculto] depois',raw
bad,d=at('v1',k=K3);x=cofre.send(pair(bad,d,'/v1/models',method='GET'));raw=x.read();assert x.status==401 and K3.encode() not in raw and b'[oculto]' in raw;ok('Resposta do destino com a chave dentro, inteira ou partida, chega sem ela')
refused('redirecionar',lambda:go('volta'));refused('comprimido',lambda:go('zip'));refused('pela metade',lambda:go('meio'));refused('32 MB',lambda:go('grande'))
refused('certificado',lambda:go('v1',porta='9443'));refused('certificado',lambda:go('v1',nome='outro.contrato.test'))
for n in ('dentro','laco','elo'):refused('rede interna',lambda:go('v1',nome=n+'.contrato.test'))
refused('não foi encontrado',lambda:go('v1',nome='sumiu.contrato.test'));refused('recusou a conexão',lambda:go('v1',porta='8555'));ok('Recusados: redirecionamento, certificado inválido ou de outro nome, nome que resolve para dentro, resposta comprimida, cortada ou grande demais')
t0=time.time();i,d=at('parado');refused('tempo limite',lambda:cofre.send(pair(i,d,'/parado/models',method='GET',segundos=2)).read());assert time.time()-t0<8
i,d=at('lento');x=cofre.send(pair(i,d,'/lento/models',method='GET',segundos=3));t0=time.time();it=x.parts();next(it);assert time.time()-t0<1.5,'o primeiro pedaço esperou o fim'
refused('tempo limite',lambda:list(it));assert time.time()-t0<6;ok('Resposta repassada em pedaços na hora, com prazo total')

# Recibo: sem ele, vencido, repetido, alterado, de outra fábrica, de outro destino ou de outro caminho.
p=pair(con,D(),'/v1/models',method='GET');m,b=p;assert cofre.send(p).read();refused('já usado',lambda:cofre.send(p))
refused('sem recibo',lambda:cofre.send((dict(m,recibo=None),b)));refused('sem recibo',lambda:cofre.send((dict(op='enviar'),b)));refused('Recibo inválido',lambda:cofre.send((dict(m,assinatura='0'*64),b)))
m,b=pair(con,D(),'/v1/models',method='GET');refused('Recibo inválido',lambda:cofre.send((dict(m,recibo=m['recibo'].replace('/v1/models"','/v1/outros"')),b)))
R=json.loads(m['recibo'])
def forged(**k):
    # Assina de propósito com a chave da API: mostra o que o serviço recusa mesmo com assinatura boa.
    import hmac;text=cofre.canon({**R,'id':uuid.uuid4().hex,'emitido':time.time(),'vence':time.time()+20,**k});return dict(m,recibo=text,assinatura=hmac.new(cofre.RECEIPT.read_bytes(),text.encode(),'sha256').hexdigest()),b
refused('vencido',lambda:cofre.send(forged(emitido=time.time()-40,vence=time.time()-10)));refused('vencido',lambda:cofre.send(forged(vence=time.time()+9000)));refused('vencido',lambda:cofre.send(forged(emitido=time.time()+900,vence=time.time()+920)));refused('vencido',lambda:cofre.send(forged(emitido=1,vence=time.time()+5)))
refused('outra fábrica',lambda:cofre.send(forged(org=OB)));refused('outro tipo',lambda:cofre.send(forged(tipo='parar')));refused('fora da lista',lambda:cofre.send(forged(caminho='/v1/files')));refused('outro destino',lambda:cofre.send(forged(destino=D(nome='outro.contrato.test'))));refused('não permitido',lambda:cofre.send(forged(cabecalhos={'X-Copia':'1'})))
for d in (D(nome='44.190.200.10'),D(esquema='http'),D(nome='mac',porta=5432,esquema='http')):refused('',lambda:cofre.send(forged(destino=d)))
refused('não é o que',lambda:cofre.send(forged(tamanho=0,hash='0'*64)));refused('Falta a credencial',lambda:cofre.send(forged(credencial=None)))
assert cofre.send(forged()).read();ok('Recusados: recibo ausente, adulterado, vencido, repetido, de outra fábrica, de outro destino e de outro caminho')

# Linha trocada de fábrica, de item, de versão ou de destino não abre. O serviço de banco também recusa mexer na linha.
def lift(c):return c.execute('SELECT s.*,k.wrapped,k.master FROM vault_secrets s JOIN vault_keys k ON k.org=s.org AND k.id=s.key WHERE s.item=%s AND s.state=%s',(con,'Ativa')).fetchone()
L=tx(lift,A,OWNER);cb=new(B);key(cb,K2,B);LB=tx(lambda c:c.execute("SELECT s.*,k.wrapped,k.master FROM vault_secrets s JOIN vault_keys k ON k.org=s.org AND k.id=s.key WHERE s.item=%s",(cb,)).fetchone(),B,OWNER);assert L['wrapped']!=LB['wrapped']
def as_row(o,i,ver,keyrow,cipher):cr=dict(org=o,escopo='conexao',item=i,versao=ver,destino=D());f,b=forged(org=o,credencial=cr);return dict(f,chave=dict(id=keyrow['key'],cifra=keyrow['wrapped'],mestra=keyrow['master']),cifra=cipher),b
assert cofre.send(as_row(OA,con,1,L,L['cipher'])).read();refused('não pertence',lambda:cofre.send(as_row(OA,con,1,L,LB['cipher'])));refused('de novo',lambda:cofre.send(as_row(OB,cb,1,L,L['cipher'])));refused('não pertence',lambda:cofre.send(as_row(OB,cb,1,LB,L['cipher'])));refused('não pertence',lambda:cofre.send(as_row(OA,con,2,L,L['cipher'])));refused('não pertence',lambda:cofre.send(as_row(OA,cb,1,L,L['cipher'])));refused('de novo',lambda:cofre.send(as_row(OA,con,1,dict(L,master='0'*24),L['cipher'])))
def firm(sql,*v):
    try:tx(lambda c:c.execute(sql,v),A,OWNER)
    except psycopg.Error:return
    raise AssertionError('o banco aceitou: '+sql)
firm('UPDATE vault_secrets SET org=%s WHERE item=%s',OB,con);firm('UPDATE vault_secrets SET destination=%s::jsonb WHERE item=%s',json.dumps(D(nome='mal.test')),con);firm('UPDATE vault_secrets SET cipher=%s WHERE item=%s','x',con);firm('DELETE FROM vault_secrets WHERE item=%s',con);firm("UPDATE vault_keys SET wrapped='"+'x'*60+"'")
n=lambda F:tx(lambda c:c.execute('SELECT count(*) n FROM vault_secrets WHERE item=%s',(con,)).fetchone()['n'],F,OWNER);assert (n(A),n(B))==(1,0);no(404,'',lambda:op(CON,'conferir',B,id=con));no(404,'',lambda:key(con,K2,B));ok('Trocar a linha de fábrica, conexão, versão ou destino faz a leitura falhar; a fábrica B não enxerga nada de A')

# Trocar, revogar e vencer valem no pedido seguinte.
old=pair(con,D(),'/v1/models',method='GET');key(con,K2);v=item(con)['credencial'];assert v['versao']==2 and v['final']==K2[-4:] and op(CON,'conferir',id=con)['ok']
c1=tx(lambda c:c.execute('SELECT version,state,cipher IS NULL vazio FROM vault_secrets WHERE item=%s ORDER BY version',(con,)).fetchall(),A,OWNER);assert [(r['state'],r['vazio']) for r in c1]==[('Trocada',True),('Ativa',False)],c1
assert cofre.send(old).read()   # recibo de antes da troca ainda vale até vencer, só para o mesmo destino
late=pair(con,D(),'/v1/models',method='GET');op(CON,'revogar_chave',id=con);refused('revogada',lambda:cofre.send(late));assert item(con)['credencial']['situacao']=='Credencial revogada';no(409,'Credencial revogada',lambda:op(CON,'conferir',id=con));no(409,'Não há chave ativa',lambda:op(CON,'revogar_chave',id=con));no(409,'Destino e chave',lambda:op(CON,'rotate',id=con))
e=new(expires=str(date.today()+timedelta(1)));key(e,K1)
real=cofre.date
class Later(real):
    @classmethod
    def today(k):return real.today()+timedelta(9)
cofre.date=Later
try:assert item(e)['credencial']['situacao']=='Credencial vencida';no(409,'Credencial vencida',lambda:pair(e,D(),'/v1/models'))
finally:cofre.date=real
g=new();key(g,K1);op(CON,'revoke',id=g);assert item(g)['credencial']['situacao']=='Credencial revogada';no(409,'',lambda:key(g,K1));ok('Trocar, revogar e vencer valem no pedido seguinte, e o valor cifrado antigo é apagado')

# Cópia aberta em outra instância: a mestra é outra.
f=new();key(f,K1);mine=cofre.master
try:
    cofre.master=lambda:'f'*24;assert item(f)['credencial']['situacao']=='Credencial precisa ser cadastrada de novo';no(409,'cadastrada de novo',lambda:op(CON,'conferir',id=f))
finally:cofre.master=mine
ok('Com outra chave mestra, a conexão pede novo cadastro')

# Teto por destino e parada de emergência.
i,d=at('lento');res=[]
def slow(F=None,i=i,d=d):
    try:x=cofre.send(pair(i,d,'/lento/models',F,method='GET',segundos=25));res.append('abriu');list(x.parts());res.append('inteiro')
    except cofre.Refused as e:res.append(str(e))
T=[threading.Thread(target=slow) for _ in range(5)];[x.start() for x in T];time.sleep(2.5);assert sum('Muitos pedidos' in r for r in res)==1 and res.count('abriu')==4,res
t0=time.time();h=op(GOV,'suspend',scope='Fornecedor',key='bom.contrato.test',mode='interromper',reason='Ensaio de emergência');[x.join(10) for x in T];assert time.time()-t0<6 and sum('emergência' in r for r in res)==4 and h['envios_encerrados']==4,(res,h)
r=op(CON,'conferir',id=f);assert not r['ok'] and 'emergência' in r['texto'],r
op(GOV,'resume',who=PA,id=h['parada'],note='Ensaio encerrado');assert op(CON,'conferir',id=f)['ok']
# A parada de uma fábrica não encerra o envio de outra.
res.clear();ib,db=at('lento',B);w=threading.Thread(target=slow,args=(B,ib,db));w.start();time.sleep(1);assert cofre.halt(OA,'Global')==0;ready=pair(f,D(),'/v1/models',method='GET');assert cofre.halt(OA,'Global')==0;refused('emergência',lambda:cofre.send(ready));assert res==['abriu'];assert cofre.halt(OB,'Global')==1;w.join(5);assert 'emergência' in res[-1];ok('A parada corta pedido novo, recibo já emitido e envio em curso, só na fábrica dela')

# Serviço cheio: a parada não espera vaga. Conexões presas ocupam as 24 vagas dos envios.
import socket,ambiente
CONT='x'*(8*2**20-40);held=[]
for _ in range(24):
    m,b=pair(f,D(),'/v1/chat/completions',body='{"p":"cheio"}');q=socket.socket(socket.AF_UNIX);q.connect(ambiente.SERVICES['saida'][0]);q.sendall(cofre.canon(m).encode()+b'\n');held.append(q)   # sem o conteúdo: fica à espera
time.sleep(1);t0=time.time();assert cofre.halt(OA,'Global') is not None and time.time()-t0<3;[q.close() for q in held];time.sleep(1)
# Conferência em curso e chave trocada no meio: o resultado antigo não vale para a chave nova.
tr,_=at('v1');orig=cofre.send
def swap(p):cofre.send=orig;a=orig(p);key(tr,K2);return a
cofre.send=swap
try:op(CON,'conferir',id=tr)
finally:cofre.send=orig
assert item(tr)['real']=='Não verificado',item(tr);ok('A parada passa com o serviço cheio, e a conferência antiga não vale para a chave nova')
# Memória no pior caso aceito: conteúdos de 8 MB ao mesmo tempo, no teto por destino.
def big():
    try:r=cofre.send((lambda m,b:(m,b))(*pair_big()));r.read();res.append('foi')
    except cofre.Refused as e:res.append(str(e))
def pair_big():
    body=CONT.encode();c=json.loads(pair(f,D(),'/v1/chat/completions',body='x')[0]['recibo']);import hmac;base=pair(f,D(),'/v1/chat/completions',body='x')[0]
    text=cofre.canon({**c,'id':uuid.uuid4().hex,'emitido':time.time(),'vence':time.time()+50,'tamanho':len(body),'hash':hashlib.sha256(body).hexdigest()});return dict(base,recibo=text,assinatura=hmac.new(cofre.RECEIPT.read_bytes(),text.encode(),'sha256').hexdigest()),body
res.clear();T=[threading.Thread(target=big) for _ in range(10)];[x.start() for x in T];[x.join(60) for x in T];assert res.count('foi')>=4 and all(r=='foi' or 'Muitos pedidos' in r or 'não está no ar' in r for r in res) and cofre.ask(dict(op='estado')),res;ok(f'Dez conteúdos de 8 MB ao mesmo tempo: {res.count("foi")} enviados, os outros recusados, e o serviço segue no ar')

# O registro guarda destino, tamanho, tempo e hash, nunca a chave.
def dump(c):return json.dumps(c.execute('SELECT * FROM admin_log').fetchall(),default=str)
for F in (A,B):
    s=tx(dump,F,OWNER);assert not any(k in s for k in (K1,K2,K3))
key(con,K2);J=tx(lambda c:(people.system(c),(s:=sessao.start(c,OWNER,A,0,'teste'),sessao.csrf(s)))[1]);print('DADOS '+json.dumps(dict(A=A,B=B,con=con,J=J)));print('api OK')
