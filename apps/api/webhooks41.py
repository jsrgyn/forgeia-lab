"""Transactional outbox and loopback-only HTTP consumer for the lab."""
from base64 import b64encode
from http.client import HTTPConnection, HTTPException
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread, Lock
import hmac, json, os, secrets, time, uuid
import access, library
from catalog import require, connect, dict_row, digest

AREA='Webhooks de saída'
ENV=os.getenv('FORGEIA_ENV')
FIELDS={'code':'codigo','state':'situacao','version':'revisao'}
EVENTS=['Cadastrar','Editar','Aprovar','Rejeitar','Publicar']
seen=set()
mutex=Lock()


def headers(key,ident,raw,now=None):
    stamp=str(int(time.time() if now is None else now))
    signature=hmac.digest(key,(ident+'.'+stamp+'.').encode()+raw,'sha256')
    return {'webhook-id':ident,'webhook-timestamp':stamp,
            'webhook-signature':'v1,'+b64encode(signature).decode(),
            'Content-Type':'application/cloudevents+json'}


def receive(key,h,raw,consumer):
    try:
        stamp=int(h['webhook-timestamp'])
        ident=h['webhook-id']
        expected=headers(key,ident,raw,stamp)['webhook-signature']
        if abs(time.time()-stamp)>300 or not hmac.compare_digest(expected,h['webhook-signature']):
            return 401
        if json.loads(raw)['id']!=ident:return 400
    except (TypeError,KeyError,ValueError):
        return 400
    with mutex:
        if (consumer,ident) in seen:return 200
        seen.add((consumer,ident))
    return 202


def deliver(key,job,response=None):
    raw=json.dumps(job['event'],sort_keys=True,separators=(',',':')).encode()
    h=headers(key,job['id'],raw)
    class Receiver(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def do_POST(self):
            data=self.rfile.read(int(self.headers['Content-Length']))
            self.send_response(response or receive(key,self.headers,data,job['sub']))
            self.send_header('Retry-After','2')
            self.end_headers()
    with HTTPServer(('127.0.0.1',0),Receiver) as server:
        server.timeout=2
        thread=Thread(target=server.handle_request,daemon=True)
        thread.start()
        conn=HTTPConnection('127.0.0.1',server.server_port,timeout=2)
        try:
            conn.request('POST','/forgeia',raw,h)
            result=conn.getresponse()
            return result.status,int(result.getheader('Retry-After','0'))
        finally:
            conn.close()
            thread.join(2)


def records(c):
    subs,jobs={},{}
    for row in c.execute('SELECT info FROM admin_log WHERE area=%s ORDER BY seq',(AREA,)):
        x=row['info']
        if x['env']==ENV:
            (subs if 'reference' in x else jobs)[x['id']]=x
    return subs,jobs


def envelope(sub,event,ident,correlation,hops):
    return dict(specversion='1.0',id=ident,type='lab.forgeia.demand.v1',
        source=f"/{ENV}/{sub['org']}/backlog",time=event['utc'],action=event['action'],
        correlation=correlation,hops=hops+1,datacontenttype='application/json',
        data={FIELDS[k]:event[k] for k in sub['fields']})


def enqueue(c,event,origin='backlog',correlation=None,hops=0,test=None):
    if ENV not in ('simulation','staging') or not access.extras(event['project']):return
    from admin import log
    sector=access.SECTOR[event['role']]
    subs,jobs=records(c)
    correlation=correlation or event['hash']
    for sub in subs.values():
        if not sub['active'] or sub['sector']!=sector:continue
        if test:
            if sub['id']!=test:continue
        elif sub['action']!=event['action'] or sub['priority'] not in ('*',event['content']['prioridade']):continue
        if origin in (sub['destination'],sub['id']) or hops>=3:continue
        ident=digest([sub['id'],correlation])
        if ident in jobs:continue
        item=dict(id=ident,sub=sub['id'],env=ENV,status='Fila',tries=0,due=0,
                  event=envelope(sub,event,ident,correlation,hops))
        log(c,sub['org'],event['actor'],AREA,'enqueue',item)


def manage(c,org,project,actor,cmd,version,log):
    require(ENV in ('simulation','staging'))
    access.check(c,project,actor,'Usar conexão')
    seat=access.row(c,project,actor)
    sector=seat['sector']
    subs,jobs=records(c)
    own={k:x for k,x in subs.items() if x['actor']==actor and x['sector']==sector}
    jobs={k:x for k,x in jobs.items() if x['sub'] in own}
    d,op=cmd.args,cmd.op
    if op=='list':
        return dict(version=version,sector=sector,events=EVENTS,fields=FIELDS,
            records=[{k:v for k,v in x.items() if k!='reference'} for x in own.values()],
            jobs=list(jobs.values())[::-1],
            audit=c.execute('SELECT seq,actor,action,created FROM admin_log WHERE actor=%s AND area=%s ORDER BY seq DESC LIMIT 30',(actor,AREA)).fetchall())
    require(cmd.expected==version,409)
    if op=='subscribe':
        require(d['destination']=='local:reference' and d['sector']==sector)
        require(d['action'] in EVENTS and d['priority'] in ('*','Alta','Média','Baixa')
                and isinstance(d['fields'],list) and 1<=len(d['fields'])<=3 and set(d['fields'])<=FIELDS.keys(),422)
        require(sum(x['active'] for x in own.values())<10,429)
        sub=dict(id=uuid.uuid4().hex,actor=actor,org=str(org),env=ENV,sector=sector,
                 action=d['action'],priority=d['priority'],fields=d['fields'],destination=d['destination'],
                 active=True,reference=secrets.token_hex(16),generation=seat['generation'])
    elif op in ('retry','dispatch'):
        job=jobs.get(d['id'])
        require(job and own[job['sub']]['active'])
        if op=='retry':
            require(job['status']=='Falha',409)
            job.update(tries=0,due=0,status='Fila')
        else:
            require(job['status'] in ('Fila','Reservada') and job['due']<=time.time(),409)
            job.update(status='Reservada',due=time.time()+15,lease=uuid.uuid4().hex)
        log(c,org,actor,AREA,op,job)
        return dict(id=job['id'])
    else:
        sub=own.get(d['id'])
        require(sub and sub['active'])
        if op=='test':
            from datetime import datetime,timezone
            enqueue(c,dict(project=project,role=access.ROLES[project][actor],actor=actor,
                    hash=uuid.uuid4().hex,utc=datetime.now(timezone.utc).isoformat(),action='Teste',
                    code='D00',state='Teste',version=1),test=sub['id'])
            return {}
        require(op in ('rotate','pause'),422)
        sub.update(reference=secrets.token_hex(16),active=op=='rotate')
    log(c,org,actor,AREA,op,sub)
    return dict(id=sub['id'])


def dispatch(project,actor,ident,transport=deliver):
    from admin import log
    def load(db,sent=False):
        c=db.cursor(row_factory=dict_row)
        seat=access.row(c,project,actor)
        subs,jobs=records(c)
        job=jobs.get(ident)
        require(job and job['status']=='Reservada',409)
        sub=subs[job['sub']]
        require(sub['actor']==actor and sub['sector']==seat['sector'] and sub['active']
                and sub['destination']=='local:reference' and access.extras(project))
        access.check(c,project,actor,'Usar conexão',sub['generation'])
        if not sent:
            import gov116
            gov116.stop(c,project,actor,vendor=gov116.HOOK,tool=AREA)
        return c,sub,job
    with connect() as db:
        _,sub,job=load(db)
        key=library.secret(sub['org'],project,'out:'+ENV+':'+sub['reference'])
    try:code,delay=transport(key,job)
    except (OSError,HTTPException):code,delay=0,0
    with connect() as db:
        c,current,latest=load(db,True)
        require(current==sub and latest==job,409)
        n=job['tries']+1
        transient=code in (0,408,429) or code>=500
        state='Entregue' if 200<=code<300 else 'Fila' if transient and n<3 else 'Falha'
        wait=max(delay if code==429 else 0,2**n)+secrets.randbelow(1000)/1000
        job.update(status=state,tries=n,code=code,due=time.time()+wait)
        log(c,sub['org'],actor,AREA,state,job)
        return dict(status=state,code=code)
