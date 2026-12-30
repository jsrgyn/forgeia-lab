"""Signed local sources, durable inbox and human-gated incident handling."""
from collections import deque
from typing import Literal
import hmac, os, re, secrets, time, uuid
from base64 import b64encode
from fastapi import Request, BackgroundTasks, HTTPException
from pydantic import BaseModel, Field
from psycopg import Error
import access, backlog, library, roster, webhooks41
from catalog import connect, dict_row, digest, require, router
from operations33 import allowed
from sementes import base

AREA='Entrada de incidentes'
ENV=os.getenv('FORGEIA_ENV')
traffic=deque()
# O endereço leva a chave da fábrica. Os antigos começam por uma letra e seguem aceitos.
ADDRESS='([ab]|[A-Za-z]{2,40}-)[0-9a-f]{32}'


def owner_of(source_id):
    """Fábrica do endereço e a pessoa que recebe por ela. O segredo ainda precisa conferir."""
    if '-' not in source_id:return base.INBOX[source_id[0]]
    found=access.people.everywhere().get(source_id.split('-')[0])
    require(found,401)
    try:return found.project,access.people.pick(found,'Autoria')
    except HTTPException:raise HTTPException(401,'Fábrica sem responsável pela entrada')


class Incident(BaseModel,extra='forbid'):
    component:str=Field(pattern='^[a-z][a-z0-9-]{1,30}$')
    category:Literal['error','unknown']
    message:str=Field(min_length=1,max_length=400)


class Status(BaseModel,extra='forbid'):
    tracking:str=Field(pattern='^[a-f0-9]{64}$')


def config(c):
    sources,items={},{}
    for r in c.execute('SELECT info FROM admin_log WHERE area=%s ORDER BY seq',(AREA,)):
        x=r['info']
        if x['env']==ENV:
            (sources if 'reference' in x else items)[x['id']]=x
    return sources,items


def context(c,project,person):
    require(access.extras(project))
    account=access.row(c,project,person)
    access.check(c,project,person,'Editar')
    org=c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id']
    return org,account


def secret(org,project,source):
    return library.secret(org,project,'in:'+ENV+':'+source['reference'])


def route(c,project,actor,org,source,item,log,human=False):
    if item['code']:return
    agent=roster.roster(c,org,project).get(source['agent'])
    if not source['available']:
        item['status']='Fila indisponível'
    elif not human and (not source['auto'] or item['category']!='error' or item['risk']):
        item['status']='Triagem humana'
    elif source['agent'] and (not agent or agent['status']!='Ativo' or not agent['validated']):
        item['status']='Agente inativo'
    else:
        history=backlog.history(c)
        _,items=config(c)
        related=next((x['code'] for x in items.values() if x['group']==item['group'] and x['code']
            and history[x['code']][-1]['state'] not in ('Cancelada','Rejeitada',backlog.Z)),None)
        if not related:
            code=next('D'+str(i) for i in range(900000,1000000) if 'D'+str(i) not in history)
            backlog.execute(c,project,actor,backlog.Command(action='Cadastrar',key='in-'+item['id'],code=code,
              reason='Triagem de suporte',evidence=item['id'],content=backlog.Ticket(
              problema='Incidente externo · '+item['component'],objetivo='Diagnosticar sem aplicar correção',
              perfis='Suporte',fluxo='Diagnóstico e autorização humana antes da correção',
              regras='Revisão independente, QA e implantação humana',referencias=item['id'],
              prioridade='Baixa',responsavel=agent['label'] if agent else 'Suporte')))
        item.update(code=related or code,status='Encaminhado')
    log(c,org,actor,AREA,'triage' if human else 'route',item)


def process(project,actor,tracking):
    from admin import log
    try:
        with connect() as db:
            c=db.cursor(row_factory=dict_row)
            org,account=context(c,project,actor)
            sources,items=config(c)
            item=items[tracking]
            source=sources[item['source']]
            if source['active'] and account['generation']==source['generation'] and item['status']=='Recebido':
                route(c,project,actor,org,source,item,log)
    except (Error,HTTPException):
        # The accepted inbox item remains available to the operator.
        return


@router.post('/inbox/v1/{source_id}/{op}',status_code=202)
async def accept(source_id:str,op:str,request:Request,tasks:BackgroundTasks):
    from admin import log
    require(allowed(traffic,100),429)
    require(re.fullmatch(ADDRESS,source_id) and op in ('events','status'),404)
    raw=b''
    async for chunk in request.stream():
        require(len(raw)+len(chunk)<=4096,413)
        raw+=chunk
    h=request.headers
    ident=h.get('webhook-id','')
    stamp=h.get('webhook-timestamp','')
    require(re.fullmatch('[a-zA-Z0-9_-]{8,64}',ident) and re.fullmatch('[0-9]{10}',stamp)
            and abs(time.time()-int(stamp))<=300,401)
    project,actor=owner_of(source_id)
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        org,account=context(c,project,actor)
        sources,items=config(c)
        source=sources.get(source_id)
        # Vale o acesso de quem cadastrou o endereço, mesmo que outra pessoa responda hoje pela função.
        if source and source.get('owner',actor)!=actor:
            actor=source['owner']
            org,account=context(c,project,actor)
        require(source and source['active'] and source['generation']==account['generation'],401)
        signature=webhooks41.headers(secret(org,project,source),ident,raw,int(stamp))['webhook-signature']
        require(hmac.compare_digest(signature.encode(),h.get('webhook-signature','').encode()),401)
        try:payload=(Status if op=='status' else Incident).model_validate_json(raw)
        except ValueError:raise HTTPException(422,'Evento inválido')
        if op=='status':
            item=items.get(payload.tracking)
            require(item and item['source']==source_id,404)
            state=backlog.history(c)[item['code']][-1]['state'] if item['code'] else item['status']
            return dict(status=state,code=item['code'],receipts=item['receipts'])
        tracking=digest([source_id,ident])
        item=items.get(tracking)
        fingerprint=digest(raw.hex())
        if item:
            require(item['fingerprint']==fingerprint,409)
            item['receipts']+=1
        else:
            # Only a recognized error code can trigger low-risk intake.
            safe=bool(re.fullmatch('ERR_[A-Z0-9_]{2,48}',payload.message))
            item=dict(id=tracking,env=ENV,source=source_id,fingerprint=fingerprint,
                group=digest([source_id,payload.component,payload.category,payload.message]),
                category=payload.category,component=payload.component,risk=not safe,
                summary=payload.message if safe else 'Texto externo retido para triagem',
                status='Recebido',receipts=1,code='')
            tasks.add_task(process,project,actor,tracking)
        log(c,org,actor,AREA,'receive',item)
    return dict(tracking=tracking)


def manage(c,org,project,actor,cmd,version,log):
    require(access.job(project,actor)=='Autoria')
    _,account=context(c,project,actor)
    sources,items=config(c)
    agents=roster.roster(c,org,project)
    candidates={k:v['label'] for k,v in agents.items() if v['function'] in ('Analista','Suporte')}
    if cmd.op=='list':
        return dict(version=version,agents=candidates,records=[{k:v for k,v in x.items() if k!='reference'} for x in sources.values()],
            items=list(items.values())[::-1],audit=c.execute('SELECT seq,actor,action,created FROM admin_log WHERE area=%s ORDER BY seq DESC LIMIT 30',(AREA,)).fetchall())
    require(cmd.expected==version,409)
    d=cmd.args
    if cmd.op=='register':
        require(type(d['auto']) is bool and (not d['agent'] or d['agent'] in candidates),422)
        source=dict(id=project+'-'+uuid.uuid4().hex,owner=actor,env=ENV,reference=secrets.token_hex(16),
            generation=account['generation'],agent=d['agent'],auto=d['auto'],available=True,active=True)
    else:
        if cmd.op=='triage' and d['id'].startswith('mail-'):
            item=items.get(d['tracking'])
            require(item and item['source']==d['id'] and not item['code'],409)
            route(c,project,actor,org,dict(agent='',available=True),item,log,True)
            return {}
        source=sources.get(d['id'])
        require(source and source['active'])
        if cmd.op=='triage':
            item=items.get(d['tracking'])
            require(item and item['source']==source['id'] and not item['code'],409)
            route(c,project,actor,org,source,item,log,True)
            return {}
        require(cmd.op in ('queue','revoke','manual','secret'),422)
        if cmd.op=='queue':source['available']=not source['available']
        elif cmd.op=='manual':source.update(agent='',auto=False)
        # O segredo sai da referência: trocar a referência derruba o anterior na hora.
        elif cmd.op=='secret':source['reference']=secrets.token_hex(16)
        else:source['active']=False
    log(c,org,actor,AREA,cmd.op,source)
    # Mostrado só a quem cadastrou ou trocou, nesta resposta. Não vai para a lista nem para o registro.
    if cmd.op in ('register','secret'):return dict(id=source['id'],endereco=f"/api/inbox/v1/{source['id']}/events",segredo='whsec_'+b64encode(secret(org,project,source)).decode())
    return dict(id=source['id'])
