"""Mail configuration, typed templates and isolated synthetic mailboxes."""
from email.parser import BytesParser
from email import policy
from email.message import EmailMessage
import base64,html,os,re,secrets,time
from typing import Literal
from pydantic import BaseModel,Field
from catalog import digest,require
import access,library,inbox42
from mail_transport44 import exchange,SINK
import ambiente

AREA='E-mail'
ENV=os.getenv('FORGEIA_ENV')
TYPES=['Pedido de aprovação','Devolução','Tarefa pronta','Incidente']
LANG=['pt-BR','en']
PORTAL={e:('http' if e=='simulation' else 'https')+'://127.0.0.1:'+os.getenv('FORGEIA_PORT','')+'/' for e in ('simulation','staging')}


class Account(BaseModel,extra='forbid'):
    alias:str=Field(pattern='^[a-z][a-z0-9-]{1,30}$')
    sector:Literal['QA','Suporte']
    read:Literal['IMAP','POP3','Gmail','']
    send:Literal['SMTP','Gmail','']
    reply:str=Field(pattern='^[a-z][a-z0-9-]{1,30}@example[.]invalid$')
    folder:Literal['INBOX','Archive']='INBOX'
    interval:int=Field(ge=1,le=1440)
    quota:int=Field(ge=1,le=100)


class Model(BaseModel,extra='forbid'):
    subject:str=Field(min_length=1,max_length=100,pattern='^[^\\r\\n]+$')
    text:str=Field(min_length=1,max_length=800)
    html:str=Field(min_length=1,max_length=1200)


class Values(BaseModel,extra='forbid',strict=True):
    code:str=Field(pattern='^D[0-9]{2,6}$')
    version:int=Field(ge=1,le=999999)


def initial(kind,lang):
    label=kind if lang==LANG[0] else ['Approval request','Returned','Task ready','Incident'][TYPES.index(kind)]
    title=label+' · {code}'
    return dict(subject=title,text=title+' v{version}',html='<strong>'+title+'</strong> v{version}',revision=1)


def render(account,model,values):
    v=Values.model_validate(values).model_dump()
    def replace(text):
        require(not re.search('[{}]',re.sub(r'\{(code|version)\}','',text)),422,'Variável inválida')
        return text.format(**v)
    body=html.escape(replace(model['html']))
    body=re.sub(r'&lt;(/?(?:strong|em|p)|br)&gt;',r'<\1>',body)
    return dict(sender=account['sender'],subject=replace(model['subject']),
                text=replace(model['text'])+'\n'+PORTAL[ENV],html=body+f'<p><a href="{PORTAL[ENV]}">Portal</a></p>',
                revision=model['revision'])


def state(c):
    rows={'accounts':{},'models':{},'routes':{},'messages':{}}
    for r in c.execute('SELECT info FROM admin_log WHERE area=%s ORDER BY seq',(AREA,)):
        if r['info']['env']!=ENV:continue
        for group,values in r['info']['changes'].items():rows[group].update(values)
    return rows


def incoming(account,provider,raw):
    require(len(raw)<=65536,413)
    msg=BytesParser(policy=policy.default).parsebytes(raw)
    files=[]
    for part in msg.walk():
        if part.is_multipart():continue
        if part.get_filename() or part.get_content_disposition()=='attachment' or part.get_content_type()!='text/plain':
            data=part.get_payload(decode=True) or b''
            require(len(files)<3 and len(data)<=8192,413)
            files.append(dict(size=len(data),hash=digest(data.hex()),quarantine=base64.b64encode(data).decode()))
    return dict(id=digest([account['alias'],account['read'],account['folder'],provider]),
                alias=account['alias'],files=files,tracking='',fingerprint=digest(raw.hex()))


def manage(c,org,project,actor,cmd,version,log):
    ambiente.gate(AREA)
    access.check(c,project,actor,'Usar conexão')
    require('Acesso' in access.effective(c,access.row(c,project,actor),'Restrita','acesso'))
    data=state(c)
    accounts,models,routes,messages=data.values()
    d,op=cmd.args,cmd.op
    def save(**changes):log(c,org,actor,AREA,op,dict(env=ENV,changes=changes))
    if op=='list':
        return dict(version=version,types=TYPES,langs=LANG,records=[
            {k:v for k,v in x.items() if k not in ('reference',)} for x in accounts.values()],
            routes=routes,models={k+l:models.get(k+l,initial(k,l)) for k in TYPES for l in LANG},
            messages=[dict(id=x['id'],alias=x['alias'],count=len(x['files']),tracking=x['tracking']) for x in messages.values()],
            audit=c.execute('SELECT seq,actor,action,created FROM admin_log WHERE area=%s ORDER BY seq DESC LIMIT 30',(AREA,)).fetchall())
    require(version==cmd.expected,409)
    if op=='account':
        a=Account.model_validate(d).model_dump()
        alias=a['alias']
        require(alias not in accounts and (a['send'] or a['read']),409)
        require(a['folder']=='INBOX' or a['read']=='IMAP',422)
        a.update(sender=alias+'@example.invalid',expires=time.time()+1800,reference=secrets.token_hex(16),
                 used=0,next=0,active=True)
        save(accounts={alias:a})
        return {}
    if op in ('model','preview','deliver','route'):
        kind=d['kind']
        require(kind in TYPES or (op=='route' and kind=='*'),422)
        if op!='route':
            lang=d['lang']
            require(lang in LANG,422)
            model=models.get(kind+lang,initial(kind,lang))
            if op=='model':
                edited=Model.model_validate(d['model']).model_dump()
                edited.update(revision=model['revision']+1)
                render(dict(sender=''),edited,dict(code='D01',version=1))
                save(models={kind+lang:edited})
                return {}
    if op=='deliver':
        sector=d['sector']
        alias=routes.get(sector+kind,routes.get(sector+'*'))
    elif op=='forward':
        msg=messages[d['message']]
        alias=msg['alias']
    else:alias=d['alias']
    a=accounts.get(alias)
    require(a and a['active'],404)
    if op=='route':
        require(a['send'])
        save(routes={a['sector']+kind:alias})
        return {}
    if op=='preview':return render(a,model,d['values'])
    if op=='forward':
        if msg['tracking']:return dict(tracking=msg['tracking'])
        tracking=digest(['mail',msg['id']])
        source='mail-'+alias
        item=dict(id=tracking,env=ENV,source=source,fingerprint=msg['fingerprint'],group=tracking,
            category='unknown',component='email',risk=True,summary='Mensagem em quarentena · '+alias,
            status='Triagem humana',receipts=1,code='')
        log(c,org,actor,inbox42.AREA,'receive',item)
        msg['tracking']=tracking
        save(messages={msg['id']:msg})
        return dict(tracking=tracking)
    if op=='renew':a.update(reference=secrets.token_hex(16),expires=time.time()+1800)
    elif op=='disable':a['active']=False
    else:
        require(op in ('test','receive','deliver'),422)
        mode=d['mode'] if op=='test' else 'read' if op=='receive' else 'send'
        require(mode in ('read','send') and a[mode])
        token=library.secret(org,project,'mail:'+ENV+':'+mode+':'+a['reference']).hex()
        if op=='test':
            result=exchange(a[mode],a,token,op)
            save()
            return result
        require(a['used']<a['quota'],429)
        a['used']+=1
        if op=='deliver':
            preview=render(a,model,d['values'])
            mail=EmailMessage()
            mail['From']=a['sender']
            mail['Reply-To']=a['reply']
            mail['To']=SINK
            mail['Subject']=preview['subject']
            mail.set_content(preview['text'])
            mail.add_alternative(preview['html'],subtype='html')
            result=exchange(a[mode],a,token,op,mail)
            save(accounts={alias:a})
            return dict(sender=a['sender'],**result)
        require(a['next']<=time.time(),429)
        a['next']=time.time()+60*a['interval']
        message=incoming(a,*exchange(a[mode],a,token,op))
        key=message['id']
        save(accounts={alias:a},messages={key:messages.get(key,message)})
        return dict(duplicate=key in messages,id=key)
    save(accounts={alias:a})
    return {}
