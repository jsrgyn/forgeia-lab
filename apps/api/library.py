"""Local library. Immutable snapshots are projected from the scoped audit log."""
from pathlib import Path
from uuid import uuid4
from time import monotonic
from hashlib import sha256
import hmac
from pydantic import BaseModel,Field
from typing import Literal
import access,listas
from catalog import require,digest

AREA='Biblioteca'
TABS=['Ferramentas','Integrações','Regras','Documentos','Capacidades']
CAT='Consultar catálogo'
WEB136,APP136='Verificar projeto React','Verificar projeto React Native'
FORM='Validar formulário'
SCHEMAS={CAT:('prefixo: texto','itens: texto[]','Clientes'),FORM:('nome: texto','válido: booleano','Lua Azul'),
         WEB136:('nenhuma','disponível: booleano',''),APP136:('nenhuma','disponível: booleano',''),
         'Conector local':('nome: texto','válido: booleano','Sol Verde'),
         'Condição':('prioridade: inteiro de 0 a 10','atende: booleano','3'),
         'Referência':('nenhuma','nome: texto','Ficha')}
OPTIONS={TABS[0]:[CAT,FORM,WEB136,APP136],TABS[1]:['Conector local'],TABS[2]:['Condição'],TABS[3]:['Referência'],TABS[4]:['Referência']}
# O que a peça faz com o que está fora dela. É da peça, não de quem cadastra.
EFFECTS={'Conector local':'Envia para fora'}
SOBRE={CAT:'Procura itens publicados pelo começo do nome.',FORM:'Confere se um nome está escrito do jeito aceito.',WEB136:'Confere código, testes, pacote e tela de um projeto React, sem rede.',APP136:'Confere o código de um aplicativo React Native, sem rede.','Conector local':'Manda o valor ao sistema ligado e devolve se ele foi aceito.','Condição':'Diz se uma prioridade passa pela regra.','Referência':'Aponta para algo guardado em outro lugar.'}
STEPS={'validate':('Rascunho','Validado'),'review':('Validado','Revisado'),'publish':('Revisado','Publicado'),
       'suspend':('Publicado','Suspenso'),'deprecate':('Publicado','Depreciado')}


class Draft(BaseModel,extra='forbid'):
    name:str=Field(pattern=r'^[\w À-ÿ-]{2,70}$')
    tab:str
    adapter:str
    dependency:str=''
    threshold:str=Field(default='1',pattern='^([0-9]|10)$')
    comparison:Literal['igual','mínimo','máximo']='mínimo'
    about:str=Field(default='',max_length=300)
    # Funções de agente que podem usar. Vazio: todas.
    functions:list[str]=Field(default_factory=list,max_length=20)


def items(c):
    return {r['info']['item']['id']:dict(dict(about='',functions=[]),**r['info']['item']) for r in c.execute(
        "SELECT info FROM admin_log WHERE area=%s AND info ? 'item' ORDER BY seq",(AREA,))}


def tools(c):
    """As ferramentas que um agente pode receber: as da Biblioteca e as do registro único."""
    import ferramentas
    return {**ferramentas.do_cadastro(c),**items(c)}


def available(records,key,existing=False):
    seen=set()
    while key:
        item=records.get(key)
        require(item and key not in seen and (item['status']=='Publicado' or
                (existing and item['status'] in ('Suspenso','Depreciado'))),409,'Vínculo indisponível')
        seen.add(key)
        key=item['dependency']


def serves(records,key,function):
    """Ferramenta em uso e aberta à função do agente."""
    available(records,key);item=records[key]
    require(not item['functions'] or function in item['functions'],409,f"A ferramenta {item['name']} não é liberada para a função {function}")


def secret(org,project,ref):
    require(ref,409,'Referência indisponível')
    return hmac.digest(access.people.vault_key(project,org),f'{org}/{ref}'.encode(),'sha256')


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
    elif adapter in (WEB136,APP136):
        import os,tech67
        result={'disponível':os.path.exists(tech67.SOCKET),'uso':'A verificação roda quando uma revisão é enviada em Integração e entrega'}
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
    import responsaveis
    records=items(c)
    op,d=cmd.op,dict(cmd.args)
    if op in ('lista','ver','opcoes'):return tela(c,org,project,actor,op,d,records)
    if op=='list':
        return dict(version=version,options=OPTIONS,records=list(records.values()),
            audit=c.execute("SELECT seq,created,actor,action FROM admin_log WHERE area=%s ORDER BY seq DESC LIMIT 30",(AREA,)).fetchall())
    seen,chave,charge=str(d.pop('versao','') or ''),str(d.pop('chave','') or ''),str(d.pop('responsavel','') or '')
    before=listas.repetido(c,AREA,actor,chave)
    if before:return before
    if seen:require(d.get('id') in records and mark(records[d['id']])==seen,409,'Outra pessoa mudou este item enquanto você olhava')
    else:require(cmd.expected==version or (chave and op=='draft'),409,'Atualize a biblioteca')
    if op=='run':
        require(set(d)<= {'id','value'},422)
        result=execute(c,org,project,actor,d['id'],d.get('value',''))
        log(c,org,actor,AREA,op,{'id':d['id']})
        return result
    access.check(c,project,actor,'Autorizar ferramenta' if op not in ('review','preview') else 'Ler')
    if op=='draft':
        spec=Draft.model_validate(d)
        from agents import SPECIALTIES
        require(spec.tab in OPTIONS and spec.adapter in OPTIONS[spec.tab] and spec.name.strip() and set(spec.functions)<=set(SPECIALTIES),422)
        available(records,spec.dependency)
        entry,out,example=SCHEMAS[spec.adapter]
        connector=spec.tab==TABS[1]
        item=dict(**spec.model_dump(),id=str(uuid4()),owner=actor,status='Rascunho',version=1,scope=project,
                  risk='Médio' if connector else 'Baixo',classification='Interna',limit='80 caracteres, 2 s, 20 itens',example=example,
                  permission='Usar conexão' if connector else 'Executar',input=entry,output=out,
                  destination='local:formulario' if connector else 'interno',ref=None)
    else:
        require(set(d)=={'id'},422)
        item=records.get(d['id'])
        require(item,404,'Item indisponível')
        if op=='preview':
            return {'dependentes':[i['name'] for i in records.values() if i['dependency']==item['id']]}
        if op=='clone':
            old=item['id'];item={**Draft.model_validate({k:item[k] for k in Draft.model_fields}).model_dump(),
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
                require(not (why:=access.sem_revisao(project,actor,item['owner'],'cadastrou não revisa')),403,'Você não pode revisar: '+why)
                item['reviewer']=actor
            if op=='publish':
                item['digest']=digest({k:v for k,v in item.items() if k not in ('ref','status')})
            item['status']=after
    log(c,org,actor,AREA,op,{'item':item,**(dict(values=dict(chave=chave),result=dict(id=item['id'])) if chave else {})})
    if op=='draft' and charge:responsaveis.assign(c,org,project,actor,'Ferramentas',item['id'],charge)
    if op=='clone':responsaveis.carry(c,org,actor,'Ferramentas',old,item['id'])
    return {'id':item['id']}


# ---------- Tela ----------
SITUATIONS=('Rascunho','Validado','Revisado','Publicado','Suspenso','Depreciado','Revogado')
def mark(item):return digest(item)[:20]
def effect(item):return item.get('efeito') or EFFECTS.get(item['adapter'],'Lê')
def tela(c,org,project,actor,op,d,records):
    import responsaveis,roster
    from agents import SPECIALTIES
    if op=='opcoes':
        return dict(tipos=TABS,pecas={t:[dict(id=a,nome=a,sobre=SOBRE[a],efeito=EFFECTS.get(a,'Lê')) for a in v] for t,v in OPTIONS.items()},funcoes=list(SPECIALTIES),
            publicados=[dict(id=x['id'],nome=x['name']+' v'+str(x['version'])) for x in records.values() if x['status']=='Publicado'],pessoas=responsaveis.able(c,project,'Ferramentas'),eu=actor)
    who=responsaveis.current(c,org,project,'Ferramentas');label=lambda p:access.people.label(project,p) if p else ''
    if op=='lista':
        rows=[dict(id=x['id'],nome=x['name'],versao=x['version'],tipo=x['tab'],peca=x['adapter'],efeito=effect(x),risco=x['risk'],situacao=x['status'],responsavel_nome=label(who.get(x['id']) or responsaveis.key(project,x['owner'])),usa=', '.join(x['functions']) or 'Todos os agentes') for x in records.values()]
        orders=dict(nome='nome',tipo='tipo',efeito='efeito',risco='risco',situacao=lambda x:SITUATIONS.index(x['situacao']));same=lambda k:lambda x,v:x[k]==v
        p=listas.Pedido(d,orders,dict(tipo=tuple(TABS),situacao=SITUATIONS,efeito=('Lê','Grava','Envia para fora')),'nome')
        return dict(listas.recorte(p,rows,'id',orders,('nome','peca'),{k:same(k) for k in ('tipo','situacao','efeito')}),opcoes=dict(tipo=TABS,situacao=list(SITUATIONS),efeito=['Lê','Envia para fora']))
    require(set(d)=={'id'} and d['id'] in records,404,'Item indisponível');x=records[d['id']]
    return dict(id=x['id'],versao=mark(x),nome=x['name'],numero=x['version'],tipo=x['tab'],peca=x['adapter'],sobre=x['about'] or SOBRE.get(x['adapter'],''),efeito=effect(x),risco=x['risk'],situacao=x['status'],exige=x['permission'],recebe=x['input'],entrega=x['output'],exemplo=x['example'],limite=x['limit'],classe=x['classification'],
        destino=x['destination'],funcoes=x['functions'],credencial=bool(x['ref']),referencia=x['ref'],impressao=x.get('digest'),regra=f"{x['comparison']} {x['threshold']}" if x['tab']=='Regras' else '',depende=(records.get(x['dependency']) or {}).get('name',''),dependentes=[dict(id=i['id'],nome=i['name']) for i in records.values() if i['dependency']==x['id']],
        agentes=[dict(id=r['id'],nome=r['label']) for r in roster.roster(c,org,project).values() if x['id'] in r['tools']],revisor=label(x.get('reviewer')),meu=x['owner']==actor,nao_revisa=access.sem_revisao(project,actor,x['owner'],'cadastrou não revisa'))
