"""Serviço de saída: o único contêiner com rede externa e o único que tem a chave mestra do cofre.
Cifra a credencial que a API recebe da tela, e só ele decifra, na hora de montar o cabeçalho de um pedido com recibo válido.
Não tem banco nem porta: atende por arquivo de canal. Escreve no registro só destino, tamanho, tempo, situação e hash."""
import base64,hashlib,hmac,http.client,ipaddress,json,os,re,secrets,socket,socketserver,ssl,struct,sys,threading,time
from pathlib import Path
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
import destinos

PATH='/saida/service.sock'
MASTER=Path('/run/secrets/saida_master')
RECEIPT=Path('/run/secrets/saida_recibo')
# Endereço do Mac visto de dentro da VM do laboratório. Só vale para a exceção do servidor de modelos.
MAC_ADDRESS='192.168.5.2'
LINE=200_000;BODY=8*2**20;ANSWER=32*2**20;CONNECT=10;SILENCE=120;SECONDS=600;LIFE=60
PER_DESTINATION=4;TOTAL=12;CLIENTS=24;HELD=40*2**20   # soma dos conteúdos em memória ao mesmo tempo
METHODS=('GET','POST');EXTRA={'anthropic-version'};BACK=('content-type','retry-after','x-request-id','request-id')
# Corpo que não é JSON: só formulário com arquivo, com a divisória que a própria plataforma sorteia.
TYPE=re.compile('multipart/form-data; boundary=forgeia[0-9a-f]{32}')
BORN=time.time()


class No(Exception):
    """Recusa com frase própria. Nunca leva conteúdo, cabeçalho ou credencial."""


NOTES=threading.Lock()
def note(**k):
    """Uma linha por vez: dois envios que terminam juntos não se misturam no registro."""
    with NOTES:sys.stdout.write(json.dumps(k,ensure_ascii=False)+'\n');sys.stdout.flush()
def canon(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def b64(v):return base64.b64encode(v).decode()
def raw(v,limit=20_000):
    if not isinstance(v,str) or len(v)>limit:raise No('Pedido inválido')
    try:return base64.b64decode(v,validate=True)
    except ValueError:raise No('Pedido inválido') from None
def file(path):
    data=path.read_bytes()
    if len(data)!=32:raise SystemExit('Chave do serviço de saída inválida')
    return data
def fingerprint(master):return hmac.digest(master,b'identidade','sha256')[:12].hex()


# ---------- Cofre ----------
def label(e):
    """Dado autenticado: fábrica, escopo, item, versão e destino. Outra linha, outra fábrica ou outro destino não abrem."""
    return canon(dict(v=1,**{k:e[k] for k in ('org','escopo','item','versao','destino')}))
def seal(key,data,aad):n=secrets.token_bytes(12);return n+AESGCM(key).encrypt(n,data,aad)
def unseal(key,data,aad):return AESGCM(key).decrypt(data[:12],data[12:],aad)
def envelope(e):
    if not isinstance(e,dict) or type(e.get('versao')) is not int or any(not isinstance(e.get(k),str) or not 1<=len(e[k])<=80 for k in ('org','escopo','item')):raise No('Pedido inválido')
    if why:=destinos.wrong(e.get('destino')):raise No(why)


class Vault:
    def __init__(s,master):s.master=master;s.id=fingerprint(master)
    def data_key(s,org,key):
        """Chave de dados da fábrica, guardada no banco já protegida pela mestra."""
        if not isinstance(key,dict) or key.get('mestra')!=s.id:raise No('Credencial precisa ser cadastrada de novo')
        try:return unseal(s.master,raw(key.get('cifra')),canon(['fabrica',org,key.get('id')]))
        except InvalidTag:raise No('Credencial precisa ser cadastrada de novo') from None
    def store(s,m):
        e=m.get('envelope');envelope(e);value=m.get('valor');key=m.get('chave')
        if not isinstance(value,str) or not 8<=len(value)<=4096 or not value.isascii() or not value.isprintable() or ' ' in value:raise No('A chave precisa ter de 8 a 4096 caracteres, sem espaço nem quebra de linha')
        if isinstance(key,dict) and key.get('mestra')==s.id:data=s.data_key(e['org'],key)
        else:
            # Primeira credencial da fábrica, ou cópia restaurada em outra instância: nasce uma chave de dados nova.
            data=secrets.token_bytes(32);ident=secrets.token_hex(16)
            key=dict(id=ident,mestra=s.id,cifra=b64(seal(s.master,data,canon(['fabrica',e['org'],ident]))))
        return dict(chave=key,cifra=b64(seal(data,value.encode(),label(e))))
    def open(s,e,key,cipher):
        try:return unseal(s.data_key(e['org'],key),raw(cipher),label(e)).decode()
        except InvalidTag:raise No('Credencial não pertence a esta conexão, fábrica ou destino') from None


# ---------- Recibo ----------
class Receipts:
    """Assinado pela porta de saída da API ou do worker, com prazo curto e um uso só."""
    def __init__(s,key):s.key=key;s.used={};s.lock=threading.Lock()
    def read(s,m,purpose):
        text,mark=m.get('recibo'),m.get('assinatura')
        if not isinstance(text,str) or not isinstance(mark,str) or not text or not mark:raise No('Pedido sem recibo da porta de saída')
        if not hmac.compare_digest(hmac.new(s.key,text.encode(),'sha256').hexdigest().encode(),mark.encode()):raise No('Recibo inválido')
        r=json.loads(text);now=time.time()
        if r.get('tipo')!=purpose:raise No('Recibo de outro tipo')
        # Antes desta partida não há memória dos recibos já usados.
        if not r['emitido']<=now+5 or now>=r['vence'] or r['vence']-r['emitido']>LIFE or r['emitido']<BORN:raise No('Recibo vencido')
        with s.lock:
            s.used={k:v for k,v in s.used.items() if v>now}
            if r['id'] in s.used:raise No('Recibo já usado')
            s.used[r['id']]=r['vence']+5
        return r


# ---------- Rede ----------
def outside(ip):
    """Só endereço público. Nome que resolve para dentro é recusado."""
    a=ipaddress.ip_address(ip)
    if a.version==6 and (a.ipv4_mapped or a.sixtofour or a.teredo or a in ipaddress.ip_network('64:ff9b::/96')):return False
    return a.is_global and not a.is_multicast and not a.is_reserved and not (a.version==6 and a.is_site_local)
def resolve(d):
    if d['nome']==destinos.MAC:return [(socket.AF_INET,(MAC_ADDRESS,d['porta']))]
    try:found=socket.getaddrinfo(d['nome'],d['porta'],type=socket.SOCK_STREAM)
    except (OSError,UnicodeError):raise No('O nome do destino não foi encontrado') from None
    if not found or not all(outside(f[4][0]) for f in found):raise No('O nome do destino aponta para uma rede interna')
    return [(f[0],f[4]) for f in sorted(found,key=lambda f:f[0]!=socket.AF_INET)]
def link(d,call):
    """Conecta no endereço já conferido, sem nova resolução, e confere o certificado pelo nome."""
    last=None
    for family,where in resolve(d)[:4]:
        call.alive();sock=socket.socket(family,socket.SOCK_STREAM);sock.settimeout(CONNECT)
        try:sock.connect(where)
        except OSError as e:last=e;sock.close();continue
        call.hold(sock)
        if d['esquema']=='http':return sock
        context=ssl.create_default_context();context.minimum_version=ssl.TLSVersion.TLSv1_2
        try:safe=context.wrap_socket(sock,server_hostname=d['nome'])
        except ssl.SSLCertVerificationError:raise No('O certificado do destino não é válido') from None
        call.hold(safe);return safe
    raise No('O destino não respondeu a tempo' if isinstance(last,TimeoutError) else 'O destino recusou a conexão')


class Call:
    """Um envio em curso. Pode ser encerrado pelo prazo ou pela emergência."""
    def __init__(s,r):s.r=r;s.why='';s.sock=None;s.lock=threading.Lock()
    def alive(s):
        if s.why:raise No(s.why)
    def hold(s,sock):
        with s.lock:s.sock=sock
        s.alive()
    def cut(s,why):
        with s.lock:
            s.why=s.why or why
            if s.sock:
                # Pela classe de base: a versão TLS solta a cifra antes de fechar, e um envio em curso poderia sair em claro.
                try:socket.socket.shutdown(s.sock,socket.SHUT_RDWR)
                except OSError:pass


class Board:
    """Envios em curso, vagas por destino e paradas recentes."""
    def __init__(s):s.calls=set();s.halts=[];s.lock=threading.Lock()
    @staticmethod
    def hit(halt,r):
        return r['org']==halt['org'] and (halt['escopo']=='Global' or r['etiquetas'].get(halt['escopo'],'').casefold()==halt['alvo'].casefold())
    @staticmethod
    def stopped(halt):return {'Conexão':'A chave desta conexão foi revogada','Pedido':'Pedido cancelado'}.get(halt['escopo']) or 'Interrompido pela parada de emergência'
    def enter(s,r):
        call=Call(r);place=(r['destino']['nome'],r['destino']['porta'])
        with s.lock:
            # Recibo emitido antes da parada e apresentado depois dela também não sai.
            if any(h['quando']>=r['emitido'] and s.hit(h,r) for h in s.halts):raise No(s.stopped(next(h for h in s.halts if h['quando']>=r['emitido'] and s.hit(h,r))))
            if len(s.calls)>=TOTAL or sum(c.r['tamanho'] for c in s.calls)+r['tamanho']>HELD or sum((c.r['destino']['nome'],c.r['destino']['porta'])==place for c in s.calls)>=PER_DESTINATION:raise No('Muitos pedidos ao mesmo tempo para este destino. Tente de novo em instantes')
            s.calls.add(call)
        return call
    def leave(s,call):
        with s.lock:s.calls.discard(call)
    def halt(s,order):
        now=time.time()
        with s.lock:
            s.halts=[h for h in s.halts if h['quando']>now-LIFE-10]+[dict(order,quando=now)]
            found=[c for c in s.calls if s.hit(order,c.r)]
        for c in found:c.cut(s.stopped(order))
        return len(found)


def hide(chunks,key):
    """Repassa os pedaços trocando a credencial por [oculto], mesmo partida entre dois pedaços. Só segura o fim que pode ser o começo dela."""
    if not key:yield from chunks;return
    mark=key.encode();rest=b''
    for part in chunks:
        rest=(rest+part).replace(mark,b'[oculto]')
        keep=next((n for n in range(min(len(mark)-1,len(rest)),0,-1) if mark.startswith(rest[-n:])),0)
        out,rest=(rest[:-keep],rest[-keep:]) if keep else (rest,b'')
        if out:yield out
    if rest:yield rest


class Server(socketserver.ThreadingUnixStreamServer):
    daemon_threads=True;request_queue_size=64
    def __init__(s,path,master,receipt):
        s.vault=Vault(master);s.receipts=Receipts(receipt);s.board=Board();s.gate=threading.BoundedSemaphore(CLIENTS);super().__init__(path,Handler)
    def handle_error(s,request,client):
        # O rastro de um erro poderia trazer o pedido. Fica só o tipo.
        note(falha=type(sys.exc_info()[1]).__name__)


class Handler(socketserver.StreamRequestHandler):
    timeout=SILENCE
    def say(s,v):s.wfile.write(canon(v)+b'\n')
    def handle(s):
        held=False
        try:
            s.connection.settimeout(5);line=s.rfile.readline(LINE);s.connection.settimeout(SILENCE)
            if not line:return
            try:
                m=json.loads(line)
                if not isinstance(m,dict):raise No('Pedido inválido')
                op=m.get('op')
                # Estado e parada não entram na fila dos envios: a emergência precisa passar com o serviço cheio.
                if op not in ('estado','parar'):
                    held=s.server.gate.acquire(timeout=5)
                    if not held:raise No('Serviço de saída ocupado. Tente de novo em instantes')
                if op=='estado':s.say(dict(ok=True,mestra=s.server.vault.id,em_curso=len(s.server.board.calls)))
                elif op=='guardar':s.say(dict(ok=True,**s.server.vault.store(m)))
                elif op=='parar':s.say(dict(ok=True,encerrados=s.server.board.halt(s.server.receipts.read(m,'parar'))))
                elif op=='enviar':s.send(m)
                else:raise No('Pedido inválido')
            except No as e:s.say(dict(ok=False,motivo=str(e)))
            except (ValueError,KeyError,TypeError,AttributeError):s.say(dict(ok=False,motivo='Pedido inválido'))
        except OSError:pass
        finally:
            if held:s.server.gate.release()

    def send(s,m):
        start=time.monotonic();r=None;call=None;status=0;size=0;seen=hashlib.sha256();why='';sent=0;said=False;timer=None
        try:
            r=s.server.receipts.read(m,'enviar');d=r['destino'];cred=r.get('credencial')
            if bad:=destinos.wrong(d):raise No(bad)
            if not destinos.fits(d,r['caminho']) or r['metodo'] not in METHODS:raise No('Caminho fora da lista deste destino')
            if set(r['cabecalhos'])-EXTRA:raise No('Cabeçalho não permitido')
            if r.get('tipo_corpo') and not TYPE.fullmatch(r['tipo_corpo']):raise No('Tipo de conteúdo não permitido')
            sent=r['tamanho']
            if type(sent) is not int or not 0<=sent<=BODY:raise No('Conteúdo maior que o limite de 8 MB')
            # A vaga vem antes do conteúdo: o que passa do teto nem chega a ocupar memória.
            call=s.server.board.enter(r);body=s.rfile.read(sent)
            if len(body)!=sent or hashlib.sha256(body).hexdigest()!=r['hash']:raise No('O conteúdo não é o que a porta de saída autorizou')
            key='';head={'Host':d['nome'] if d['porta']==443 else f"{d['nome']}:{d['porta']}",'Accept-Encoding':'identity','Connection':'close',**r['cabecalhos']}
            if d['nome']==destinos.MAC:head['Host']=f"localhost:{d['porta']}"
            if sent:head.update({'Content-Type':r.get('tipo_corpo') or 'application/json','Content-Length':str(sent)})
            if cred:
                if cred['org']!=r['org']:raise No('Recibo de outra fábrica')
                if cred['destino']!=d or not d['cabecalho']:raise No('Credencial cadastrada para outro destino')
                key=s.server.vault.open(cred,m.get('chave'),m.get('cifra'));name,prefix=destinos.AUTH[d['cabecalho']];head[name]=prefix+key
            elif d['cabecalho']:raise No('Falta a credencial desta conexão')
            timer=threading.Timer(min(SECONDS,max(1,r['segundos'])),call.cut,('O destino passou do tempo limite',));timer.daemon=True;timer.start()
            conn=http.client.HTTPConnection(d['nome'],d['porta']);conn.sock=link(d,call)
            # Modelo local pode levar minutos para abrir e só então escrever. Vale o prazo do pedido.
            conn.sock.settimeout(SECONDS if d['nome']==destinos.MAC else SILENCE)
            conn.putrequest(r['metodo'],r['caminho'],skip_host=True,skip_accept_encoding=True)
            for k,v in head.items():conn.putheader(k,v)
            conn.endheaders(body or None);answer=conn.getresponse();status=answer.status
            if 300<=status<400:raise No('O destino tentou redirecionar o pedido')
            if (answer.getheader('content-encoding') or 'identity')!='identity':raise No('O destino respondeu em formato comprimido')
            clear=lambda v:(v.replace(key,'[oculto]') if key else v)[:200]
            s.say(dict(ok=True,status=status,cabecalhos={k:clear(answer.getheader(k)) for k in BACK if answer.getheader(k)}));said=True
            def parts():
                nonlocal size
                while part:=answer.read1(65536):
                    call.alive();size+=len(part)
                    if size>ANSWER:raise No('Resposta maior que o limite de 32 MB')
                    yield part
                call.alive()
                if answer.length:raise No('A resposta do destino veio pela metade')
            # O texto em JSON pode trazer a barra escapada: a forma escapada também é trocada.
            for part in hide(hide(parts(),key),key.replace('/','\\/') if '/' in key else ''):seen.update(part);s.wfile.write(struct.pack('>I',len(part))+part)
        except No as e:why=str(e)
        except TimeoutError:why='O destino não respondeu a tempo'
        except (OSError,http.client.HTTPException) as e:
            why=type(e).__name__ if isinstance(e,BrokenPipeError) else 'A conexão com o destino caiu'
        finally:
            if timer:timer.cancel()
            if call:
                if call.why:why=call.why
                call.cut('fim');s.server.board.leave(call)
                if call.sock:call.sock.close()
        took=round((time.monotonic()-start)*1000)
        end=dict(ok=not why,motivo=why,status=status,enviados=sent,recebidos=size,ms=took,hash=seen.hexdigest())
        note(**dict(recibo=r and r['id'],destino=r and destinos.address(r['destino']) if r and not destinos.wrong(r.get('destino')) else '',**{k:end[k] for k in ('status','motivo','enviados','recebidos','ms')},pedido=r and r.get('hash'),resposta=end['hash']))
        if said:s.wfile.write(struct.pack('>I',0))
        s.say(end)


def main():
    from environment32 import outbound
    outbound(os.environ)
    Path(PATH).unlink(missing_ok=True)
    with Server(PATH,file(MASTER),file(RECEIPT)) as server:
        note(situacao='no ar',mestra=server.vault.id);server.serve_forever()


if __name__=='__main__':main()
