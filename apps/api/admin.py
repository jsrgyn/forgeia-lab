from datetime import date
from fastapi import Request, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from psycopg import IntegrityError
from psycopg.errors import ReadOnlySqlTransaction
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb
from catalog import router, identity, require, connect
from backlog import context
import ambiente, arquivos, ausencias, listas, vistas, structure, access, catalog, matriz, library, skills, roster, connections, local_ai, model_profiles, routing, memories, designer, durable, delegation, code_agent, software, office, units


class Operation(BaseModel,extra="forbid"):
    area:str="Estrutura"
    op:str="list"
    args:dict={}
    expected:int=0


class StructureInput(BaseModel):
    model_config=ConfigDict(extra="forbid",str_strip_whitespace=True,str_max_length=150)
    id:str=""
    kind:str=""
    name:str=""
    parent:str=""
    owner:str=""
    target:str=""
    scope:str=""
    duty:str=""
    since:date|None=None
    until:date|None=None
    versao:str=""
    chave:str=""
    # Ficha do lugar. Sem valor quer dizer que a tela não mandou o campo, e ele fica como está.
    about:str|None=Field(None,max_length=500)
    place:str|None=None
    substitute:str|None=None
    hours:dict|None=None
    orchestrator:str|None=None


def log(c,org,actor,area,action,info):
    c.execute("INSERT INTO admin_log(org,actor,area,action,info) VALUES(%s,%s,%s,%s,%s)",
              (org,actor,area,action,Jsonb(info)))
    # O que um módulo gera entra no registro único de arquivos, apontado para esta linha.
    if area in arquivos.PRODUTORES:arquivos.do_diario(c,org,actor,area,info)


def manage(c,project,person,command,session_key=None):
    """Porta dos módulos: perfil e alcance pela matriz única, antes de qualquer código do módulo."""
    require(access.extras(project),404,"Recursos desativados")
    resource=matriz.resource(command.area)
    if not access.ACTIVE or command.op=='modules' or (command.op=='theme' and command.area=='Kit de Design') or not resource:return run(c,project,person,command,session_key)
    context(c,project,person);outer=matriz.current() and c.execute("""SELECT current_setting('lab.reach',true) a,current_setting('lab.reach_nodes',true) b,current_setting('lab.reach_agents',true) d,current_setting('lab.reach_areas',true) e""").fetchone()
    with matriz.using(resource):
        mine=access.gate(c,project,person,resource,not reading(command.area,command.op),command.op.startswith(('export','download')))
        result=run(c,project,person,command,session_key)
        if command.op in ('list','lista','ver','arvore','ausencias') and isinstance(result,dict):
            writes=sorted(mine&set(matriz.WRITES.get(command.area,matriz.WRITE)))
            if result.get('view') and not writes:result=bare(result,command.area)
            # Botões da tela saem daqui: a mesma conta que recusaria a chamada direta.
            if not outer:result['permissao']=dict(gravar=bool(writes),acoes=sorted(mine),leituras=reads(command.area))
        # Módulo que consulta outro: ao voltar, vale de novo o alcance de quem chamou.
        if outer:c.execute("SELECT set_config('lab.reach',%s,true),set_config('lab.reach_nodes',%s,true),set_config('lab.reach_agents',%s,true),set_config('lab.reach_areas',%s,true)",tuple(v or '' for v in outer.values()))
    return result


def bare(view,area):
    """Tela descrita pelo servidor, sem os botões e formulários que gravam."""
    def keep(v):return not (isinstance(v,dict) and 'op' in v and 'title' in v and not reading(area,v['op']))
    def walk(v):
        if isinstance(v,list):return [walk(x) for x in v if keep(x)]
        return {k:walk(x) for k,x in v.items()} if isinstance(v,dict) else v
    return walk(view)


# Áreas em que cada pessoa vê só o que ela mesma fez.
OWN=('Notificações','Suporte e logs')
def history(c,project,person,role,area,args):
    """Histórico de qualquer módulo, por cursor. Só quem fez, o quê e quando; o conteúdo fica na ficha."""
    require(set(args)<={'antes','tamanho','registro'},422,'Verifique os campos da consulta')
    if access.ACTIVE:
        require(area in matriz.AREA,404,'Este registro não tem histórico próprio')
        need={r:access.effective(c,access.row(c,project,person),resource=r) for r in {matriz.AREA.get(area,'estrutura'),'acesso'}}
        gone=matriz.lacks(area,need,role);require(not gone,403,f'{area} pede {gone}')
    where,values='area=%s',[area]
    if area in OWN:where+=' AND actor=%s';values.append(person)
    if args.get('registro'):
        where+=" AND %s IN (info->>'id',info->'item'->>'id',info->'entry'->>'id',info->'result'->>'id',info->'values'->>'id',info->>'alias')";values.append(str(args['registro'])[:120])
    import people
    out=listas.diario(c,{k:v for k,v in args.items() if k!='registro'},where,values)
    for r in out['itens']:r['quem']=people.label(project,r['actor'])
    return out


def reads(area):
    import evo
    return [*[o for a,o in CONSULTS if a==area],*(getattr(__import__(evo.MODULES[area]),'READS',()) if area in evo.MODULES else ())]


# Módulos que somam a história inteira a cada abertura: entram na fila das leituras pesadas.
HISTORIA=('Custos e orçamento','Métricas e capacidade','Relatórios e painéis','Observabilidade de IA')
def reading(area,op):
    """Só o que não grava nada. Consulta declarada pelo módulo conta como leitura."""
    import evo
    if op in ('list','theme','lista','ver','opcoes','historico') or (area,op) in CONSULTS:return True
    return area in evo.MODULES and op in getattr(__import__(evo.MODULES[area]),'READS',())


# Consultas dos módulos que não têm lista própria de leituras.
CONSULTS={(area,op) for area,ops in {'Pessoas e agentes':'organograma acesso profissoes instrucao','Configuração por escopo':'visao setor','Estrutura':'preview arvore ausencias alcance','Nova unidade':'preview','Biblioteca':'preview','Biblioteca editorial':'comments compare find fragments open','Biblioteca de arquivos':'inspect openapi',
    'Conhecimento · RAG':'search conteudo','Conhecimento e RAG':'mostrar','Memórias':'search','Skills':'preview','Documentos locais':'inspect template','Personas e kits':'compare simulate','Personalidades e especializações':'card','Portabilidade':'preview',
    'IA · Conexões':'modelos','Suporte e logs':'query','Analistas e BI':'report','Áudio local':'contracts','Estúdio de imagem':'contracts preview','E-mail':'preview','Vídeo local':'preview','Revisão de texto':'guide','Kit de Design':'files guide tokens',
    'Kit de Marketing':'files','Kit de Social & Conteúdo':'files','Kit de Vendas':'files','Kit de Finanças':'files','Kit Jurídico':'files','Kit de Operações':'report'}.items() for op in ops.split()}


def run(c,project,person,command,session_key=None):
    role=context(c,project,person)
    org=c.execute("SELECT org_id FROM lab_orgs").fetchone()['org_id']
    access.lock(c,org)
    op=command.op
    area=command.area
    people=list(access.jobs(project))
    editable=role=='Produto'
    version=access.version(c)
    import ambiente,evo,gov116
    if op=='modules':
        require(area=='Estrutura' and access.ACTIVE)
        return dict(modules=ambiente.modules())
    # Etapa 116: única passagem de toda operação administrativa; durante uma parada, só consulta e contenção.
    gov116.gate(c,project,person,area,op)
    state=ambiente.describe(area)
    if not state['open'] and area in ambiente.MODULES:
        # A leitura do tema do portal continua: quem não escolheu tema recebe vazio.
        require(op in ('list','theme'),409,ambiente.closed(area))
        if op=='list':return dict(version=version,audit=[],unavailable=dict(reason=state['reason'],needs=state['needs']))
    ambiente.screen(area,op,command.args)
    # Mapa de dependências: a recusa daqui tem a mesma frase que a tela mostra antes de abrir o formulário.
    if access.ACTIVE:
        import dependencias
        dependencias.porta(c,project,area,op,command.args)
    if op=='historico':return history(c,project,person,role,area,command.args)
    if area in evo.MODULES:return evo.manage(c,org,project,person,command,version,log)
    import escopos
    if area==escopos.AREA:return escopos.manage(c,org,project,person,command,version,log)
    import google83
    if area==google83.AREA:return google83.manage(c,org,project,person,command,version,log)
    import library83
    if area==library83.AREA:return library83.manage(c,org,project,person,command,version,log)
    import profiles83
    if area==profiles83.AREA:return profiles83.manage(c,org,project,person,command,version,log)
    import bindings82
    if area==bindings82.AREA:return bindings82.manage(c,org,project,person,command,version,log,session_key)
    import rag81
    if area==rag81.AREA:return rag81.manage(c,org,project,person,command,version,log)
    import interop78
    if area==interop78.AREA:
        return interop78.manage(c,org,project,person,command,version,log)
    import ceo77
    if area==ceo77.AREA:
        return ceo77.manage(c,org,project,person,command,version,log)
    import legal76
    if area==legal76.AREA:
        return legal76.manage(c,org,project,person,command,version,log)
    import ops75
    if area==ops75.AREA:
        return ops75.manage(c,org,project,person,command,version,log)
    import finance74
    if area==finance74.AREA:
        return finance74.manage(c,org,project,person,command,version,log)
    import data73
    if area==data73.AREA:
        return data73.manage(c,org,project,person,command,version,log)
    import sales72
    if area==sales72.AREA:
        return sales72.manage(c,org,project,person,command,version,log)
    import social71
    if area==social71.AREA:
        return social71.manage(c,org,project,person,command,version,log)
    import marketing70
    if area==marketing70.AREA:
        return marketing70.manage(c,org,project,person,command,version,log)
    import design69
    if area==design69.AREA:
        return design69.manage(c,org,project,person,command,version,log)
    import devkit68
    if area==devkit68.AREA:
        return devkit68.manage(c,org,project,person,command,version,log)
    import tech67
    if area==tech67.AREA:
        return tech67.manage(c,org,project,person,command,version,log)
    import documents66
    if area==documents66.AREA:
        return documents66.manage(c,org,project,person,command,version,log)
    import audio65
    if area==audio65.AREA:
        return audio65.manage(c,org,project,person,command,version,log)
    import video64
    if area==video64.AREA:
        return video64.manage(c,org,project,person,command,version,log)
    import image63
    if area==image63.AREA:
        return image63.manage(c,org,project,person,command,version,log)
    import text62
    if area==text62.AREA:
        return text62.manage(c,org,project,person,command,version,log)
    import gateway61
    if area==gateway61.AREA:
        return gateway61.manage(c,org,project,person,command,version,log)
    import central60
    if area==central60.AREA:
        return central60.manage(c,org,project,person,command,version,log)
    import api59
    if area==api59.AREA:
        return api59.manage(c,org,project,person,command,version,log)
    import orch58
    if area==orch58.AREA:
        return orch58.manage(c,org,project,person,command,version,log)
    import kits57
    if area==kits57.AREA:
        return kits57.manage(c,org,project,person,command,version,log)
    import runtimes53
    if area==runtimes53.AREA:
        return runtimes53.manage(c,org,project,person,command,version,log)
    import bi52
    if area==bi52.AREA:
        return bi52.manage(c,org,project,person,command,version,log)
    import support51
    if area==support51.AREA:
        return support51.manage(c,org,project,person,command,version,log)
    import qa50
    if area==qa50.AREA:
        return qa50.manage(c,org,project,person,command,version,log)
    import design49
    if area==design49.AREA:
        return design49.manage(c,org,project,person,command,version,log)
    import databases48
    if area==databases48.AREA:
        return databases48.manage(c,org,project,person,command,version,log)
    import editor47
    if area==editor47.AREA:
        return editor47.manage(c,org,project,person,command,version,log)
    import adapters46
    if area==adapters46.AREA:
        return adapters46.manage(c,org,project,person,command,version,log)
    import notify45
    if area==notify45.AREA:
        return notify45.manage(c,org,project,person,command,version,log)
    import mail44
    if area==mail44.AREA:
        return mail44.manage(c,org,project,person,command,version,log)
    import inbox42
    if area==inbox42.AREA:
        return inbox42.manage(c,org,project,person,command,version,log)
    import webhooks41
    if area==webhooks41.AREA:
        return webhooks41.manage(c,org,project,person,command,version,log)
    import service40
    if area==service40.AREA:
        return service40.clients(c,org,project,person,command,version,log)
    import connectors
    if area==connectors.AREA:
        return connectors.manage(c,org,project,person,command,version,log)
    if area=='Recuperação':
        from pathlib import Path
        import json
        require(role=='Operações' and op=='list')
        access.check(c,project,person,'Aprovar entrega')
        path=Path('/srv/recovery/status.json')
        report=json.loads(path.read_text()) if path.is_file() else {}
        return dict(version=version,audit=[],status={k:report[k] for k in
            ('state','time','environment','seconds','snapshotAge','dispatch','category') if k in report})
    import portable
    if area==portable.AREA:
        return portable.manage(c,org,project,person,command,version,log,session_key)
    if area==units.AREA and access.ACTIVE:
        return units.manage(c,org,project,person,command,version,log)
    if area==office.AREA and access.ACTIVE:
        return office.manage(c,org,project,person,command,version,log)
    if area==software.AREA and access.ACTIVE:
        return software.manage(c,org,project,person,command,version,log)
    if area==code_agent.AREA and access.ACTIVE:
        return code_agent.manage(c,org,project,person,command,version,log)
    if area==delegation.AREA and access.ACTIVE:
        return delegation.manage(c,org,project,person,command,version,log)
    if area==durable.AREA and access.ACTIVE:
        return durable.manage(c,org,project,person,command,version,log)
    if area==designer.AREA and access.ACTIVE:
        return designer.manage(c,org,project,person,command,version,log)
    if area==memories.AREA and access.ACTIVE:
        return memories.manage(c,org,project,person,command,version,log,session_key)
    if area==routing.AREA and access.ACTIVE:
        return routing.manage(c,org,project,person,command,version,log,session_key)
    if area==model_profiles.AREA and access.ACTIVE:
        require(command.op in ('list','compare','check'),409,'O cadastro de modelo agora é um só. Libere o modelo em Conexões')
        return model_profiles.manage(c,org,project,person,command,version,log)
    if area==local_ai.AREA and access.ACTIVE:
        return local_ai.manage(c,org,project,person,command,version,log)
    if area==connections.AREA and access.ACTIVE:
        return connections.manage(c,org,project,person,command,version,log)
    if area==roster.AREA and access.ACTIVE:
        return roster.manage(c,org,project,person,command,version,log)
    if area==skills.AREA and access.ACTIVE:
        return skills.manage(c,org,project,person,command,version,log)
    if area==library.AREA and access.ACTIVE:
        return library.manage(c,org,project,person,command,version,log)
    if area==access.AREA and access.ACTIVE:
        return access.manage(c,org,project,person,command,version,log)
    if access.ACTIVE:
        editable=bool(set(access.effective(c,access.row(c,project,person),resource='estrutura'))&set(matriz.WRITES['Estrutura']))
    require(area=="Estrutura",404,"Módulo inexistente")
    if op=='lista':return structure.listing(c,project,command.args)
    if op=='opcoes':return structure.options(c,project)
    if op=='ver':
        require(set(command.args)=={'id'},422,'Escolha um item');return structure.record(c,project,str(command.args['id']))
    if op=='list':
        return dict(**structure.snapshot(c),editable=editable,people=people,version=version,
                    audit=c.execute("SELECT * FROM admin_log WHERE area=%s ORDER BY seq DESC LIMIT 30",(area,)).fetchall())
    if op=='arvore':return structure.tree(c,project,command.args)
    if op=='ausencias':return ausencias.listing(c,project,command.args)
    if op=='alcance':
        require(set(command.args)=={'id'},422,'Escolha um item');return structure.grant(c,org,project,person,str(command.args['id']))
    require(editable)
    values=StructureInput.model_validate(command.args)
    # Quem informa a versão do registro, ou a chave de um envio novo, não depende do que mudou no resto da fábrica.
    # Alocar leva a demanda ao lugar escolhido, qualquer que fosse o anterior: não há registro aberto a conferir.
    before=listas.repetido(c,area,person,values.chave)
    if before:return before
    require(command.expected==version or (values.versao and values.id) or (values.chave and (op=='create' or op=='afastar')) or op in ('retornar','conceder','allocate'),409,"Dados alterados. Atualize a tela.")
    if op in ('afastar','retornar','relogio','conceder'):
        result=special(c,org,project,person,op,values)
        log(c,org,person,area,op,dict(values=values.model_dump(mode='json'),result=result));return result
    result=structure.change(c,org,person,dict(op=op,**values.model_dump()),people)
    if op!='preview':
        log(c,org,person,area,op,dict(values=values.model_dump(mode="json"),result=result))
    return result


def special(c,org,project,person,op,v):
    """Afastamento e alcance do responsável. Mexem no que é da fábrica inteira: alcance limitado não basta."""
    require(not access.confined(c),403,'Só quem cuida da fábrica inteira faz isso')
    if op=='conceder':return structure.grant(c,org,project,person,v.id,give=True)
    if op=='afastar':return ausencias.register(c,org,project,person,v.model_dump())
    if op=='retornar':return ausencias.finish(c,org,project,person,v.id)
    # Relógio do teste: adianta o dia sem esperar. Fora da simulação não existe.
    ambiente.only_trial('Relógio controlado só existe na simulação');require(v.since,422,'Informe o dia')
    from datetime import datetime,time
    return ausencias.turn(c,org,project,datetime.combine(v.since,time(12),access.people.tz()))


@router.post('/documents/{project}')
@router.post('/editor/{project}')
@router.post('/runtimes/{project}')
@router.post('/rag/{project}')
@router.post('/evo/{project}')
@router.post('/admin/{project}')
def admin(project:str,command:Operation,request:Request):
    person=identity(request,project)
    if request.url.path.startswith('/api/evo/'):
        import evo,profiles83,library83
        require(command.area in (*evo.MODULES,profiles83.AREA,library83.AREA,skills.AREA))
    if request.url.path.startswith('/api/rag/'):
        require(command.area=='Conhecimento · RAG')
    if request.url.path.startswith('/api/documents/'):
        require(command.area=='Documentos locais')
    if request.url.path.startswith('/api/editor/'):
        require(command.area=='Biblioteca editorial')
    if request.url.path.startswith('/api/runtimes/'):
        require(command.area=='Runtimes e formatos')
    pesada=command.area in HISTORIA and command.op in ('list','colecao','quality','ver')
    try:
        import significado
        with significado.da_tela(request,project,person,command),access.vez(pesada,True),connect() as db:
            c=db.cursor(row_factory=dict_row);access.reading(command.op in ('list','lista','ver','opcoes','historico','theme','modules','colecao'))
            catalog.authorize(c,request,project,person,'Ler')
            pede=None
            if command.op=='colecao':
                pede=command.args;require(set(pede)<=vistas.CAMPOS and isinstance(pede.get('contexto',{}),dict),422,'Verifique os campos da consulta')
                command=command.model_copy(update=dict(op='list',args=pede.get('contexto',{})))
            result=manage(c,project,person,command,catalog.digest(request.cookies.get(catalog.cookie_name)))
        # Toda tela de módulo sai daqui com lista limitada; o resto vem por página.
        if command.op=='list' and isinstance(result,dict):
            names={r['person']:r['name'] for r in access.people.factory(project).rows}
            return dict(vistas.pagina(result,pede,names,command.area) if pede else vistas.recortar(result,command.area),nomes=names)
        import evo
        if command.area in evo.MODULES or command.area==connections.AREA:return evo.finish(result)
        import rag81
        if command.area==rag81.AREA and isinstance(result,dict) and result.get('preparar'):significado.agenda(project,result['runner'],result['alias'],result['preparar'])
        if command.area in (rag81.AREA,'Biblioteca editorial','Conhecimento e RAG') and isinstance(result,dict) and result.get("ticket"):
            for job in (result,*result.get('outros',[])):rag81.schedule(project,job.get("runner",person),job)
        import webhooks41
        import video64
        import audio65
        if command.area==audio65.AREA and command.op in ("submit","resume","video"):
            (video64 if command.op=="video" else audio65).schedule(result)
        if command.area==video64.AREA and command.op in ("submit","resume"):
            video64.schedule(result)
        import gateway61
        if command.area==gateway61.AREA and command.op in ("submit","resume"):
            gateway61.schedule(project,result)
        if command.area==webhooks41.AREA and command.op=='dispatch':
            return webhooks41.dispatch(project,person,result['id'])
        return result
    except ReadOnlySqlTransaction:raise HTTPException(403,'Seu perfil só consulta este módulo. Esta operação grava')
    except (ValueError,KeyError,TypeError,IntegrityError):
        raise HTTPException(422,"Dados inválidos ou referência indisponível")


# A exibição usa uma sessão própria, que só lê os totais. A do portal termina quando a TV começa.
from fastapi import Response


@router.post('/display/{project}')
def display(project:str, request:Request, response:Response, body:dict):
    import sessao
    catalog.guard(request);key=request.cookies.get(catalog.cookie_name)
    if project=='read':
        with connect() as db:row=sessao.find(db.cursor(row_factory=dict_row),key,kinds=('tv','tv-demo'))
        require(not body and row,403)
        project,person,generation,demo=row['project'],row['person'],row['generation'],row['kind']=='tv-demo'
    else:
        person=identity(request,project)
        generation=request.state.generation
        require(body in ({'mode':'Ao vivo'},{'mode':'Demonstração'}))
        demo=body['mode']=='Demonstração'
        require(not demo or ambiente.trial(),404,'A demonstração só existe na simulação')
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        access.check(c,project,person,'Ler',generation)
        require(access.extras(project))
        if demo:
            summary=office.counts(office.demonstration())
        else:
            data=manage(c,project,person,Operation(area=office.AREA))
            summary=office.counts(data['people'])
            summary['queue']=sum(j['state']=='fila' for j in data['work'])
    if body:
        with connect() as db:
            token=sessao.start(db.cursor(row_factory=dict_row),person,project,generation,request.headers.get('x-agent'),key,kind='tv-demo' if demo else 'tv',minutes=15)
        catalog.put_cookie(response,catalog.cookie_name,token,900)
    return dict(**summary,demo=demo)
