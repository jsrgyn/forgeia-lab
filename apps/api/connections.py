"""Conexões com provedores. Na simulação, só o ensaio em laço local. Em homologação e produção, a chave fica cifrada no cofre e o pedido sai pelo serviço de saída."""
from datetime import date
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler,HTTPServer
from threading import Thread
from uuid import uuid4
import json,time
from pydantic import BaseModel,Field
import library,access
from catalog import require
import ambiente,cofre,destinos,evo,providers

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


# Destino de cada provedor conhecido: nome, caminhos liberados e forma da chave. O primeiro caminho lista modelos, sem custo.
KNOWN={'OpenAI':('api.openai.com',['/v1/models','/v1/chat/completions'],'bearer'),'Anthropic':('api.anthropic.com',['/v1/models','/v1/messages'],'x-api-key'),
    'Gemini Developer':('generativelanguage.googleapis.com',['/v1beta/models','/v1beta/models/{m}:generateContent','/v1beta/models/{m}:streamGenerateContent'],'x-goog-api-key'),
    'DeepSeek':('api.deepseek.com',['/models','/chat/completions'],'bearer')}
HEADERS={'Anthropic':{'anthropic-version':'2023-06-01'}}
OWNERS={v[0]:k for k,v in KNOWN.items()}
HERE='Servidor de modelos deste Mac'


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


def target(r,d):
    """Destino liberado para esta conexão, montado aqui: a pessoa só informa endereço quando o provedor não é conhecido."""
    if r['provider'] in KNOWN:
        require(not {'onde','nome','porta','base','servidor'}&set(d),422,'O destino deste provedor é fixo')
        name,paths,auth=KNOWN[r['provider']];out=dict(esquema='https',nome=name,porta=443,caminhos=[p.replace('{m}',r['model']) for p in paths],cabecalho=auth)
    elif d.get('onde')=='mac':
        port=str(d.get('servidor') or '');require(port.isdecimal() and int(port) in destinos.MAC_PORTS,422,'Escolha o servidor de modelos deste Mac')
        out=dict(esquema='http',nome=destinos.MAC,porta=int(port),caminhos=['/v1/models','/v1/chat/completions'],cabecalho='bearer' if d.get('valor') else '')
    else:
        port=str(d.get('porta') or 443);require(port.isdecimal() and len(port)<6,422,'Porta inválida');base=str(d.get('base') or '/v1').rstrip('/')
        out=dict(esquema='https',nome=str(d.get('nome') or '').strip().lower(),porta=int(port),caminhos=[base+'/models',base+'/chat/completions'],cabecalho='bearer')
    why=destinos.wrong(out);require(not why,422,why)
    # Com outro nome, a parada e o teto do fornecedor não alcançariam a conexão.
    require(r['provider'] in KNOWN or out['nome'] not in OWNERS,422,f"Este endereço é do provedor {OWNERS.get(out['nome'])}. Cadastre a conexão com ele");return out
def vendor(r):
    """Nome do fornecedor que precisa estar aprovado em Segurança e privacidade."""
    return r['provider'] if r['provider'] in KNOWN else HERE if r['destino']['nome']==destinos.MAC else r['destino']['nome']


def check(c,org,project,actor,r,version,log):
    """Pede a lista de modelos ao destino. O pedido sai depois de confirmar a transação, e o resultado entra em outra."""
    import sec97
    require(r.get('destino'),409,'Cadastre o destino e a chave desta conexão');require(date.fromisoformat(r['expires'])>date.today(),409,'A validade da conexão passou');require(r['used']<r['quota'],409,'A cota de testes desta conexão acabou')
    x=evo.Ctx(c,org,project,actor,AREA,{},version,log);d=r['destino'];age=lambda c:(cofre.row(c,r['id']) or {}).get('version');before=age(c)
    e=sec97.egress(x.of(sec97.AREA),vendor(r),'modelo','Pública','',envio=dict(destino=d,caminho=d['caminhos'][0],metodo='GET',item=r['id'],cabecalhos=HEADERS.get(r['provider']),segundos=20,ferramenta=AREA),interno=d['nome']==destinos.MAC)
    if not e['ok']:
        # A decisão da porta de saída fica registrada: por isso a recusa volta como resultado, e não como erro que desfaz a gravação.
        text='Pedido não enviado. '+e['motivo'];log(c,org,actor,AREA,'conferir',dict(item=dict(r,last=text)));return dict(ok=False,texto=text,fornecedor=vendor(r))
    out={}
    def run():
        status=0;found=None
        try:
            a=cofre.send(e['envio']);status=a.status;raw=a.read();why=''
            if status==200:
                try:v=json.loads(raw);found=any(str(m.get('id') or m.get('name') or '').removeprefix('models/')==r['model'] for m in (v.get('data') or v.get('models') or []))
                except (ValueError,AttributeError,TypeError):why='O destino respondeu, mas não com uma lista de modelos'
        except cofre.Refused as x:why=str(x)
        text=why or {200:'O destino respondeu e a conexão está conferida.'+('' if found else f" O modelo {r['model']} não apareceu na lista dele."),401:'O destino recusou a chave',403:'A chave não tem permissão neste destino',404:'O destino não tem este caminho',429:'O destino pediu para esperar: limite atingido'}.get(status,f'O destino respondeu com o código {status}')
        good=status==200 and not why
        def write(x):
            now=records(x.c)[r['id']]
            # Quem trocou a chave ou o destino no meio da conferência não herda o resultado da anterior.
            if now['status']!='Revogado' and now.get('destino')==d and age(x.c)==before and (not d['cabecalho'] or cofre.row(x.c,r['id'])['state']=='Ativa'):x.log(x.c,x.org,x.actor,AREA,'conferir',dict(item=dict(now,used=now['used']+1,last=text,real='Conferido em '+time.strftime('%d/%m/%Y %H:%M') if good else 'Não verificado')))
        evo.within(project,actor,AREA,write);out.update(ok=good,texto=text,codigo=status)
    out['_after']=[run];return out


def manage(c,org,project,actor,cmd,version,log):
    rows=records(c);cut=False
    op,d=cmd.op,cmd.args
    if op=='list':
        keys=cofre.show(c,rows);live=[dict(r,credencial=keys.get(k),onde=destinos.address(r['destino']) if r.get('destino') else None,fornecedor=vendor(r) if r.get('destino') else None) for k,r in rows.items()]
        return dict(saida=cofre.absent(),conhecidos={k:v[0] for k,v in KNOWN.items()},mac=[dict(id=str(p),name=f'{n}, porta {p}') for p,n in destinos.MAC_PORTS.items()],version=version,trial=ambiente.trial(),engine=providers.engine(),providers=list(ADAPTERS),personal=PERSONAL,scope=project,records=live,
                    audit=c.execute('SELECT seq,actor,action,created FROM admin_log WHERE area=%s ORDER BY seq DESC LIMIT 30',(AREA,)).fetchall())
    require(cmd.expected==version,409,'Atualize conexões')
    access.check(c,project,actor,'Usar conexão' if op in ('test','conferir') else 'Gerenciar modelo')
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
            cofre.revoke(c,r['id'],actor);cut=True
            r.update(status='Revogado',ref=None)
        elif op=='chave':
            # O valor chega uma vez, vai cifrado para o cofre e não entra no registro nem na resposta.
            require(set(d)<={'id','valor','onde','nome','porta','base','servidor'},422,'Verifique os campos da chave');require(r['ref'],403,'Este produto usa o seu próprio login: não guarde chave aqui')
            cofre.ready();r['destino']=target(r,d);value=d.get('valor') or ''
            if r['destino']['cabecalho']:cofre.store(c,org,actor,r['id'],value,r['destino'],'modelo',date.fromisoformat(r['expires']))
            else:cofre.revoke(c,r['id'],actor)
            r.update(real='Não verificado',last=None)
        elif op=='revogar_chave':
            require(cofre.revoke(c,r['id'],actor),409,'Não há chave ativa nesta conexão');cut=True;r.update(real='Não verificado',last=None)
        elif op=='conferir':
            return check(c,org,project,actor,r,version,log)
        else:
            require(r['provider'] in ADAPTERS and r['ref'],403,'Produto interativo sem delegação')
            if op=='rotate':
                require(ambiente.trial(),409,'Cadastre a chave nova em Destino e chave')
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
    # Revogar também encerra o que já estava saindo com esta chave.
    return dict(r,_after=[lambda:cofre.halt(org,'Conexão',r['id'])]) if cut and not ambiente.trial() else r
