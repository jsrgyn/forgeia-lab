"""Servidor de contrato do teste do cofre: roda em contêiner próprio, com certificado de uma autoridade de teste.
Porta 8443, certificado bom. Porta 9443, certificado de autoridade desconhecida. Aceita só as chaves cujo hash está em CHAVES."""
import hashlib,json,os,ssl,threading,time
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
GOOD=set(os.environ['CHAVES'].split(','));SEEN=[]
class H(BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    def log_message(s,*a):pass
    def out(s,code,body,**head):
        s.send_response(code);s.send_header('Content-Length',str(len(body)));s.send_header('Content-Type','application/json')
        for k,v in head.items():s.send_header(k.replace('_','-'),v)
        s.end_headers();s.wfile.write(body)
    def pieces(s,parts,gap):
        s.send_response(200);s.send_header('Transfer-Encoding','chunked');s.send_header('Content-Type','text/event-stream');s.end_headers()
        for p in parts:s.wfile.write(b'%x\r\n'%len(p)+p+b'\r\n');s.wfile.flush();time.sleep(gap)
        s.wfile.write(b'0\r\n\r\n')
    def go(s):
        body=s.rfile.read(int(s.headers.get('Content-Length') or 0));auth=s.headers.get('Authorization','');key=auth.removeprefix('Bearer ');good=hashlib.sha256(key.encode()).hexdigest() in GOOD
        SEEN.append(dict(caminho=s.path,bom=good,pedido=hashlib.sha256(body).hexdigest(),cabecalhos=sorted(k.lower() for k in s.headers)));base=s.path.split('/')[1]
        if s.path=='/vistos':return s.out(200,json.dumps(SEEN[:-1]).encode())
        if not good:return s.out(401,json.dumps(dict(error=f'Chave {key} recusada')).encode())
        if base=='eco':
            # Devolve a chave partida entre pedaços, no cabeçalho e no corpo.
            raw=('antes '+key+' depois').encode();return s.pieces([raw[i:i+7] for i in range(0,len(raw),7)],.01)
        if base=='volta':return s.out(302,b'',Location='https://bom.contrato.test:8443/v1/models')
        if base=='lento':return s.pieces([b'data: %d\n\n'%i for i in range(200)],.15)
        if base=='parado':time.sleep(40);return s.out(200,b'{}')
        if base=='grande':return s.pieces([b'x'*2**20]*40,0)
        if base=='zip':return s.out(200,b'x',Content_Encoding='gzip')
        if base=='meio':s.send_response(200);s.send_header('Content-Length','100');s.end_headers();s.wfile.write(b'metade');s.close_connection=True;return
        s.out(200,json.dumps(dict(data=[dict(id='modelo-contrato')],id='x',x_request_id=key)).encode(),x_request_id='r-'+key)
    do_GET=do_POST=go
def serve(port,name):
    c=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER);c.load_cert_chain(f'/contrato/{name}.pem',f'/contrato/{name}.key');h=ThreadingHTTPServer(('0.0.0.0',port),H);h.daemon_threads=True;h.socket=c.wrap_socket(h.socket,server_side=True,do_handshake_on_connect=False);h.serve_forever()
threading.Thread(target=serve,args=(9443,'ruim'),daemon=True).start();print('no ar',flush=True);serve(8443,'bom')
