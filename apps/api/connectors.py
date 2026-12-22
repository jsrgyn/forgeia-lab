"""Versioned connector definitions. Only the built-in loopback fixture is routable."""
import base64, json, os, re, secrets
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread
from typing import Literal
from pydantic import BaseModel, Field, ConfigDict
import access, library
from catalog import require
from portable import safe

AREA='Central de integrações'
ROUTES={'simulation':'local:simulation','staging':'local:staging'}


class Manifest(BaseModel):
    model_config=ConfigDict(extra='forbid',strict=True)
    name:str=Field(pattern=r'^[a-z][a-z0-9-]{1,39}$')
    version:str=Field(pattern=r'^[1-9][0-9]?\.[0-9]{1,3}\.[0-9]{1,3}$')
    protocol:Literal['OpenAPI','GraphQL','AsyncAPI']
    auth:Literal['key','oauth2','service']
    description:dict


def examples():
    info=dict(title='Projetos fictícios',version='1.0.0')
    return [
      dict(name='projetos',version='1.0.0',protocol='OpenAPI',auth='key',
        description=dict(openapi='3.1.1',info=info,paths={'/projects':{
          'get':dict(operationId='listProjects',responses={'200':{'description':'Lista'}}),
          'post':dict(operationId='addProject',responses={'201':{'description':'Criado'}})}})),
      dict(name='consulta',version='1.0.0',protocol='GraphQL',auth='oauth2',
           description=dict(operations=['query Projects { projects { title } }'])),
      dict(name='eventos',version='1.0.0',protocol='AsyncAPI',auth='service',
           description=dict(asyncapi='3.0.0',info=info,channels={'projects':{'address':'projects'}},
                            operations={'observed':{'action':'receive','channel':{'$ref':'#/channels/projects'}}}))]


def operations(spec):
    doc=spec.description
    safe(json.dumps(spec.model_dump(),ensure_ascii=False))
    result={}
    def add(key,path,read):
        require(isinstance(key,str) and re.fullmatch('[A-Za-z][A-Za-z0-9_]{0,50}',key) and key not in result,422)
        result[key]=dict(path=path,read=read)
    if spec.protocol=='OpenAPI':
        require(set(doc)=={'openapi','info','paths'} and doc['openapi']=='3.1.1',422)
        require(isinstance(doc['paths'],dict),422)
        for path,methods in doc['paths'].items():
            require(re.fullmatch('/[a-zA-Z][a-zA-Z0-9_-]{0,48}',path),422)
            require(isinstance(methods,dict),422)
            for method,op in methods.items():
                require(method in ('get','post') and set(op)=={'operationId','responses'},422)
                require(isinstance(op['responses'],dict) and op['responses'],422)
                for status,response in op['responses'].items():
                    require(re.fullmatch('[1-5][0-9]{2}',status) and set(response)=={'description'} and
                            isinstance(response['description'],str),422)
                add(op['operationId'],path,method=='get')
    elif spec.protocol=='GraphQL':
        require(set(doc)=={'operations'},422)
        for q in doc['operations']:
            match=re.fullmatch(r'query ([A-Za-z]+) \{ projects \{ title \} \}',q)
            require(match,422)
            add(match[1],'/graphql',True)
    else:
        require(set(doc)=={'asyncapi','info','channels','operations'} and doc['asyncapi']=='3.0.0',422)
        require(isinstance(doc['channels'],dict) and isinstance(doc['operations'],dict),422)
        for channel,value in doc['channels'].items():
            require(re.fullmatch('[a-z]+',channel) and value=={'address':channel},422)
        for name,op in doc['operations'].items():
            require(set(op)=={'action','channel'} and op['action'] in ('receive','send'),422)
            require(op['channel'] in [{'$ref':'#/channels/'+k} for k in doc['channels']],422)
            add(name,'/'+op['channel']['$ref'].split('/')[-1],op['action']=='receive')
    if 'info' in doc:
        info=doc['info']
        require(set(info)=={'title','version'} and all(isinstance(x,str) and x for x in info.values()),422)
    require(0<len(result)<=20,422)
    return result


def local(spec,operation,project,credential):
    route=operations(spec)[operation]
    require(route['read'],403)
    if spec.protocol=='AsyncAPI':
        require(spec.auth=='service' and len(credential)==32,403)
        return dict(channel=route['path'][1:],payload=dict(title=project),transport='Evento em memória')
    require(route['path'] in ('/projects','/graphql'),409,'Operação indisponível no receptor local')
    key=credential.hex()
    bearer=secrets.token_urlsafe(24)
    basic='Basic '+base64.b64encode(('fixture:'+key).encode()).decode()
    header,value={'key':('X-API-Key',key),'service':('Authorization',basic),
                  'oauth2':('Authorization','Bearer '+bearer)}[spec.auth]
    class Receiver(BaseHTTPRequestHandler):
        def log_message(self,*_):pass
        def answer(self,obj):
            data=json.dumps(obj).encode()
            self.send_response(200);self.send_header('Content-Type','application/json')
            self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
        def do_POST(self):
            raw=self.rfile.read(int(self.headers.get('Content-Length',0)))
            if self.path=='/token' and self.headers.get('Authorization')==basic and raw==b'grant_type=client_credentials':
                return self.answer(dict(access_token=bearer,token_type='Bearer',expires_in=30))
            if self.path=='/graphql' and self.headers.get(header)==value and json.loads(raw)['query'] in spec.description['operations']:
                return self.answer(dict(data=dict(projects=[dict(title=project)])))
            self.send_error(403)
        def do_GET(self):
            if self.path=='/projects' and self.headers.get(header)==value:
                return self.answer(dict(projects=[dict(title=project)]))
            self.send_error(403)
    with HTTPServer(('127.0.0.1',0),Receiver) as server:
        def request(method,path,body,headers):
            server.timeout=2
            t=Thread(target=server.handle_request,daemon=True);t.start()
            conn=HTTPConnection('127.0.0.1',server.server_port,timeout=2)
            try:
                conn.request(method,path,body,headers)
                r=conn.getresponse()
                require(r.status==200,502,'Destino recusado')
                return json.loads(r.read(4096))
            finally:conn.close();t.join(3)
        if spec.auth=='oauth2':
            value='Bearer '+request('POST','/token','grant_type=client_credentials',
                {'Authorization':basic,'Content-Type':'application/x-www-form-urlencoded'})['access_token']
        if spec.protocol=='GraphQL':
            return request('POST','/graphql',json.dumps(dict(query='query '+operation+' { projects { title } }')),
                           {header:value,'Content-Type':'application/json'})
        return request('GET',route['path'],None,{header:value})


def records(c):
    return {r['entry']['alias']:r['entry'] for r in c.execute(
        "SELECT info->'entry' entry FROM admin_log WHERE area=%s ORDER BY seq",(AREA,))}


def manage(c,org,project,actor,cmd,version,log):
    env=os.environ.get('FORGEIA_ENV')
    require(env in ROUTES)
    rows=records(c)
    op,d=cmd.op,cmd.args
    account=access.row(c,project,actor)
    if op=='list':
        return dict(version=version,examples=examples(),schema=Manifest.model_json_schema(),
                    sectors=sorted(set(access.SECTOR.values())),destination=ROUTES[env],
                    records=[{k:v for k,v in x.items() if k!='reference'} for x in rows.values()],
                    audit=c.execute('SELECT seq,actor,action,created FROM admin_log WHERE area=%s ORDER BY seq DESC LIMIT 30',(AREA,)).fetchall())
    access.check(c,project,actor,'Usar conexão' if op=='call' else 'Autorizar ferramenta')
    require(version==cmd.expected,409,'Versão alterada')
    alias=d['alias']
    require(re.fullmatch(r'[a-z][a-z0-9-]{1,32}',alias),422)
    safe(alias)
    entry=rows.get(alias)
    result={}
    if op=='install':
        require(set(d)=={'alias','account','manifest','destination','sector','quota'},422)
        require(d['destination']==ROUTES[env] and d['sector'] in access.SECTOR.values(),403)
        require(type(d['quota']) is int and 1<=d['quota']<=1000 and re.fullmatch('[a-z][a-z0-9-]{1,30}',d['account']),422)
        safe(d['account'])
        spec=Manifest.model_validate(d['manifest'])
        ops=operations(spec)
        if entry:
            old=Manifest.model_validate(entry['definition'])
            require(old.name==spec.name and old.protocol==spec.protocol and old.auth==spec.auth and
                old.version.split('.')[0]==spec.version.split('.')[0] and
                tuple(map(int,old.version.split('.')))<tuple(map(int,spec.version.split('.'))) and
                all(ops.get(k)==v for k,v in operations(old).items()),409,'Atualização incompatível')
        entry=dict(alias=alias,definition=spec.model_dump(),destination=d['destination'],sector=d['sector'],
            account=d['account'],reference=secrets.token_hex(16),used=0,quota=d['quota'],
            operations={k:dict(**v,state='Desativada' if v['read'] else 'Bloqueada') for k,v in ops.items()})
    else:
        require(entry and entry['destination']==ROUTES[env],404)
        require(set(d)==({'alias'} if op in ('rotate','revoke') else {'alias','operation'}),422)
        if op in ('rotate','revoke'):
            entry['reference']=secrets.token_hex(16) if op=='rotate' else None
            for operation in entry['operations'].values():
                operation.pop('health',None)
                if operation['read']:operation['state']='Desativada' if op=='rotate' else 'Revogada'
        else:
            key=d['operation']
            operation=entry['operations'][key]
            require(operation['read'] and entry['reference'])
            if op=='publish':
                require(operation['state']=='Testada',409)
                operation['state']='Publicada'
            else:
                require(op in ('test','call'),422)
                if op=='call':require(account['sector']==entry['sector'] and operation['state']=='Publicada')
                require(entry['used']<entry['quota'],429)
                result=local(Manifest.model_validate(entry['definition']),key,project,
                    library.secret(org,project,entry['reference']))
                entry['used']+=1
                operation['health']='OK local'
                if op=='test':operation['state']='Testada'
    log(c,org,actor,AREA,op,dict(entry=entry,operation=d.get('operation','')))
    return result
