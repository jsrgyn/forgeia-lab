"""Synthetic routing and budget journal. No provider network capability."""
from time import time
from uuid import uuid4
from typing import Literal
from pydantic import BaseModel,Field
import access,model_profiles
from catalog import require

AREA='IA · Políticas de seleção'
ORDER=['Sessão','Atividade','Evento','Etapa','Agente','Processo','Setor','Fábrica','Padrão']
MODES=['Fixo','Preferência ordenada','Automático limitado']


class Policy(BaseModel,extra='forbid'):
    name:str=Field(min_length=2,max_length=60)
    mode:str
    budget:int=Field(ge=1,le=100000)
    quota:int=Field(ge=1,le=500)
    quality:int=Field(ge=0,le=100)
    cost:int=Field(ge=0,le=100)
    latency:int=Field(ge=0,le=100)
    timeout:int=Field(ge=1,le=60)
    local:Literal['Sim','Não']='Sim'
    choices:list[str]=Field(min_length=1,max_length=10)
    rules:dict[str,list[str]]={}


def choose(policy,profiles,metrics,request,permitted,now):
    refused={}
    scores={}
    scope='Padrão'
    preferred=None
    # Valor fixado em um nível vem antes de regra, sessão e escolha de quem pede.
    if request.get('locked'):scope,preferred='Configuração fixada',request['locked']
    for k in () if preferred else ORDER:
        matches=policy['rules'].get(k,[])
        if k=='Sessão' and request.get('session'):
            matches=[request['session']]
        if k=='Agente' and request.get('agent'):
            matches=[request['agent']]
        if not matches and k in request.get('place',{}):
            matches=[request['place'][k]]
        if matches:
            scope=k
            if len(set(matches))>1:
                return dict(status='Aguardar intervenção',reason='Empate obrigatório',scope=k)
            preferred=matches[0]
            break
    choices=policy['choices']
    if request.get('locked'):
        choices=[preferred] if preferred in choices else []
    elif policy['mode']=='Fixo':
        choices=choices[:1]
    for key in choices:
        m=profiles.get(key)
        reason=None
        if not permitted or not m:
            reason='Permissão ou organização'
        elif request.get('providers') is not None and request['vendors'].get(m['connection']) not in request['providers']:
            reason='Provedor não permitido neste lugar'
        elif key in policy['revoked']:
            reason='Modelo revogado'
        elif m['embeddings'] or m['profile'] not in (request.get('task','Programação'),'Simulação'):
            reason='Capacidade'
        elif m['connection']!='fake':
            reason='Privacidade e residência' if policy['local']=='Sim' or request['data']=='Restrita' else 'Conexão externa desabilitada'
        elif policy['until'].get(key,0)>now:
            reason='Circuito aberto'
        elif policy['spent']+sum(x['amount'] for x in policy['holds'].values())+1>policy['budget'] or policy['calls']>=policy['quota']:
            reason='Orçamento ou cota'
        elif policy['mode']==MODES[2]:
            report=metrics.get(key)
            if not report or (policy['cost'] and report['cost'] is None):
                reason='Métrica ausente'
            else:
                scores[key]=policy['quality']*report['success']/6-policy['cost']*(report['cost'] or 0)-policy['latency']*report['latency_us']/1000
        if reason:
            refused[key]=reason
    eligible=[k for k in choices if k not in refused]
    if preferred not in choices and preferred:
        refused[preferred]='Fora da lista autorizada'
    selected=None
    if preferred in eligible:
        selected=preferred
    elif eligible:
        selected=max(eligible,key=lambda k:scores.get(k,0))
    return dict(status='Selecionado' if selected else 'Aguardar intervenção',selected=selected,scope=scope,
                rejected=refused,scores=scores)


import telemetry
@telemetry.span("routing")
def manage(c,org,project,actor,cmd,version,log,session_key):
    records={}
    metrics={}
    for row in c.execute('SELECT area,info FROM admin_log WHERE area IN (%s,%s) ORDER BY seq',(AREA,model_profiles.AREA)):
        x=row['info']
        if row['area']==AREA:
            records[x['item']['id']]=x['item']
        else:
            metrics.update({r['id']:r for r in x.get('reports',[])})
    profiles=model_profiles.records(c)
    d,op=cmd.args,cmd.op
    if op=='list':
        return dict(version=version,profiles=list(profiles.values()),records=list(records.values()),modes=MODES,order=ORDER,
            audit=c.execute('SELECT seq,actor,action,created FROM admin_log WHERE area=%s ORDER BY seq DESC LIMIT 30',(AREA,)).fetchall())
    access.check(c,project,actor,'Gerenciar modelo' if op in ('create','revoke') else 'Usar conexão')
    if op in ('create','revoke'):
        require(cmd.expected==version,409,'Atualize a política')
    now=time()
    if op=='create':
        p=Policy.model_validate(d).model_dump()
        require(p['mode'] in MODES and set(p['choices'])<=set(profiles) and set(p['rules'])<=set(ORDER),422)
        require(all(set(vals)<=set(p['choices']) for vals in p['rules'].values()),422)
        p.update(id=str(uuid4()),spent=0,holds={},calls=0,revoked=[],until={},pins={},failures={})
        result={'id':p['id']}
    else:
        p=records.get(d['id'])
        require(p,404)
        if op=='revoke':
            require(d['model'] in p['choices'])
            p['revoked'].append(d['model'])
            result={'revogado':d['model']}
        elif op=='settle':
            h=p['holds'].get(d['hold'])
            require(h and h['actor']==actor,409)
            require(d['outcome'] in ('Sucesso','Falha','Timeout'),422)
            outcome='Timeout' if h['deadline']<=now else d['outcome']
            key=h['selected']
            if key in p['revoked']:
                outcome='Revogado'
            p['spent']+=h['amount'] if outcome in ('Sucesso','Timeout') else 0
            p['holds'].pop(d['hold'])
            p['failures'][key]=0 if outcome=='Sucesso' else p['failures'].get(key,0)+1
            if p['failures'][key]>=2:
                p['until'][key]=now+30
            result=dict(status=outcome,spent=p['spent'])
        else:
            require(op in ('simulate','reserve'),422)
            access.check(c,project,actor,'Executar')
            require(set(d)<={'id','session','activity','data','agent','executor'} and d['data'] in ('Restrita','Sintética'),422)
            require(isinstance(d['activity'],str) and 0<len(d['activity'])<=80,422)
            for field in ('session','agent','executor'):
                require(isinstance(d.get(field,''),str),422)
            key=actor+'/'+d['activity']
            require(session_key)
            session='session/'+session_key
            prior=p['pins'].get(key) or p['pins'].get(session)
            import escopos,roster
            require(not d.get('executor') or d['executor'] in roster.roster(c,org,project),422,'Agente desconhecido')
            # Sem agente informado, vale o que a instância e a fábrica definem.
            request={**d,**escopos.routed(c,org,project,d.get('executor') or '')}
            if prior:
                request.update(session=prior['selected'],data=prior['data'] if prior['data']=='Restrita' else d['data'])
            result=choose(p,profiles,metrics,request,True,now)
            if op=='simulate':
                return result
            if result.get('selected'):
                selected=result['selected']
                if prior and prior['selected']!=selected:
                    result.update(previous=prior['selected'],decision='Reavaliadas restrições antes da alternativa')
                p['pins'][key]=dict(selected=selected,data=request['data'],revision=profiles[selected]['revision'])
                p['pins'][session]=p['pins'][key]
                hold=str(uuid4())
                p['holds'][hold]=dict(actor=actor,selected=selected,deadline=now+p['timeout'],amount=1)
                p['calls']+=1
                result.update(hold=hold)
    log(c,org,actor,AREA,op,dict(item=p,result=result))
    return result


def embedding(c,project,actor,key):
    access.check(c,project,actor,'Usar conexão')
    profile=model_profiles.records(c).get(key)
    require(profile and profile['connection']=='fake',409,'Sem embedding local autorizado')
    model_profiles.compatible(profile,'Embeddings')
    return dict(model=profile['model'],revision=profile['revision'],dimension=4,provider='Simulação')
