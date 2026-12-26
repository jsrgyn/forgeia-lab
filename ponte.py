"""Ponte do portal: leva as conexões de uma porta local ao contêiner web, que não publica porta.
Um só processo no contêiner atende todas. O navegador abre várias ao mesmo tempo, e o contêiner limita processos.
Quadro nos dois sentidos: número da conexão (4 bytes), tamanho (4 bytes) e conteúdo. Tamanho zero encerra a conexão."""
import itertools,queue,socket,socketserver,struct,subprocess,threading

INSIDE="""
const net=require('net'),open=new Map();let got=Buffer.alloc(0)
const send=(id,data)=>{const h=Buffer.alloc(8);h.writeUInt32BE(id);h.writeUInt32BE(data?data.length:0,4);process.stdout.write(data?Buffer.concat([h,data]):h)}
const start=id=>{const s=net.connect(4173,'127.0.0.1');open.set(id,s);s.on('data',d=>send(id,d));s.on('error',()=>{});s.on('close',()=>{if(open.delete(id))send(id)});return s}
process.stdin.on('data',d=>{
  got=Buffer.concat([got,d])
  while(got.length>=8){
    const id=got.readUInt32BE(0),size=got.readUInt32BE(4);if(got.length<8+size)break
    const part=got.subarray(8,8+size);got=got.subarray(8+size)
    if(size)(open.get(id)||start(id)).write(part);else{const s=open.get(id);open.delete(id);s?.destroy()}
  }
})
process.stdin.on('end',()=>process.exit())
"""


class Link:
    """O processo dentro do contêiner e quem espera resposta dele."""
    def __init__(s,container):
        s.lock=threading.Lock();s.waiting={};s.alive=True
        s.process=subprocess.Popen(['docker','exec','-i',container,'node','-e',INSIDE],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
        threading.Thread(target=s.read,daemon=True).start()
    def read(s):
        pipe=s.process.stdout
        while len(head:=pipe.read(8))==8:
            key,size=struct.unpack('>II',head);data=pipe.read(size) if size else None
            if box:=s.waiting.get(key):box.put(data)
        s.alive=False
        for box in list(s.waiting.values()):box.put(None)
        s.process.wait()
    def send(s,key,data=b''):
        with s.lock:s.process.stdin.write(struct.pack('>II',key,len(data))+data);s.process.stdin.flush()


def serve(container,port):
    link=None;gate=threading.Lock();numbers=itertools.count(1)
    def current():
        # Contêiner reiniciado: o processo antigo terminou e a próxima conexão abre outro.
        nonlocal link
        with gate:
            if not link or not link.alive:link=Link(container)
            return link

    class Forward(socketserver.BaseRequestHandler):
        def handle(self):
            way,key,box=current(),next(numbers),queue.Queue();way.waiting[key]=box
            def answer():
                try:
                    while (data:=box.get()) is not None:self.request.sendall(data)
                    self.request.shutdown(socket.SHUT_RDWR)
                except OSError:pass
            back=threading.Thread(target=answer,daemon=True);back.start()
            try:
                while data:=self.request.recv(65536):way.send(key,data)
                way.send(key)
            except OSError:pass
            finally:way.waiting.pop(key,None);box.put(None);back.join(5)

    class Server(socketserver.ThreadingTCPServer):
        # Permite reabrir a ponte logo depois de fechar. Porta em uso por outro programa continua recusada.
        allow_reuse_address=True;request_queue_size=64;daemon_threads=True
    with Server(('127.0.0.1',port),Forward) as server:server.serve_forever()
