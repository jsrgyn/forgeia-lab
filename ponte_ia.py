"""Ponte pessoal: leva perguntas de texto do ForgeIA ao programa oficial Claude Code, já com o login da própria pessoa neste Mac.
Fica no terminal de quem a abriu. Fechou, acabou: não há porta, serviço nem dado guardado. Este processo não abre arquivo, chaveiro nem variável de credencial."""
import json,os,secrets,signal,struct,subprocess,sys,tempfile,threading
from pathlib import Path

LUGARES=('~/.local/bin/claude','/opt/homebrew/bin/claude','/usr/local/bin/claude')
AMBIENTE=('HOME','PATH','USER','LOGNAME','SHELL','TMPDIR','LANG','LC_ALL','TERM')   # só isto chega ao programa: chave de API de outro uso não entra
SEGUNDOS,ENTRADA,SAIDA=300,200_000,1_000_000
PAPEL='Responda só com texto. Você não tem ferramentas nem arquivos. Siga a seção Instrução. O resto é o pedido.'
# Dentro do contêiner: um soquete local, que some quando este processo termina.
DENTRO='''
import os,queue,select,socket,socketserver,struct,sys,threading,itertools
P='/tmp/ponte-ia.sock';boxes={};gate=threading.Lock();ids=itertools.count(1);out=sys.stdout.buffer
def send(k,d=b''):
    with gate:out.write(struct.pack('>II',k,len(d))+d);out.flush()
class H(socketserver.StreamRequestHandler):
    def handle(s):
        line=s.rfile.readline(1200000)
        if not line.endswith(b'\\n'):return
        k=next(ids);box=boxes[k]=queue.Queue();send(k,line)
        while True:
            try:s.wfile.write(box.get(timeout=.3));break
            except queue.Empty:
                if select.select([s.connection],[],[],0)[0] and not s.connection.recv(1):send(k);break
        boxes.pop(k,None)
class S(socketserver.ThreadingUnixStreamServer):daemon_threads=True
try:
    c=socket.socket(socket.AF_UNIX);c.settimeout(2);c.connect(P);sys.exit(3)
except OSError:pass
if os.path.lexists(P):os.unlink(P)
os.umask(0o177);v=S(P,H);threading.Thread(target=v.serve_forever,daemon=True).start();send(0,b'pronta');i=sys.stdin.buffer
while len(h:=i.read(8))==8:
    k,n=struct.unpack('>II',h);d=i.read(n)
    if b:=boxes.get(k):b.put(d)
os.unlink(P);os._exit(0)
'''


def achar():
    """O programa oficial no lugar em que o instalador dele o põe."""
    return next((str(p) for x in LUGARES if (p:=Path(x).expanduser()).is_file() and os.access(p,os.X_OK)),None)
def versao(programa):return subprocess.run([programa,'--version'],capture_output=True,text=True,timeout=20,env=ambiente(),stdin=subprocess.DEVNULL).stdout.strip()[:60]
def ambiente():return {k:os.environ[k] for k in AMBIENTE if k in os.environ}


class Ponte:
    def __init__(s,programa,diz=print,segundos=SEGUNDOS):
        s.programa,s.diz,s.segundos=programa,diz,segundos;s.versao=versao(programa);s.dono=None;s.trabalhos=False;s.erros=0;s.vez=threading.Lock();s.correndo={};s.trava=threading.Lock();s.fim=threading.Event();s.novo()
    def novo(s):s.codigo='-'.join(''.join(secrets.choice('ABCDEFGHJKMNPQRSTUVWXYZ23456789') for _ in range(4)) for _ in range(2));s.erros=0;s.diz('Código para ligar à sua conta, de uso único: '+s.codigo)
    def atende(s,chave,m):
        """Uma mensagem da plataforma. A recusa é decidida aqui, no Mac de quem abriu."""
        quem=(m.get('project'),m.get('person'));op=m.get('op');no=lambda t,k='recusa':dict(ok=False,tipo=k,texto=t)
        if op=='estado':return dict(ok=True,versao=s.versao,ligada=s.dono==quem,de_outra=bool(s.dono and s.dono!=quem),trabalhos=s.trabalhos and s.dono==quem)
        with s.trava:
            if op=='ligar':
                if s.dono:return no('Esta ponte já está ligada a uma conta. O código vale uma vez.')
                if not all(quem) or not secrets.compare_digest(str(m.get('codigo') or '').strip().upper().encode(),s.codigo.encode()):
                    s.erros+=1
                    if s.erros>=5:s.diz('Cinco códigos errados. A ponte fechou.');s.fim.set()
                    return no('Código errado. Confira no terminal em que a ponte está aberta.')
                s.dono,s.trabalhos,s.codigo=quem,m.get('trabalhos') is True,secrets.token_hex(16);s.diz(f"Ligada à conta de {str(m.get('nome'))[:60]}. Feche com Control+C.");return dict(ok=True,versao=s.versao)
            if s.dono!=quem or not all(quem):return no('A ponte só atende a pessoa que a abriu.')
            if op=='desligar':s.dono=None;s.trabalhos=False;s.cortar();s.diz('Desligada pela tela.');s.novo();return dict(ok=True)
        if op!='perguntar':return no('Pedido desconhecido.')
        if m.get('origem')!='tela':return no('A ponte só atende pedido feito por você na tela.')
        if m.get('trabalho') and not s.trabalhos:return no('A ponte está ligada só para testes.')
        texto,instrucao=m.get('texto'),m.get('instrucao')
        if not isinstance(texto,str) or not isinstance(instrucao,str) or set(m)-{'op','project','person','origem','trabalho','texto','instrucao'}:return no('A ponte só leva texto.')
        if len(texto)+len(instrucao)>ENTRADA:return no('O texto passa do limite da ponte.','contexto')
        if not s.vez.acquire(blocking=False):return no('A ponte atende um pedido por vez.','ocupada')
        try:return s.roda(chave,f'# Instrução\n{instrucao}\n\n# Pedido\n{texto}')
        finally:s.vez.release()
    def roda(s,chave,texto):
        no=lambda k,t:dict(ok=False,tipo=k,texto=t)
        with tempfile.TemporaryDirectory(prefix='ponte-ia-') as pasta:
            p=subprocess.Popen([s.programa,'-p','--safe-mode','--tools','','--strict-mcp-config','--no-session-persistence','--output-format','json','--system-prompt',PAPEL],cwd=pasta,env=ambiente(),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,start_new_session=True);s.correndo[chave]=p
            try:raw,_=p.communicate(texto.encode(),timeout=s.segundos)
            except subprocess.TimeoutExpired:mata(p);p.communicate();return no('tempo','O programa passou do tempo limite.')
            finally:s.correndo.pop(chave,None);mata(p)
        if len(raw)>SAIDA:return no('formato','A resposta passa do limite da ponte.')
        try:d=json.loads(raw);t=d['result'];assert isinstance(t,str)
        except (ValueError,KeyError,TypeError,AssertionError):return no('formato','O programa não respondeu no formato esperado.')
        if d.get('is_error') or p.returncode:
            low=t.lower();return no('limite','O limite da sua assinatura foi atingido.') if 'limit' in low else no('credencial','O programa pede login. Abra o Claude Code e entre na sua conta.') if 'login' in low or 'log in' in low or 'auth' in low else no('indisponivel','O programa informou uma falha.')
        u=d.get('usage') if isinstance(d.get('usage'),dict) else {};n=lambda k:u[k] if isinstance(u.get(k),int) else 0
        return dict(ok=True,texto=t,medido=bool(u),entrada=n('input_tokens')+n('cache_read_input_tokens')+n('cache_creation_input_tokens'),saida=n('output_tokens'),cache=n('cache_read_input_tokens'))
    def cortar(s,chave=None):
        for k,p in list(s.correndo.items()):
            if chave is None or k==chave:mata(p)


def mata(p):
    try:os.killpg(p.pid,signal.SIGKILL)
    except (ProcessLookupError,PermissionError):pass
def liga(ponte,container):
    """O lado de dentro de um contêiner. Devolve o processo, ou levanta quando já há outra ponte."""
    q=subprocess.Popen(['docker','exec','-i',container,'python','-B','-c',DENTRO],stdin=subprocess.PIPE,stdout=subprocess.PIPE,start_new_session=True);trava=threading.Lock()
    if len(h:=q.stdout.read(8))<8 or q.stdout.read(struct.unpack('>II',h)[1])!=b'pronta':sys.exit('Já existe uma ponte aberta neste ambiente.' if q.wait()==3 else 'Ambiente fora do ar. Use sh lab32 up.')
    def responde(k,raw):
        try:r=ponte.atende((container,k),json.loads(raw))
        except Exception:r=dict(ok=False,tipo='indisponivel',texto='A ponte não conseguiu atender.')
        d=json.dumps(r).encode()
        try:
            with trava:q.stdin.write(struct.pack('>II',k,len(d))+d);q.stdin.flush()
        except OSError:pass
    def le():
        while len(h:=q.stdout.read(8))==8:
            k,n=struct.unpack('>II',h);raw=q.stdout.read(n)
            if n:threading.Thread(target=responde,args=(k,raw),daemon=True).start()
            else:ponte.cortar((container,k))
        ponte.fim.set()
    threading.Thread(target=le,daemon=True).start();return q
def servir(projeto,programa=None,diz=lambda t:print(t,flush=True)):
    programa=programa or achar()
    if not programa:sys.exit('Claude Code não encontrado neste Mac. Instale pelo site oficial, entre na sua conta e rode de novo. Outro caminho: cadastrar a Anthropic com chave, em Conexões e modelos.')
    ponte=Ponte(programa,diz=lambda t:None);ponte.diz=diz;lados=[]
    try:
        for x in ('-api-1','-worker-1'):lados.append(liga(ponte,projeto+x))
        diz(f'Ponte pessoal aberta. Programa: {programa} · {ponte.versao}');diz('Só para o seu próprio trabalho. Em Conexões e modelos, abra Ponte pessoal e digite o código.');ponte.novo();signal.signal(signal.SIGTERM,lambda *a:ponte.fim.set())
        while not ponte.fim.wait(1):pass
    except KeyboardInterrupt:pass
    finally:
        ponte.cortar()
        for q in lados:
            try:q.stdin.close();q.wait(5)
            except (OSError,subprocess.TimeoutExpired):q.kill()
        diz('Ponte fechada.')
