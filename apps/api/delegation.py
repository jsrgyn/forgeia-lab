"""Bounded, human-operated coordination over the existing durable event journal."""
from uuid import uuid4
from time import time
from typing import Literal
from pydantic import BaseModel,Field
from catalog import require,digest
import backlog,access,escolha,escopos,roster,routing,jobs,model_profiles

AREA='Coordenação'
TEXT={'claim':'Posse exclusiva concedida','pause':'Execução pausada','transfer':'Responsabilidade transferida',
      'resume':'Contexto retomado','doubt':'Qual regra precisa de confirmação humana?',
      'fail':'Especialista indisponível','escalate':'Encaminhada ao responsável humano',
      'deliver':'Entrega registrada sem aprovação','delegate':'Delegação aceita','cancel':'Delegação cancelada por uma pessoa','create':'Tarefa na fila'}


class Task(BaseModel,extra='forbid'):
    code:str
    function:Literal['Analista','Programador']
    priority:int=Field(ge=1,le=5)
    minutes:int=Field(ge=1,le=1440)
    policy:str
    dependency:str=''
    emergency:bool=False


def manage(c,org,project,actor,cmd,version,log):
    agents={k:r for k,r in roster.roster(c,org,project).items() if r['status']=='Ativo' and r['validated']}
    rows={}
    policies={}
    for row in c.execute('SELECT area,info FROM admin_log WHERE area IN (%s,%s) ORDER BY seq',(AREA,routing.AREA)):
        x=row['info']['item']
        (rows if row['area']==AREA else policies)[x['id']]=x
    history=backlog.history(c)
    now=time()
    op,d=cmd.op,cmd.args;asked,before=op,None
    def rank(x):
        return (not x['emergency'],-(x['priority']+int((now-x['created'])/60)),x['deadline'],x['id'])
    ordered=sorted(rows.values(),key=rank)
    if op=='list':
        return dict(version=version,records=ordered,agents=list(agents.values()),policies=list(policies.values()),codes=list(history),
            audit=c.execute('SELECT seq,created,actor,action FROM admin_log WHERE area=%s ORDER BY seq DESC LIMIT 30',(AREA,)).fetchall())
    access.check(c,project,actor,'Executar')
    require(cmd.expected==version,409,'Outro responsável alterou a fila')
    if op=='create':
        spec=Task.model_validate(d)
        require(spec.code in history and spec.policy in policies,404)
        require(not spec.dependency or spec.dependency in rows,409)
        if spec.emergency:
            access.check(c,project,actor,'Aprovar entrega')
        event=history[spec.code][-1]
        require(spec.function in jobs.allowed(event),409)
        pack=jobs.pinned(c,project,event)
        r=dict(**spec.model_dump(),id=str(uuid4()),name=spec.code+' · '+spec.function,created=now,
               deadline=now+60*spec.minutes,status='Fila',owner=None,chain=[],messages=[],tokens=0,
               context=digest([event['hash'],pack]),source=event['hash'],steps=0,credits=0)
    else:
        r=rows.get(d['id'])
        require(r,404);before=r['owner']
        require(r['status'] not in ('Entregue','Cancelada'),409)
        require(op in TEXT,422)
        if op in ('claim','delegate','transfer','resume','deliver','doubt'):
            event=history[r['code']][-1]
            require(digest([event['hash'],jobs.pinned(c,project,event)])==r['context'],409,'Contexto alterado')
            require(not r['dependency'] or rows[r['dependency']]['status']=='Entregue',409)
            require(all(history[x][-1]['state']==backlog.Z for x in event['content']['dependencias']),409)
        if op in ('claim','delegate','transfer'):
            if op=='claim':
                require(r['status']=='Fila',409)
                pool=[x for x in ordered if x['status']=='Fila' and x['function']==r['function'] and x['emergency']==r['emergency']
                      and (not x['dependency'] or rows[x['dependency']]['status']=='Entregue')]
                require(pool[0]['id']==r['id'],409,'Há outra tarefa prioritária')
            else:
                require(r['owner'] and (op=='transfer' or r['status']=='Executando'),409)
            target=agents.get(d['target'])
            require(target and target['function']==r['function'] and target['scope']==project)
            require(actor==target['human'] or access.row(c,project,actor)['admin'])
            if op=='claim':
                require(target['level'] in ('Líder','Orquestrador'))
            limit=1 if r['emergency'] else target['capacity']
            require(sum(x['owner']==target['id'] and x['status']=='Executando' and x['emergency']==r['emergency'] for x in ordered)<limit,409)
            if op=='delegate' and (target['id'] in r['chain'] or len(r['chain'])>=3):
                op='escalate'
                r['status']='Ciclo interrompido'
            else:
                r['owner']=target['id']
                r['chain']=[target['id']] if op=='transfer' else r['chain']+[target['id']]
                r['status']='Pausada' if op=='transfer' else 'Executando'
        elif op=='cancel':
            require(isinstance(d.get('reason'),str) and d['reason'].strip(),422,'Escreva o motivo')
            r['status']='Cancelada';r['reason']=d['reason'].strip()[:350]
        elif op=='resume':
            require(r['status'] in ('Pausada','Intervenção humana') and r['owner'] in agents,409)
            r['status']='Executando'
        else:
            require(r['status']=='Executando',409)
            r['status']={'pause':'Pausada','fail':'Falha','doubt':'Intervenção humana','escalate':'Intervenção humana','deliver':'Entregue'}[op]
        owner=agents.get(r['owner']);boss=access.row(c,project,actor)['admin'] or op=='cancel' and access.jobs(project).get(actor)=='Operações'
        import ausencias
        require(boss or owner and (owner['human']==actor or owner['human'] in ausencias.replaced(c,actor)),403,'Quem responde pelo agente decide')
        require(owner or op=='cancel',409,'O agente desta delegação não está ativo')
        if op in ('claim','delegate','resume','deliver','doubt'):
            access.check(c,project,actor,'Usar conexão')
            policy=policies[r['policy']]
            profiles=model_profiles.records(c)
            route=escolha.pela_politica(policy,profiles,{},dict(data='Restrita',task='Análise' if r['function']=='Analista' else 'Programação',**escopos.routed(c,org,project,r['id'])),True,now)
            require(route.get('selected'),409,'Aguardar configuração permitida')
            r['model']=route['selected']
            r['credits']+=1
            r['tokens']+=len(TEXT[op].encode())
        if op!='cancel' and (r['steps']>=8 or r['credits']>min(6,policies[r['policy']]['budget']) or now>=r['deadline'] or r['tokens']>512):
            op='escalate'
            r['status']='Limite atingido'
        if op=='deliver':
            require(isinstance(d.get('evidence'),str) and d['evidence'].strip(),422)
            r['evidence']=digest([r['context'],d['evidence']])
        r['steps']+=1
    r['messages'].append(dict(type=op,summary=TEXT[op],recipient=r['owner'] if op not in ('doubt','escalate','fail') else actor,
                              activity=r['id'],context=r['context'],utc=now,**(dict(answer=d['answer'].strip()[:350],by=actor) if op=='resume' and isinstance(d.get('answer'),str) and d['answer'].strip() else {})))
    log(c,org,actor,AREA,op,dict(item=r))
    import fatos
    fatos.de_delegacao(c,org,r,asked,before,actor)
    return dict(id=r['id'],status=r['status'],owner=r['owner'],context=r['context'])
