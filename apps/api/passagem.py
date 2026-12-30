"""Duas passagens do serviço de saída que não são um pedido e uma resposta: a escuta do Slack (Socket Mode) e a saída do navegador.
A escuta só confirma ao Slack o que a plataforma já gravou. A saída do navegador é um túnel cifrado, aberto só para os domínios do recibo."""
import base64,hashlib,http.client,json,os,re,secrets,select,socket,socketserver,struct,threading,time
from urllib.parse import urlsplit

PATH='/passagem/proxy.sock'
WSS=re.compile(r'(?:[a-z0-9-]+\.)+slack\.com')
QUADRO=2**20;TUNEL=60*2**20;TUNEIS=48


# ---------- Slack ----------
class Fio:
    """O necessário do WebSocket (RFC 6455) para receber texto e responder."""
    def __init__(s,sock,host,path):
        s.sock=sock;s.buf=b'';key=base64.b64encode(secrets.token_bytes(16)).decode()
        sock.sendall(f'GET {path} HTTP/1.1\r\nHost: {host}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n'.encode())
        while b'\r\n\r\n' not in s.buf:
            part=sock.recv(4096)
            if not part or len(s.buf)>16384:raise OSError
            s.buf+=part
        head,s.buf=s.buf.split(b'\r\n\r\n',1);L=head.decode('latin-1').split('\r\n');H={k.strip().lower():v.strip() for k,_,v in (l.partition(':') for l in L[1:])}
        if ' 101 ' not in L[0]+' ' or H.get('sec-websocket-accept')!=base64.b64encode(hashlib.sha1((key+'258EAFA5-E914-47DA-95CA-C5AB0DC85B11').encode()).digest()).decode():raise OSError
    def exato(s,n):
        while len(s.buf)<n:
            part=s.sock.recv(65536)
            if not part:raise OSError
            s.buf+=part
        v,s.buf=s.buf[:n],s.buf[n:];return v
    def manda(s,op,data):
        m=secrets.token_bytes(4);n=len(data);s.sock.sendall(bytes([0x80|op])+(bytes([0x80|n]) if n<126 else b'\xfe'+struct.pack('>H',n))+m+bytes(b^m[i%4] for i,b in enumerate(data)))
    def texto(s):
        """Próxima mensagem inteira, ou None quando o outro lado encerra."""
        out=b''
        while True:
            a,b=s.exato(2);op=a&15;n=b&127
            if b&128:raise OSError
            if n>125:n=struct.unpack('>H' if n==126 else '>Q',s.exato(2 if n==126 else 8))[0]
            if n+len(out)>QUADRO:raise OSError
            v=s.exato(n)
            if op==8:return None
            if op==9:s.manda(10,v[:125]);continue
            if op==10:continue
            out+=v
            if a&128:return out.decode('utf-8','replace')


def escuta(link,d,key,segundos,call,No,abriu,entrega):
    """Abre o Socket Mode e repassa cada evento. `entrega` só volta verdadeiro depois de a plataforma gravar; então o Slack recebe a confirmação."""
    fim=time.monotonic()+segundos;c=http.client.HTTPConnection(d['nome'],d['porta']);c.sock=link(dict(d,esquema='https'),call);c.sock.settimeout(20)
    c.request('POST','/api/apps.connections.open',b'',{'Host':d['nome'],'Authorization':'Bearer '+key,'Content-Type':'application/x-www-form-urlencoded','Accept-Encoding':'identity','Connection':'close'});r=c.getresponse();raw=r.read(65537);c.close()
    if r.status==429:return 429
    try:v=json.loads(raw)
    except ValueError:return 502
    if not v.get('ok'):return 429 if v.get('error')=='ratelimited' else 401
    u=urlsplit(str(v.get('url') or ''))
    if u.scheme!='wss' or not WSS.fullmatch(u.hostname or '') or (u.port or 443)!=443:raise No('O Slack indicou um endereço fora de slack.com')
    sock=link(dict(nome=u.hostname,porta=443,esquema='https'),call);sock.settimeout(20);fio=Fio(sock,u.hostname,(u.path or '/')+('?'+u.query if u.query else ''));abriu()
    while (resta:=fim-time.monotonic())>0:
        sock.settimeout(resta)
        try:t=fio.texto()
        except TimeoutError:break
        if t is None:break
        call.alive()
        try:m=json.loads(t)
        except ValueError:continue
        if m.get('type')=='disconnect':break
        if e:=m.get('envelope_id'):
            if not entrega(m):raise No('A plataforma não gravou a mensagem recebida')
            fio.manda(1,json.dumps(dict(envelope_id=e)).encode())
    try:fio.manda(8,b'\x03\xe8')
    except OSError:pass
    return 200


# ---------- Navegador ----------
def cabe(host,dominios):
    """Nome exato, ou qualquer nome abaixo de um domínio escrito como *.exemplo.com."""
    return any(host==d or d[:2]=='*.' and host.endswith(d[1:]) for d in dominios)


class Passagem(socketserver.ThreadingUnixStreamServer):
    daemon_threads=True;request_queue_size=64
    def __init__(s,saida,link,outro,No,note):s.saida,s.link,s.outro,s.No,s.note=saida,link,outro,No,note;s.sessoes={};s.vagas=threading.BoundedSemaphore(TUNEIS);super().__init__(PATH,Tunel)
    def handle_error(s,*_):s.note(falha='passagem')


class Tunel(socketserver.StreamRequestHandler):
    """A primeira conexão apresenta o recibo e fica aberta: enquanto ela vive, a sessão vale. Caiu, venceu ou foi parada, todos os túneis fecham."""
    timeout=20;rbufsize=0
    def say(s,**v):s.wfile.write((json.dumps(v,ensure_ascii=False)+'\n').encode())
    def handle(s):
        try:
            line=b''
            while not line.endswith(b'\n') and len(line)<20000:
                c=s.connection.recv(1)
                if not c:return
                line+=c
            m=json.loads(line)
            if m.get('op')=='sessao':s.sessao(m)
            elif m.get('op')=='tunel':s.tunel(m)
        except s.server.No as e:s.say(ok=False,motivo=str(e))
        except (OSError,ValueError,KeyError,TypeError,AttributeError):pass
    def sessao(s,m):
        P=s.server;r=P.saida.receipts.read(m,'navegar');call=P.saida.board.enter(dict(r,destino=dict(nome='navegador',porta=0),tamanho=0));tok=secrets.token_hex(16);q=dict(r=r,call=call,lixo=set(),bytes=0,hosts={},fora=set(),trava=threading.Lock());P.sessoes[tok]=q;t0=time.monotonic();fim=t0+min(120,r['segundos'])
        try:
            s.say(ok=True,sessao=tok);s.connection.settimeout(.5)
            while time.monotonic()<fim and not call.why:
                try:
                    if not s.connection.recv(1):break
                except TimeoutError:pass
        finally:
            P.sessoes.pop(tok,None);call.cut('fim');P.saida.board.leave(call)
            with q['trava']:
                for k in q['lixo']:
                    try:socket.socket.shutdown(k,socket.SHUT_RDWR)
                    except OSError:pass
            P.note(recibo=r['id'],navegador=q['hosts'],recusados=sorted(q['fora'])[:20],recebidos=q['bytes'],ms=round((time.monotonic()-t0)*1000),motivo='' if call.why=='fim' else call.why)
    def tunel(s,m):
        P=s.server;q=P.sessoes.get(m.get('sessao'))
        if not q or q['call'].why:raise P.No('Sessão encerrada')
        h=str(m.get('host') or '').lower()
        if m.get('porta')!=443 or not P.outro.public(h) or not cabe(h,q['r']['dominios']):q['fora'].add(h[:100]);raise P.No('Domínio não previsto')
        if not P.vagas.acquire(blocking=False):raise P.No('Muitas conexões ao mesmo tempo')
        lado=None
        try:
            solta=type('Solta',(),dict(alive=lambda _:q['call'].alive(),hold=lambda _,k:q['call'].alive()))();lado=P.link(dict(nome=h,porta=443,esquema='http'),solta)
            with q['trava']:q['lixo'].update((lado,s.connection));q['hosts'][h]=q['hosts'].get(h,0)+1
            s.say(ok=True);lado.settimeout(20);par={s.connection:lado,lado:s.connection}
            while not q['call'].why and m['sessao'] in P.sessoes:
                for a in select.select(list(par),[],[],1)[0]:
                    v=a.recv(65536)
                    if not v:return
                    if a is lado:
                        with q['trava']:q['bytes']+=len(v)
                        if q['bytes']>TUNEL:return
                    par[a].sendall(v)
        finally:
            P.vagas.release()
            if lado:
                with q['trava']:q['lixo'].discard(lado);q['lixo'].discard(s.connection)
                lado.close()
