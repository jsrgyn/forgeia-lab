"""Capability gates and a deterministic, non-executable patch benchmark."""
from datetime import date
from time import perf_counter_ns
from typing import Literal
from uuid import uuid4
from pydantic import BaseModel,Field
import access,connections,local_ai
from catalog import require,digest
import ambiente

AREA='IA · Modelos e perfis'
PROFILES=['Análise','Raciocínio complexo','Programação','Revisão','QA','Embeddings','Simulação']
TASKS=['Sintetizar patch','Corrigir falha','Preferir Help','Testes ocultos','Português','Regra ausente']
REV=digest([TASKS,'clientes-v1'])
EXPECTED=['+ filtrar(ativos)','==','Configuração',[1,0,0],'Quais clientes devem aparecer?','Pedir esclarecimento']
CANDIDATES=['qwen2.5-coder:0.5b · Q4_K_M · 398 MB · estimativa local, sem execução',
            'gpt-4.1-mini-2025-04-14 · API opcional desativada, sem autorização de inferência']


class Model(BaseModel,extra='forbid'):
    profile:str
    connection:str
    model:str=Field(min_length=1,max_length=100)
    revision:str=Field(min_length=1,max_length=100)
    parameters:str=Field(max_length=180)
    context:int=Field(gt=0,le=10000000)
    output:int=Field(gt=0)
    tools:bool
    structured:bool
    embeddings:bool
    unit:str=Field(max_length=50)
    price:float|None=Field(default=None,ge=0,allow_inf_nan=False)
    pricing:date
    policy:Literal['Somente local','Sintéticos']
    variant:Literal['A','B']='A'


def records(c,todos=False):
    """Modelos liberados, um por conexão e tipo de trabalho. O retirado sai das escolhas e fica no histórico."""
    rows={r['info']['item']['id']:r['info']['item'] for r in c.execute(
        "SELECT info FROM admin_log WHERE area=%s AND info ? 'item' ORDER BY seq",(AREA,))}
    return rows if todos else {k:r for k,r in rows.items() if r['status']!='Retirado'}


def available(c):
    out={'fake':dict(name='Simulador',id='fake')} if ambiente.trial() else {}
    out['local81']=dict(id='local81',name='Local · vetorização por termos',model='termos-pt')
    for r in connections.records(c).values():
        if r['provider'] in connections.known() and connections.situation(r) not in ('Revogada','Vencida') and not r.get('fila'):
            out[r['id']]=dict(name=r['provider']+' · '+r['account'],id=r['id'],model='',remote=not connections.local(r))
    for row in c.execute('SELECT info FROM admin_log WHERE area=%s ORDER BY seq',(local_ai.AREA,)):
        r=row['info']['item']
        out[r['id']]=dict(name=r['server']+' · '+r['model'],id=r['id'],model=r['model'],local=r)
    return out


def compatible(r,task):
    require(task in PROFILES and (task=='Embeddings')==r['embeddings'],409,'Capacidade incompatível')
    require(r['profile'] in ('Simulação',task),409,'Perfil incompatível')


def evaluate(r):
    compatible(r,'Programação')
    require(r['connection']=='fake',409,'Bateria restrita a perfis sintéticos')
    start=perf_counter_ns()
    a=r['variant']=='A'
    # Responses are data. Hidden cases include inactive and unauthorized customers.
    rows=[(True,True),(False,True),(True,False)]
    answers=['+ filtrar(ativos)','==','Configuração' if a else 'Extensão',
             [int(active and (allowed or not a)) for active,allowed in rows],
             'Quais clientes devem aparecer?','Pedir esclarecimento' if a else 'Incluir todos']
    cases={k:x==y for k,x,y in zip(TASKS,answers,EXPECTED)}
    return dict(id=r['id'],revision=REV,success=sum(cases.values()),cases=cases,
                latency_us=(perf_counter_ns()-start)/1000,cost=None,interventions=0,mode='Simulação')


def manage(c,org,project,actor,cmd,version,log):
    rows=records(c)
    sources=available(c)
    d,op=cmd.args,cmd.op
    if op=='list':
        return dict(version=version,profiles=PROFILES,candidates=CANDIDATES,records=list(rows.values()),
                    sources=[dict(id=x['id'],name=x['name']) for x in sources.values()],
                    audit=c.execute('SELECT seq,actor,action,created,info->\'reports\' reports FROM admin_log WHERE area=%s ORDER BY seq DESC LIMIT 30',(AREA,)).fetchall())
    require(cmd.expected==version,409,'Atualize perfis')
    access.check(c,project,actor,'Gerenciar modelo')
    if op=='create':
        spec=Model.model_validate(d)
        source=sources.get(spec.connection)
        require(source and spec.output<=spec.context and spec.profile in PROFILES,422)
        if spec.connection=='local81':
            require(spec.profile=='Embeddings' and spec.embeddings and spec.revision=='1' and
                    spec.policy=='Somente local' and spec.output in (128,256,512),422)
        require(spec.connection=='fake' or source['model']==spec.model,409)
        require(not (source.get('remote') and spec.policy=='Somente local'))
        r=dict(**spec.model_dump(mode='json'),id=str(uuid4()),name=spec.profile+' · '+spec.model,verified=[],status='Informado')
        compatible(r,spec.profile)
    else:
        r=rows.get(d['id'])
        require(r and r['connection'] in sources,404)
        if op=='compare':
            require(d['other'] in rows and d['other']!=d['id'],422)
            reports=[evaluate(r),evaluate(rows[d['other']])]
            log(c,org,actor,AREA,op,dict(reports=reports))
            return reports
        if op=='check':
            compatible(r,d['task'])
            return {'compatível':True}
        require(op=='validate' and set(d)=={'id'})
        local=sources[r['connection']].get('local')
        require(local and local['reviewed'] and local['revision']==r['revision'] and r['profile']=='Análise',409,
                'Exige teste real do perfil e evidência local')
        require(local['server']=='Ollama' and local['context']>=r['context'],409)
        health=local_ai.probe(local,local_ai.diagnostics())
        require(health['status']=='Disponível' and local['memory']<=min(2048,local_ai.diagnostics()['free']),409)
        response=local_ai.local_request(local,'/api/generate',dict(model=r['model'],stream=False,
            prompt='Informe somente o campo ausente entre nome e prazo na ficha nome Lua.',options=dict(num_predict=min(16,r['output']))))
        require(response.get('done') and response['response'].strip().lower().strip('.')=='prazo',409)
        r.update(status='Validado',verified=['Análise'],evidence=digest([r['revision'],'prazo',health]))
    log(c,org,actor,AREA,op,dict(item=r))
    return r
