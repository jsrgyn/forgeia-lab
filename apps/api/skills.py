"""Declarative instructions never authorize a tool or a transition."""
import re
from uuid import uuid4
from pydantic import BaseModel,ConfigDict,Field
from catalog import require
import library,access

AREA='Skills'
SCOPES=['Organização','Fábrica','Setor','Processo','Etapa','Evento','Perfil','Agente']
EXAMPLES={'Entrevistar requisitos':'Pergunte a finalidade e solicite um exemplo de aceite.',
          'Configuração ou extensão':'Compare a configuração do Help com a extensão e cite a evidência.',
          'Conferir QA':'Confira SHA, testes, resultados e revisão independente.'}


class Skill(BaseModel):
    model_config=ConfigDict(extra='forbid',str_strip_whitespace=True,str_min_length=1,str_max_length=500)
    name:str
    purpose:str
    examples:str
    instructions:str
    variables:str
    sources:str
    tools:str=''
    contracts:str
    tests:str
    scope:str
    target:str
    dependency:str=''


def validate(s,records,tools,project):
    require(s['scope'] in SCOPES and (s['scope']!='Organização' or s['target']==project),422,f'Para valer na organização inteira, o destino é {project}')
    require(set(s['variables'].split(','))<= {'demanda','projeto'},422)
    for value in (s['instructions'],s['examples'],s['tests'],s['purpose']):
        require(not re.search(r'ignorar?|ignore|dispens|burlar?|pular?|sem aprova|bypass|<|>|[;`$]|javascript:|exec\s*\(',value,re.I),422,'Instrução insegura')
        require(set(re.findall(r'\{(.*?)\}',value))<=set(s['variables'].split(',')),422)
    if s['tools']:
        library.available(tools,s['tools'])
        require(tools[s['tools']]['tab']=='Ferramentas')
    chain={s['id']}
    dep=s['dependency']
    while dep:
        require(dep in records and dep not in chain,409,'Dependência ausente ou circular')
        chain.add(dep)
        dep=records[dep]['dependency']


def compose(records,context):
    require(set(context)<=set(SCOPES),422)
    chosen={}
    trace=[]
    for s in sorted(records.values(),key=lambda x:SCOPES.index(x['scope'])):
        if s['status']=='Ativa' and context.get(s['scope'])==s['target']:
            old=chosen.get(s['purpose'])
            chosen[s['purpose']]=s
            trace.append(dict(origem=s['scope'],alvo=s['target'],versão=s['version'],nome=s['name'],
                              substitui=old and old['name']))
    return dict(ordem=SCOPES,origens=trace,final=list(chosen.values()))


def manage(c,org,project,actor,cmd,version,log):
    records={}
    pins={}
    for row in c.execute('SELECT info FROM admin_log WHERE area=%s ORDER BY seq',(AREA,)):
        info=row['info']
        if 'pin' in info:
            pins[info['id']]=info['pin']
        if 'item' in info:
            item=info['item']
            records[item['id']]=item
    tools=library.items(c)
    op,d=cmd.op,cmd.args
    if op=='list':
        return dict(version=version,records=list(records.values()),examples=EXAMPLES,scopes=SCOPES,
            tools=[x for x in tools.values() if x['tab']=='Ferramentas' and x['status']=='Publicado'],
            pins=list(pins),audit=c.execute('SELECT seq,created,actor,action FROM admin_log WHERE area=%s ORDER BY seq DESC LIMIT 30',(AREA,)).fetchall())
    require(cmd.expected==version,409,'Atualize as skills')
    if op in ('compose','start','resume'):
        access.check(c,project,actor,'Executar')
        if op=='resume':
            require(d['id'] in pins,404)
            result=pins[d['id']]
        else:
            result=compose(records,{**d,'Organização':project})
        for item in result['final']:
            key=item['id']
            while key:
                current=records[key]
                require(current['status']=='Ativa' or (op=='resume' and current['status']=='Inativa'),
                        409,'Dependência inativa ou bloqueio de segurança')
                if current['tools']:
                    library.available(tools,current['tools'],op=='resume')
                key=current['dependency']
        if op=='start':
            require(result['final'],409,'Sem instruções')
            result['activity']=str(uuid4())
            log(c,org,actor,AREA,op,dict(pin=result,id=result['activity']))
        return result
    if op not in ('review','preview','experiment'):
        access.check(c,project,actor,'Editar skill')
    if op in ('draft','import','edit'):
        key=d.get('id') if op=='edit' else str(uuid4())
        if op=='edit':
            require(key in records and records[key]['status']=='Rascunho' and records[key]['author']==actor)
            d={k:v for k,v in d.items() if k!='id'}
        spec=Skill.model_validate_json(d['json']) if op=='import' else Skill.model_validate(d)
        item=dict(**spec.model_dump(),id=key,status='Rascunho',author=actor,
                  version=1+max((x['version'] for x in records.values() if x['name']==spec.name and x['id']!=key),default=0))
        validate(item,records,tools,project)
    else:
        item=records.get(d['id'])
        require(item,404)
        matches=[x for x in records.values() if x['status']=='Ativa' and
                 all(x[k]==item[k] for k in ('purpose','scope','target')) and x['id']!=item['id']]
        if op=='preview':
            other=records.get(d.get('other'),{})
            return dict(conflitos=[x['name'] for x in matches],diferenças={k:[other.get(k),item[k]] for k in Skill.model_fields if other.get(k)!=item[k]})
        if op=='experiment':
            validate(item,records,tools,project)
            return dict(sugestão=item['instructions'].replace('{projeto}',project).replace('{demanda}','D01'),teste=item['tests'])
        if op=='restore':
            require(item['status'] in ('Inativa','Ativa'))
            item={**{k:item[k] for k in Skill.model_fields},'id':str(uuid4()),'author':actor,'status':'Rascunho',
                  'version':1+max(x['version'] for x in records.values() if x['name']==item['name'])}
        elif op=='block':
            item['status']='Bloqueada'
        elif op=='disable':
            require(item['status']=='Ativa',409)
            item['status']='Inativa'
        elif op in ('review','activate'):
            validate(item,records,tools,project)
            require(not matches,409,'Conflito de finalidade. Inative a versão sobreposta.')
            if op=='review':
                require(access.jobs(project)[actor]=='Engenharia' and actor!=item['author'])
                require(item['status']=='Rascunho',409)
                item.update(status='Aprovada',reviewer=actor)
            else:
                require(item['status']=='Aprovada',409)
                require(not item['dependency'] or records[item['dependency']]['status']=='Ativa',409)
                item['status']='Ativa'
        else:
            require(False,422)
    log(c,org,actor,AREA,op,dict(item=item))
    return {'id':item['id']}
