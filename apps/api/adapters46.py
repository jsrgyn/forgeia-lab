"""Offline provider contracts. Only local projections and pending proposals are writable."""
import os,re
from catalog import require,digest
import access,backlog
import ambiente

AREA='Serviços e Git'
ENV=os.getenv('FORGEIA_ENV')


class Trello:
    edition,version='Cloud','1'
    path='GET /1/boards/lab/cards'
    @staticmethod
    def read(body):
        return [(str(x['id']),x['name'],x['dateLastActivity']) for x in body]
    @staticmethod
    def comment(key,text):
        return dict(method='POST',path=f'/1/cards/{key}/actions/comments',params=dict(text=text))


class GLPI:
    edition,version='GLPI 10','V1'
    path='GET /apirest.php/Ticket'
    @staticmethod
    def read(body):
        return [(str(x['id']),x['name'],x['date_mod']) for x in body]
    @staticmethod
    def comment(key,text):
        return dict(method='POST',path='/apirest.php/ITILFollowup',
                    body=dict(input=dict(itemtype='Ticket',items_id=int(key),content=text)))


class GoogleAds:
    edition,version='Google Ads','v26'
    path='POST /v26/customers/1234567890/googleAds:search'
    query='SELECT campaign.id, campaign.name, metrics.clicks FROM campaign'
    @staticmethod
    def read(body):
        return [(str(x['campaign']['id']),x['campaign']['name'],int(x['metrics']['clicks'])) for x in body['results']]


class MetaAds:
    edition,version='Marketing API','v27.0'
    path='GET /v27.0/act_100/insights?level=campaign&fields=campaign_id,campaign_name,clicks'
    @staticmethod
    def read(body):
        return [(str(x['campaign_id']),x['campaign_name'],int(x['clicks'])) for x in body['data']]


class Wiki:
    edition,version='MediaWiki','Action API'
    path='GET /api.php?action=query&list=search&format=json'
    @staticmethod
    def read(body):
        return [(str(x['pageid']),x['title'],x['timestamp']) for x in body['query']['search']]


class GitHub:
    edition,version='GitHub.com','2022-11-28'
    path='GET /repos/lab/app/branches'
    @staticmethod
    def read(body):
        return [(x['commit']['sha'],x['name'],x['protected']) for x in body]


class Forgejo:
    edition,version='Forgejo','v1'
    path='GET /api/v1/repos/lab/app/branches'
    @staticmethod
    def read(body):
        return [(x['commit']['id'],x['name'],x['protected']) for x in body]


PROVIDERS={'Trello':Trello,'GLPI':GLPI,'Google Ads':GoogleAds,'Meta Ads':MetaAds,
           'Wiki':Wiki,'GitHub':GitHub,'Forgejo':Forgejo}


def fixture(adapter,revision=1):
    stamp=f'2026-01-{revision:02d}T12:00:00Z'
    body=[]
    for n in range(1,4):
        if adapter==Trello:x=dict(id=str(n),name='Cartão '+str(n),dateLastActivity=stamp)
        elif adapter==GLPI:x=dict(id=n,name='Chamado '+str(n),date_mod=stamp)
        elif adapter==GoogleAds:x=dict(campaign=dict(id=str(n),name='Campanha '+str(n)),metrics=dict(clicks=str(n*7)))
        elif adapter==MetaAds:x=dict(campaign_id=str(n),campaign_name='Campanha '+str(n),clicks=str(n*2))
        elif adapter==Wiki:x=dict(pageid=n,title='Artigo '+('privado' if n==2 else str(n)),timestamp=stamp)
        else:x=dict(name='main' if n==1 else 'tarefa/D0'+str(n),protected=n==1,
                    commit={('sha' if adapter==GitHub else 'id'):str(n)*40})
        body.append(x)
    if adapter==GoogleAds:body=dict(results=body)
    if adapter==MetaAds:body=dict(data=body)
    if adapter==Wiki:body=dict(query=dict(search=body))
    return dict(edition=adapter.edition,version=adapter.version,body=body)


def detect(adapter,metadata):
    require((metadata['edition'],metadata['version'])==(adapter.edition,adapter.version),409,'Contrato incompatível')
    return adapter.read(metadata['body'])


def records(c):
    return {x['info']['id']:x['info'] for x in c.execute('SELECT info FROM admin_log WHERE area=%s ORDER BY seq',(AREA,)) if x['info']['env']==ENV}


def manage(c,org,project,actor,cmd,version,log):
    ambiente.gate(AREA)
    access.check(c,project,actor,'Usar conexão')
    seat=access.row(c,project,actor)
    private='Acesso' in access.effective(c,seat,'Restrita','acesso')
    d,op=cmd.args,cmd.op
    state=records(c)
    if op=='list':
        return dict(version=version,providers=list(PROVIDERS),canImport=access.jobs(project)[actor]=='Autoria',
            records=[x for x in state.values() if x['actor']==actor],
            audit=c.execute('SELECT seq,actor,action,created FROM admin_log WHERE area=%s AND actor=%s ORDER BY seq DESC LIMIT 30',(AREA,actor)).fetchall())
    require(cmd.expected==version,409)
    name=d['provider']
    adapter=PROVIDERS[name]
    scope=digest([str(org),ENV,name,actor])
    def save(key,**info):
        row=dict(id=key,actor=actor,env=ENV,provider=name,**info)
        log(c,org,actor,AREA,op,row)
        return row
    if op=='browse':
        offset=d.get('offset',0)
        require(type(offset) is int and 0<=offset<=1000,422)
        text=d.get('query','')
        require(len(text)<=60,422)
        wiki=d.get('wiki','manual')
        require(wiki in ('manual','operacao'),422)
        data=fixture(adapter)
        rows=[]
        for key,title,value in detect(adapter,data):
            if adapter==Wiki and key=='2' and not private:continue
            if text.casefold() not in title.casefold():continue
            rows.append(dict(key=key,title=title,value=value,source=('local:'+wiki+'?curid='+key if adapter==Wiki else name+'/'+key)))
        return dict(edition=data['edition'],version=data['version'],request=adapter.path,items=rows[offset:offset+2],
                    next=offset+2 if len(rows)>offset+2 else None)
    access.check(c,project,actor,'Editar')
    if op=='link':
        require(adapter in (GitHub,Forgejo) and d['code'] in backlog.history(c))
        require(re.fullmatch('[a-f0-9]{40}',d['sha']) and d['branch']=='tarefa/'+d['code'])
        rows=detect(adapter,fixture(adapter))
        require(d['branch']!='main' and not any(protected and branch==d['branch'] for _,branch,protected in rows))
        key=digest([scope,d['code'],d['sha']])
        return state.get(key) or save(key,code=d['code'],sha=d['sha'],branch=d['branch'],status='Proposta de PR local',base='main')
    require(adapter in (Trello,GLPI) and access.jobs(project)[actor]=='Autoria')
    external=d['key']
    key=digest([scope,external])
    row=state.get(key)
    if op=='sync':
        revision=d.get('revision',1)
        require(type(revision) is int and revision in (1,2),422)
        entry=next((x for x in detect(adapter,fixture(adapter,revision)) if x[0]==external),None)
        require(entry,404)
        if row and (revision<=row['revision'] or d.get('origin')=='ForgeIA'):return row
        history=backlog.history(c)
        if row:
            local=history[row['code']][-1]
            if local['version']!=row['local']:
                return save(key,external=external,code=row['code'],revision=row['revision'],local=row['local'],
                            stamp=row['stamp'],status='Conflito',comment=row['comment'],incoming=entry[2])
            code=row['code']
        else:
            code=next('D'+str(i) for i in range(800000,900000) if 'D'+str(i) not in history)
            backlog.execute(c,project,actor,backlog.Command(action='Cadastrar',key=key,code=code,
                reason='Entrada '+name,evidence=key,content=backlog.Ticket(problema=entry[1],objetivo='Avaliar solicitação',
                perfis='Suporte',fluxo='Triagem',regras='Exigir revisão',referencias=name+'/'+external,
                prioridade='Baixa',responsavel=actor)))
        return save(key,external=external,code=code,revision=revision,local=row['local'] if row else 1,
                    stamp=entry[2],status='Sincronizado',comment=row['comment'] if row else None)
    require(row,404)
    if op=='comment':
        if row['comment']:return row
        row['comment']=adapter.comment(external,'ForgeIA · demanda '+row['code'])
    elif op=='resolve':
        require(row['status']=='Conflito' and d['choice'] in ('local','externo'),409)
        if d['choice']=='externo':row['stamp']=row['incoming']
        row.update(status='Resolvido · '+d['choice'],revision=2,local=backlog.history(c)[row['code']][-1]['version'])
    else:require(False,403)
    log(c,org,actor,AREA,op,row)
    return row
