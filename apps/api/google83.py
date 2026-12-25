"""Etapa 83 (complemento) · Integrações > Google Drive e Workspace.

Adaptador para as APIs REST públicas: OAuth 2.0 (authorization code + PKCE, refresh, revoke, tokeninfo),
Drive v3, Docs v1, Sheets v4, Slides v1 e Forms v1. Endpoints conferidos com a documentação oficial
(developers.google.com/drive/api/reference/rest/v3, /docs/api, /sheets/api, /slides/api, /forms/api,
developers.google.com/identity/protocols/oauth2). Sem conta autorizada no laboratório: em simulação o mesmo
código fala com um servidor simulado em loopback; fora da simulação só aceita os hosts oficiais por HTTPS.

Tokens ficam cifrados (AES-GCM) com chave derivada do cofre do projeto e nunca saem do servidor:
não aparecem em listas, logs, exportações, prompts, API ou MCP."""
import base64,hashlib,json,os,re,secrets,time,urllib.parse,urllib.request,urllib.error,uuid
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
import access,gateway61,library,roster
from catalog import require,digest

AREA='Integrações · Google Workspace'
ENV=gateway61.ENV
OFFICIAL=dict(auth='https://accounts.google.com/o/oauth2/v2/auth',token='https://oauth2.googleapis.com/token',
    revoke='https://oauth2.googleapis.com/revoke',tokeninfo='https://oauth2.googleapis.com/tokeninfo',
    drive='https://www.googleapis.com/drive/v3',upload='https://www.googleapis.com/upload/drive/v3',
    docs='https://docs.googleapis.com/v1',sheets='https://sheets.googleapis.com/v4',
    slides='https://slides.googleapis.com/v1',forms='https://forms.googleapis.com/v1')
S='https://www.googleapis.com/auth/'
# Operação → API, escopo mínimo, risco e se exige autorização específica.
OPS={
 'drive.search':('Drive',S+'drive.readonly','leitura',False),'drive.list':('Drive',S+'drive.readonly','leitura',False),
 'drive.metadata':('Drive',S+'drive.readonly','leitura',False),'drive.read':('Drive',S+'drive.readonly','leitura',False),
 'drive.export':('Drive',S+'drive.readonly','leitura',False),'drive.create_folder':('Drive',S+'drive.file','escrita',False),
 'drive.upload':('Drive',S+'drive.file','escrita',False),'drive.copy':('Drive',S+'drive.file','escrita',False),
 'drive.update':('Drive',S+'drive.file','escrita',False),'drive.move':('Drive',S+'drive.file','escrita',True),
 'drive.share':('Drive',S+'drive.file','efeito externo',True),'drive.delete':('Drive',S+'drive.file','efeito externo',True),
 'docs.create':('Docs',S+'documents','escrita',False),'docs.read':('Docs',S+'documents.readonly','leitura',False),
 'sheets.read':('Sheets',S+'spreadsheets.readonly','leitura',False),'sheets.write':('Sheets',S+'spreadsheets','escrita',False),
 'slides.create':('Slides',S+'presentations','escrita',False),
 'forms.create':('Forms',S+'forms.body','escrita',False),'forms.publish':('Forms',S+'forms.body','efeito externo',True),
 'forms.responses':('Forms',S+'forms.responses.readonly','leitura',False)}
NATIVE={'application/vnd.google-apps.document':['application/pdf','application/vnd.openxmlformats-officedocument.wordprocessingml.document','text/plain'],
        'application/vnd.google-apps.spreadsheet':['application/pdf','application/vnd.openxmlformats-officedocument.spreadsheetml.sheet','text/csv'],
        'application/vnd.google-apps.presentation':['application/pdf','application/vnd.openxmlformats-officedocument.presentationml.presentation']}
FOLDER='application/vnd.google-apps.folder'
SHORTCUT='application/vnd.google-apps.shortcut'
MODES=('Desativado','Manual','Automático por tarefa','Obrigatório')
TARGETS=('Agente','Setor','Líder','Orquestrador','Processo','Atividade','Sessão')
PERSONAS=[('Gestor de Drive','drive-gestor',['drive.search','drive.list','drive.metadata','drive.create_folder','drive.copy']),
 ('Especialista Google Workspace','workspace-especialista',['drive.search','drive.metadata','docs.read','sheets.read']),
 ('Redator e revisor documental','docs-redator',['docs.create','docs.read','drive.export']),
 ('Analista de planilhas','sheets-analista',['sheets.read','sheets.write']),
 ('Especialista em apresentações','slides-especialista',['slides.create','drive.export']),
 ('Criador de formulários','forms-criador',['forms.create','forms.responses']),
 ('Analista de PDF e OCR','pdf-ocr',['drive.read']),('Especialista XML, XSD, WSDL e SOAP','xml-soap',['drive.read']),
 ('Integrador REST e OpenAPI','rest-openapi',['drive.read']),('Designer de landing pages','landing-designer',['drive.read','drive.export'])]


class GoogleError(Exception):
    def __init__(self,status,reason):
        super().__init__(reason);self.status=status;self.reason=reason


def records(c,project):
    out=dict(connection={},assignment={},authorization={},indexed={},history=[])
    for x in c.execute('SELECT info FROM admin_log WHERE area=%s ORDER BY seq',(AREA,)):
        d=x['info']
        if d.get('env')!=ENV or d.get('project')!=project:continue
        out[d['kind']][d['id']]=d
        out['history'].append({k:d[k] for k in ('kind','id','at','actor','event') if k in d})
    return out


def box(org,project,conn_id):
    return AESGCM(library.secret(org,project,'google83/'+conn_id))


def seal(org,project,conn_id,data):
    n=secrets.token_bytes(12)
    return base64.b64encode(n+box(org,project,conn_id).encrypt(n,json.dumps(data).encode(),conn_id.encode())).decode()


def unseal(org,project,conn_id,blob):
    raw=base64.b64decode(blob)
    return json.loads(box(org,project,conn_id).decrypt(raw[:12],raw[12:],conn_id.encode()))


def endpoints(conn):
    if ENV=='simulation' and conn.get('endpoint'):
        base=conn['endpoint']
        require(re.fullmatch(r'http://127\.0\.0\.1:\d{2,5}',base),422,'Servidor simulado só em loopback')
        return {k:base+'/'+k for k in OFFICIAL}
    return dict(OFFICIAL)


def http(method,url,token=None,data=None,form=None,raw=None,ctype=None,limit=2_000_000,timeout=10):
    u=urllib.parse.urlsplit(url)
    require(u.scheme=='https' and (u.hostname or '').endswith(('googleapis.com','accounts.google.com')) or
            u.scheme=='http' and u.hostname=='127.0.0.1' and ENV=='simulation',403,'Destino fora da lista permitida')
    headers={}
    body=None
    if token:headers['Authorization']='Bearer '+token
    if form is not None:body=urllib.parse.urlencode(form).encode();headers['Content-Type']='application/x-www-form-urlencoded'
    elif data is not None:body=json.dumps(data).encode();headers['Content-Type']='application/json'
    elif raw is not None:body=raw;headers['Content-Type']=ctype
    req=urllib.request.Request(url,body,headers,method=method)
    try:
        with urllib.request.urlopen(req,timeout=timeout) as r:
            payload=r.read(limit+1)
            if len(payload)>limit:raise GoogleError(413,'Resposta acima do limite')
            kind=r.headers.get('Content-Type','')
            return json.loads(payload) if 'json' in kind else payload
    except urllib.error.HTTPError as e:
        try:reason=json.loads(e.read(4096)).get('error',{})
        except Exception:reason={}
        msg=reason.get('message') if isinstance(reason,dict) else str(reason)
        raise GoogleError(e.code,(msg or e.reason or '')[:160])
    except (urllib.error.URLError,TimeoutError) as e:
        raise GoogleError(503,'Serviço indisponível')


class Client:
    """Executa chamadas com renovação automática do token de acesso. Nunca devolve tokens."""
    def __init__(self,c,org,project,conn,log,actor):
        self.c,self.org,self.project,self.conn,self.log,self.actor=c,org,project,conn,log,actor
        self.url=endpoints(conn)
        require(conn.get('secret'),409,'Conexão sem credencial')
        # Etapa 97: destino real só com fornecedor aprovado e vigente; o servidor simulado em loopback não é saída.
        if self.url==dict(OFFICIAL):
            import sec97
            sec97.guard(c,org,project,actor,log,'Google Workspace','integração','Interna','conexão '+conn['id'])
        import gov116
        gov116.stop(c,project,actor,vendor='Google Workspace')
        self.tok=unseal(org,project,conn['id'],conn['secret'])

    def refresh(self):
        require(self.tok.get('refresh'),401,'Token expirado e sem renovação; reconecte')
        try:
            r=http('POST',self.url['token'],form=dict(grant_type='refresh_token',refresh_token=self.tok['refresh'],
                client_id=self.conn['client_id']))
        except GoogleError as e:
            require(False,401,'Renovação recusada ('+str(e.status)+'); reconecte a conta')
        self.tok.update(access=r['access_token'],expires=time.time()+int(r.get('expires_in',3600)))
        self.conn['secret']=seal(self.org,self.project,self.conn['id'],self.tok)
        save(self.c,self.org,self.project,self.actor,self.log,'connection',dict(self.conn,event='renovada'))

    def __call__(self,method,api,path,**k):
        if self.tok.get('expires',0)<time.time()+30:self.refresh()
        for attempt in (1,2):
            try:return http(method,self.url[api]+path,self.tok['access'],**k)
            except GoogleError as e:
                if e.status==401 and attempt==1:self.refresh();continue
                fail(e)


def fail(e):
    labels={401:'Autenticação recusada',403:'Permissão ou escopo insuficiente no Google',404:'Recurso inexistente ou sem acesso',
            409:'Conflito de versão',412:'Conflito de versão',429:'Cota excedida',503:'Serviço indisponível'}
    require(False,e.status if e.status in labels else 502,labels.get(e.status,'Falha no Google')+(': '+e.reason if e.reason else ''))


def save(c,org,project,actor,log,kind,d):
    d=dict(d,kind=kind,env=ENV,project=project,actor=actor,at=time.time())
    d.setdefault('id',str(uuid.uuid4()))
    log(c,org,actor,AREA,kind,d)
    return d


def public(conn):
    return {k:v for k,v in conn.items() if k not in ('secret','verifier','client_secret_ref','oauth_state')}


def scopes_for(ops):
    return sorted({OPS[o][1] for o in ops})


# --- Escopo: pasta raiz, drives compartilhados e atalhos -------------------------------------------------
FIELDS='id,name,mimeType,parents,driveId,version,md5Checksum,size,trashed,modifiedTime,shortcutDetails'


def inside(call,conn,file_id,depth=0):
    """Confere se o arquivo está sob a pasta raiz ou em drive compartilhado permitido. Resolve atalhos e
    exige que o alvo também esteja no escopo."""
    require(depth<12,403,'Hierarquia profunda demais')
    meta=call('GET','drive',f'/files/{urllib.parse.quote(file_id)}?fields={FIELDS}&supportsAllDrives=true')
    require(not meta.get('trashed'),404,'Arquivo na lixeira')
    if meta['mimeType']==SHORTCUT:
        target=meta.get('shortcutDetails',{}).get('targetId')
        require(target,403,'Atalho sem alvo')
        t=inside(call,conn,target,depth+1)
        within(call,conn,meta,depth)
        return t
    within(call,conn,meta,depth)
    return meta


def within(call,conn,meta,depth):
    if meta['id']==conn['root'] or meta.get('driveId') in conn['shared_drives']:return
    parents=meta.get('parents') or []
    require(parents,403,'Fora da pasta autorizada')
    parent=call('GET','drive',f'/files/{urllib.parse.quote(parents[0])}?fields={FIELDS}&supportsAllDrives=true')
    require(depth<12,403,'Hierarquia profunda demais')
    within(call,conn,parent,depth+1)


# --- Acesso efetivo: conexão ∩ atribuição. Persona nunca amplia. -----------------------------------------
def effective(state,conn,agent,ctx):
    if conn['status']!='Ativa':return dict(allowed=[],mode='Desativado',reason='Conexão '+conn['status'].lower(),origins=[])
    found=[a for a in state['assignment'].values() if a['connection']==conn['id'] and a['active'] and
           (a['target']=='Agente' and a['value']==agent or a['target']!='Agente' and ctx.get(a['target'])==a['value'])]
    if not found:return dict(allowed=[],mode='Desativado',reason='Sem atribuição',origins=[])
    order={k:i for i,k in enumerate(TARGETS)}
    found.sort(key=lambda a:(-order[a['target']],a['at']))
    mode=next((a['mode'] for a in found),'Desativado')
    if mode=='Desativado':return dict(allowed=[],mode=mode,reason='Desativado na atribuição',origins=[a['target'] for a in found])
    ops=set(conn['operations'])
    for a in found:ops&=set(a['actions'])
    folders=set.intersection(*[set(a['folders']) for a in found if a['folders']]) if any(a['folders'] for a in found) else {conn['root']}
    return dict(allowed=sorted(ops),mode=mode,reason='',folders=sorted(folders),formats=sorted(set.intersection(*[set(a['formats']) for a in found if a['formats']]) if any(a['formats'] for a in found) else set()),
                persona=found[0].get('persona'),skills=sorted({s for a in found for s in a.get('skills',[])}),origins=[a['target'] for a in found])


def manage(c,org,project,actor,cmd,version,log):
    require(ENV in ('simulation','staging','production'),403)
    access.check(c,project,actor,'Ler')
    st=records(c,project)
    op,a=cmd.op,cmd.args
    agents={k:v for k,v in roster.roster(c,org,project).items() if v['status']=='Ativo'}
    if op=='list':
        return dict(version=version,env=ENV,connections=[public(x) for x in st['connection'].values()],
            assignments=list(st['assignment'].values()),operations={k:dict(api=v[0],scope=v[1],risk=v[2],authorization=v[3]) for k,v in OPS.items()},
            personas=[dict(name=n,alias=al,operations=o) for n,al,o in PERSONAS],modes=MODES,targets=TARGETS,
            agents={k:v['name'] for k,v in agents.items()},indexed=list(st['indexed'].values()),
            audit=c.execute('SELECT seq,actor,action,created FROM admin_log WHERE area=%s ORDER BY seq DESC LIMIT 40',(AREA,)).fetchall())
    require(cmd.expected==version,409,'Atualize a central')
    conn=st['connection'].get(a.get('connection') or a.get('id') or '')
    if op=='register':
        access.check(c,project,actor,'Autorizar ferramenta')
        ops=a.get('operations') or []
        require(ops and set(ops)<=set(OPS),422,'Operações inválidas')
        require(a.get('auth') in ('OAuth de usuário','Conta de serviço'),422,'Modo de autenticação inválido')
        require(not a.get('delegation'),403,'Delegação administrativa não é habilitada por padrão')
        require(re.fullmatch(r'[a-z][a-z0-9-]{2,30}',a.get('alias') or ''),422,'Alias inválido')
        require(not [x for x in st['connection'].values() if x['alias']==a['alias'] and x['status']!='Revogada'],409,'Alias em uso')
        require(re.fullmatch(r'[\w.-]{10,120}\.apps\.googleusercontent\.com',a.get('client_id') or ''),422,'Client ID OAuth inválido')
        require(re.fullmatch(r'[a-z0-9/_-]{3,60}',a.get('client_secret_ref','')),422,'Segredo do cliente só por referência do cofre')
        require(re.fullmatch(r'https://[\w.-]+(:\d+)?/[\w/.-]*',a.get('redirect_uri','')) or
                ENV=='simulation' and re.fullmatch(r'http://127\.0\.0\.1:\d+/[\w/.-]*',a.get('redirect_uri','')),422,'URI de retorno deve ser HTTPS')
        d=dict(name=gateway61.safe(a['name'])[:60],alias=a['alias'],owner=a.get('owner',actor),gcp_project=a.get('gcp_project','')[:60],
            apis=sorted({OPS[o][0] for o in ops}),auth=a['auth'],delegation=False,client_id=a['client_id'],client_secret_ref=a['client_secret_ref'],
            redirect_uri=a['redirect_uri'],root=a['root'],shared_drives=a.get('shared_drives',[]),operations=sorted(ops),
            formats=a.get('formats',[]),max_bytes=min(int(a.get('max_bytes',2_000_000)),2_000_000),quota=int(a.get('quota',60)),
            output=a.get('output') or a['root'],endpoint=a.get('endpoint','') if ENV=='simulation' else '',scopes=scopes_for(ops),
            status='Cadastrada',secret=None,event='cadastrada')
        endpoints(d)
        return dict(id=save(c,org,project,actor,log,'connection',d)['id'])
    require(conn,404,'Conexão inexistente')
    if op=='authorize':
        access.check(c,project,actor,'Autorizar ferramenta')
        require(conn['status'] in ('Cadastrada','Desconectada'),409)
        verifier=secrets.token_urlsafe(48)
        state=secrets.token_urlsafe(24)
        challenge=base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b'=').decode()
        url=endpoints(conn)['auth']+'?'+urllib.parse.urlencode(dict(client_id=conn['client_id'],redirect_uri=conn['redirect_uri'],
            response_type='code',scope=' '.join(conn['scopes']),access_type='offline',prompt='consent',include_granted_scopes='false',
            state=state,code_challenge=challenge,code_challenge_method='S256'))
        save(c,org,project,actor,log,'connection',dict(conn,verifier=seal(org,project,conn['id'],verifier),oauth_state=digest(state),event='consentimento solicitado'))
        return dict(url=url,state=state)
    if op=='callback':
        require(conn.get('oauth_state')==digest(a.get('state','')),403,'Estado OAuth inválido')
        verifier=unseal(org,project,conn['id'],conn['verifier'])
        try:
            r=http('POST',endpoints(conn)['token'],form=dict(grant_type='authorization_code',code=a.get('code',''),
                redirect_uri=conn['redirect_uri'],client_id=conn['client_id'],code_verifier=verifier))
        except GoogleError as e:fail(e)
        granted=set((r.get('scope') or '').split())
        missing=sorted(set(conn['scopes'])-granted)
        tok=dict(access=r['access_token'],refresh=r.get('refresh_token'),expires=time.time()+int(r.get('expires_in',3600)))
        save(c,org,project,actor,log,'connection',dict(conn,secret=seal(org,project,conn['id'],tok),verifier=None,oauth_state=None,
            granted=sorted(granted),missing=missing,status='Conectada',event='conectada'))
        return dict(status='Conectada',missing=missing)
    call=lambda:Client(c,org,project,conn,log,actor)
    if op=='test':
        cl=call()
        info=http('GET',endpoints(conn)['tokeninfo']+'?access_token='+urllib.parse.quote(cl.tok['access'])) if cl.tok.get('expires',0)>time.time()+30 else None
        if info is None:
            cl.refresh();info=http('GET',endpoints(conn)['tokeninfo']+'?access_token='+urllib.parse.quote(cl.tok['access']))
        granted=set(info.get('scope','').split())
        about=cl('GET','drive','/about?fields=user(emailAddress),storageQuota')
        root=inside(cl,conn,conn['root'])
        caps={o:(OPS[o][1] in granted) for o in conn['operations']}
        ok=all(caps.values()) and root['mimeType']==FOLDER
        save(c,org,project,actor,log,'connection',dict(conn,status='Testada' if ok else 'Conectada',capabilities=caps,
            account=digest(about.get('user',{}).get('emailAddress',''))[:16],event='teste sem alteração'))
        return dict(ok=ok,capabilities=caps,root=root['name'],changes=0)
    if op=='activate':
        access.check(c,project,actor,'Aprovar entrega')
        require(conn['status']=='Testada' and actor!=conn['owner'],409,'Ativação exige teste e outra pessoa')
        save(c,org,project,actor,log,'connection',dict(conn,status='Ativa',approver=actor,event='ativada'))
        return dict(status='Ativa')
    if op in ('disconnect','revoke'):
        access.check(c,project,actor,'Autorizar ferramenta')
        if op=='revoke' and conn.get('secret'):
            tok=unseal(org,project,conn['id'],conn['secret'])
            try:http('POST',endpoints(conn)['revoke'],form=dict(token=tok.get('refresh') or tok['access']))
            except GoogleError:pass  # revogação local vale mesmo com o provedor indisponível
        removed=purge(c,org,project,actor,log,st,conn['id'])
        save(c,org,project,actor,log,'connection',dict(conn,secret=None,status='Revogada' if op=='revoke' else 'Desconectada',event=op))
        return dict(status='Revogada' if op=='revoke' else 'Desconectada',removed_from_rag=removed)
    if op=='assign':
        access.check(c,project,actor,'Gerenciar modelo')
        require(a.get('target') in TARGETS and a.get('mode') in MODES and isinstance(a.get('value'),str) and a['value'],422)
        if a['target']=='Agente':require(a['value'] in agents,404,'Agente inexistente')
        actions=a.get('actions') or []
        require(set(actions)<=set(OPS),422,'Ação inválida')
        d=dict(id=a.get('assignment') or str(uuid.uuid4()),connection=conn['id'],target=a['target'],value=a['value'],mode=a['mode'],
            persona=a.get('persona',''),skills=a.get('skills',[]),actions=sorted(actions),folders=a.get('folders',[]),
            formats=a.get('formats',[]),destination=a.get('destination',''),active=True,event='atribuída')
        return dict(id=save(c,org,project,actor,log,'assignment',d)['id'])
    if op=='unassign':
        access.check(c,project,actor,'Gerenciar modelo')
        x=st['assignment'].get(a.get('assignment'))
        require(x,404)
        save(c,org,project,actor,log,'assignment',dict(x,active=False,event='removida'))
        return {}
    if op=='effective':
        return effective(st,conn,a.get('agent'),a.get('context') or {})
    if op=='grant':  # autorização específica e de uso único para ações sensíveis
        access.check(c,project,actor,'Aprovar entrega')
        require(OPS.get(a.get('operation'),(0,0,0,False))[3],422,'Operação não exige autorização específica')
        d=dict(connection=conn['id'],operation=a['operation'],file=a.get('file',''),agent=a.get('agent'),used=False,approver=actor,event='autorizada')
        return dict(id=save(c,org,project,actor,log,'authorization',d)['id'])
    if op=='invoke':
        return invoke(c,org,project,actor,log,st,conn,a,agents)
    if op=='index':
        return index(c,org,project,actor,log,st,conn,a,agents)
    if op=='sync':
        return sync(c,org,project,actor,log,st,conn)
    require(False,422,'Operação desconhecida')


def invoke(c,org,project,actor,log,st,conn,a,agents):
    agent=a.get('agent')
    require(agent in agents,403,'Agente inativo')
    operation=a.get('operation')
    require(operation in OPS,422,'Operação desconhecida')
    eff=effective(st,conn,agent,a.get('context') or {})
    require(operation in eff['allowed'],403,eff['reason'] or 'Operação fora do acesso efetivo')
    require(eff['mode']!='Manual' or a.get('confirmed') is True,409,'Modo manual exige confirmação humana')
    if OPS[operation][3]:
        g=next((g for g in st['authorization'].values() if g['connection']==conn['id'] and g['operation']==operation and not g['used']
                and g['file']==a.get('file','') and g['agent']==agent),None)
        require(g,403,'Ação sensível exige autorização específica')
        save(c,org,project,actor,log,'authorization',dict(g,used=True,event='usada'))
    cl=Client(c,org,project,conn,log,actor)
    q=urllib.parse.quote
    started=time.monotonic()
    result={}
    fid=a.get('file')
    def scoped(x):
        meta=inside(cl,conn,x)
        if eff['folders']!=[conn['root']]:
            require(any(in_folder(cl,meta,f) for f in eff['folders']),403,'Fora das pastas da atribuição')
        return meta
    if operation in ('drive.search','drive.list'):
        parent=a.get('folder') or eff['folders'][0]
        scoped(parent)
        query=f"'{parent}' in parents and trashed=false"
        if operation=='drive.search':
            term=re.sub(r"[^\w\s.-]",'',a.get('query',''))[:60]
            query+=f" and name contains '{term}'"
        r=cl('GET','drive',f'/files?q={q(query)}&pageSize={min(int(a.get("page_size",20)),100)}&fields=nextPageToken,files({FIELDS})'
             +(f'&pageToken={q(a["page_token"])}' if a.get('page_token') else '')+'&supportsAllDrives=true&includeItemsFromAllDrives=true')
        result=dict(files=[{k:f.get(k) for k in ('id','name','mimeType','version','size')} for f in r.get('files',[])],next=r.get('nextPageToken'))
    elif operation=='drive.metadata':
        m=scoped(fid);result={k:m.get(k) for k in ('id','name','mimeType','version','size','modifiedTime')}
    elif operation=='drive.read':
        m=scoped(fid)
        require(m['mimeType'] not in NATIVE,409,'Arquivo nativo do Google: use exportação')
        require(int(m.get('size') or 0)<=conn['max_bytes'],413,'Arquivo acima do limite')
        raw=cl('GET','drive',f'/files/{q(m["id"])}?alt=media&supportsAllDrives=true',limit=conn['max_bytes'])
        result=dict(id=m['id'],version=m.get('version'),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),content=base64.b64encode(raw).decode())
    elif operation=='drive.export':
        m=scoped(fid)
        target=a.get('mime')
        require(target in NATIVE.get(m['mimeType'],[]),422,'Exportação não suportada para este tipo')
        raw=cl('GET','drive',f'/files/{q(m["id"])}/export?mimeType={q(target)}',limit=conn['max_bytes'])
        result=dict(id=m['id'],mime=target,bytes=len(raw),content=base64.b64encode(raw).decode())
    elif operation=='drive.create_folder':
        parent=a.get('folder') or conn['output'];scoped(parent)
        name=gateway61.safe(a['name'])[:100]
        same=cl('GET','drive',f"/files?q={q(f'{chr(39)}{parent}{chr(39)} in parents and name={chr(39)}{name}{chr(39)} and trashed=false')}&fields=files(id,name,mimeType)")
        found=[f for f in same.get('files',[]) if f['mimeType']==FOLDER]
        result=dict(id=found[0]['id'],reused=True) if found else dict(id=cl('POST','drive','/files?fields=id',data=dict(name=name,mimeType=FOLDER,parents=[parent]))['id'],reused=False)
    elif operation=='drive.upload':
        parent=a.get('folder') or conn['output'];scoped(parent)
        raw=base64.b64decode(a['content'],validate=True)
        require(len(raw)<=conn['max_bytes'],413,'Arquivo acima do limite')
        mime=a.get('mime','application/octet-stream')
        require(not conn['formats'] or mime in conn['formats'],415,'Formato não permitido na conexão')
        name=gateway61.safe(a['name'])[:100]
        md5=hashlib.md5(raw).hexdigest()
        same=cl('GET','drive',f"/files?q={q(f'{chr(39)}{parent}{chr(39)} in parents and name={chr(39)}{name}{chr(39)} and trashed=false')}&fields=files(id,md5Checksum)")
        dup=[f for f in same.get('files',[]) if f.get('md5Checksum')==md5]
        if dup:result=dict(id=dup[0]['id'],reused=True)
        else:
            if same.get('files'):name=name.rsplit('.',1)[0]+f' (cópia {time.strftime("%Y%m%d%H%M%S")})'+('.'+name.rsplit('.',1)[1] if '.' in name else '')
            boundary='forgeia'+secrets.token_hex(8)
            body=(f'--{boundary}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n'+json.dumps(dict(name=name,parents=[parent]))+
                  f'\r\n--{boundary}\r\nContent-Type: {mime}\r\n\r\n').encode()+raw+f'\r\n--{boundary}--'.encode()
            r=cl('POST','upload','/files?uploadType=multipart&fields=id,version',raw=body,ctype='multipart/related; boundary='+boundary)
            result=dict(id=r['id'],version=r.get('version'),reused=False,name=name)
    elif operation=='drive.copy':
        m=scoped(fid);parent=a.get('folder') or conn['output'];scoped(parent)
        r=cl('POST','drive',f'/files/{q(m["id"])}/copy?fields=id',data=dict(name=gateway61.safe(a.get('name') or 'Cópia de '+m['name'])[:100],parents=[parent]))
        result=dict(id=r['id'])
    elif operation=='drive.update':
        m=scoped(fid)
        require(str(a.get('expected_version'))==str(m.get('version')),409,'Conflito de versão: o arquivo mudou no Drive')
        raw=base64.b64decode(a['content'],validate=True)
        require(len(raw)<=conn['max_bytes'],413)
        r=cl('PATCH','upload',f'/files/{q(m["id"])}?uploadType=media&fields=id,version',raw=raw,ctype=m['mimeType'])
        result=dict(id=r['id'],version=r.get('version'))
    elif operation=='drive.move':
        m=scoped(fid);target=a['folder'];scoped(target)
        r=cl('PATCH','drive',f'/files/{q(m["id"])}?addParents={q(target)}&removeParents={q(",".join(m.get("parents",[])))}&fields=id,parents',data={})
        result=dict(id=r['id'],parents=r.get('parents'))
    elif operation=='drive.share':
        m=scoped(fid)
        require(re.fullmatch(r'[\w.+-]+@[\w-]+\.(invalid|test|example)',a.get('email','')),422,'Laboratório só compartilha com endereços de teste')
        r=cl('POST','drive',f'/files/{q(m["id"])}/permissions?sendNotificationEmail=false',data=dict(type='user',role='reader',emailAddress=a['email']))
        result=dict(permission=r.get('id'))
    elif operation=='drive.delete':
        m=scoped(fid)
        cl('PATCH','drive',f'/files/{q(m["id"])}',data=dict(trashed=True))  # lixeira, recuperável
        result=dict(id=m['id'],trashed=True)
    elif operation=='docs.create':
        parent=a.get('folder') or conn['output'];scoped(parent)
        d=cl('POST','docs','/documents',data=dict(title=gateway61.safe(a['title'])[:100]))
        reqs=[dict(insertText=dict(location=dict(index=1),text=gateway61.safe(a.get('text','Rascunho'))[:5000]))]
        cl('POST','docs',f'/documents/{q(d["documentId"])}:batchUpdate',data=dict(requests=reqs))
        cl('PATCH','drive',f'/files/{q(d["documentId"])}?addParents={q(parent)}&fields=id',data={})
        result=dict(id=d['documentId'],draft=True)
    elif operation=='docs.read':
        m=scoped(fid)
        d=cl('GET','docs',f'/documents/{q(m["id"])}')
        text=''.join(r.get('textRun',{}).get('content','') for b in d.get('body',{}).get('content',[]) for r in b.get('paragraph',{}).get('elements',[]))
        result=dict(id=m['id'],title=d.get('title'),text=text[:20000])
    elif operation=='sheets.read':
        m=scoped(fid)
        rng=a['range'];require(re.fullmatch(r"[\w ]{1,40}![A-Z]{1,3}\d{1,5}(:[A-Z]{1,3}\d{1,5})?",rng),422,'Intervalo inválido')
        r=cl('GET','sheets',f'/spreadsheets/{q(m["id"])}/values/{q(rng)}?valueRenderOption=FORMULA')
        result=dict(range=r.get('range'),values=r.get('values',[]))
    elif operation=='sheets.write':
        m=scoped(fid)
        rng=a['range'];require(re.fullmatch(r"[\w ]{1,40}![A-Z]{1,3}\d{1,5}(:[A-Z]{1,3}\d{1,5})?",rng),422,'Intervalo inválido')
        values=a['values']
        require(isinstance(values,list) and len(values)<=200 and all(isinstance(r,list) and len(r)<=26 for r in values),422)
        current=cl('GET','sheets',f'/spreadsheets/{q(m["id"])}/values/{q(rng)}?valueRenderOption=FORMULA').get('values',[])
        formulas=[(i,j) for i,row in enumerate(current) for j,v in enumerate(row) if isinstance(v,str) and v.startswith('=')]
        preview=dict(range=rng,cells=sum(len(r) for r in values),formulas=len(formulas))
        if not a.get('confirmed'):return dict(preview=preview,applied=False)
        require(not formulas or a.get('overwrite_formulas') is True,409,'O intervalo tem fórmulas; confirme a sobrescrita explicitamente')
        safe=[[("'"+v) if isinstance(v,str) and v.startswith(('=','+','-','@')) and not a.get('formulas_allowed') else v for v in r] for r in values]
        r=cl('PUT','sheets',f'/spreadsheets/{q(m["id"])}/values/{q(rng)}?valueInputOption=RAW',data=dict(range=rng,values=safe))
        result=dict(updated=r.get('updatedCells'),preview=preview,applied=True)
    elif operation=='slides.create':
        parent=a.get('folder') or conn['output'];scoped(parent)
        p=cl('POST','slides','/presentations',data=dict(title=gateway61.safe(a['title'])[:100]))
        cl('PATCH','drive',f'/files/{q(p["presentationId"])}?addParents={q(parent)}&fields=id',data={})
        result=dict(id=p['presentationId'],draft=True)
    elif operation=='forms.create':
        f=cl('POST','forms','/forms',data=dict(info=dict(title=gateway61.safe(a['title'])[:100])))
        items=[dict(createItem=dict(item=dict(title=gateway61.safe(x)[:200],questionItem=dict(question=dict(textQuestion=dict()))),location=dict(index=i)))
               for i,x in enumerate(a.get('questions',[])[:20])]
        if items:cl('POST','forms',f'/forms/{q(f["formId"])}:batchUpdate',data=dict(requests=items))
        result=dict(id=f['formId'],published=False,note='Publicação e leitura de respostas são operações separadas')
    elif operation=='forms.responses':
        r=cl('GET','forms',f'/forms/{q(fid)}/responses')
        counts={}
        for resp in r.get('responses',[]):
            for qid,ans in resp.get('answers',{}).items():
                for v in ans.get('textAnswers',{}).get('answers',[]):
                    counts.setdefault(qid,{}).setdefault(v.get('value','')[:40],0)
                    counts[qid][v.get('value','')[:40]]+=1
        result=dict(responses=len(r.get('responses',[])),aggregated=counts,individual='não exibidas por padrão')
    else:require(False,422,'Operação sem adaptador nesta versão')
    log(c,org,actor,AREA,'tool',dict(connection=conn['id'],agent=agent,operation=operation,resource=digest(str(fid or a.get('folder') or ''))[:16],
        result='ok',ms=round((time.monotonic()-started)*1000,1),persona=eff.get('persona'),mode=eff['mode']))
    return result


def in_folder(cl,meta,folder,depth=0):
    if meta['id']==folder:return True
    if depth>12 or not meta.get('parents'):return False
    parent=cl('GET','drive',f'/files/{urllib.parse.quote(meta["parents"][0])}?fields={FIELDS}')
    return in_folder(cl,parent,folder,depth+1)


def index(c,org,project,actor,log,st,conn,a,agents):
    """Fonte opcional do RAG: indexa um arquivo autorizado em uma base da 81 com citação por arquivo e revisão."""
    import rag81
    result=invoke(c,org,project,actor,log,st,conn,dict(a,operation='drive.read'),agents)
    bases=rag81.states(c,org,project)
    s=bases.get(a['alias'])
    require(s and s['owner']==actor and s['agent']==a['agent'],403,'Base fora do vínculo')
    text=base64.b64decode(result['content']).decode('utf-8','replace')
    title=f'drive:{a["file"]}'
    rag81.put(s,title,text[:32000],a.get('category','Manuais'),'txt','Própria')
    s['job']=dict(id=uuid.uuid4().hex,status='Na fila',full=False,wizard=False)
    rag81.store(c,org,project,s)
    save(c,org,project,actor,log,'indexed',dict(id=digest([conn['id'],a['file'],a['alias']])[:24],connection=conn['id'],file=a['file'],
        alias=a['alias'],title=title,version=result['version'],event='indexado'))
    return dict(alias=a['alias'],title=title,version=result['version'],ticket=s['job']['id'])


def purge(c,org,project,actor,log,st,conn_id,only=None):
    import rag81
    removed=0
    bases=rag81.states(c,org,project)
    for x in st['indexed'].values():
        if x['connection']!=conn_id or x.get('removed') or only and x['file'] not in only:continue
        s=bases.get(x['alias'])
        if s and x['title'] in s['docs']:
            s['docs'].pop(x['title'])
            for gen in (s['generation'],s['previous']):gen.get('items',{}).pop(x['title'],None)
            rag81.store(c,org,project,s)
        save(c,org,project,actor,log,'indexed',dict(x,removed=True,event='removido do índice'))
        removed+=1
    return removed


def sync(c,org,project,actor,log,st,conn):
    """Propaga exclusões, lixeira e saída de escopo ao índice."""
    cl=Client(c,org,project,conn,log,actor)
    gone=[]
    for x in st['indexed'].values():
        if x['connection']!=conn['id'] or x.get('removed'):continue
        try:inside(cl,conn,x['file'])
        except Exception:gone.append(x['file'])
    return dict(removed=purge(c,org,project,actor,log,st,conn['id'],set(gone)) if gone else 0,checked=len(st['indexed']))
