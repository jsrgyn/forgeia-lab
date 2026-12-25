"""Servidor local de contrato do GLPI 10 (API legada), só em loopback e só na simulação. Reproduz sessão, paginação, notas privadas e documentos.
Contrato: github.com/glpi-project/glpi, 10.0/bugfixes, apirest.md. Consultado em 24/12/2026."""
import json,re,threading,time
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer

ITEMS=('Ticket','ITILFollowup','ITILSolution','Ticket_User','Group_Ticket','Document','KnowbaseItem','KnowbaseItem_Item','User','Group','ITILCategory','Entity')
stamp=lambda:time.strftime('%Y-%m-%d %H:%M:%S')
class State:
    """IDs começam no relógio para não repetir números entre reinícios do servidor de contrato."""
    def __init__(s):
        s.next=int(time.time())%10**8*10;s.rows={k:{} for k in ITEMS};s.sessions=set();s.writes=0;s.lose=0;s.down=False;s.lock=threading.RLock()
        for t,names in dict(Entity=['Matriz','Filial'],ITILCategory=['ERP','Aplicações'],Group=['Suporte N1','Suporte N2','Suporte N3'],User=['lia.ficticia','davi.ficticio','rui.ficticio']).items():
            for n,name in enumerate(names,1):s.rows[t][n]=dict(id=n,name=name)
    def add(s,t,d):
        with s.lock:
            s.next+=1;r=dict(d,id=s.next,date_mod=stamp());s.rows[t][s.next]=r
            if t=='Ticket':r.setdefault('status',1);r.setdefault('entities_id',1)
            if d.get('itemtype')=='Ticket' and d.get('items_id') in s.rows['Ticket']:
                k=s.rows['Ticket'][d['items_id']];k['date_mod']=stamp()
                if t=='ITILSolution':k['status']=5
            return s.next
APP,USER='app-de-ensaio','usuario-de-ensaio'
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*a):pass
    def reply(self,code,body,**h):
        raw=json.dumps(body).encode();self.send_response(code);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(raw)))
        for k,v in h.items():self.send_header(k.replace('_','-'),v)
        self.end_headers();self.wfile.write(raw)
    def run(self,method):
        s=self.server.state;path,_,q=self.path.partition('?');parts=[p for p in path.split('/')[2:] if p];size=int(self.headers.get('Content-Length') or 0);raw=self.rfile.read(size);q=dict(p.split('=',1) for p in q.split('&') if '=' in p)
        if s.down:return self.reply(503,['ERROR_UNKNOWN','indisponível'])
        if method=='GET' and size:return self.reply(400,['ERROR','GET sem corpo'])
        if parts[0]=='initSession':
            if self.headers.get('App-Token')!=APP:return self.reply(400,['ERROR_WRONG_APP_TOKEN_PARAMETER',''])
            if self.headers.get('Authorization')!='user_token '+USER:return self.reply(401,['ERROR_GLPI_LOGIN_USER_TOKEN',''])
            t='s'+str(time.time_ns());s.sessions.add(t);return self.reply(200,dict(session_token=t))
        t=self.headers.get('Session-Token')
        if t not in s.sessions:return self.reply(401,['ERROR_SESSION_TOKEN_INVALID',''])
        if parts[0]=='killSession':s.sessions.discard(t);return self.reply(200,True)
        if parts[0]=='getGlpiConfig':return self.reply(200,dict(cfg_glpi=dict(version='10.0.99-contrato')))
        if parts[0]=='getMyEntities':return self.reply(200,dict(myentities=list(s.rows['Entity'].values())))
        if parts[0]=='getActiveProfile':return self.reply(200,dict(active_profile=dict(name='Integração',ticket=7,followup=7)))
        if parts[0] not in ITEMS:return self.reply(400,['ERROR_RESOURCE_NOT_FOUND_NOR_COMMONDBTM',''])
        with s.lock:
            table=s.rows[parts[0]]
            if method=='GET':
                if len(parts)==1:rows=sorted(table.values(),key=lambda r:(r.get('date_mod',''),r['id']),reverse=q.get('order')=='DESC')
                elif int(parts[1]) not in table:return self.reply(404,['ERROR_ITEM_NOT_FOUND',''])
                elif len(parts)==2:return self.reply(200,table[int(parts[1])])
                else:rows=[r for r in s.rows[parts[2]].values() if int(parts[1]) in (r.get('items_id'),r.get('tickets_id'))]
                a,b=map(int,q.get('range','0-49').split('-'))
                if a and a>=len(rows):return self.reply(400,['ERROR_RANGE_EXCEED_TOTAL',''])
                part=rows[a:b+1];return self.reply(200 if len(part)==len(rows) else 206,part,Content_Range=f'{a}-{a+max(len(part)-1,0)}/{len(rows)}')
            s.writes+=1
            if 'multipart' in (self.headers.get('Content-Type') or ''):
                m=json.loads(re.search(rb'name="uploadManifest".*?\r\n\r\n(.*?)\r\n--',raw,re.S)[1])['input'];body=dict(m,content_bytes=len(re.search(rb'name="filename\[0\]".*?\r\n\r\n(.*?)\r\n--',raw,re.S)[1]))
            else:body=json.loads(raw)['input']
            if method=='PUT':
                if int(parts[1]) not in table:return self.reply(404,['ERROR_ITEM_NOT_FOUND',''])
                table[int(parts[1])].update(body,date_mod=stamp());code,out=200,[{parts[1]:True,'message':''}]
            else:n=s.add(parts[0],body);code,out=201,dict(id=n,message='')
        if s.lose:s.lose-=1;self.close_connection=True;self.connection.close();return   # gravou, mas a resposta se perdeu
        self.reply(code,out)
    def do_GET(self):self.run('GET')
    def do_POST(self):self.run('POST')
    def do_PUT(self):self.run('PUT')
_server=None;_lock=threading.Lock()
def server():
    global _server
    with _lock:
        if not _server:
            _server=ThreadingHTTPServer(('127.0.0.1',0),Handler);_server.daemon_threads=True;_server.state=State();threading.Thread(target=_server.serve_forever,daemon=True).start()
    return _server
def url():return f'http://127.0.0.1:{server().server_port}/apirest.php'
