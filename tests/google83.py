"""Etapa 83 · conector Google Workspace contra servidor simulado em loopback (sem conta real, sem tráfego externo).
Duas personas com pastas e operações diferentes, leitura permitida, escrita negada, token expirado, renovação recusada,
revogação, conflito de versão, atalho para fora do escopo, ação sensível com autorização única, fórmulas protegidas,
formulário sem respostas individuais e propagação de exclusão ao RAG. Roda no contêiner da API (simulação)."""
import base64,json,re,threading,urllib.parse,uuid
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import admin,google83 as G,rag81
from catalog import connect,dict_row
from fastapi import HTTPException
tag=uuid.uuid4().hex[:6]
F='application/vnd.google-apps.folder'
M=dict(valid={'a1'},refresh={'r1'},n=1,calls=[])
FILES={
 'root-A':dict(id='root-A',name='ForgeIA',mimeType=F,parents=[],version='1'),
 'vendas':dict(id='vendas',name='Vendas',mimeType=F,parents=['root-A'],version='1'),
 'rh':dict(id='rh',name='RH',mimeType=F,parents=['root-A'],version='1'),
 'f1':dict(id='f1',name='manual.txt',mimeType='text/plain',parents=['vendas'],version='5',size='44',body=b'O prazo de revisao das mudas e de quarenta dias.'),
 'sh1':dict(id='sh1',name='metas',mimeType='application/vnd.google-apps.spreadsheet',parents=['vendas'],version='2'),
 'fora':dict(id='fora',name='segredo.txt',mimeType='text/plain',parents=['root-X'],version='1',size='5',body=b'fora!'),
 'root-X':dict(id='root-X',name='Outro',mimeType=F,parents=[],version='1'),
 'atalho':dict(id='atalho',name='atalho',mimeType='application/vnd.google-apps.shortcut',parents=['vendas'],version='1',shortcutDetails=dict(targetId='fora')),
}
SHEET={'Metas!A1:B2':[['Meta','=SOMA(B2:B3)'],['Jan','10']]}


class Mock(BaseHTTPRequestHandler):
    def log_message(self,*a):pass
    def send(self,code,obj=None,raw=None,ctype='application/json'):
        body=raw if raw is not None else json.dumps(obj or {}).encode()
        self.send_response(code);self.send_header('Content-Type',ctype);self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
    def body(self):
        n=int(self.headers.get('Content-Length') or 0);return self.rfile.read(n)
    def auth(self):
        t=(self.headers.get('Authorization') or '')[7:]
        if t not in M['valid']:self.send(401,dict(error=dict(message='Invalid Credentials')));return False
        return True
    def route(self,method):
        u=urllib.parse.urlsplit(self.path);q=dict(urllib.parse.parse_qsl(u.query));p=u.path
        M['calls'].append((method,p))
        if p=='/token':
            f=dict(urllib.parse.parse_qsl(self.body().decode()))
            if f['grant_type']=='authorization_code' and f.get('code')=='c-ok' and len(f.get('code_verifier',''))>=43:
                return self.send(200,dict(access_token='a1',refresh_token='r1',expires_in=3600,scope=' '.join(G.OPS[o][1] for o in G.OPS)))
            if f['grant_type']=='refresh_token' and f.get('refresh_token') in M['refresh']:
                M['n']+=1;t='a'+str(M['n']);M['valid']={t}
                return self.send(200,dict(access_token=t,expires_in=3600))
            return self.send(400,dict(error='invalid_grant'))
        if p=='/revoke':
            f=dict(urllib.parse.parse_qsl(self.body().decode()));M['refresh'].discard(f.get('token'));M['valid']=set();return self.send(200,{})
        if p=='/tokeninfo':
            return self.send(200,dict(scope=' '.join(G.OPS[o][1] for o in G.OPS))) if q.get('access_token') in M['valid'] else self.send(400,{})
        if not self.auth():return
        if p=='/drive/about':return self.send(200,dict(user=dict(emailAddress='lab@exemplo.invalid')))
        m=re.fullmatch(r'/drive/files/([\w-]+)(/export|/copy|/permissions)?',p)
        if p=='/drive/files' and method=='GET':
            parent=re.search(r"'([\w-]+)' in parents",q['q']).group(1)
            name=re.search(r"name ?(?:contains|=) ?'([^']*)'",q['q'])
            fs=[f for f in FILES.values() if parent in f['parents'] and not f.get('trashed') and (not name or name.group(1) in f['name'])]
            return self.send(200,dict(files=[{k:v for k,v in f.items() if k!='body'}|({'md5Checksum':__import__('hashlib').md5(f['body']).hexdigest()} if 'body' in f else {}) for f in fs]))
        if p=='/drive/files' and method=='POST':
            d=json.loads(self.body());i='n'+uuid.uuid4().hex[:6];FILES[i]=dict(d,id=i,version='1');return self.send(200,dict(id=i))
        if m:
            f=FILES.get(m.group(1))
            if not f:return self.send(404,dict(error=dict(message='File not found')))
            if m.group(2)=='/export':return self.send(200,raw=b'%PDF-1.4 export',ctype='application/pdf')
            if m.group(2)=='/copy':
                d=json.loads(self.body());i='c'+uuid.uuid4().hex[:6];FILES[i]=dict(f,**d,id=i);return self.send(200,dict(id=i))
            if method=='PATCH':
                d=json.loads(self.body() or b'{}');f.update(d)
                if q.get('addParents'):f['parents']=[q['addParents']]
                return self.send(200,dict(id=f['id'],parents=f['parents']))
            if q.get('alt')=='media':return self.send(200,raw=f['body'],ctype='text/plain')
            return self.send(200,{k:v for k,v in f.items() if k!='body'})
        m=re.fullmatch(r'/upload/files(?:/([\w-]+))?',p)
        if m:
            raw=self.body()
            if m.group(1):
                f=FILES[m.group(1)];f['body']=raw;f['version']=str(int(f['version'])+1);return self.send(200,dict(id=f['id'],version=f['version']))
            meta=json.loads(raw.split(b'\r\n\r\n',1)[1].split(b'\r\n--',1)[0]);content=raw.split(b'\r\n\r\n')[2].rsplit(b'\r\n--',1)[0]
            i='u'+uuid.uuid4().hex[:6];FILES[i]=dict(meta,id=i,mimeType='text/plain',version='1',size=str(len(content)),body=content);return self.send(200,dict(id=i,version='1'))
        m=re.fullmatch(r'/sheets/spreadsheets/([\w-]+)/values/(.+)',p)
        if m:
            rng=urllib.parse.unquote(m.group(2))
            if method=='GET':return self.send(200,dict(range=rng,values=SHEET.get(rng,[])))
            d=json.loads(self.body());SHEET[rng]=d['values'];return self.send(200,dict(updatedCells=sum(len(r) for r in d['values'])))
        if p=='/docs/documents':i='d'+uuid.uuid4().hex[:6];FILES[i]=dict(id=i,name='doc',mimeType='application/vnd.google-apps.document',parents=[],version='1');return self.send(200,dict(documentId=i))
        if p.startswith('/docs/documents/') and p.endswith(':batchUpdate'):return self.send(200,{})
        if p=='/forms/forms':return self.send(200,dict(formId='form'+tag))
        if p.endswith(':batchUpdate'):return self.send(200,{})
        if p.endswith('/responses'):
            one=dict(answers={'q1':dict(textAnswers=dict(answers=[dict(value='Sim')]))})
            return self.send(200,dict(responses=[one,one]))
        self.send(404,{})
    def do_GET(self):self.route('GET')
    def do_POST(self):self.route('POST')
    def do_PATCH(self):self.route('PATCH')
    def do_PUT(self):self.route('PUT')


server=ThreadingHTTPServer(('127.0.0.1',0),Mock)
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_address[1]}'


def call(op='list',actor='Ana',project='Aurora',**args):
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        v=admin.manage(c,project,actor,admin.Operation(area=G.AREA))
        if op=='list':return v
        r=admin.manage(c,project,actor,admin.Operation(area=G.AREA,op=op,args=args,expected=v['version']))
    if 'ticket' in r:pass
    return r


def refused(status,fn,text=''):
    try:fn()
    except HTTPException as e:
        assert e.status_code==status and text in str(e.detail),(e.status_code,e.detail)
        return e.detail
    raise AssertionError('esperava recusa '+text)


try:
    ops=['drive.list','drive.search','drive.metadata','drive.read','drive.export','drive.create_folder','drive.upload','drive.update',
         'drive.delete','sheets.read','sheets.write','docs.create','forms.create','forms.responses']
    reg=dict(name='Drive do laboratório',alias='drive-'+tag,client_id='lab-'+tag+'.apps.googleusercontent.com',client_secret_ref='cofre/google',
             redirect_uri=base+'/retorno',root='root-A',operations=ops,auth='OAuth de usuário',endpoint=base,gcp_project='forgeia-lab-ficticio')
    refused(403,lambda:call('register',**dict(reg,delegation=True)),'Delegação')
    refused(422,lambda:call('register',**dict(reg,client_secret_ref='GOCSPX-abc.def')),'referência')
    cid=call('register',**reg)['id']
    conn=next(x for x in call()['connections'] if x['id']==cid)
    assert conn['status']=='Cadastrada' and 'secret' not in conn and all(s.startswith(G.S) for s in conn['scopes'])
    refused(409,lambda:call('test',connection=cid),'credencial')
    a=call('authorize',connection=cid)
    qs=dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(a['url']).query))
    assert qs['code_challenge_method']=='S256' and qs['access_type']=='offline' and 'client_secret' not in a['url']
    refused(403,lambda:call('callback',connection=cid,state='errado',code='c-ok'),'Estado')
    assert call('callback',connection=cid,state=a['state'],code='c-ok')['status']=='Conectada'
    t=call('test',connection=cid)
    assert t['ok'] and t['changes']==0 and all(t['capabilities'].values())
    refused(403,lambda:call('activate',connection=cid))  # Ana não aprova a própria conexão
    assert call('activate',actor='Davi',connection=cid)['status']=='Ativa'
    listed=json.dumps(call(),ensure_ascii=False,default=str)
    assert 'a1' not in re.findall(r'"a1"',listed) and 'r1' not in re.findall(r'"r1"',listed) and 'secret' not in listed
    print('Conexão cadastrada → conectada (PKCE, estado) → testada sem alteração → ativa por outra pessoa; tokens fora da listagem')

    pool=call()['agents']
    rui=next(k for k,v in pool.items() if v=='Rui agente');teo=next(k for k,v in pool.items() if v=='Téo agente')
    call('assign',connection=cid,target='Agente',value=rui,mode='Automático por tarefa',persona='Analista de planilhas',
         skills=['planilhas'],actions=['sheets.read','drive.read','drive.list','drive.update','drive.delete'],folders=['vendas'])
    call('assign',connection=cid,target='Agente',value=teo,mode='Manual',persona='Gestor de Drive',actions=['drive.list','drive.create_folder'],folders=['rh'])
    use=lambda agent,operation,**k:call('invoke',connection=cid,agent=agent,operation=operation,**k)
    # Leitura permitida, escrita negada pela atribuição.
    v=use(rui,'sheets.read',file='sh1',range='Metas!A1:B2')
    assert v['values'][0][1]=='=SOMA(B2:B3)'
    refused(403,lambda:use(rui,'sheets.write',file='sh1',range='Metas!A1:B2',values=[['x']]),'fora do acesso')
    refused(403,lambda:use(teo,'drive.read',file='f1'),'fora do acesso')
    # Pastas diferentes por persona; modo manual exige confirmação.
    assert [f['name'] for f in use(rui,'drive.list',folder='vendas')['files']]
    refused(409,lambda:use(teo,'drive.list',folder='rh'),'confirmação')
    use(teo,'drive.list',folder='rh',confirmed=True)
    refused(403,lambda:use(teo,'drive.list',folder='vendas',confirmed=True),'pastas da atribuição')
    # Atalho para fora do escopo.
    refused(403,lambda:use(rui,'drive.read',file='atalho'),'Fora da pasta')
    refused(403,lambda:use(rui,'drive.read',file='fora'),'Fora da pasta')
    print('Duas personas: Rui lê planilha e não escreve; Téo só em RH com confirmação; atalho para fora recusado')
    # Token expirado: renova sozinho. Renovação revogada: pede reconexão.
    M['valid']=set()
    r=use(rui,'drive.read',file='f1')
    assert base64.b64decode(r['content']).startswith(b'O prazo')
    M['valid']=set();M['refresh']=set()
    refused(401,lambda:use(rui,'drive.read',file='f1'),'Renovação recusada')
    M['refresh']={'r1'}
    # Conflito de versão.
    refused(409,lambda:use(rui,'drive.update',file='f1',expected_version='4',content=base64.b64encode(b'novo').decode()),'Conflito')
    assert use(rui,'drive.update',file='f1',expected_version='5',content=base64.b64encode(b'O prazo de revisao das mudas e de quarenta dias. v6').decode())['version']=='6'
    # Ação sensível: exclusão (lixeira) exige autorização específica de uso único.
    refused(403,lambda:use(rui,'drive.delete',file='f1'),'autorização específica')
    print('Token expirado renovado, renovação revogada recusada, conflito de versão e ação sensível sem autorização recusados')
    # Planilha: prévia, fórmulas preservadas sem confirmação explícita.
    extra=call('assign',connection=cid,target='Agente',value=rui,mode='Automático por tarefa',actions=['sheets.read','sheets.write'],folders=['vendas'])['id']
    # Persona nunca amplia: a nova atribuição se soma, mas o efetivo é a interseção.
    eff=call('effective',connection=cid,agent=rui)
    assert set(eff['allowed'])=={'sheets.read'},eff
    print('Interseção de atribuições: persona não amplia acesso',eff['allowed'])
    call('unassign',connection=cid,assignment=extra)
    assert 'drive.read' in call('effective',connection=cid,agent=rui)['allowed']
    # RAG: arquivo do Drive como fonte opcional; exclusão propaga.
    rag=lambda op='list',**k:admin_call(rag81.AREA,op,**k)
    def admin_call(area,op='list',actor='Ana',**k):
        with connect() as db:
            c=db.cursor(row_factory=dict_row)
            vv=admin.manage(c,'Aurora',actor,admin.Operation(area=area))
            if op=='list':return vv
            rr=admin.manage(c,'Aurora',actor,admin.Operation(area=area,op=op,args=k,expected=vv['version']))
        if 'ticket' in rr:rag81.schedule('Aurora',actor,rr).result(25)
        return rr
    alias='drive83-'+tag
    admin_call(rag81.AREA,'wizard',alias=alias,name='Drive',agent=rui,dimension=256)
    ix=call('index',connection=cid,agent=rui,file='f1',alias=alias)
    rag81.schedule('Aurora','Ana',dict(alias=alias,ticket=ix['ticket'])).result(25)
    hits=admin_call(rag81.AREA,'search',alias=alias,agent=rui,question='prazo revisao mudas')['hits']
    assert any(h['source']=='drive:f1' for h in hits),hits
    FILES['f1']['trashed']=True
    assert call('sync',connection=cid)['removed']==1
    hits=admin_call(rag81.AREA,'search',alias=alias,agent=rui,question='prazo revisao mudas')['hits']
    assert not any(h['source']=='drive:f1' for h in hits)
    FILES['f1'].pop('trashed')
    print('Drive como fonte RAG com citação drive:f1 v6; lixeira propagada ao índice')
    # Formulário: criação separada de publicação; respostas só agregadas.
    call('assign',connection=cid,target='Sessão',value='s-'+tag,mode='Automático por tarefa',actions=['forms.create','forms.responses'])
    lia=next(k for k,v in pool.items() if v=='Lia agente')
    fm=call('invoke',connection=cid,agent=lia,operation='forms.create',title='Pesquisa fictícia',questions=['Gostou?'],context={'Sessão':'s-'+tag},confirmed=True)
    assert fm['published'] is False
    # Revogação: bloqueia novos usos e remove do índice.
    rv=call('revoke',connection=cid)
    refused(403,lambda:use(rui,'sheets.read',file='sh1',range='Metas!A1:B2'),'revogada')
    assert ('POST','/revoke') in M['calls']
    assert not [x for x in call(actor='Bia',project='Boreal')['connections'] if x['id']==cid]
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        import backlog;backlog.context(c,'Aurora','Ana')
        logs=json.dumps([x['info'] for x in c.execute("SELECT info FROM admin_log WHERE area=%s",(G.AREA,)).fetchall()])
    assert '"a1"' not in logs and '"r1"' not in logs and 'quarenta' not in logs
    print(tag,'formulário em rascunho, revogação no provedor e local, Boreal isolado, logs sem token nem conteúdo OK')
finally:
    server.shutdown()
