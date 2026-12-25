"""Coletor OTLP/HTTP de contrato, só em loopback e só na simulação. Contrato: opentelemetry.io/docs/specs/otlp, consultado em 24/12/2026."""
import json,threading
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
class H(BaseHTTPRequestHandler):
    def log_message(self,*a):pass
    def do_POST(self):
        s=self.server;raw=self.rfile.read(int(self.headers.get('Content-Length') or 0));code,out=200,{}
        if s.mode=='indisponível':code=503
        elif s.mode=='recusa':code=400
        else:
            b=json.loads(raw);spans=[p for r in b['resourceSpans'] for q in r['scopeSpans'] for p in q['spans']]
            if s.mode=='parcial':out=dict(partialSuccess=dict(rejectedSpans='1',errorMessage='limite'));spans=spans[1:]
            s.got.append(dict(path=self.path,headers=dict(self.headers),body=raw.decode(),spans=spans))
        r=json.dumps(out).encode();self.send_response(code);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(r)));self.end_headers();self.wfile.write(r)
_s=None;_l=threading.Lock()
def server():
    global _s
    with _l:
        if not _s:_s=ThreadingHTTPServer(('127.0.0.1',0),H);_s.daemon_threads=True;_s.mode='disponível';_s.got=[];threading.Thread(target=_s.serve_forever,daemon=True).start()
    return _s
def url():return f'http://127.0.0.1:{server().server_port}'
