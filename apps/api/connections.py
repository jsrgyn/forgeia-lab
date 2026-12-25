"""Provider contracts. The sole transport is a short-lived loopback simulator."""
from datetime import date
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler,HTTPServer
from threading import Thread
from uuid import uuid4
import json,time
from pydantic import BaseModel,Field
import library,access
from catalog import require
import ambiente,providers

AREA='IA · Conexões'
PERSONAL=['Codex com ChatGPT','Claude Code','Google Antigravity']


class Chat:
    path='/v1/chat/completions'
    def request(self,model,key):
        return self.path,{'Authorization':'Bearer '+key},dict(model=model,messages=[dict(role='user',content='Teste')])
    def parse(self,d):
        return d['choices'][0]['message']['content']


class OpenAI(Chat):
    pass


class DeepSeek(Chat):
    path='/chat/completions'


class Anthropic:
    def request(self,model,key):
        return '/v1/messages',{'x-api-key':key,'anthropic-version':'2023-06-01'},dict(
            model=model,max_tokens=8,messages=[dict(role='user',content='Teste')])
    def parse(self,d):
        return d['content'][0]['text']


class Gemini:
    def request(self,model,key):
        return '/v1beta/models/'+model+':generateContent',{'x-goog-api-key':key},dict(
            contents=[dict(parts=[dict(text='Teste')])])
    def parse(self,d):
        return d['candidates'][0]['content']['parts'][0]['text']


ADAPTERS={'OpenAI':OpenAI(),'Anthropic':Anthropic(),'Gemini Developer':Gemini(),'DeepSeek':DeepSeek(),'Compatível':Chat()}


def simulate(provider,model,key,case='200'):
    adapter=ADAPTERS[provider]
    path,headers,body=adapter.request(model,key)
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):
            pass
        def do_POST(self):
            data=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
            if provider=='Gemini Developer':
                valid=(self.path=='/v1beta/models/'+model+':generateContent' and self.headers.get('x-goog-api-key')==key
                       and data=={'contents':[{'parts':[{'text':'Teste'}]}]})
                out={'candidates':[{'content':{'parts':[{'text':'OK'}]}}]}
            else:
                valid=data.get('model')==model and data.get('messages')==[{'role':'user','content':'Teste'}]
                if provider=='Anthropic':
                    valid=valid and self.path=='/v1/messages' and self.headers.get('x-api-key')==key and self.headers.get('anthropic-version')=='2023-06-01' and data.get('max_tokens')==8
                    out={'content':[{'type':'text','text':'OK'}]}
                else:
                    valid=valid and self.headers.get('Authorization')=='Bearer '+key and self.path==('/chat/completions' if provider=='DeepSeek' else '/v1/chat/completions')
                    out={'choices':[{'message':{'content':'OK'}}]}
            if case=='timeout':
                time.sleep(.25)
                return
            self.send_response(int(case) if valid else 400)
            self.end_headers()
            self.wfile.write(json.dumps(out if case=='200' else {}).encode())
    with HTTPServer(('127.0.0.1',0),Handler) as server:
        server.timeout=1
        t=Thread(target=server.handle_request)
        t.start()
        conn=HTTPConnection('127.0.0.1',server.server_port,timeout=.15)
        try:
            conn.request('POST',path,json.dumps(body),{**headers,'Content-Type':'application/json'})
            response=conn.getresponse()
            data=json.loads(response.read(8192))
            if response.status==200:
                require(adapter.parse(data)=='OK',502)
            return str(response.status)
        except TimeoutError:
            return 'timeout'
        finally:
            conn.close()
            t.join()


class Config(BaseModel,extra='forbid'):
    provider:str
    account:str=Field(pattern=r'^[A-Za-z0-9-]{1,24}$')
    model:str=Field(pattern=r'^[A-Za-z0-9.-]{1,48}$')
    region:str=Field(pattern=r'^[a-z0-9-]{1,24}$')
    quota:int=Field(ge=1,le=1000)
    expires:date


def records(c):
    return {r['info']['item']['id']:r['info']['item'] for r in c.execute(
        "SELECT info FROM admin_log WHERE area=%s ORDER BY seq",(AREA,))}


def manage(c,org,project,actor,cmd,version,log):
    rows=records(c)
    op,d=cmd.op,cmd.args
    if op=='list':
        return dict(version=version,trial=ambiente.trial(),engine=providers.engine(),providers=list(ADAPTERS),personal=PERSONAL,scope=project,records=list(rows.values()),
                    audit=c.execute('SELECT seq,actor,action,created FROM admin_log WHERE area=%s ORDER BY seq DESC LIMIT 30',(AREA,)).fetchall())
    require(cmd.expected==version,409,'Atualize conexões')
    access.check(c,project,actor,'Usar conexão' if op=='test' else 'Gerenciar modelo')
    if op=='create':
        cfg=Config.model_validate(d)
        require(cfg.provider in ADAPTERS or cfg.provider in PERSONAL,422)
        personal=cfg.provider in PERSONAL
        r=dict(**cfg.model_dump(mode='json'),scope=project,id=str(uuid4()),owner=actor,
               product=cfg.provider if personal else 'API',runtime='Interativo externo' if personal else 'Simulador' if ambiente.trial() else 'Sem chamada',
               ref=None if personal else str(uuid4()),used=0,status='Configurado',real='Não verificado',enabled=False)
    else:
        r=rows.get(d['id'])
        require(r,404)
        require(r['status']!='Revogado',409)
        if op=='revoke':
            r.update(status='Revogado',ref=None)
        else:
            require(r['provider'] in ADAPTERS and r['ref'],403,'Produto interativo sem delegação')
            if op=='rotate':
                r.update(ref=str(uuid4()),status='Configurado')
            elif op=='test':
                case=d.get('case','200')
                require(set(d)<={'id','case'} and case in ('200','401','403','429','timeout'),422)
                if date.fromisoformat(r['expires'])<=date.today():
                    code='Expirado'
                elif r['used']>=r['quota']:
                    code='Cota esgotada'
                else:
                    code=simulate(r['provider'],r['model'],library.secret(org,project,r['ref']).hex(),case)
                    r['used']+=1
                r.update(last=code,status='Autenticado (simulação)' if code=='200' else 'Indisponível')
            else:
                require(False,403)
    log(c,org,actor,AREA,op,dict(item=r))
    return r
