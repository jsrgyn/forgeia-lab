"""Isolated QA runner. Starts its own loopback fixture, never reaches other hosts.

Usage inside a disposable container without network:
  python qa50runner.py api v1|v2
  python qa50runner.py perf v2 [seconds<=5] [concurrency<=4]
Prints one JSON document with JUnit XML and, for perf, a summary.
"""
import hashlib,json,sys,threading,time
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from xml.sax.saxutils import escape,quoteattr

PIPELINES=('api','perf')
LIMITS=dict(seconds=5,concurrency=4,requests=2000)


def fixture(version):
    data=[dict(id=n,nome=f'Cliente {n}') for n in range(1,31)]
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*a):pass
        def reply(self,status,body):
            raw=json.dumps(body).encode()
            self.send_response(status);self.send_header('Content-Type','application/json')
            self.send_header('Content-Length',str(len(raw)));self.end_headers();self.wfile.write(raw)
        def do_GET(self):
            if not self.path.startswith('/clientes'):return self.reply(404,{})
            limit=int(self.path.partition('limit=')[2] or 10)
            self.reply(200,data[:min(limit,20)])
        def do_POST(self):
            body=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
            # v1 contains the seeded defect: empty names are accepted.
            if version=='v2' and not body.get('nome','').strip():return self.reply(422,{'erro':'nome obrigatório'})
            self.reply(201,dict(id=31,nome=body.get('nome','')))
    server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    return server,f'http://127.0.0.1:{server.server_address[1]}'


def call(base,method,path,body=None):
    req=Request(base+path,method=method,data=json.dumps(body).encode() if body is not None else None,
                headers={'Content-Type':'application/json'})
    try:
        with urlopen(req,timeout=2) as r:return r.status,json.loads(r.read())
    except HTTPError as e:return e.code,json.loads(e.read() or b'{}')


def api(base):
    cases=[]
    def case(name,fn):
        start=time.monotonic()
        try:fn();error=None
        except AssertionError as e:error=str(e) or 'falha de asserção'
        cases.append(dict(name=name,seconds=round(time.monotonic()-start,4),error=error))
    def listing():
        s,b=call(base,'GET','/clientes?limit=5')
        assert s==200 and len(b)==5,f'esperado 200 com 5 itens, obtido {s} com {len(b)}'
    def create():
        s,b=call(base,'POST','/clientes',{'nome':'Lua Azul'})
        assert s==201 and b['nome']=='Lua Azul',f'esperado 201, obtido {s}'
    def invalid():
        s,_=call(base,'POST','/clientes',{'nome':' '})
        assert s==422,f'esperado 422 para nome vazio, obtido {s}'
    case('API-001 listar clientes paginados',listing)
    case('API-002 criar cliente válido',create)
    case('API-003 recusar cliente sem nome',invalid)
    return cases


def perf(base,seconds,concurrency):
    if not (0<seconds<=LIMITS['seconds'] and 0<concurrency<=LIMITS['concurrency']):
        raise SystemExit('Limites de duração ou concorrência excedidos')
    samples,errors,issued=[],[0],[0]
    stop=time.monotonic()+seconds
    lock=threading.Lock()
    def worker():
        while time.monotonic()<stop:
            with lock:
                if issued[0]>=LIMITS['requests']:return
                issued[0]+=1
            t=time.monotonic()
            s,_=call(base,'GET','/clientes?limit=10')
            with lock:
                if s==200:samples.append((time.monotonic()-t)*1000)
                else:errors[0]+=1
    threads=[threading.Thread(target=worker) for _ in range(concurrency)]
    begin=time.monotonic()
    for t in threads:t.start()
    for t in threads:t.join()
    elapsed=time.monotonic()-begin
    samples.sort()
    pick=lambda q:round(samples[min(len(samples)-1,int(q*len(samples)))],2) if samples else None
    summary=dict(requests=len(samples)+errors[0],errors=errors[0],seconds=round(elapsed,2),concurrency=concurrency,
                 rps=round((len(samples)+errors[0])/elapsed,1),p50=pick(.5),p95=pick(.95),max=round(samples[-1],2) if samples else None,
                 thresholds={'p95<200ms':bool(samples) and pick(.95)<200,'erros=0':errors[0]==0})
    cases=[dict(name='PERF-001 p95 abaixo de 200 ms',seconds=summary['seconds'],
                error=None if summary['thresholds']['p95<200ms'] else f"p95 {summary['p95']} ms"),
           dict(name='PERF-002 sem erros sob carga',seconds=summary['seconds'],
                error=None if summary['thresholds']['erros=0'] else f"{errors[0]} erros")]
    return cases,summary


def junit(suite,cases):
    fails=sum(1 for c in cases if c['error'])
    body=''.join(f'<testcase classname={quoteattr(suite)} name={quoteattr(c["name"])} time="{c["seconds"]}">'+
                 (f'<failure message={quoteattr(c["error"])}>{escape(c["error"])}</failure>' if c['error'] else '')+'</testcase>'
                 for c in cases)
    return f'<testsuite name={quoteattr(suite)} tests="{len(cases)}" failures="{fails}">{body}</testsuite>'


if __name__=='__main__':
    pipeline,version,*rest=sys.argv[1:]
    if pipeline not in PIPELINES or version not in ('v1','v2'):
        raise SystemExit('Pipeline não autorizado')
    server,base=fixture(version)
    started=time.time()
    summary=None
    if pipeline=='api':cases=api(base)
    else:cases,summary=perf(base,float(rest[0]) if rest else 2,int(rest[1]) if len(rest)>1 else 2)
    server.shutdown()
    print(json.dumps(dict(format='junit',pipeline='qa50-'+pipeline,fixture=version,target='127.0.0.1 loopback do runner',
        runner=hashlib.sha256(open(__file__,'rb').read()).hexdigest(),started=started,
        content=junit('qa50-'+pipeline,cases),performance=summary),ensure_ascii=False))
