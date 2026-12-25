"""Personal notification outbox. External channels are contract simulators only."""
from datetime import datetime
from zoneinfo import ZoneInfo
from typing import Literal
from pydantic import BaseModel,Field
import hmac,json,os,time
from catalog import require,digest
import access,backlog,library,webhooks41
import ambiente

AREA='Notificações'
ENV=os.getenv('FORGEIA_ENV')
# Fora da simulação só existe o aviso dentro do portal: os outros canais são contratos simulados.
CHANNELS=['Interna','E-mail','SMS','WhatsApp','Web Push','Equipe'] if ambiente.trial() else ['Interna']
SCENARIOS=('normal','falha','incerto','revogada','modelo ausente') if ambiente.trial() else ('normal',)
EVENTS=['Aprovação','Devolução','Incidente']
ZONES=['America/Sao_Paulo','UTC','Europe/Lisbon']
STATES=['Enviado','Aceito','Entregue','Lido']
TEXT={'pt-BR':'Há uma atualização. Consulte o portal.','en':'An update is available. Open the portal.'}


class Preference(BaseModel,extra='forbid',strict=True):
    channel:str
    account:str=Field(pattern='^[a-z][a-z0-9-]{1,30}$')
    event:str
    severity:Literal['Todas','Alta','Média','Baixa']
    language:Literal['pt-BR','en']
    zone:str
    start:int=Field(ge=0,le=23)
    end:int=Field(ge=0,le=23)
    minutes:int=Field(ge=1,le=1440)
    budget:int=Field(ge=0,le=100)
    consent:bool
    summary:bool
    reminder:bool
    fallback:str


def records(c):
    prefs,jobs={},{}
    for r in c.execute('SELECT info FROM admin_log WHERE area=%s ORDER BY seq',(AREA,)):
        x=r['info']
        if x['env']==ENV:
            (prefs if 'consent' in x else jobs)[x['id']]=x
    return prefs,jobs


def enqueue(c,event):
    if not access.extras(event['project']):return
    from admin import log
    prefs,jobs=records(c)
    org=c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id']
    for job in jobs.values():
        if job['code']==event['code'] and job['event']=='Aprovação' and job['state']=='Fila':
            job.update(state='Cancelado',reason='Decisão ou nova revisão')
            log(c,org,event['actor'],AREA,'cancel',job)
    decision=backlog.MATRIX.get((event['state'],'Aprovar'))
    if decision:kind,role='Aprovação',decision[0]
    elif event['action']=='Devolver':kind,role='Devolução','Autoria'
    elif event['action']=='Cadastrar' and event['content']['perfis']=='Suporte':kind,role='Incidente','Autoria'
    else:return
    for p in prefs.values():
        if p['event']!=kind or access.jobs(event['project']).get(p['person'])!=role:continue
        if decision and p['person']==event['author']:continue
        key=digest([p['id'],event['hash']])
        if key in jobs:continue
        now=time.time()
        severity=event['content']['prioridade']
        reason='Aguardando processamento'
        state='Fila'
        if p['severity'] not in ('Todas',severity):reason='Fora da severidade';state='Omitido'
        if not p['consent']:reason='Sem consentimento';state='Omitido'
        row=dict(id=key,env=ENV,pref=p['id'],person=p['person'],code=event['code'],event=kind,
            severity=severity,revision=event['version'],state=state,reason=reason,level=0,
            due=now+(60*p['minutes'] if p['summary'] else 0))
        log(c,org,event['actor'],AREA,'queue',row)


def quiet(p,now):
    hour=datetime.fromtimestamp(now,ZoneInfo(p['zone'])).hour
    start,end=p['start'],p['end']
    return start<=hour<end if start<=end else hour>=start or hour<end


def contract(p):
    message=TEXT[p['language']]
    name=p['account']
    return {
        'Interna':dict(text=message),
        'E-mail':dict(subject=message,to='caixa@example.invalid',sender=name+'@example.invalid'),
        'SMS':dict(To='+15005550006',From='+15005550001',Body=message),
        'WhatsApp':dict(messaging_product='whatsapp',to='15005550006',type='template',
            template=dict(name='forgeia_aviso',language=dict(code='pt_BR' if p['language']=='pt-BR' else 'en_US'))),
        'Web Push':dict(TTL=300,body=message),
        'Equipe':dict(text=message)
    }[p['channel']]


def callback(job,key,body,h):
    stamp=h.get('webhook-timestamp','')
    require(stamp.isdigit() and abs(time.time()-int(stamp))<=300,401)
    expected=webhooks41.headers(key,job['id'],body,int(stamp))
    require(h.get('webhook-id')==job['id'] and hmac.compare_digest(expected['webhook-signature'],h.get('webhook-signature','')),401)
    value=json.loads(body)
    require(value['id']==job['id'] and value['state'] in STATES+['Falha'],422)
    state=value['state']
    if job['state']==state:return
    require(job['state'] in STATES+['Incerto'] and (job['state']=='Incerto' or
        (state=='Falha' and job['state'] in STATES[:2]) or (state in STATES and STATES.index(state)>STATES.index(job['state']))),409)
    job.update(state=state,reason='Comprovante assinado do simulador' if ambiente.trial() else 'Aviso disponível no portal')


def manage(c,org,project,actor,cmd,version,log):
    ambiente.gate(AREA)
    seat=access.row(c,project,actor)
    access.check(c,project,actor,'Ler')
    prefs,jobs=records(c)
    own={k:p for k,p in prefs.items() if p['person']==actor}
    queue={k:j for k,j in jobs.items() if j['person']==actor}
    d,op=cmd.args,cmd.op
    if op=='list':
        return dict(version=version,records=list(own.values()),jobs=list(queue.values())[::-1],
            channels=CHANNELS,scenarios=SCENARIOS,events=EVENTS,zones=ZONES,sector=seat['sector'],
            audit=c.execute('SELECT seq,actor,action,created FROM admin_log WHERE area=%s AND actor=%s ORDER BY seq DESC LIMIT 30',(AREA,actor)).fetchall())
    require(cmd.expected==version,409)
    def save(x,action=op):log(c,org,actor,AREA,action,x.copy())
    if op=='save':
        p=Preference.model_validate(d).model_dump()
        require(p['event'] in EVENTS and p['channel'] in CHANNELS and p['zone'] in ZONES
                and p['fallback'] in ['',*CHANNELS] and p['fallback']!=p['channel'],422)
        ident=digest([actor,p['event']])
        old=own.get(ident,{})
        p.update(id=ident,env=ENV,person=actor,sector=seat['sector'],used=old.get('used',0),last=old.get('last',0))
        save(p)
        if not p['consent']:
            for x in queue.values():
                if x['pref']==ident and x['state']=='Fila':
                    x.update(state='Cancelado',reason='Consentimento revogado')
                    save(x,'cancel')
        return {}
    if op=='read':
        j=queue.get(d['id'])
        require(j and j['channel']=='Interna' and j['state']=='Entregue')
        j.update(state='Lido',reason='Leitura confirmada no portal')
        save(j)
        return {}
    require(op=='process' and d['scenario'] in SCENARIOS,422)
    now=time.time()
    history=backlog.history(c)
    for job in queue.values():
        if job['state']!='Fila' or job['due']>now:continue
        p=own[job['pref']]
        channel=p['fallback'] if job['level']==2 else p['channel']
        def stop(reason,state='Omitido'):
            job.update(state=state,reason=reason)
            save(job)
        if job['event']=='Aprovação' and history[job['code']][-1]['version']!=job['revision']:
            stop('Decisão registrada','Cancelado');continue
        if not p['consent'] or not channel or seat['sector']!=p['sector']:
            stop('Sem consentimento ou canal permitido');continue
        if quiet(p,now):stop('Horário de silêncio','Fila');continue
        if p['used']>=p['budget']:stop('Orçamento esgotado');continue
        if p['last'] and now-p['last']<60*p['minutes']:
            stop('Intervalo mínimo','Fila');continue
        group=[j for j in queue.values() if j['pref']==p['id'] and j['level']==job['level']
               and j['state']=='Fila' and j['due']<=now] if p['summary'] else [job]
        scenario=d['scenario']
        if scenario=='revogada' and channel=='Web Push':
            p['consent']=False
            save(p,'opt-out')
            stop('Assinatura revogada','Falha');continue
        if scenario=='modelo ausente' and channel=='WhatsApp':
            stop('Modelo sem aprovação simulada','Falha');continue
        payload=contract(dict(p,channel=channel))
        job.update(channel=channel,state='Enviado',reason='Preferência e consentimento válidos',count=len(group),payload=digest(payload))
        save(job,'send')
        p.update(used=p['used']+1,last=now)
        save(p,'budget')
        if scenario=='incerto':
            stop('Conciliar antes de qualquer cobrança','Incerto')
        else:
            key=library.secret(org,project,'notify:'+ENV+':'+p['id'])
            for state in (['Falha'] if scenario=='falha' else ['Aceito','Entregue']):
                raw=json.dumps(dict(id=job['id'],state=state)).encode()
                callback(job,key,raw,webhooks41.headers(key,job['id'],raw))
                save(job,state)
        for x in group:
            if x!=job:
                x.update(state=job['state'],reason='Resumo '+job['id'][:8],channel=channel)
                save(x,'summary')
            level=2 if job['state']=='Falha' else x['level']+1
            if job['state']=='Incerto' or level>2:continue
            if level==2 and not p['fallback']:continue
            if job['state']!='Falha' and (not p['reminder'] or x['event']!='Aprovação'):continue
            ident=digest([x['pref'],x['code'],x['revision'],level])
            if ident in jobs:continue
            save(dict(x,id=ident,level=level,due=now+60*p['minutes'],state='Fila',
                      reason='Lembrete' if level==1 else 'Escalonamento permitido'),'schedule')
    return {}
