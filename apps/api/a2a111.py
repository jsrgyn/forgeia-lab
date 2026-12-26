"""Etapa 111 · adaptador Agent2Agent 1.0 (JSON-RPC), opcional. Delegar trabalho a um agente é diferente de usar uma ferramenta MCP.
Saída: só para agente revisado, com cartão fixado por hash, competência permitida, classe, prazo e custo. Entrada: identidade por credencial própria.
Toda resposta externa é dado: não aciona ferramenta, não aprova nada e não muda permissão."""
import http.client,ipaddress,json,os,secrets,socket,ssl,time,uuid
from urllib.parse import urlsplit
from fastapi import APIRouter,Request
from fastapi.responses import JSONResponse
import evo,fin112,mem107,obs103,sec97,motor103 as motor
from catalog import digest,require
import ambiente

AREA='Agentes externos (A2A)';VERSION='1.0';LOCAL=['tradutor','conferente'];T='TASK_STATE_';FINAL={T+k for k in ('COMPLETED','FAILED','CANCELED','REJECTED')};STATES=FINAL|{T+k for k in ('SUBMITTED','WORKING','INPUT_REQUIRED','AUTH_REQUIRED')}
LABEL={T+'SUBMITTED':'Recebida','WORKING':'',T+'WORKING':'Em andamento',T+'INPUT_REQUIRED':'Pede dados',T+'AUTH_REQUIRED':'Pede autorização',T+'COMPLETED':'Concluída',T+'FAILED':'Falhou',T+'CANCELED':'Cancelada',T+'REJECTED':'Recusada'}
CLASSES=obs103.CLASSES;SIZE=262144;SKILL='consultar-conhecimento';router=APIRouter()
ERRORS={-32001:'TASK_NOT_FOUND',-32002:'TASK_NOT_CANCELABLE',-32003:'PUSH_NOTIFICATION_NOT_SUPPORTED',-32004:'UNSUPPORTED_OPERATION',-32005:'CONTENT_TYPE_NOT_SUPPORTED',-32007:'EXTENDED_AGENT_CARD_NOT_CONFIGURED',-32009:'VERSION_NOT_SUPPORTED'}
class Fault(Exception):
    def __init__(s,text,code=0,retry=False):super().__init__(text);s.code=code;s.retry=retry


# ---------- Transporte ----------
def base_of(p):
    if p['base'].startswith('contrato local:'):
        import peer111
        return peer111.base(p['base'].split(':',1)[1])
    return p['base']
def request(p,method,url,body=None,timeout=4):
    """Sem redirecionamento, com limite de tamanho e destino igual ao cadastrado. Endereço privado só no contrato local."""
    b=urlsplit(base_of(p));u=urlsplit(url);local=p['base'].startswith('contrato local:')
    if (u.scheme,u.hostname,u.port)!=(b.scheme,b.hostname,b.port):raise Fault('O cartão aponta para outro endereço')
    if not local and (ambiente.trial() or u.scheme!='https'):raise Fault('Saída externa bloqueada neste ambiente')
    H={'A2A-Version':VERSION,'Accept':'application/json'};tok=token_of(p)
    if tok and body is not None:H['Authorization']='Bearer '+tok
    try:
        if local:c=http.client.HTTPConnection(u.hostname,u.port,timeout=timeout)
        else:
            ip=socket.getaddrinfo(u.hostname,u.port or 443,type=socket.SOCK_STREAM)[0][4][0]
            if not ipaddress.ip_address(ip).is_global:raise Fault('Endereço privado recusado')
            # Conecta ao IP conferido e valida o certificado pelo nome, para que uma troca de DNS não desvie o envio.
            c=http.client.HTTPSConnection(u.hostname,u.port or 443,timeout=timeout,context=ssl.create_default_context());c._create_connection=lambda a,*r,**k:socket.create_connection((ip,a[1]),timeout)
        try:
            c.request(method,u.path or '/',None if body is None else json.dumps(body,ensure_ascii=False).encode(),{**H,**({'Content-Type':'application/json'} if body is not None else {})});r=c.getresponse();raw=r.read(SIZE+1)
        finally:c.close()
        if len(raw)>SIZE:raise Fault('Resposta acima de 256 KB')
        if r.status!=200:raise Fault(f'Agente respondeu {r.status}',r.status,r.status in (408,429,502,503,504))
        return json.loads(raw)
    except (OSError,http.client.HTTPException) as e:raise Fault('Sem resposta: '+type(e).__name__,retry=True) from None
    except ValueError:raise Fault('Resposta não é JSON') from None
def token_of(p):
    if p['base'].startswith('contrato local:'):return 'contrato-'+p['base'].split(':',1)[1]
    return p.get('_token','')
def rpc(p,method,params):
    i=uuid.uuid4().hex;r=request(p,'POST',p['url'] if not p['base'].startswith('contrato local:') else base_of(p)+'/rpc',dict(jsonrpc='2.0',id=i,method=method,params=params))
    if not isinstance(r,dict) or r.get('jsonrpc')!='2.0' or r.get('id')!=i:raise Fault('Envelope JSON-RPC inválido')
    if r.get('error'):raise Fault(evo.mask(str(r['error'].get('message'))[:200]),r['error'].get('code',0))
    return r.get('result')
def parse_card(d,base):
    """Campos obrigatórios da versão 1.0. Só a ligação JSON-RPC 1.0 é aceita."""
    try:
        for k in ('name','description','version','capabilities','defaultInputModes','defaultOutputModes','skills','supportedInterfaces'):assert k in d,'falta '+k
        i=next((i for i in d['supportedInterfaces'] if i['protocolBinding']=='JSONRPC' and i['protocolVersion']==VERSION),None);assert i,'sem JSON-RPC 1.0'
        a,b=urlsplit(i['url']),urlsplit(base);assert (a.scheme,a.hostname,a.port)==(b.scheme,b.hostname,b.port),'aponta para outro endereço'
        S=[dict(id=str(s['id'])[:60],name=str(s['name'])[:80],description=str(s['description'])[:200]) for s in d['skills'][:40]];assert S,'sem competências';port=a.port
    except (AssertionError,KeyError,TypeError,AttributeError,ValueError) as e:raise Fault('Cartão inválido: '+(str(e) or 'formato'))
    fixed=json.loads(json.dumps(d).replace(':'+str(port),':porta') if port else json.dumps(d));return dict(title=evo.mask(str(d['name']))[:80],about=evo.mask(str(d['description']))[:200],skills=S,url=i['url'],hash=digest(fixed),streaming=bool(d['capabilities'].get('streaming')))


# ---------- Cadastro e revisão ----------
def register(x):
    x.role('Engenharia','Operações');k=x.text('base',200,5);require(k.startswith('contrato local:') and k.split(':',1)[1] in LOCAL and ambiente.trial() or k.startswith('https://') and urlsplit(k).hostname and '@' not in k,422,'Endereço https ou contrato local');n=x.text('name',60,3);require(n not in {p['name'] for p in x.items('parceiro').values()},409,'Nome já usado')
    return dict(id=x.save('parceiro',dict(name=n,base=k.rstrip('/'),card=None,url='',skills=[],max_class='Pública',minutes=30,daily=20,price=None,ceiling=None,state='Sem cartão'),'cadastrar agente externo')['id'])
def discover(x):
    """Lê o cartão. Ler não habilita: qualquer mudança no cartão suspende o uso até nova revisão."""
    x.role('Engenharia','Operações');p=x.get('parceiro',x.text('id',20))
    try:c=parse_card(request(p,'GET',base_of(p)+'/.well-known/agent-card.json'),base_of(p))
    except Fault as e:x.save('parceiro',dict(p,state='Indisponível' if p['state']!='Habilitado' else p['state'],problem=str(e)),'falha na descoberta');return dict(situacao='Falhou',motivo=str(e))
    same=p['card'] and p['card']['hash']==c['hash'];st=p['state'] if same and p['state']=='Habilitado' else 'Em revisão';x.save('parceiro',dict(p,card=c,url=c['url'],state=st,problem='',author=x.actor if not same else p['author']),'ler cartão');return dict(situacao=st,agente=c['title'],competencias=c['skills'],mudou=bool(p['card']) and not same)
def approve(x):
    x.role('Produto','Operações');p=x.get('parceiro',x.text('id',20));x.independent(p);require(p['card'],409,'Leia o cartão antes')
    if x.pick('result',['habilitar','suspender'])=='suspender':x.save('parceiro',dict(p,state='Suspenso'),'suspender agente');return
    require(x.args.get('hash')==p['card']['hash'],409,'O cartão mudou depois da leitura');S=x.many('skills',[s['id'] for s in p['card']['skills']]);require(S,422,'Escolha ao menos uma competência');c=x.pick('max_class',CLASSES[:2],'Pública');money=lambda k:x.num(k,0,10000,None,float) if x.args.get(k) is not None else None
    x.save('parceiro',dict(p,skills=S,max_class=c,minutes=x.num('minutes',1,1440,30),daily=x.num('daily',1,1000,20),price=money('price'),ceiling=money('ceiling'),state='Habilitado',approved=x.actor),'habilitar agente')


# ---------- Delegação ----------
def usable(x,p,skill,klass):
    if p['state']!='Habilitado':return 'Agente não habilitado: '+p['state'].lower()
    if skill not in p['skills']:return 'Competência não liberada: '+skill
    if CLASSES.index(klass)>CLASSES.index(p['max_class']):return f"Classe {klass} acima do permitido ({p['max_class']})"
    if klass not in obs103.clearance(x):return 'Você não lê esta classe de dado'
    today=[t for t in x.items('tarefa',AREA).values() if t['partner']==p['id'] and t['created'][:10]==evo.now()[:10]]
    if len(today)>=p['daily']:return 'Limite diário de tarefas atingido'
    if p['ceiling'] is not None:
        if p['price'] is None:return 'Preço desconhecido com teto definido'
        if sum(t['cost'] or 0 for t in today)+p['price']>p['ceiling']:return 'Teto diário de custo atingido'
    return ''
def delegate(x):
    x.check('Executar');p=x.get('parceiro',x.text('partner',20));s=x.text('skill',60,1);c=x.pick('class',CLASSES,'Pública');text=x.text('text',4000,3);wide=x.many('scopes');require(not wide,403,'Delegação não transfere permissões: '+', '.join(wide));key=str(x.args.get('key') or '')[:60];old=key and next((t for t in x.items('tarefa').values() if t['key']==digest([x.actor,key])),None)
    if old:return dict(id=old['id'],situacao=LABEL.get(old['remote'],old['state']))
    why=usable(x,p,s,c);require(not why,403,why);g=sec97.egress(x.of(sec97.AREA),p['name'],'integração',c,text)
    if not g['ok']:return dict(situacao='Bloqueada na saída',motivo=g['motivo'])
    fin112.hold(x,'agente externo',p['name'],s,refs=dict(agente=p['name']),key=key and 'a2a'+key,value=None if p['price'] is None else dict(BRL=p['price']));m=x.num('minutes',1,p['minutes'],p['minutes']);t=x.save('tarefa',dict(partner=p['id'],skill=s,klass=c,message_id=uuid.uuid4().hex,remote_id='',context='',remote='',state='Na fila',tries=0,deadline=time.time()+m*60,cost=p['price'],key=digest([x.actor,key]) if key else '',hash=digest(g['conteudo']),seen=[],result=''),'delegar');mem107.put(x,t['id'],'mensagem',dict(text=g['conteudo']),'a2a:'+t['id'],10080)
    out={};x.after.append(lambda:out.update(push(x.project,x.actor,t['id'])));return dict(id=t['id'],resultado=out)
def apply(x,t,r):
    """Aplica um estado recebido. Evento repetido, fora de ordem ou posterior ao fim não altera nada."""
    if not isinstance(r,dict) or not isinstance(r.get('status'),dict) or r['status'].get('state') not in STATES or not r.get('id') or t['remote_id'] and r['id']!=t['remote_id']:raise Fault('Tarefa inválida na resposta')
    s=r['status'];k=digest([s['state'],s.get('timestamp'),r.get('artifacts')]);at=str(s.get('timestamp') or '')
    if k in t['seen']:return t,'repetido'
    if t['remote'] in FINAL:return t,'ignorado: tarefa já encerrada'
    if at and t.get('at_remote') and at<t['at_remote']:return t,'ignorado: mais antigo'
    parts=[q for a in (r.get('artifacts') or [])[:10] for q in a.get('parts',[])] if s['state']==T+'COMPLETED' else (s.get('message') or {}).get('parts',[]);text=sec97.minimize(x.of(sec97.AREA),'\n'.join(str(q.get('text')) for q in parts[:20] if isinstance(q.get('text'),str))[:8000])[0];i=''
    if text:i=evo.new();mem107.put(x,i,'mensagem',dict(text=text),'a2a:'+t['id'],10080)
    return x.save('tarefa',dict(t,remote_id=str(r['id'])[:120],context=str(r.get('contextId') or '')[:120],remote=s['state'],at_remote=at,state='Encerrada' if s['state'] in FINAL else 'Acompanhando',seen=[*t['seen'],k][-20:],result=i or t['result'],suspicious=bool(motor.INJECT.search(text)),problem=''),'receber estado',AREA),'aplicado'
def exchange(project,actor,ident,method,params):
    """Chama fora da transação e aplica depois. A permissão e a habilitação são conferidas de novo antes do envio."""
    def pre(x):
        import gov116
        t=x.get('tarefa',ident);p=x.get('parceiro',t['partner']);halt=gov116.blocked(x.c,x.project,x.actor,vendor=p['name'],agent=p['name'],tool=AREA) or sec97.standing(x.of(sec97.AREA),p['name'],'integração',t['klass'],False)
        # Nenhum método alcança fornecedor suspenso, nem consulta de estado. Sem entrega anterior, a tarefa fica retida.
        if halt:
            if not t['remote_id']:x.save('tarefa',dict(t,state='Retida',problem=halt),'reter envio')
            return None,None,None
        if method=='SendMessage' and p['state']!='Habilitado':x.save('tarefa',dict(t,state='Retida',problem='Agente '+p['state'].lower()),'reter envio');return None,None,None
        # O limite de tentativas vale para o mesmo messageId; a contraparte reconhece a repetição.
        if method=='SendMessage':t=x.save('tarefa',dict(t,tries=t['tries']+1),'tentar envio')
        return t,p,params(x,t)
    t,p,q=evo.within(project,actor,AREA,pre)
    if not t:return dict(situacao='Retida')
    try:r=rpc(p,method,q);r=r.get('task') if method=='SendMessage' and isinstance(r,dict) else r;err=None
    except Fault as e:r,err=None,e
    def post(x):
        t=x.get('tarefa',ident)
        try:
            if err:raise err
            t,how=apply(x,t,r)
        except Fault as e:
            end=method=='SendMessage' and not e.retry or t['tries']>=3 and not t['remote_id'];t=x.save('tarefa',dict(t,problem=str(e),state='Falhou' if end and not t['remote_id'] else t['state']),'registrar falha');return dict(situacao=t['state'],motivo=str(e),pode_repetir=e.retry)
        b=t['result'] and mem107.body(x,t['result']);return dict(situacao=LABEL[t['remote']],evento=how,resposta=(b or {}).get('text',''),aviso='Conteúdo externo com instrução suspeita. Nada foi executado' if t.get('suspicious') else '')
    return evo.within(project,actor,AREA,post)
def push(project,actor,ident):
    def q(x,t):b=mem107.body(x,t['id']);require(b,410,'Conteúdo vencido');return dict(message=dict(messageId=t['message_id'],role='ROLE_USER',parts=[dict(text=b['text'],mediaType='text/plain')]),configuration=dict(acceptedOutputModes=['text/plain'],returnImmediately=True))
    return exchange(project,actor,ident,'SendMessage',q)
def mine(x):t=x.get('tarefa',x.text('id',20));require(x.actor==t['author'] or x.job=='Operações',404,'Tarefa indisponível');return t
def resend(x):
    t=mine(x);require(t['state'] in ('Na fila','Retida') and not t['remote_id'] and t['tries']<3,409,'Tarefa não pode ser reenviada');p=x.get('parceiro',t['partner']);require(p['state']=='Habilitado',403,'Agente não habilitado');out={};x.after.append(lambda:out.update(push(x.project,x.actor,t['id'])));return dict(resultado=out)
def refresh(x):
    t=mine(x);require(t['remote_id'],409,'Tarefa ainda não aceita');late=t['remote'] not in FINAL and time.time()>t['deadline'];out={};x.after.append(lambda:out.update(exchange(x.project,x.actor,t['id'],'CancelTask' if late else 'GetTask',lambda y,k:dict(id=k['remote_id']))));return dict(prazo='vencido: cancelamento pedido' if late else 'vigente',resultado=out)
def cancel(x):
    t=mine(x);require(t['remote'] not in FINAL and t['state']!='Cancelada',409,'Tarefa já encerrada')
    if not t['remote_id']:x.save('tarefa',dict(t,state='Cancelada'),'cancelar antes do envio');return dict(situacao='Cancelada antes do envio')
    out={};x.after.append(lambda:out.update(exchange(x.project,x.actor,t['id'],'CancelTask',lambda y,k:dict(id=k['remote_id']))));return dict(resultado=out)
def answer(x):
    """Responde a um pedido de dados na mesma tarefa, passando pela mesma porta de saída."""
    t=mine(x);require(t['remote']==T+'INPUT_REQUIRED',409,'A tarefa não pede dados');p=x.get('parceiro',t['partner']);why=usable(x,p,t['skill'],t['klass']);require(not why or 'Limite' in why,403,why);g=sec97.egress(x.of(sec97.AREA),p['name'],'integração',t['klass'],x.text('text',2000,1));require(g['ok'],403,g['motivo']);mid=uuid.uuid4().hex;out={};x.after.append(lambda:out.update(exchange(x.project,x.actor,t['id'],'SendMessage',lambda y,k:dict(message=dict(messageId=mid,taskId=k['remote_id'],contextId=k['context'],role='ROLE_USER',parts=[dict(text=g['conteudo'])])))));return dict(resultado=out)


# ---------- Entrada: outros agentes pedem trabalho ao ForgeIA ----------
def partner_in(x):
    """Credencial própria por agente. O segredo aparece uma vez; fica só o hash. O pedido usa a leitura da pessoa responsável, limitada a dado público."""
    x.role('Operações');k=secrets.token_urlsafe(32);human=x.pick('human',[p for p in evo.access.jobs(x.project) if p!='Agente']);d=x.save('entrada',dict(name=x.text('name',60,3),human=human,secret=digest(k),review=x.args.get('review',True) is True,daily=x.num('daily',1,1000,50),until=time.time()+x.num('days',1,365,30)*86400,state='Ativa'),'liberar entrada');return dict(id=d['id'],credencial=k,aviso='Guarde agora. Não será mostrada de novo')
def revoke_in(x):x.role('Operações');d=x.get('entrada',x.text('id',20));x.save('entrada',dict(d,state='Revogada'),'revogar entrada')
def release(x):
    x.role('Operações','Engenharia','Produto');t=x.get('recebida',x.text('id',40));require(t['state']==T+'SUBMITTED',409,'Pedido já decidido')
    if x.pick('result',['aceitar','recusar'])=='recusar':x.save('recebida',dict(t,state=T+'REJECTED',stamp=iso(),note='Recusado pelo responsável'),'recusar pedido')
    else:run_in(x,t)
def iso():return time.strftime('%Y-%m-%dT%H:%M:%S.000Z',time.gmtime())
def run_in(x,t):
    b=mem107.body(x,t['id'].replace('in-',''))
    if not b:return x.save('recebida',dict(t,state=T+'FAILED',stamp=iso(),note='Conteúdo vencido'),'falhar pedido',AREA)
    r,a,_=obs103.ask(x,b['text'],feature='agente',refs=dict(agente=t['from_']),docs=[d for d in obs103.knowledge(x) if d.get('klass')=='Pública'],classes=['Pública']);ok=a and a['claims'] and not a['problems'] and not a['abstained'];i=''
    if ok:i=evo.new();mem107.put(x,i,'mensagem',dict(text=a['text']),t['id'],10080)
    return x.save('recebida',dict(t,state=T+('COMPLETED' if ok else 'REJECTED'),stamp=iso(),artifact=i,note='' if ok else 'Sem fonte pública para responder',request=r['id']),'atender pedido',AREA)
def wire(x,t):
    out=dict(id=t['id'],contextId=t['context'],status=dict(state=t['state'],timestamp=t['stamp']))
    if t.get('note'):out['status']['message']=dict(messageId='n-'+t['id'],role='ROLE_AGENT',parts=[dict(text=t['note'])])
    b=t.get('artifact') and mem107.body(x,t['artifact'])
    if b:out['artifacts']=[dict(artifactId=t['artifact'],name='resposta',parts=[dict(text=b['text'],mediaType='text/plain')])]
    return out
class Rpc(Exception):
    def __init__(s,code,text):s.code,s.text=code,text
def serve(x,d,method,p):
    if not isinstance(p,dict):raise Rpc(-32602,'Invalid parameters')
    own=lambda i:next((t for t in x.items('recebida').values() if t['id']==i and t['partner']==d['id']),None)
    if method in ('SendStreamingMessage','SubscribeToTask'):raise Rpc(-32004,'Streaming is not supported')
    if 'PushNotificationConfig' in method:raise Rpc(-32003,'Push notifications are not supported')
    if method=='GetExtendedAgentCard':raise Rpc(-32007,'Extended card is not configured')
    if method in ('GetTask','CancelTask'):
        t=own(p.get('id'))
        if not t:raise Rpc(-32001,'Task not found')
        if method=='CancelTask':
            if t['state'] in FINAL and t['state']!=T+'CANCELED':raise Rpc(-32002,'Task cannot be canceled')
            if t['state']!=T+'CANCELED':t=x.save('recebida',dict(t,state=T+'CANCELED',stamp=iso()),'cancelar pedido')
        return wire(x,t)
    if method=='ListTasks':
        n=p.get('pageSize',50);at=p.get('pageToken') or '0'
        if type(n) is not int or not 1<=n<=100 or not str(at).isdigit():raise Rpc(-32602,'Invalid parameters')
        L=sorted((t for t in x.items('recebida').values() if t['partner']==d['id'] and p.get('status') in (None,t['state']) and p.get('contextId') in (None,t['context'])),key=lambda t:t['stamp'],reverse=True);a=int(at);W=[wire(x,t) for t in L[a:a+n]]
        if not p.get('includeArtifacts'):[w.pop('artifacts',None) for w in W]
        return dict(tasks=W,nextPageToken=str(a+n) if a+n<len(L) else '',pageSize=n,totalSize=len(L))
    if method!='SendMessage':raise Rpc(-32601,'Method not found')
    m=p.get('message')
    if not isinstance(m,dict) or not isinstance(m.get('messageId'),str) or not 0<len(m['messageId'])<=120 or m.get('role')!='ROLE_USER' or not isinstance(m.get('parts'),list) or not m['parts']:raise Rpc(-32602,'Invalid message')
    import gov116
    if gov116.blocked(x.c,x.project,x.actor,agent=d['name'],vendor=d['name'],tool=AREA):raise Rpc(-32004,'Operation suspended by the operator')
    if any(not isinstance(q,dict) or not isinstance(q.get('text'),str) for q in m['parts']):raise Rpc(-32005,'Only text parts are accepted')
    dup=next((t for t in x.items('recebida').values() if t['partner']==d['id'] and digest(m['messageId']) in t['messages']),None)
    if dup:return dict(task=wire(x,dup))
    text='\n'.join(q['text'] for q in m['parts']).strip()
    if m.get('taskId'):
        if not own(m['taskId']):raise Rpc(-32001,'Task not found')
        raise Rpc(-32004,'This agent does not continue tasks')
    if not 3<=len(text)<=4000:raise Rpc(-32602,'Text must have 3 to 4000 characters')
    if sum(t['partner']==d['id'] and t['created'][:10]==evo.now()[:10] for t in x.items('recebida').values())>=d['daily']:raise Rpc(-32004,'Daily limit reached')
    i=evo.new();clean=sec97.minimize(x.of(sec97.AREA),text)[0];wide=(p.get('metadata') or m.get('metadata') or {});wide=isinstance(wide,dict) and (wide.get('scopes') or wide.get('role'));t=dict(id='in-'+i,partner=d['id'],from_=d['name'],context=str(m.get('contextId') or uuid.uuid4().hex)[:120],messages=[digest(m['messageId'])],stamp=iso(),hash=digest(clean),state=T+'SUBMITTED',note='',artifact='')
    # Pedido que tenta levar permissão junto é recusado, e não apenas ignorado.
    if wide:return dict(task=wire(x,x.save('recebida',dict(t,state=T+'REJECTED',note='Delegação não amplia permissões'),'recusar ampliação')))
    mem107.put(x,i,'mensagem',dict(text=clean),t['id'],10080);t=x.save('recebida',t,'receber pedido');return dict(task=wire(x,t if d['review'] else run_in(x,t)))
def card(host):
    scheme=ambiente.scheme()
    return dict(name='ForgeIA Lab',description='Consulta fontes públicas aprovadas do laboratório.',version='1.0.0',supportedInterfaces=[dict(url=f'{scheme}://{host}/a2a/{p}',protocolBinding='JSONRPC',protocolVersion=VERSION) for p in evo.access.people.everywhere()],capabilities=dict(streaming=False,pushNotifications=False,extendedAgentCard=False),securitySchemes=dict(parceiro=dict(httpAuthSecurityScheme=dict(scheme='Bearer'))),securityRequirements=[dict(schemes=dict(parceiro=dict(list=[])))],defaultInputModes=['text/plain'],defaultOutputModes=['text/plain'],skills=[dict(id=SKILL,name='Consultar conhecimento público',description='Responde com fonte ou recusa quando não há fonte.',tags=['conhecimento'])])
def handle(project,auth,version,raw):
    """Devolve (status HTTP, corpo). Sem credencial válida nada é revelado, nem se a tarefa existe."""
    i=None
    def fail(c,m):return 200,dict(jsonrpc='2.0',id=i,error=dict(code=c,message=m,**({'data':[{'@type':'type.googleapis.com/google.rpc.ErrorInfo','reason':ERRORS[c],'domain':'a2a-protocol.org'}]} if c in ERRORS else {})))
    if not auth.startswith('Bearer '):return 401,{}
    found=evo.access.people.everywhere().get(project)
    if not found or 'Operações' not in found.jobs.values():return 401,{}
    lead=evo.access.people.pick(found,'Operações');h=digest(auth[7:]);d=evo.within(project,lead,AREA,lambda x:next((dict(d) for d in x.items('entrada').values() if secrets.compare_digest(d['secret'],h) and d['state']=='Ativa' and d['until']>time.time()),None))
    if not d:return 401,{}
    try:q=json.loads(raw)
    except ValueError:return fail(-32700,'Invalid JSON payload')
    if not isinstance(q,dict) or q.get('jsonrpc')!='2.0' or not isinstance(q.get('method'),str) or not isinstance(q.get('id'),(str,int)):return fail(-32600,'Request payload validation error')
    i=q['id']
    if (version or '0.3')!=VERSION:return fail(-32009,'Protocol version not supported')
    try:return 200,dict(jsonrpc='2.0',id=i,result=evo.within(project,d['human'],AREA,lambda x:serve(x,d,q['method'],q.get('params') or {})))
    except Rpc as e:return fail(e.code,e.text)
    except Exception as e:
        if type(e).__name__=='HTTPException':return fail(-32602,'Request refused')
        raise
@router.get('/.well-known/agent-card.json')
def get_card(request:Request):return JSONResponse(card(request.headers.get('x-forgeia-host') or '127.0.0.1:'+os.getenv('FORGEIA_PORT','4173')))
@router.post('/a2a/{project}')
async def post_rpc(project:str,request:Request):
    from starlette.concurrency import run_in_threadpool
    raw=await request.body()
    if len(raw)>65536:return JSONResponse({},status_code=413)
    code,body=await run_in_threadpool(handle,project,request.headers.get('authorization',''),request.headers.get('a2a-version',''),raw);return JSONResponse(body,status_code=code,headers={'WWW-Authenticate':'Bearer'} if code==401 else None)


def view(x):
    F=evo.field;P=x.items('parceiro');lead=x.job in ('Engenharia','Operações');cards=[]
    for p in evo.novos(P.values()):
        e=dict(id=p['id']);c=p['card'];cards.append(evo.card(p['name'],p['base'],c and f"{c['title']}: {c['about']}",c and 'Competências: '+', '.join(s['name'] for s in c['skills']),p['state']=='Habilitado' and f"Liberado: {', '.join(p['skills'])} · até classe {p['max_class']} · {p['minutes']} min · {p['daily']} por dia · preço {'desconhecido' if p['price'] is None else 'BRL '+str(p['price'])}",p.get('problem'),badge=p['state'],key=p['id'],actions=[evo.action('discover','Ler cartão',**e)] if lead else [],forms=([evo.form('approve','Revisar',F('result','Decisão','text',['habilitar','suspender']),F('skills','Competências','multi',[s['id'] for s in c['skills']]),F('max_class','Classe máxima','text',CLASSES[:2],'Pública'),F('minutes','Prazo máximo (min)','number',value=30),F('daily','Tarefas por dia','number',value=20),F('price','Preço por tarefa em BRL','number',optional=True),F('ceiling','Teto diário em BRL','number',optional=True),extra=dict(e,hash=c['hash']))] if c and x.job in ('Produto','Operações') and p['author']!=x.actor else [])))
    mineL=[t for t in x.items('tarefa').values() if t['author']==x.actor or x.job=='Operações'][-500:][::-1];tc=[]
    for t in mineL:
        b=t['result'] and mem107.body(x,t['result']);e=dict(id=t['id']);act=[]
        if t['remote_id'] and t['remote'] not in FINAL:act=[evo.action('refresh','Consultar estado',**e),evo.action('cancel','Cancelar',True,**e)]
        elif not t['remote_id'] and t['state'] in ('Na fila','Retida'):act=[evo.action('resend','Tentar de novo',**e),evo.action('cancel','Cancelar',True,**e)]
        tc.append(evo.card(P[t['partner']]['name']+' · '+t['skill'],b and 'Conteúdo externo: '+b['text'],t.get('suspicious') and 'Contém instrução suspeita. Nada foi executado',t['problem'] if t.get('problem') else '',badge=LABEL.get(t['remote']) or t['state'],key=t['id'],actions=act,forms=[evo.form('answer','Enviar dados pedidos',F('text','Resposta','textarea'),extra=e)] if t['remote']==T+'INPUT_REQUIRED' else []))
    R=[t for t in x.items('recebida').values()][-500:][::-1] if x.job in ('Operações','Engenharia','Produto') else [];ready=[dict(id=p['id'],name=p['name']) for p in P.values() if p['state']=='Habilitado']
    return dict(title=AREA,intro='Protocolo A2A 1.0 por JSON-RPC. Nenhum agente externo é habilitado sozinho.',sections=[
        evo.section('Delegar',cards=tc,forms=[evo.form('delegate','Delegar tarefa',F('partner','Agente','text',ready),F('skill','Competência','text',sorted({s for p in P.values() for s in p['skills']})),F('class','Classe dos dados','text',CLASSES[:2],'Pública'),F('text','Pedido','textarea'),F('minutes','Prazo (min)','number',optional=True))]),
        evo.section('Agentes externos',cards=cards,forms=[evo.form('register','Cadastrar agente',F('name','Nome, igual ao do fornecedor aprovado'),F('base','Endereço https ou contrato local:tradutor'))] if lead else []),
        *([evo.section('Pedidos recebidos','Outros agentes consultam só fontes públicas.',cards=[evo.card('De '+t['from_'],(b:=mem107.body(x,t['id'].replace('in-',''))) and 'Conteúdo externo: '+b['text'],t['note'],badge=LABEL[t['state']],key=t['id'],forms=[evo.form('release','Decidir',F('result','Decisão','text',['aceitar','recusar']),extra=dict(id=t['id']))] if t['state']==T+'SUBMITTED' else []) for t in R],table=evo.table(['Agente','Responsável','Situação'],[[d['name'],d['human'],d['state']] for d in evo.novos(x.items('entrada').values())]),forms=[evo.form('partner_in','Liberar entrada',F('name','Agente'),F('human','Responsável','text',[p for p in evo.access.jobs(x.project) if p!='Agente']),F('review','Pessoa aceita cada pedido','checkbox',value=True),F('days','Validade (dias)','number',value=30)),evo.form('revoke_in','Revogar entrada',F('id','Agente','text',[dict(id=d['id'],name=d['name']) for d in evo.novos(x.items('entrada').values()) if d['state']=='Ativa']))] if x.job=='Operações' else [])] if x.job in ('Operações','Engenharia','Produto') else []),
        evo.section('A2A ou MCP','A2A delega um trabalho a outro agente, que decide como fazer. MCP oferece uma ferramenta que o ForgeIA chama. As permissões são separadas.',open=False)])


OPS={k:globals()[k] for k in ('register','discover','approve','delegate','resend','refresh','cancel','answer','partner_in','revoke_in','release')}
READS=()
