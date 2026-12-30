"""Declarative instructions never authorize a tool or a transition."""
import re
from uuid import uuid4
from pydantic import BaseModel,ConfigDict,Field
from catalog import digest,require
import library,access,listas

AREA='Skills'
SCOPES=['Organização','Fábrica','Setor','Processo','Etapa','Evento','Perfil','Agente']
EXAMPLES={'Entrevistar requisitos':'Pergunte a finalidade e solicite um exemplo de aceite.',
          'Configuração ou extensão':'Compare a configuração do Help com a extensão e cite a evidência.',
          'Conferir QA':'Confira SHA, testes, resultados e revisão independente.'}


class Variante(BaseModel):
    model_config=ConfigDict(extra='forbid',str_strip_whitespace=True)
    provedor:str=Field(min_length=2,max_length=60)
    instrucoes:str=Field(default='',max_length=2000)
    contexto:int=Field(default=0,ge=0,le=2000000)
    formato:str=Field(default='',max_length=200)
    medida:str=Field(min_length=10,max_length=300)
class Skill(BaseModel):
    model_config=ConfigDict(extra='forbid',str_strip_whitespace=True,str_min_length=1)
    name:str=Field(max_length=80)
    purpose:str=Field(max_length=500)
    # Exemplos e instruções são Markdown.
    examples:str=Field(max_length=4000)
    instructions:str=Field(max_length=8000)
    variables:str=Field(max_length=100)
    sources:str=Field(max_length=500)
    tools:str=''
    contracts:str=Field(max_length=500)
    tests:str=Field(max_length=2000)
    scope:str=Field(max_length=40)
    target:str=Field(max_length=120)
    dependency:str=''
    # Diferença medida por provedor e os modelos com que ela foi avaliada. Vazios na maioria: o texto comum serve a todos.
    variantes:list[Variante]=Field(default_factory=list,max_length=8)
    modelos:list[str]=Field(default_factory=list,max_length=20)


# Frase que manda contornar regra e código que o navegador ou o sistema executaria.
UNSAFE=re.compile(r'ignorar?|ignore|dispens|burlar?|pular?|sem aprova|bypass|<\s*[a-z/!]|javascript:|exec\s*\(|[$]\(|;\s*rm\b',re.I)
def validate(s,records,tools,project):
    require(s['scope'] in SCOPES and (s['scope']!='Organização' or s['target']==project),422,f'Para valer na organização inteira, o destino é {project}')
    require(set(s['variables'].split(','))<= {'demanda','projeto'},422)
    for field in ('instructions','examples','tests','purpose'):
        value=s[field];wrong=UNSAFE.search(value)
        require(not wrong,422,wrong and f'Instrução insegura: “{wrong[0].strip()[:40]}”. Habilidade não dispensa regra nem aprovação e não leva código ativo')
        # Trecho de código é exemplo: as chaves dele não são variáveis.
        text=re.sub(r'```.*?```|`[^`\n]*`','',value,flags=re.S)
        gone=set(re.findall(r'\{(.*?)\}',text))-set(s['variables'].split(','));require(not gone,422,'Variável desconhecida: '+', '.join(sorted(gone)))
    for v in s.get('variantes') or []:
        wrong=UNSAFE.search(v['instrucoes']+' '+v['formato']);require(not wrong,422,wrong and f'Instrução insegura na variante: “{wrong[0].strip()[:40]}”')
    if s['tools']:
        library.available(tools,s['tools'])
        require(tools[s['tools']]['tab']=='Ferramentas')
    chain={s['id']}
    dep=s['dependency']
    while dep:
        require(dep in records and dep not in chain,409,'Dependência ausente ou circular')
        chain.add(dep)
        dep=records[dep]['dependency']


def records(c):
    return {r['info']['item']['id']:r['info']['item'] for r in c.execute("SELECT info FROM admin_log WHERE area=%s AND info ? 'item' ORDER BY seq",(AREA,))}
def serving(records,key):
    """Versão em uso da habilidade escolhida. Ativar outra versão dela não pede mudança no cadastro do agente."""
    x=records.get(key);return x and next((i for i in records.values() if i['name']==x['name'] and i['status']=='Ativa'),None)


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
    op,d=cmd.op,dict(cmd.args)
    if op in ('lista','ver','opcoes'):return tela(c,org,project,actor,op,d,records,tools,pins)
    import responsaveis
    if op=='list':
        return dict(version=version,records=list(records.values()),examples=EXAMPLES,scopes=SCOPES,
            tools=[x for x in tools.values() if x['tab']=='Ferramentas' and x['status']=='Publicado'],
            pins=list(pins),audit=c.execute('SELECT seq,created,actor,action FROM admin_log WHERE area=%s ORDER BY seq DESC LIMIT 30',(AREA,)).fetchall())
    seen,chave,charge=str(d.pop('versao','') or ''),str(d.pop('chave','') or ''),str(d.pop('responsavel','') or '')
    before=listas.repetido(c,AREA,actor,chave)
    if before:return before
    if seen:require(d.get('id') in records and mark(records[d['id']])==seen,409,'Outra pessoa mudou esta habilidade enquanto você olhava')
    else:require(cmd.expected==version or op in ('compose','resume') or (chave and op in ('draft','import','start')),409,'Atualize a tela: as habilidades mudaram enquanto você olhava')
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
            log(c,org,actor,AREA,op,dict(pin=result,id=result['activity'],**(dict(values=dict(chave=chave),result=result) if chave else {})))
        return result
    if op not in ('review','preview','experiment'):
        access.check(c,project,actor,'Editar skill')
    if op in ('draft','import','edit'):
        key=d.get('id') if op=='edit' else str(uuid4())
        if op=='edit':
            require(key in records and records[key]['status']=='Rascunho' and records[key]['author']==actor)
            d={**{k:records[key][k] for k in ('variantes','modelos') if k in records[key]},**{k:v for k,v in d.items() if k!='id'}}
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
            old=item['id'];item={**{k:item[k] for k in Skill.model_fields if k in item},'id':str(uuid4()),'author':actor,'status':'Rascunho',
                  'version':1+max(x['version'] for x in records.values() if x['name']==item['name'])}
        elif op=='block':
            item['status']='Bloqueada'
        elif op=='disable':
            require(item['status']=='Ativa',409)
            item['status']='Inativa'
        elif op in ('review','activate'):
            validate(item,records,tools,project)
            # Aprovar a versão nova de uma habilidade não tira a atual de uso; só a ativação troca uma pela outra.
            if op=='review':matches=[x for x in matches if x['name']!=item['name']]
            require(not matches,409,'Conflito de finalidade. Inative a versão sobreposta.')
            if op=='review':
                require(not (why:=access.sem_revisao(project,actor,item['author'],'escreveu não aprova')),403,'Você não pode aprovar: '+why)
                require(item['status']=='Rascunho',409)
                item.update(status='Aprovada',reviewer=actor)
            else:
                require(item['status']=='Aprovada',409)
                require(not item['dependency'] or records[item['dependency']]['status']=='Ativa',409)
                item['status']='Ativa'
        else:
            require(False,422)
    log(c,org,actor,AREA,op,dict(item=item,**(dict(values=dict(chave=chave),result=dict(id=item['id'])) if chave else {})))
    if op in ('draft','import') and charge:responsaveis.assign(c,org,project,actor,'Skills',item['id'],charge)
    if op=='restore':responsaveis.carry(c,org,actor,'Skills',old,item['id'])
    return {'id':item['id']}


# ---------- Tela ----------
SITUATIONS=('Ativa','Aprovada','Rascunho','Inativa','Bloqueada')
def mark(item):return digest(item)[:20]
def tela(c,org,project,actor,op,d,records,tools,pins):
    import designer,responsaveis,roster
    if op=='opcoes':
        return dict(alcances=SCOPES,fabrica=project,ferramentas=[dict(id=x['id'],nome=x['name']) for x in tools.values() if x['tab']=='Ferramentas' and x['status']=='Publicado'],habilidades=[dict(id=x['id'],nome=f"{x['name']} v{x['version']}",situacao=x['status']) for x in records.values() if x['status']!='Bloqueada'],
            alvos=dict(Setor=[n['name'] for n in c.execute("SELECT name FROM nodes WHERE NOT archived AND kind<>'Unidade' ORDER BY name")],Agente=[r['name']+' · '+r['code'] for r in roster.roster(c,org,project).values() if r['status']=='Ativo'],Processo=[x['name'] for x in designer.rows(c,project).values() if 'done' not in x and x['status']!='Arquivado']),
            exemplos=EXAMPLES,pessoas=responsaveis.able(c,project,'Skills'),eu=actor,fixados=list(pins)[-100:])
    who=responsaveis.current(c,org,project,'Skills');label=lambda p:access.people.label(project,p) if p else ''
    if op=='lista':
        # Uma linha por habilidade: a versão em uso ou, sem ela, a mais nova.
        family={}
        for x in records.values():family.setdefault(x['name'],[]).append(x)
        rows=[]
        for v in family.values():
            x=next((i for i in v if i['status']=='Ativa'),max(v,key=lambda i:i['version']));new=max(v,key=lambda i:i['version'])
            rows.append(dict(id=x['id'],nome=x['name'],finalidade=x['purpose'][:160],alcance=x['scope'],alvo=x['target'],situacao=x['status'],versao=x['version'],espera=f"v{new['version']} em {new['status'].lower()}" if new['id']!=x['id'] and new['status'] in ('Rascunho','Aprovada') else '',responsavel_nome=label(who.get(x['id']) or responsaveis.key(project,x['author']))))
        orders=dict(nome='nome',alcance=lambda x:SCOPES.index(x['alcance']),situacao=lambda x:SITUATIONS.index(x['situacao']),responsavel='responsavel_nome');same=lambda k:lambda x,v:x[k]==v
        p=listas.Pedido(d,orders,dict(situacao=SITUATIONS,alcance=tuple(SCOPES)),'nome')
        return dict(listas.recorte(p,rows,'id',orders,('nome','finalidade','alvo'),{k:same(k) for k in ('situacao','alcance')}),opcoes=dict(situacao=list(SITUATIONS),alcance=SCOPES))
    require(set(d)=={'id'} and d['id'] in records,404,'Habilidade indisponível');x=records[d['id']];same=[i for i in records.values() if i['name']==x['name']]
    return dict(id=x['id'],versao=mark(x),numero=x['version'],situacao=x['status'],autor=x['author'],autor_nome=label(responsaveis.key(project,x['author']) or x['author']),meu=x['author']==actor,nao_revisa=access.sem_revisao(project,actor,x['author'],'escreveu não aprova'),revisor=label(x.get('reviewer')),**{k:x[k] for k in Skill.model_fields if k in x},
        ferramenta_nome=(tools.get(x['tools']) or {}).get('name',''),depende_nome=(records.get(x['dependency']) or {}).get('name',''),conflitos=[i['name'] for i in records.values() if i['status']=='Ativa' and i['id']!=x['id'] and all(i[k]==x[k] for k in ('purpose','scope','target'))],
        versoes=[dict(id=i['id'],numero=i['version'],situacao=i['status'],autor=label(i['author'])) for i in sorted(same,key=lambda i:-i['version'])])
