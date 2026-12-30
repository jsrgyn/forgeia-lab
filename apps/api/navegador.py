"""Navegador dos agentes: um Chromium por pedido, com perfil novo e apagado no fim. Sem rede própria: só alcança o serviço de saída, e só os domínios do recibo.
Um pedido por vez, para caber na memória."""
import json,os,signal,socket,socketserver,subprocess,tempfile,threading
from pathlib import Path

PATH='/navegador/service.sock';PASSAGEM='/passagem/proxy.sock'
TEMPO=75;PROPRIOS=('.googleapis.com','clients2.google.com','accounts.google.com');vez=threading.Lock()


def linha(sock,n=20000):
    out=b''
    while not out.endswith(b'\n') and len(out)<n:
        c=sock.recv(1)
        if not c:break
        out+=c
    return out
def fala(m):
    s=socket.socket(socket.AF_UNIX);s.settimeout(30);s.connect(PASSAGEM);s.sendall(json.dumps(m).encode()+b'\n');return s,json.loads(linha(s) or b'{}')
class Ponte(socketserver.ThreadingTCPServer):
    """O Chromium só sabe falar com um proxy por TCP. Este fica dentro do contêiner e repassa cada CONNECT à passagem."""
    daemon_threads=True;allow_reuse_address=True
    def handle_error(s,*_):pass
class Conecta(socketserver.BaseRequestHandler):
    def handle(s):
        k=s.request;k.settimeout(20);head=b''
        while b'\r\n\r\n' not in head and len(head)<16384:
            p=k.recv(4096)
            if not p:return
            head+=p
        verbo,alvo,*_=head.split(b'\r\n')[0].decode('latin-1').split(' ')+['','']
        if verbo=='FECHA':
            # Antes de enviar o formulário. Se a conexão cai sem resposta, o Chromium repete o POST sozinho em outra. Daqui até a resposta só existe uma.
            s.server.uma.clear();s.server.dona=None;s.server.caiu=False
            for x in list(s.server.vivas):
                try:x.shutdown(socket.SHUT_RDWR)
                except OSError:pass
            return k.sendall(b'HTTP/1.1 204 No Content\r\n\r\n')
        if verbo=='ABRE':s.server.uma.set();return k.sendall(b'HTTP/1.1 204 No Content\r\n\r\n')
        if verbo!='CONNECT':return k.sendall(b'HTTP/1.1 403 Forbidden\r\nContent-Length: 0\r\nConnection: close\r\n\r\n')   # sem TLS não sai
        h,_,p=alvo.rpartition(':');h=h.lower();minha=False
        if not any(h==d or d[:2]=='*.' and h.endswith(d[1:]) for d in s.server.dominios):
            # Quem decide é a passagem; aqui só se evita que o próprio Chromium, que procura os serviços dele, ocupe a vez.
            if not h.endswith(PROPRIOS):s.server.fora.add(h[:100])
            return k.sendall(b'HTTP/1.1 403 Forbidden\r\nContent-Length: 0\r\nConnection: close\r\n\r\n')
        if not s.server.uma.is_set():
            with s.server.trava:minha=s.server.dona is None;s.server.dona=s.server.dona or s
            # As outras esperam a resposta da primeira. Se a primeira caiu, não há outra.
            while not minha and not s.server.uma.wait(.1):
                if s.server.caiu:return k.sendall(b'HTTP/1.1 403 Forbidden\r\nContent-Length: 0\r\nConnection: close\r\n\r\n')
        try:s.tunel(k,h,p)
        finally:
            if minha:s.server.caiu=True
    def tunel(s,k,h,p):
        try:u,r=fala(dict(op='tunel',sessao=s.server.sessao,host=h,porta=int(p)))
        except (OSError,ValueError):r={}
        if not r.get('ok'):
            s.server.fora.add(h[:100]);return k.sendall(b'HTTP/1.1 403 Forbidden\r\nContent-Length: 0\r\nConnection: close\r\n\r\n')
        k.sendall(b'HTTP/1.1 200 OK\r\n\r\n');u.settimeout(None);k.settimeout(None)
        def leva(a,b):
            try:
                while v:=a.recv(65536):b.sendall(v)
            except OSError:pass
            for x in (a,b):
                try:x.shutdown(socket.SHUT_RDWR)
                except OSError:pass
        s.server.vivas.update((k,u));t=threading.Thread(target=leva,args=(k,u),daemon=True);t.start();leva(u,k);t.join(5);s.server.vivas-={k,u};u.close()
def roda(m):
    if not vez.acquire(timeout=60):return dict(ok=False,erro='ocupado')
    ponte=sessao=None
    try:
        spec=m['pedido']
        if m.get('bilhete'):
            sessao,r=fala(m['bilhete'])
            if not r.get('ok'):return dict(ok=False,erro='saida',motivo=r.get('motivo') or '')
            ponte=Ponte(('127.0.0.1',0),Conecta);ponte.sessao=r['sessao'];ponte.fora=set();ponte.vivas=set();ponte.dominios=spec['dominios'];ponte.uma=threading.Event();ponte.uma.set();ponte.trava=threading.Lock();ponte.caiu=False;ponte.dona=None;threading.Thread(target=ponte.serve_forever,daemon=True).start();spec=dict(spec,proxy=f'http://127.0.0.1:{ponte.server_address[1]}')
        elif 'paginas' not in spec:return dict(ok=False,erro='saida')
        with tempfile.TemporaryDirectory(dir='/tmp') as folder:
            p=subprocess.Popen(['node','/srv/navegador.mjs'],cwd=folder,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env=dict(PATH='/usr/local/bin:/usr/bin:/bin',HOME=folder,TMPDIR=folder),start_new_session=True)
            try:out,_=p.communicate(json.dumps(spec).encode(),TEMPO);v=json.loads(out)
            except subprocess.TimeoutExpired:v=dict(ok=False,erro='tempo',saiu=spec['modo']=='enviar')
            except ValueError:v=dict(ok=False,erro='queda',saiu=spec['modo']=='enviar')
            finally:
                try:os.killpg(p.pid,signal.SIGKILL)
                except ProcessLookupError:pass
                p.wait()
        if ponte and v.get('erro')=='fora' and ponte.fora:v.update(erro='dominio',motivo=sorted(ponte.fora)[0])   # quem recusou o desvio foi a passagem
        if ponte:v['recusados']=sorted({*v.get('recusados',[]),*ponte.fora})[:20]
        return v
    except (OSError,ValueError,KeyError,TypeError) as e:return dict(ok=False,erro='serviço',motivo=type(e).__name__)
    finally:
        if ponte:ponte.shutdown();ponte.server_close()
        if sessao:sessao.close()
        vez.release()


class Handler(socketserver.StreamRequestHandler):
    def handle(s):
        try:m=json.loads(s.rfile.readline(400000))
        except ValueError:return
        if m.get('pedido'):s.wfile.write(json.dumps(roda(m),ensure_ascii=False).encode()+b'\n')
        else:s.wfile.write(b'{"ok":true}\n')
class Server(socketserver.ThreadingUnixStreamServer):daemon_threads=True


if __name__=='__main__':
    Path(PATH).unlink(missing_ok=True);os.umask(0o077)
    with Server(PATH,Handler) as server:server.serve_forever()
