"""Local library. Immutable snapshots are projected from the scoped audit log."""
from pathlib import Path
from uuid import uuid4
from time import monotonic
from hashlib import sha256
import hmac
from pydantic import BaseModel,Field
from typing import Literal
import access
from catalog import require,digest

AREA='Biblioteca'
TABS=['Ferramentas','Integrações','Regras','Documentos','Capacidades']
CAT='Consultar catálogo'
FORM='Validar formulário'
SCHEMAS={CAT:('prefixo: texto','itens: texto[]','Clientes'),FORM:('nome: texto','válido: booleano','Lua Azul'),
         'Conector local':('nome: texto','válido: booleano','Sol Verde'),
         'Condição':('prioridade: inteiro de 0 a 10','atende: booleano','3'),
         'Referência':('nenhuma','nome: texto','Ficha')}
OPTIONS={TABS[0]:[CAT,FORM],TABS[1]:['Conector local'],TABS[2]:['Condição'],TABS[3]:['Referência'],TABS[4]:['Referência']}
STEPS={'validate':('Rascunho','Validado'),'review':('Validado','Revisado'),'publish':('Revisado','Publicado'),
       'suspend':('Publicado','Suspenso'),'deprecate':('Publicado','Depreciado')}


class Draft(BaseModel,extra='forbid'):
    name:str=Field(pattern=r'^[\w À-ÿ-]{2,70}$')
    tab:str
    adapter:str
    dependency:str=''
    threshold:str=Field(default='1',pattern='^([0-9]|10)$')
    comparison:Literal['igual','mínimo','máximo']='mínimo'


def items(c):
    return {r['info']['item']['id']:r['info']['item'] for r in c.execute(
        "SELECT info FROM admin_log WHERE area=%s AND info ? 'item' ORDER BY seq",(AREA,))}


def available(records,key,existing=False):
    seen=set()
    while key:
        item=records.get(key)
        require(item and key not in seen and (item['status']=='Publicado' or
                (existing and item['status'] in ('Suspenso','Depreciado'))),409,'Vínculo indisponível')
        seen.add(key)
        key=item['dependency']


def secret(org,project,ref):
    require(project in ('Aurora','Boreal') and ref,409,'Referência indisponível')
    key=Path('/run/secrets/library_'+project).read_bytes()
    require(len(key)==32,503,'Cofre indisponível')
    return hmac.digest(key,f'{org}/{ref}'.encode(),'sha256')


def execute(c,org,project,actor,key,value):
    start=monotonic()
    records=items(c)
    available(records,key)
    item=records[key]
    require(isinstance(value,str) and len(value)<=80,422,'Entrada inválida')
    access.check(c,project,actor,item['permission'])
    adapter=item['adapter']
    if adapter==CAT:
        result={'itens':[r['name'] for r in records.values() if r['status']=='Publicado'
                         and r['name'].casefold().startswith(value.casefold())][:20]}
    elif adapter in (FORM,'Conector local'):
        if adapter=='Conector local':
            require(item['destination']=='local:formulario')
            credential=secret(org,project,item['ref'])
            require(len(credential)==32)
        result={'válido':2<=len(value.strip())<=60 and all(x.isalpha() or x==' ' for x in value)}
    elif adapter=='Condição':
        require(value.isascii() and value.isdigit() and 0<=int(value)<=10,422,'Prioridade de 0 a 10')
        n,t=int(value),int(item['threshold'])
        result={'atende':{'mínimo':n>=t,'máximo':n<=t,'igual':n==t}[item['comparison']]}
    else:
        require(adapter=='Referência')
        result={'nome':item['name']}
    require(monotonic()-start<2,504,'Tempo esgotado')
    return result


import telemetry
@telemetry.span("tools")
def manage(c,org,project,actor,cmd,version,log):
    records=items(c)
    op,d=cmd.op,cmd.args
    if op=='list':
        return dict(version=version,options=OPTIONS,records=list(records.values()),
            audit=c.execute("SELECT seq,created,actor,action FROM admin_log WHERE area=%s ORDER BY seq DESC LIMIT 30",(AREA,)).fetchall())
    require(cmd.expected==version,409,'Atualize a biblioteca')
    if op=='run':
        require(set(d)<= {'id','value'},422)
        result=execute(c,org,project,actor,d['id'],d.get('value',''))
        log(c,org,actor,AREA,op,{'id':d['id']})
        return result
    access.check(c,project,actor,'Autorizar ferramenta' if op not in ('review','preview') else 'Ler')
    if op=='draft':
        spec=Draft.model_validate(d)
        require(spec.adapter in OPTIONS[spec.tab] and spec.name.strip(),422)
        available(records,spec.dependency)
        entry,out,example=SCHEMAS[spec.adapter]
        connector=spec.tab==TABS[1]
        item=dict(**spec.model_dump(),id=str(uuid4()),owner=actor,status='Rascunho',version=1,scope=project,
                  risk='Baixo',classification='Interna',limit='80 caracteres, 2 s, 20 itens',example=example,
                  permission='Usar conexão' if connector else 'Executar',input=entry,output=out,
                  destination='local:formulario' if connector else 'interno',ref=None)
    else:
        require(set(d)=={'id'},422)
        item=records.get(d['id'])
        require(item,404,'Item indisponível')
        if op=='preview':
            return {'dependentes':[i['name'] for i in records.values() if i['dependency']==item['id']]}
        if op=='clone':
            item={**Draft.model_validate({k:item[k] for k in Draft.model_fields}).model_dump(),
                  **{k:item[k] for k in ('scope','risk','classification','limit','example','permission','input','output','destination')},
                  'id':str(uuid4()),'owner':actor,'status':'Rascunho','version':item['version']+1,'ref':None}
        elif op=='rotate':
            require(item['tab']==TABS[1] and item['status'] in ('Rascunho','Publicado'),409)
            item['ref']=str(uuid4())
            secret(org,project,item['ref'])
        elif op=='revoke':
            require(item['status']!='Revogado',409)
            item.update(status='Revogado',ref=None)
        else:
            require(op in STEPS,422)
            before,after=STEPS[op]
            require(item['status']==before,409,'Transição indisponível')
            if op in ('validate','publish','review'):
                available(records,item['dependency'])
                require(item['tab']!=TABS[1] or item['ref'],409,'Vincule uma referência')
            if op=='review':
                require(actor!=item['owner'] and access.ROLES[project][actor]=='Engenharia')
                item['reviewer']=actor
            if op=='publish':
                item['digest']=digest({k:v for k,v in item.items() if k not in ('ref','status')})
            item['status']=after
    log(c,org,actor,AREA,op,{'item':item})
    return {'id':item['id']}
