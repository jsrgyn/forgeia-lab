"""Arquivos produzidos: um registro só para o que a fábrica gera ou recebe, com visualização, download, decisão e trilha.
O conteúdo que já está no diário é apontado, não copiado. O que chega por aqui, e as cópias para ver, ficam em `file_blobs`, uma vez por impressão."""
import base64,hashlib,re,socket,json,time,uuid
from urllib.parse import quote
from fastapi import HTTPException,Request
from fastapi.responses import Response
from psycopg.types.json import Jsonb
import access,ambiente,ausencias,formatos as F,listas,people,providers,roster
from catalog import authorize,connect,cookie_name,dict_row,identity,require,router

AREA='Arquivos'
FABRICA=300_000_000        # espaço por fábrica para o que é guardado aqui
CONVERTE=2_000_000         # maior documento que o serviço isolado converte
MINIATURA=1_500_000        # maior imagem mostrada no cartão da lista
PARTE=1_000_000            # maior trecho de áudio ou vídeo por pedido
SITUACOES=('Aguardando decisão','Em revisão','Ajustes pedidos','Aprovado','Reprovado')
ABERTAS=('Aguardando decisão','Em revisão')
TIPOS=('PDF','Documento','Planilha','Texto','Imagem','Áudio','Vídeo','Outro')
PERIODOS={'1':'Últimas 24 horas','7':'Últimos 7 dias','30':'Últimos 30 dias','90':'Últimos 90 dias'}
DECISOES={'aprovar':'Aprovar','reprovar':'Reprovar','ajustes':'Pedir ajustes','revisao':'Pedir nova revisão'}
ATO={'aprovar':'Aprovado','reprovar':'Reprovado','ajustes':'Ajustes pedidos','revisao':'Revisão pedida'}
CADASTRO=uuid.UUID('6f1d5c1e-0f0a-4c55-9d8f-2a5f0f3f1380')
ORDENS=dict(criado='criado',nome='lower(nome)',tamanho='tamanho',situacao='situacao',tipo='tipo')
sha=lambda raw:hashlib.sha256(raw).hexdigest()
ident=lambda *k:uuid.uuid5(CADASTRO,'|'.join(map(str,k)))


# ---------- Conteúdo ----------
def ocupado(c):return int(c.execute('SELECT coalesce(sum(size),0) n FROM file_blobs').fetchone()['n'])
def guarda(c,org,raw,cota=True):
    """Guarda uma vez por impressão. O limite da fábrica conta só o que ocupa espaço novo."""
    h=sha(raw)
    if c.execute('SELECT 1 FROM file_blobs WHERE hash=%s',(h,)).fetchone():return h
    if cota:
        used=ocupado(c);require(used+len(raw)<=FABRICA,413,f'A fábrica usa {mega(used)} de {mega(FABRICA)} para arquivos e este tem {mega(len(raw))}. Fale com quem administra antes de enviar outro')
    c.execute('INSERT INTO file_blobs(org,hash,size,body) VALUES(%s,%s,%s,%s) ON CONFLICT DO NOTHING',(org,h,len(raw),raw));return h
def mega(n):return f'{n/1_000_000:.1f} MB'.replace('.',',') if n>=100_000 else f'{max(1,round(n/1000))} KB'
def no_diario(c,origem):
    """Trecho apontado no diário. Só é chamado depois de o arquivo passar pelo alcance da pessoa."""
    r=access.aberta(c,lambda:c.execute('SELECT info#>>%s v FROM admin_log WHERE seq=%s',(origem['caminho'],origem['seq'])).fetchone());require(r and r['v'] is not None,409,'O conteúdo original não está mais disponível')
    return base64.b64decode(r['v']) if origem.get('base64') else r['v'].encode()
def conteudo(c,f):
    o=f['origem']
    if 'seq' in o:raw=no_diario(c,o)
    else:
        r=c.execute('SELECT body FROM file_blobs WHERE hash=%s',(f['hash'],)).fetchone();require(r,409,'O conteúdo deste arquivo não está mais disponível');raw=bytes(r['body'])
    require(sha(raw)==f['hash'],409,'O conteúdo não confere com a impressão registrada. Avise quem administra');return raw
def trecho(c,f,start,size):
    """Só a parte pedida. Do diário, o texto é aberto inteiro na memória; do depósito, o banco corta."""
    if 'seq' in f['origem']:return no_diario(c,f['origem'])[start:start+size]
    r=c.execute('SELECT substring(body from %s for %s) b FROM file_blobs WHERE hash=%s',(start+1,size,f['hash'])).fetchone();require(r,409,'O conteúdo deste arquivo não está mais disponível');return bytes(r['b'])


# ---------- Registro ----------
def lugar(c,org,demanda,agente,pessoa):
    """Setor do arquivo: o da demanda, o do agente ou aquele em que a pessoa está alocada."""
    for sql,v in (('SELECT node FROM assignments WHERE code=%s',demanda),('SELECT node FROM agent_nodes WHERE agent=%s',agente),("SELECT node FROM affiliations WHERE person=%s AND since<=current_date AND (until_day IS NULL OR until_day>=current_date) ORDER BY since DESC,id LIMIT 1",pessoa)):
        if v and (r:=c.execute(sql,(v,)).fetchone()):return r['node']
def registra(c,org,*,nome,formato,tamanho,hash,origem,chave,autor=None,agente=None,demanda=None,execucao=None,node=None,grupo=None,pedido=None,sensibilidade='Interna',legenda=None,aprovado='',criado=None):
    """Uma versão nova, ou a que já existe com a mesma chave. A anterior do grupo passa a Substituído."""
    old=c.execute('SELECT id FROM files WHERE chave=%s',(chave,)).fetchone()
    if old:return old['id'],False
    id=uuid.uuid4();grupo=grupo or id;last=c.execute('SELECT id,versao FROM files WHERE grupo=%s ORDER BY versao DESC LIMIT 1',(grupo,)).fetchone();n=last['versao']+1 if last else 1
    c.execute("""INSERT INTO files(org,id,grupo,versao,nome,tipo,formato,tamanho,hash,demanda,execucao,agente,node,autor,origem,chave,sensibilidade,pedido,legenda,situacao,criado,mudou)
        VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,coalesce(%s,now()),coalesce(%s,now()))""",(org,id,grupo,n,nome,F.tipo(formato),formato,tamanho,hash,demanda,execucao,agente,node,autor,Jsonb(origem),chave,sensibilidade,pedido,legenda,'Aprovado' if aprovado else 'Aguardando decisão',criado,criado))
    if last:
        c.execute("UPDATE files SET situacao='Substituído',mudou=now() WHERE id=%s",(last['id'],))
        # Revisão pedida para a versão antiga não vale para a nova.
        c.execute("UPDATE file_requests SET situacao='Cancelado',mudou=now() WHERE arquivo=%s AND tipo='Revisão' AND situacao='Aberto'",(last['id'],))
    marca(c,org,id,n,hash,None if agente and not autor else autor,'Registrado',dict(agente=str(agente)) if agente else {},criado)
    if aprovado:marca(c,org,id,n,hash,aprovado,'Aprovado',dict(origem=True),criado)
    return id,True
def marca(c,org,id,versao,hash,pessoa,ato,info=None,criado=None):
    c.execute('INSERT INTO file_events(org,arquivo,pessoa,ato,versao,hash,info,criado) VALUES(%s,%s,%s,%s,%s,%s,%s,coalesce(%s,now()))',(org,id,pessoa,ato,versao,hash,Jsonb(info or {}),criado))


# Onde cada módulo produtor deixa o arquivo no diário: caminho, nome, se é base64 e o que identifica o mesmo documento em outra versão.
def _documento(i):
    if i.get('kind')=='document':yield dict(caminho=['content'],nome=f"documento-{i['id'][:8]}.{i['format'].lower()}",aprovado=i.get('approved'))
def _midia(prefix):
    def find(i):
        if i.get('kind')=='file':yield dict(caminho=['content'],nome=f"{prefix}-{i['id'].removeprefix('file-')[:8]}",legenda=i.get('vtt'))
    return find
def _kit(prefix):
    def find(i):
        for k,v in (i.get('files') or {}).items():
            if isinstance(v,dict) and v.get('content'):yield dict(caminho=['files',k,'content'],nome=f"{prefix}-{i['id'][:8]}.{k.lower()}",aprovado=i.get('approved'),restrita=True)
    return find
def _um(field,prefix,ext,restrita=False):
    def find(i):
        if isinstance(i.get(field),dict) and i[field].get('content'):yield dict(caminho=[field,'content'],nome=f"{prefix}-{str(i['id'])[-8:]}.{ext}",restrita=restrita,aprovado=i.get('approver'))
    return find
def _social(i):
    if i.get('kind')=='file':yield dict(caminho=['content'],nome=str(i['id'])+'.pdf')
def _copia(i):
    if i.get('kind')=='copy' and i.get('content'):yield dict(caminho=['content'],nome=str(i.get('name') or 'copia'))
def _gerado(i):
    if i.get('kind')=='asset' and i.get('bytes'):yield dict(caminho=['bytes'],nome=f"geracao-{i['id'].removeprefix('asset-')[:8]}")
def _design(i):
    for name,versions in (i.get('assets') or {}).items():
        if versions and versions[-1].get('content'):yield dict(caminho=['assets',name,str(len(versions)-1),'content'],nome=name,texto=True,aprovado=(i.get('approval') or {}).get('actor'))
def _artefato(i):
    if i.get('kind')=='artefato':yield dict(corpo=i['id'],nome=f"{i['name']}-{i['version']}.{str((i.get('info') or {}).get('format') or 'zip').lower()}")
PRODUTORES={'Documentos locais':_documento,'Vídeo local':_midia('video'),'Áudio local':_midia('audio'),'Kit Jurídico':_kit('contrato'),'Kit de Vendas':_kit('proposta'),'Kit de Finanças':_um('files','financas','xlsx',True),
    'Kit de Operações':_um('file','relatorio-operacao','docx'),'Kit de Social & Conteúdo':_social,'Biblioteca de arquivos':_copia,'Gateway de IA':_gerado,'Design e UX':_design,'Artefatos e versões':_artefato}


def capta(c,org,actor,area,info,seq,criado=None):
    """Chamado pelo diário a cada gravação de um módulo produtor. Repetir não duplica; conteúdo novo do mesmo item vira versão."""
    n=0;project=c.execute("SELECT current_setting('lab.project',true) p").fetchone()['p']
    for x in PRODUTORES[area](info):
        base_=not x.get('texto');at,path=seq,x.get('caminho')
        if 'corpo' in x:
            r=c.execute("SELECT seq FROM admin_log WHERE area='Artefatos e versões · conteúdo' AND info->>'id'=%s ORDER BY seq LIMIT 1",(x['corpo'],)).fetchone()
            if not r:continue
            at,path=r['seq'],['body']
        origem=dict(area=area,seq=at,caminho=path,**(dict(base64=True) if base_ else {}));key=x.get('corpo') or f"{info['id']}|{'.'.join(path[:2])}"
        raw=no_diario(c,origem);h=sha(raw);chave=f'{area}|{key}|{h}'[:200];old=c.execute('SELECT id,versao,situacao FROM files WHERE chave=%s',(chave,)).fetchone()
        if old:
            # A aprovação dada no módulo de origem vale para este mesmo conteúdo.
            if x.get('aprovado') and old['situacao'] in ABERTAS:
                c.execute("UPDATE files SET situacao='Aprovado',mudou=now() WHERE id=%s",(old['id'],));marca(c,org,old['id'],old['versao'],h,actor,'Aprovado',dict(origem=True),criado)
            continue
        formato=F.confere(x['nome'],raw,False);nome=F.nome_seguro(x['nome'] if F.extensao(x['nome'])==formato else f"{x['nome'].rpartition('.')[0] or x['nome']}.{formato.lower()}")
        code=info.get('demand') or info.get('demanda');code=code if isinstance(code,str) and c.execute('SELECT 1 FROM demand_events WHERE code=%s LIMIT 1',(code,)).fetchone() else None
        author=info.get('author') if info.get('author') in people.factory(project).jobs else actor;author=author if c.execute('SELECT 1 FROM people WHERE person=%s',(author,)).fetchone() else None
        registra(c,org,nome=nome,formato=formato,tamanho=len(raw),hash=h,origem=origem,chave=chave,autor=author,demanda=code,node=lugar(c,org,code,None,author),grupo=ident(org,area,key),sensibilidade='Restrita' if x.get('restrita') else 'Interna',legenda=x.get('legenda'),aprovado=actor if x.get('aprovado') else '',criado=criado);n+=1
    return n
def do_diario(c,org,actor,area,info):
    """O registro acompanha o módulo, mas nunca o impede de gravar."""
    if not access.ACTIVE:return
    try:
        with c.connection.transaction():
            seq=c.execute('SELECT currval(pg_get_serial_sequence(%s,%s)) n',('admin_log','seq')).fetchone()['n'];access.aberta(c,lambda:capta(c,org,actor,area,info,seq))
    except Exception as error:print('Arquivo não registrado:',area,type(error).__name__,flush=True)


def recupera(c,org):
    """Registra o que os módulos geraram antes de existir este cadastro. Uma vez por fábrica, inteiro ou nada."""
    if c.execute("SELECT 1 FROM files WHERE origem ? 'seq' LIMIT 1").fetchone():return 0
    last=n=0
    while rows:=c.execute('SELECT seq,actor,area,info,created FROM admin_log WHERE area=ANY(%s) AND seq>%s ORDER BY seq LIMIT 100',(list(PRODUTORES),last)).fetchall():
        for r in rows:
            last=r['seq']
            try:
                with c.connection.transaction():n+=capta(c,org,r['actor'],r['area'],r['info'],last,r['created'])
            except (HTTPException,KeyError,ValueError,TypeError,IndexError) as error:print('Arquivo antigo não registrado:',r['area'],last,type(error).__name__,flush=True)
    return n


# ---------- Quem olha ----------
def olhar(c,project,person):
    import atividades
    return atividades.Olhar(c,project,person)
def acha(o,id,trava=False):
    """O arquivo, só se a pessoa o alcança. Fora do alcance a resposta é a de um código que não existe."""
    try:id=uuid.UUID(str(id))
    except ValueError:require(False,404,'Arquivo não encontrado')
    f=o.c.execute('SELECT * FROM files WHERE id=%s'+(' FOR UPDATE' if trava else ''),(id,)).fetchone();require(f and (f['sensibilidade']=='Interna' or o.restrita),404,'Arquivo não encontrado');return f
def nomes(o):
    if not hasattr(o,'_nomes'):o._nomes=o.every(lambda:(roster.roster(o.c,o.org,o.project),roster.sectors(o.c)))
    return o._nomes
def linha(o,f):
    agents,nodes=nomes(o);a=agents.get(str(f['agente'] or ''));return dict(id=str(f['id']),nome=f['nome'],tipo=f['tipo'],formato=f['formato'],tamanho=f['tamanho'],peso=mega(f['tamanho']),versao=f['versao'],situacao=f['situacao'],sensibilidade=f['sensibilidade'],demanda=f['demanda'],execucao=f['execucao'],criado=f['criado'],
        agente=str(f['agente'] or ''),agente_nome=a['label'] if a else '',setor=str(f['node'] or ''),setor_nome=nodes.get(str(f['node'] or ''),{}).get('name',''),autor_nome=o.name(f['autor']))
def cuida(o,f):
    """Administra o setor do arquivo: responde por ele, por um setor acima ou pela instância."""
    if o.admin:return True
    if not f['node']:return False
    return bool(o.every(lambda:o.c.execute("""WITH RECURSIVE up AS (SELECT id,parent,owner_name FROM nodes WHERE id=%s UNION SELECT n.id,n.parent,n.owner_name FROM nodes n JOIN up ON n.id=up.parent) SELECT 1 FROM up WHERE owner_name=ANY(%s)""",(f['node'],list(o.me))).fetchone()))
def pedidos(o,f):return o.c.execute("SELECT * FROM file_requests WHERE arquivo=%s ORDER BY criado DESC",(f['id'],)).fetchall()
def ultima(o,f):return not o.every(lambda:o.c.execute('SELECT 1 FROM files WHERE grupo=%s AND versao>%s',(f['grupo'],f['versao'])).fetchone())


def pode(o,f,asks=None):
    """Decisões desta pessoa sobre esta versão. Quem fez não decide sobre o que fez."""
    if f['situacao'] not in ABERTAS or f['autor'] in o.me or not {'Editar','Executar'}&o.acts:return []
    asks=pedidos(o,f) if asks is None else asks;asked=any(r['tipo']=='Revisão' and r['situacao']=='Aberto' and r['pessoa'] in o.me for r in asks);a=nomes(o)[0].get(str(f['agente'] or ''))
    if asked or 'Aprovar entrega' in o.acts or a and a['human'] in o.me or cuida(o,f):return list(DECISOES)
    return []
def falta(o,f):
    if f['situacao'] not in ABERTAS:return ''
    if f['autor'] in o.me:return 'Você enviou esta versão. Outra pessoa precisa decidir.'
    if not {'Editar','Executar'}&o.acts:return 'Seu perfil só consulta os arquivos.'
    return 'Quem decide é o responsável pelo setor ou pelo agente, quem tem a função Operações no processo ou quem recebeu o pedido de revisão.'
def quem_ajusta(o,f):
    """O agente que fez, se ainda trabalha; senão, a pessoa que enviou."""
    a=nomes(o)[0].get(str(f['agente'] or ''))
    if a and a['status']=='Ativo':return dict(agente=f['agente'],pessoa=None,nome=a['label'])
    to=f['autor'] if f['autor'] and o.on(f['autor']) else a['human'] if a and o.on(a['human']) else None
    return to and dict(agente=None,pessoa=to,nome=o.name(to))
def revisores(o,f):
    """Quem pode receber o pedido: participa da fábrica, abre este assunto e não fez o arquivo."""
    out=[]
    for p,r in o.rows.items():
        if p in (o.person,f['autor']) or not o.on(p):continue
        acts=access.effective(o.c,access.row(o.c,o.project,p),f['sensibilidade'],'demandas') if access.ACTIVE else ['Ler','Editar']
        if 'Ler' in acts and {'Editar','Executar'}&set(acts):out.append(dict(id=p,nome=r['name'],funcao=r['responsibility'] or ''))
    people.enter(o.c,o.project,o.person);return sorted(out,key=lambda x:x['nome'])


# ---------- Pastas ----------
# Pasta é uma visão dos registros: setor, equipe e demanda. Nada é guardado de novo.
NIVEIS=('setor','equipe','demanda');SEM={'setor':'Sem setor','equipe':'Direto no setor','demanda':'Sem demanda'}
def onde_fica(o):
    """Setor e equipe de cada lugar, contando os que estão acima dele."""
    if not hasattr(o,'_fica'):
        nodes=nomes(o)[1];o._fica={'':('','')}
        for k in nodes:
            at,setor,equipe,seen=k,'','',set()
            while at in nodes and at not in seen:
                seen.add(at);kind=nodes[at]['kind']
                if kind=='Equipe' and not equipe:equipe=at
                if kind in ('Setor','Unidade') and not setor:setor=at
                at=str(nodes[at]['parent'] or '')
            o._fica[k]=(setor,equipe)
    return o._fica
def caminho(text):
    """`setor/equipe/demanda`, com `-` para o que não tem. Devolve só os níveis escritos."""
    require(isinstance(text,str) and len(text)<=200 and re.fullmatch(r'[^/\x00-\x1f]{1,80}(/[^/\x00-\x1f]{1,80}){0,2}',text),422,'Pasta inválida');return ['' if x=='-' else x for x in text.split('/')]
def da_pasta(o,text):
    """Condição para a consulta de arquivos: os lugares que ficam na pasta e, no último nível, a demanda."""
    path=caminho(text);inside=[k for k,v in onde_fica(o).items() if list(v[:len(path)])==path[:2]];out=[("coalesce(node::text,'')=ANY(%s)",(inside,))]
    if len(path)==3:out.append(("coalesce(demanda,'')=%s",(path[2],)))
    return out
def pastas(o,args):
    require(set(args)<={'pasta'},422,'Verifique os campos');path=caminho(args['pasta']) if args.get('pasta','')!='' else [];fica,nodes=onde_fica(o),nomes(o)[1];require(len(path)<3,422,'Esta pasta não tem outras dentro')
    rows=o.c.execute("SELECT coalesce(node::text,'') node,coalesce(demanda,'') demanda,count(*)::int n,sum(tamanho)::bigint tamanho,max(criado) recente FROM files WHERE situacao<>'Substituído'"+('' if o.restrita else " AND sensibilidade='Interna'")+' GROUP BY 1,2').fetchall()
    name=lambda level,key:SEM[NIVEIS[level]] if not key else key if level==2 else (nodes.get(key) or {}).get('name') or 'Lugar removido'
    keys=[((*fica.get(r['node'],(r['node'],'')),r['demanda']),r) for r in rows];keys=[(k,r) for k,r in keys if list(k[:len(path)])==path];at=len(path)
    # Sem nada no alcance, a resposta não confirma nem o nome do lugar.
    require(keys or not path,404,'Pasta não encontrada, vazia ou fora do seu alcance')
    # Setor sem equipes vai direto às demandas.
    if at==1 and all(not k[1] for k,_ in keys):path,at=[*path,''],2
    G={}
    for k,r in keys:
        g=G.setdefault(k[at],dict(arquivos=0,tamanho=0,recente=r['recente']));g['arquivos']+=r['n'];g['tamanho']+=int(r['tamanho']);g['recente']=max(g['recente'],r['recente'])
    join=lambda p:'/'.join(x or '-' for x in p);items=[dict(g,pasta=join([*path,k]),tipo=NIVEIS[at],nome=name(at,k),dentro=(nodes.get(str(nodes[k]['parent'] or '')) or {}).get('name','') if k in nodes else '',peso=mega(g['tamanho'])) for k,g in G.items()];items.sort(key=lambda x:(x['nome']==SEM[NIVEIS[at]],listas.folded(x['nome'])))
    up=[dict(pasta=join(path[:i+1]),nome=name(i,path[i])) for i in range(len(path)) if i!=1 or path[1]]
    return dict(tipo=NIVEIS[at],total=len(items),itens=items[:300],caminho=up,arquivos=sum(g['arquivos'] for g in items),peso=mega(sum(g['tamanho'] for g in items)))


# ---------- Consultas ----------
def lista(o,args):
    args=dict(args);pasta,ids=args.pop('pasta',''),args.pop('ids',None);p=listas.Pedido(args,ORDENS,dict(tipo=TIPOS,situacao=SITUACOES,agente=None,setor=None,periodo=tuple(PERIODOS)),'-criado');where=[("situacao<>'Substituído'",())]
    if not o.restrita:where.append(("sensibilidade='Interna'",()))
    for k in ('tipo','situacao'):
        if k in p.filters:where.append((k+'=%s',(p.filters[k],)))
    for k,col in (('agente','agente'),('setor','node')):
        if k in p.filters:where.append((col+'::text=%s',(p.filters[k],)))
    if pasta!='':where+=da_pasta(o,pasta)
    if ids is not None:
        # Favoritos e abertos há pouco: a lista de cada pessoa fica no navegador dela.
        require(isinstance(ids,list) and len(ids)<=200 and all(isinstance(i,str) and len(i)<=40 for i in ids),422,'Escolha até 200 arquivos');where.append(('id::text=ANY(%s)',(ids,)))
    if 'periodo' in p.filters:where.append(("criado>=now()-make_interval(days=>%s)",(int(p.filters['periodo']),)))
    d=listas.consulta(o.c,p,'SELECT * FROM files',(),'id',ORDENS,('nome',"coalesce(demanda,'')"),where);agents,nodes=nomes(o)
    seen=o.c.execute("SELECT array_agg(DISTINCT agente::text) FILTER (WHERE agente IS NOT NULL) a,array_agg(DISTINCT node::text) FILTER (WHERE node IS NOT NULL) n FROM files WHERE situacao<>'Substituído'").fetchone();opt=lambda ids,name:sorted((dict(id=i,nome=name(i)) for i in ids or [] if name(i)),key=lambda x:listas.folded(x['nome']))
    d.update(itens=[linha(o,f) for f in d['itens']],opcoes=dict(tipo=list(TIPOS),situacao=list(SITUACOES),periodo=[dict(id=k,nome=v) for k,v in PERIODOS.items()],agente=opt(seen['a'],lambda i:(agents.get(i) or {}).get('label')),setor=opt(seen['n'],lambda i:(nodes.get(i) or {}).get('name'))),
        espaco=dict(usado=ocupado(o.c),limite=FABRICA,texto=f'{mega(ocupado(o.c))} de {mega(FABRICA)}',arquivo=mega(F.ARQUIVO)),envia=bool({'Editar','Executar'}&o.acts));return d


def modo(f):
    """Como mostrar: navegador, texto, tabela, cópia convertida ou só informações."""
    k=f['formato']
    if k in ('DOCX','DOC','XLS'):return 'convertido'
    return {'PDF':'pdf','Imagem':'imagem','Áudio':'audio','Vídeo':'video','Planilha':'planilha','Texto':'texto'}.get(f['tipo'],'nenhum')
def ver(o,id):
    f=acha(o,id);asks=pedidos(o,f);can=pode(o,f,asks);seen=o.every(lambda:o.c.execute('SELECT id,versao,nome,situacao,criado,hash,autor,agente,sensibilidade FROM files WHERE grupo=%s ORDER BY versao DESC',(f['grupo'],)).fetchall());agents,_=nomes(o);who=lambda r:(agents.get(str(r['agente'] or '')) or {}).get('label') or o.name(r['pessoa'] if 'pessoa' in r else r['autor'])
    events=o.c.execute("SELECT pessoa,ato,versao,info,criado FROM file_events WHERE arquivo=%s AND ato=ANY(%s) ORDER BY id DESC",(f['id'],list(ATO.values()))).fetchall();born=f['pedido'] and o.every(lambda:o.c.execute('SELECT * FROM file_requests WHERE id=%s',(f['pedido'],)).fetchone())
    show=modo(f);warn=''
    if show=='pdf' and F.pdf_ativo(conteudo(o.c,f)):show,warn='nenhum','Este PDF pede para executar algo ao abrir. Por segurança ele não é mostrado aqui.'
    return dict(linha(o,f),hash=f['hash'],modo=show,aviso=warn,convertido=bool(f['previa']),legenda=bool(f['legenda']),origem=f['origem'].get('area') or {'execucao':'Entrega de execução','agente':'Ajuste do agente','midia':'Produção de mídia'}.get(f['origem'].get('de'),'Enviado pela tela'),
        ia=dict(selo='Peça simulada' if o_['simulado'] else 'Gerado por IA' if o_['gerado_por_ia'] else 'Feito por IA a partir de um arquivo',como=' · '.join(filter(None,[o_['faz'],o_['modelo'],o_['conexao']])),entradas=[f"{e['nome']}, versão {e['versao']}" for e in o_['entradas']]) if (o_:=f['origem']).get('de')=='midia' else dict(selo='Simulado',como='Entrega de uma equipe no Simulador',entradas=[]) if o_.get('simulado') else None,
        versoes=[dict(id=str(v['id']),versao=v['versao'],nome=v['nome'],situacao=v['situacao'],criado=v['criado'],quem=who(v),hash=v['hash']) for v in seen if v['sensibilidade']=='Interna' or o.restrita],
        decisoes=[dict(id=k,nome=DECISOES[k]) for k in can],falta='' if can else falta(o,f),ajusta=(quem_ajusta(o,f) or {}).get('nome','') if can else '',revisores=revisores(o,f) if can else [],
        feitas=[dict(ato=e['ato'],quem=o.name(e['pessoa']) or 'Plataforma',quando=e['criado'],versao=e['versao'],texto=e['info'].get('texto',''),ponto=e['info'].get('ponto',''),na_origem=bool(e['info'].get('origem'))) for e in events],
        pedidos=[pedido(o,r) for r in asks],nasceu=pedido(o,born) if born else None,envia=versiona(o,f,asks),trilha=cuida(o,f),baixa=f['sensibilidade']=='Interna' or o.exporta)
def pedido(o,r):
    agents=nomes(o)[0];return dict(id=str(r['id']),tipo=r['tipo'],texto=r['texto'],ponto=r['ponto'],situacao=r['situacao'],quem=o.name(r['autor']),para=(agents.get(str(r['agente'] or '')) or {}).get('label') or o.name(r['pessoa']),quando=r['criado'],pergunta=r['pergunta'],entrega=str(r['entrega'] or ''),meu=r['autor'] in o.me)
def versiona(o,f,asks=None):
    """Quem pode mandar a próxima versão: quem recebeu o ajuste, quem fez, quem responde pelo agente ou pelo setor."""
    if not {'Editar','Executar'}&o.acts or f['situacao']=='Substituído':return False
    a=nomes(o)[0].get(str(f['agente'] or ''));asks=pedidos(o,f) if asks is None else asks
    return f['autor'] in o.me or bool(a and a['human'] in o.me) or cuida(o,f) or any(r['tipo']=='Ajuste' and r['pessoa'] in o.me for r in asks)
def trilha(o,args):
    f=acha(o,args.get('id'));require(cuida(o,f),403,'A trilha é de quem administra o setor do arquivo');before=args.get('antes');require(set(args)<={'id','antes'} and (before is None or type(before) is int),422,'Verifique os campos')
    rows=o.c.execute("""SELECT e.id seq,e.pessoa,e.ato,e.versao,e.info,e.criado created FROM file_events e WHERE e.arquivo IN (SELECT id FROM files WHERE grupo=%s) AND (%s::bigint IS NULL OR e.id<%s) ORDER BY e.id DESC LIMIT 31""",(f['grupo'],before,before)).fetchall();agents=nomes(o)[0]
    return dict(itens=[dict(seq=r['seq'],action=f"{r['ato']} · versão {r['versao']}",created=r['created'],quem=o.name(r['pessoa']) or (agents.get(r['info'].get('agente','')) or {}).get('label') or 'Plataforma') for r in rows[:30]],proximo=rows[29]['seq'] if len(rows)>30 else None)


# ---------- Conversão para ver ----------
def converte(raw,kind):
    """Pede a cópia ao serviço isolado, sem rede. Fora do ar ou recusado, a tela diz e oferece o download."""
    require(len(raw)<=CONVERTE,413,f'Só dá para mostrar documentos de até {mega(CONVERTE)}. Baixe o arquivo para abrir')
    require(ambiente.up('documentos'),503,'O serviço que converte documentos não está no ar. Baixe o arquivo para abrir')
    try:
        with socket.socket(socket.AF_UNIX) as sock:
            sock.settimeout(35);sock.connect(ambiente.SERVICES['documentos'][0]);sock.sendall(json.dumps(dict(format='VIEW',kind=kind,data=base64.b64encode(raw).decode())).encode()+b'\n');out=json.loads(sock.makefile('rb').readline(12_000_000))
    except (OSError,ValueError):require(False,503,'A conversão não respondeu. Baixe o arquivo para abrir ou tente de novo')
    require('content' in out,422,'Não foi possível converter este arquivo. Baixe-o para abrir');raw=base64.b64decode(out['content'],validate=True);require(sha(raw)==out['hash'],409,'A cópia convertida não confere');return raw
def copia(project,person,porta,id):
    """Conteúdo da cópia convertida, criada na primeira vez. A conversão corre fora da transação."""
    with connect() as db:
        o=porta(db);f=acha(o,id);require(modo(f)=='convertido',422,'Este arquivo não precisa de conversão')
        if f['previa']:return f,bytes(o.c.execute('SELECT body FROM file_blobs WHERE hash=%s',(f['previa'],)).fetchone()['body'])
        raw=conteudo(o.c,f)
    made=converte(raw,f['formato'])
    with connect() as db:
        c=db.cursor(row_factory=dict_row);people.enter(c,project,person);org=c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id'];h=guarda(c,org,made,False);c.execute('UPDATE files SET previa=%s WHERE id=%s',(h,f['id']))
    return dict(f,previa=h),made


# ---------- Gravar ----------
def campos(args,need,free=()):require(set(need)<=set(args)<=set(need)|set(free) and all(isinstance(v,(str,bool,type(None))) for v in args.values()),422,'Verifique os campos')
def texto_de(args,k,limit=1000):t=(args.get(k) or '').strip();require(len(t)<=limit,422,f'Use até {limit} caracteres');return t
def enviar(o,args):
    """Arquivo novo ou próxima versão. O tipo sai do conteúdo."""
    campos(args,('nome','conteudo'),('demanda','sensibilidade','legenda','de','chave'));raw=binario(args['conteudo']);nome=F.nome_seguro(args['nome']);formato=F.confere(nome,raw);h=sha(raw);sens=args.get('sensibilidade') or 'Interna';require(sens in ('Interna','Restrita'),422,'Escolha a sensibilidade');require(sens=='Interna' or o.restrita,403,'Seu acesso não inclui conteúdo restrito')
    vtt=texto_de(args,'legenda',200000);require(not vtt or F.tipo(formato) in ('Áudio','Vídeo') and vtt.lstrip('\ufeff').startswith('WEBVTT'),422,'A legenda é um texto WebVTT, que começa com WEBVTT, e só serve para áudio e vídeo')
    chave='envio|'+(args.get('chave') or uuid.uuid4().hex)[:80]+'|'+o.person;again=o.every(lambda:o.c.execute('SELECT id,hash FROM files WHERE chave=%s',(chave,)).fetchone())
    if again:require(again['hash']==h,409,'Esta chave de envio já foi usada com outro arquivo');return dict(id=str(again['id']),repetida=True)
    extra={}
    if args.get('de'):
        f=acha(o,args['de'],True);asks=pedidos(o,f);require(ultima(o,f),409,'Já existe uma versão mais nova. Abra-a antes de enviar outra');require(versiona(o,f,asks),403,'Quem envia a próxima versão é quem recebeu o ajuste, quem fez o arquivo ou quem responde pelo setor');require(h!=f['hash'],422,'O conteúdo é igual ao da versão atual')
        ask=next((r for r in asks if r['tipo']=='Ajuste' and r['situacao'] in ('Aberto','Com dúvida')),None);extra=dict(grupo=f['grupo'],demanda=f['demanda'],execucao=f['execucao'],node=f['node'],pedido=ask and ask['id'],sensibilidade='Restrita' if 'Restrita' in (sens,f['sensibilidade']) else 'Interna')
    else:
        code=(args.get('demanda') or '').strip() or None;require(not code or o.c.execute('SELECT 1 FROM demand_events WHERE code=%s LIMIT 1',(code,)).fetchone(),422,'Demanda não encontrada. Confira o código');node=o.every(lambda:lugar(o.c,o.org,code,None,o.person));node=node or (uuid.UUID(sorted(o.nodes)[0]) if o.limited and o.nodes and '' not in o.nodes else None);extra=dict(demanda=code,node=node,sensibilidade=sens)
    guarda(o.c,o.org,raw);id,_=o.every(lambda:registra(o.c,o.org,nome=nome,formato=formato,tamanho=len(raw),hash=h,origem=dict(de='envio'),chave=chave,autor=o.person,legenda=vtt or None,**extra))
    if extra.get('pedido'):o.c.execute("UPDATE file_requests SET situacao='Concluído',entrega=%s,pergunta='',mudou=now() WHERE id=%s",(id,extra['pedido']))
    return dict(id=str(id))
def binario(text):
    require(isinstance(text,str) and len(text)<=F.ARQUIVO*4//3+8,413,f'Cada arquivo pode ter até {F.ARQUIVO//1_000_000} MB')
    try:return base64.b64decode(text,validate=True)
    except ValueError:require(False,422,'O arquivo não chegou inteiro. Escolha de novo')


def guardar(o,args):
    """Transforma a entrega de uma execução em arquivo, em nome do agente que a fez."""
    campos(args,('execucao',));require(args['execucao'].isdigit() and len(args['execucao'])<=18,422,'Escolha uma execução');j=o.c.execute('SELECT id,code,version,specialty,state,result,audit FROM jobs WHERE id=%s',(int(args['execucao']),)).fetchone();require(j,404,'Execução não encontrada');require(j['state']=='concluído' and (j['result'] or {}).get('saida'),409,'Esta execução ainda não entregou nada')
    chave=f"execucao|{j['id']}";old=o.every(lambda:o.c.execute('SELECT id FROM files WHERE chave=%s',(chave,)).fetchone())
    if old:return dict(id=str(old['id']),repetida=True)
    raw=j['result']['saida'];who=(raw.get('agente') or {}).get('id') or next((a['agent'] for a in reversed(j['audit']) if a.get('agent')),None)
    raw=escrito(j,providers.corpo(raw)).encode();guarda(o.c,o.org,raw);code=j['code'] if o.c.execute('SELECT 1 FROM demand_events WHERE code=%s LIMIT 1',(j['code'],)).fetchone() else None
    id,_=o.every(lambda:registra(o.c,o.org,nome=F.nome_seguro(f"entrega-{j['code']}-{j['specialty'].lower()}.md"),formato='MD',tamanho=len(raw),hash=sha(raw),origem=dict(de='execucao'),chave=chave,agente=who and uuid.UUID(who),demanda=code,execucao=j['id'],node=lugar(o.c,o.org,code,who,None)));return dict(id=str(id))
def escrito(j,out):
    lines=[f"# {j['code']} · {j['specialty']}",'',f"Versão {j['version']} da demanda.",'']
    def put(v,depth=0):
        if isinstance(v,dict):
            for k,x in v.items():
                label=str(k).replace('_',' ').capitalize()
                if isinstance(x,(dict,list)):lines.append('  '*depth+f'- **{label}:**');put(x,depth+1)
                else:lines.append('  '*depth+f'- **{label}:** {simples(x)}')
        elif isinstance(v,list):
            for x in v:
                if isinstance(x,(dict,list)):put(x,depth)
                else:lines.append('  '*depth+f'- {simples(x)}')
        else:lines.append(simples(v))
    put(out);return '\n'.join(lines)[:400_000]+'\n'
def simples(v):return {True:'sim',False:'não',None:'—'}.get(v,str(v)) if isinstance(v,(bool,type(None))) else ' '.join(str(v).split())


def decidir(o,args):
    """Uma decisão sobre a versão que a pessoa viu, com a impressão dela, uma vez só."""
    campos(args,('id','decisao','hash','chave'),('texto','ponto','pessoa'));k,key=args['decisao'],args['chave'].strip();require(k in DECISOES,422,'Decisão inexistente');require(8<=len(key)<=80,422,'Falta a chave de envio');text,point=texto_de(args,'texto'),texto_de(args,'ponto',120)
    f=acha(o,args['id'],True);old=o.c.execute("SELECT ato,info FROM file_events WHERE arquivo=%s AND pessoa=%s AND info->>'chave'=%s",(f['id'],o.person,key)).fetchone()
    if old:require(old['ato']==ATO[k] and old['info'].get('texto','')==text,409,'Esta chave de envio já foi usada em outra decisão');return dict(id=str(f['id']),situacao=f['situacao'],frase=old['info']['frase'],repetida=True)
    require(args['hash']==f['hash'],409,'Você viu outro conteúdo. Abra o arquivo de novo antes de decidir');require(ultima(o,f),409,'Já existe uma versão mais nova deste arquivo. O que você escreveu não foi gravado')
    if f['situacao'] not in ABERTAS:
        e=o.c.execute('SELECT pessoa,ato FROM file_events WHERE arquivo=%s AND ato=ANY(%s) ORDER BY id DESC LIMIT 1',(f['id'],list(ATO.values()))).fetchone();require(False,409,f"{o.name(e['pessoa']) if e and e['pessoa'] else 'Outra pessoa'} já decidiu: {(e or f).get('ato',f['situacao']).lower()}. O que você escreveu não foi gravado")
    asks=pedidos(o,f);require(k in pode(o,f,asks),403,falta(o,f));info=dict(texto=text,ponto=point,chave=key);agents=nomes(o)[0]
    if k!='aprovar' and len(text)<3:listas.wrong(texto='Escreva o motivo' if k=='reprovar' else 'Escreva o que precisa mudar' if k=='ajustes' else 'Escreva o que a pessoa deve conferir')
    new=dict(aprovar='Aprovado',reprovar='Reprovado',ajustes='Ajustes pedidos',revisao='Em revisão')[k];phrase=dict(aprovar=f"Versão {f['versao']} aprovada.",reprovar=f"Versão {f['versao']} reprovada.")
    if k in ('ajustes','revisao'):
        if k=='ajustes':to=quem_ajusta(o,f);require(to,409,'Não há agente nem pessoa ativa para fazer o ajuste. Envie você a nova versão')
        else:
            to=next((dict(agente=None,pessoa=r['id'],nome=r['nome']) for r in revisores(o,f) if r['id']==args.get('pessoa')),None)
            if not to:listas.wrong(pessoa='Escolha quem vai revisar')
        id=uuid.uuid4();o.c.execute("INSERT INTO file_requests(org,id,arquivo,tipo,autor,pessoa,agente,node,demanda,texto,ponto,situacao) VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,'Aberto')",(o.org,id,f['id'],'Ajuste' if k=='ajustes' else 'Revisão',o.person,to['pessoa'],to['agente'],f['node'],f['demanda'],text,point));ajuste(o.c,o.org,to['agente'],id,f,'atribuída','Recebendo',de=o.person,para=to['agente'] and str(to['agente']),texto='Recebeu um pedido de ajuste de arquivo');info.update(pedido=str(id),para=to['nome']);phrase[k]=(f"{to['nome']} recebeu o pedido de ajuste." if k=='ajustes' else f"{to['nome']} recebeu o pedido de revisão.")
    if k!='revisao':o.c.execute("UPDATE file_requests SET situacao='Concluído',mudou=now() WHERE arquivo=%s AND tipo='Revisão' AND situacao='Aberto'",(f['id'],))
    else:o.c.execute("UPDATE file_requests SET situacao='Concluído',mudou=now() WHERE arquivo=%s AND tipo='Revisão' AND situacao='Aberto' AND id<>%s",(f['id'],id))
    if f['pedido'] and f['agente'] and k!='revisao':ajuste(o.c,o.org,f['agente'],f['pedido'],f,*dict(aprovar=('aceita','Concluindo'),reprovar=('reprovada','Ocioso'),ajustes=('devolvida','Ocioso'))[k],nivel='Informação' if k=='aprovar' else 'Aviso',de=o.person,para=str(f['agente']),texto=dict(aprovar='A entrega foi aceita',reprovar='A versão foi reprovada',ajustes='A entrega voltou para correção')[k])
    o.c.execute('UPDATE files SET situacao=%s,mudou=now() WHERE id=%s',(new,f['id']));marca(o.c,o.org,f['id'],f['versao'],f['hash'],o.person,ATO[k],dict(info,frase=phrase[k]));return dict(id=str(f['id']),situacao=new,frase=phrase[k])


def responder(o,args):
    """Resposta à dúvida do agente: o pedido volta para ele com o texto novo."""
    campos(args,('pedido','texto'));text=texto_de(args,'texto');require(len(text)>=3,422,'Escreva a resposta');r=trava(o,args['pedido']);require(r['autor'] in o.me or o.admin,403,'Quem responde é quem pediu o ajuste');require(r['situacao']=='Com dúvida',409,'Este pedido não espera resposta')
    o.c.execute("UPDATE file_requests SET situacao='Aberto',texto=%s,pergunta='',mudou=now() WHERE id=%s",(text,r['id']));f=acha(o,r['arquivo']);marca(o.c,o.org,f['id'],f['versao'],f['hash'],o.person,'Dúvida respondida',dict(texto=text,pedido=str(r['id'])));ajuste(o.c,o.org,r['agente'],r['id'],f,'retomada','Recebendo',de=o.person,para=str(r['agente']),texto='A dúvida foi respondida');return dict(id=str(r['id']),frase='O agente recebeu a resposta.')
def cancelar(o,args):
    """Desiste do pedido: o arquivo volta a esperar decisão."""
    campos(args,('pedido',),('texto',));r=trava(o,args['pedido']);require(r['autor'] in o.me or o.admin,403,'Quem cancela é quem pediu');require(r['situacao'] in ('Aberto','Com dúvida'),409,'Este pedido já terminou')
    o.c.execute("UPDATE file_requests SET situacao='Cancelado',mudou=now() WHERE id=%s",(r['id'],));f=acha(o,r['arquivo'],True);ajuste(o.c,o.org,r['agente'],r['id'],f,'cancelada','Ocioso',nivel='Aviso',de=o.person,texto='Pedido cancelado por uma pessoa')
    if f['situacao'] in ('Ajustes pedidos','Em revisão'):o.c.execute("UPDATE files SET situacao='Aguardando decisão',mudou=now() WHERE id=%s",(f['id'],))
    marca(o.c,o.org,f['id'],f['versao'],f['hash'],o.person,'Pedido cancelado',dict(texto=texto_de(args,'texto'),pedido=str(r['id'])));return dict(id=str(r['id']),frase='Pedido cancelado. O arquivo voltou a esperar uma decisão.')
def trava(o,id):
    try:id=uuid.UUID(str(id))
    except ValueError:require(False,404,'Pedido não encontrado')
    r=o.c.execute('SELECT * FROM file_requests WHERE id=%s FOR UPDATE',(id,)).fetchone();require(r,404,'Pedido não encontrado');return r


# ---------- O agente faz o ajuste ----------
TROCA=re.compile(r'(?:tro(?:car|que)|substitu(?:ir|a))\s+["“\'‘](.+?)["”\'’]\s+por\s+["“\'‘](.*?)["”\'’]',re.I)
def ajusta(raw,formato,texto):
    """Motor local de simulação: faz só trocas literais em arquivo de texto. O resto vira pergunta, sem inventar conteúdo."""
    if F.tipo(formato) not in ('Texto','Planilha') or formato in ('XLSX','XLS'):return None,'Só consigo mudar arquivos de texto. Pode enviar a próxima versão ou cancelar o pedido?'
    swaps=TROCA.findall(texto)
    if not swaps:return None,'Não entendi o que mudar. Escreva no formato: trocar "texto atual" por "texto novo".'
    text=F.decodifica(raw) or ''
    for a,b in swaps:
        if a not in text:return None,f'Não encontrei "{a[:80]}" no arquivo. Qual é o trecho exato?'
        text=text.replace(a,b)
    new=text.encode();return (new,'') if new!=raw else (None,'A troca pedida não muda nada. O que devo mudar?')
def ajuste(c,org,agente,pedido,f,fato,fase=None,**k):
    """O pedido de ajuste também é trabalho do agente."""
    import fatos
    fatos.registra(c,org,agente,'Ajuste de arquivo',f'arquivo-{pedido}',fato,fase,demanda=f['demanda'],**k)
def trabalha(c,project,org,r):
    f=c.execute('SELECT * FROM files WHERE id=%s FOR UPDATE',(r['arquivo'],)).fetchone();agent=str(r['agente']);who=dict(agente=agent,pedido=str(r['id']))
    import escopos
    with escopos.como_agente(c,agent):mine=c.execute('SELECT 1 FROM files WHERE id=%s',(r['arquivo'],)).fetchone()
    require(mine,409,'Este arquivo é de outro setor. Peça o compartilhamento na ficha do setor ou escolha um agente de lá')
    tell=lambda *a,**k:ajuste(c,org,agent,r['id'],f,*a,**k);ask=sha(r['texto'].encode())[:32];tell('iniciada','Lendo',marca='início',texto='Abriu o arquivo e o pedido',tentativa=1,info=dict(entrada=ask));tell('produção','Revisando',texto='Corrige a versão devolvida')
    raw,doubt=ajusta(conteudo(c,f),f['formato'],r['texto'])
    if doubt:c.execute("UPDATE file_requests SET situacao='Com dúvida',pergunta=%s,mudou=now() WHERE id=%s",(doubt,r['id']));marca(c,org,f['id'],f['versao'],f['hash'],None,'Agente perguntou',dict(who,texto=doubt));tell('pergunta','Com dúvida',marca='início',nivel='Aviso',de=agent,para=r['autor'],texto='Fez uma pergunta');return 'Com dúvida'
    h=guarda(c,org,raw);id,_=registra(c,org,nome=f['nome'],formato=f['formato'],tamanho=len(raw),hash=h,origem=dict(de='agente'),chave=f"ajuste|{r['id']}",agente=r['agente'],demanda=f['demanda'],execucao=f['execucao'],node=f['node'],grupo=f['grupo'],pedido=r['id'],sensibilidade=f['sensibilidade'],legenda=f['legenda'])
    c.execute("UPDATE file_requests SET situacao='Concluído',entrega=%s,mudou=now() WHERE id=%s",(id,r['id']));tell('entregue','Passando',de=agent,para=r['autor'],texto='Entregou a nova versão',info=dict(entrada=ask,resultado=h[:32]));tell('aguarda decisão','Aguardando aprovação',marca='início',de=agent,para=r['autor'],texto='Espera uma pessoa conferir');return 'Concluído'
def tick(connect):
    """Relógio do executor: pedidos de ajuste que esperam um agente, um por transação."""
    import gov116
    with connect() as db:found=people.system(db.cursor(row_factory=dict_row))
    for project,f in found.items():
        if not f.jobs or not f.active or not access.extras(project):continue
        seen=[]
        while True:
            try:
                with connect() as db:
                    c=db.cursor(row_factory=dict_row);people.enter(c,project,next(iter(f.jobs)));org=c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id']
                    r=c.execute("SELECT * FROM file_requests WHERE tipo='Ajuste' AND situacao='Aberto' AND agente IS NOT NULL AND id<>ALL(%s) ORDER BY criado,id LIMIT 1 FOR UPDATE SKIP LOCKED",(seen,)).fetchone()
                    if not r:break
                    seen.append(r['id']);a=roster.roster(c,org,project).get(str(r['agente']))
                    # Agente parado, encerrado ou suspenso por emergência: o pedido continua na fila.
                    if not a or a['status']!='Ativo' or gov116.blocked(c,project,agent=str(r['agente']),team=a['function']):continue
                    trabalha(c,project,org,r)
            except HTTPException as error:
                with connect() as db:c=db.cursor(row_factory=dict_row);people.enter(c,project,next(iter(f.jobs)));c.execute("UPDATE file_requests SET situacao='Com dúvida',pergunta=%s,mudou=now() WHERE id=%s",(str(error.detail)[:500],seen[-1]))
            except Exception as error:print('Ajuste de arquivo:',type(error).__name__,flush=True);break


# ---------- Portas ----------
LE=('lista','pastas','ver','texto','planilha','converter','trilha','demanda');GRAVA=dict(enviar=enviar,decidir=decidir,guardar=guardar,responder=responder,cancelar=cancelar)
def visto(project,person,f,ato):
    """A trilha é gravada à parte: vale também para quem só consulta. Rever em dez minutos conta uma vez."""
    with connect() as db:
        c=db.cursor(row_factory=dict_row);people.enter(c,project,person);org=c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id']
        if ato=='Visualizado' and c.execute("SELECT 1 FROM file_events WHERE arquivo=%s AND pessoa=%s AND ato=%s AND criado>now()-interval '10 minutes'",(f['id'],person,ato)).fetchone():return
        marca(c,org,f['id'],f['versao'],f['hash'],person,ato)
@router.post('/arquivos/{project}')
def arquivos(project:str,request:Request,body:dict|None=None):
    person=identity(request,project);body=dict(body or {});op=body.pop('op','lista');require(op in LE or op in GRAVA,404,'Consulta inexistente');writes=op in GRAVA
    def porta(db):
        c=db.cursor(row_factory=dict_row);access.reading(not writes);authorize(c,request,project,person,'Ler','demandas');o=olhar(c,project,person)
        if writes:
            require({'Editar','Executar'}&o.acts,403,'Seu perfil só consulta os arquivos')
            if access.ACTIVE:access.gate(c,project,person,'demandas',True,False,request.state.generation);o=olhar(c,project,person)
        return o
    if op=='converter':
        require(set(body)=={'id'},422,'Escolha um arquivo');f,_=copia(project,person,porta,body['id']);return dict(id=str(f['id']),convertido=True)
    if op in ('texto','planilha'):
        page,tab=body.get('pagina',1),body.get('aba',0);require(set(body)<={'id','pagina','aba'} and type(page) is int and 1<=page<=100000 and type(tab) is int and 0<=tab<F.ABAS,422,'Verifique os campos')
        with connect() as db:o=porta(db);f=acha(o,body.get('id'));require(modo(f) in (op,'convertido') and (modo(f)=='texto' or f['tipo']=='Planilha'),422,'Este arquivo não abre assim');raw=conteudo(o.c,f)
        if modo(f)=='convertido':f,raw=copia(project,person,porta,f['id'])
        out=F.texto(raw,f['formato'],page) if op=='texto' else F.planilha(raw,'XLSX' if f['formato']=='XLS' else f['formato'],tab,page)
        if page==1:visto(project,person,f,'Visualizado')
        return out
    with connect() as db:
        o=porta(db)
        if writes:return GRAVA[op](o,body)
        if op=='lista':return lista(o,body)
        if op=='pastas':return pastas(o,body)
        if op=='trilha':return trilha(o,body)
        if op=='demanda':campos(body,('demanda',));return dict(itens=da_demanda(o,body['demanda']))
        require(set(body)=={'id'},422,'Escolha um arquivo');return ver(o,body['id'])
def da_demanda(o,code,execucao=None):
    rows=o.c.execute("SELECT * FROM files WHERE demanda=%s AND (%s::bigint IS NULL OR execucao=%s) AND situacao<>'Substituído' ORDER BY criado DESC LIMIT 50",(code,execucao,execucao)).fetchall();return [linha(o,f) for f in rows if f['sensibilidade']=='Interna' or o.restrita]


FAIXA=re.compile(r'bytes=(\d*)-(\d*)$')
@router.get('/arquivo/{project}/{id}/{como}')
def binario_da_tela(project:str,id:str,como:str,request:Request):
    """Conteúdo binário. Sessão, fábrica, permissão e alcance são conferidos a cada pedido, inclusive em cada trecho de vídeo."""
    import sessao
    require(como in ('ver','baixar','legenda','miniatura'),404,'Arquivo não encontrado');require(request.headers.get('sec-fetch-site','same-origin') in ('same-origin','none'),403,'Abra o arquivo pela plataforma')
    with connect() as db:row=sessao.find(db.cursor(row_factory=dict_row),request.cookies.get(cookie_name),False)
    require(row and not row['must_change'],401,'Sua sessão terminou. Entre de novo');require(row['project']==project,404,'Arquivo não encontrado');person=row['person'];request.state.generation=row['generation']
    def porta(db):c=db.cursor(row_factory=dict_row);access.reading(True);authorize(c,request,project,person,'Ler','demandas');return olhar(c,project,person)
    head={'X-Content-Type-Options':'nosniff','Cache-Control':'no-store'};ranged=re.match(FAIXA,request.headers.get('range','')) if como=='ver' else None
    with connect() as db:
        o=porta(db);f=acha(o,id);how=modo(f)
        if como=='legenda':require(f['legenda'],404,'Este arquivo não tem legenda');return Response(f['legenda'],media_type='text/vtt; charset=utf-8',headers=head)
        if como=='miniatura':
            # Só para o cartão da lista: não conta como visualização e fica de fora o que é restrito ou pesado.
            require(how=='imagem' and f['sensibilidade']=='Interna' and f['tamanho']<=MINIATURA,404,'Sem miniatura');raw=conteudo(o.c,f);raw=F.svg(raw) if f['formato']=='SVG' else raw;return Response(raw,200,head,F.mime(f['formato']))
        if como=='baixar':require(f['sensibilidade']=='Interna' or o.exporta,403,'Baixar conteúdo restrito exige a permissão Exportar');raw=conteudo(o.c,f)
        elif how in ('audio','video'):
            size=f['tamanho'];a,b=(ranged[1],ranged[2]) if ranged else ('','');start=int(a) if a else max(0,size-int(b)) if b else 0;end=min(int(b) if a and b else size-1,size-1)
            if ranged and (start>=size or start>end):return Response(status_code=416,headers={**head,'Content-Range':f'bytes */{size}','Accept-Ranges':'bytes'})
            # Sem fim pedido, vai só um trecho: o reprodutor busca o resto conforme toca ou avança.
            if ranged:end=min(end,start+PARTE-1)
            raw=trecho(o.c,f,start,end-start+1)
        elif how in ('pdf','imagem'):
            raw=conteudo(o.c,f);require(how!='pdf' or not F.pdf_ativo(raw),422,'Este PDF não é mostrado por segurança')
            if f['formato']=='SVG':raw=F.svg(raw)
        else:require(how=='convertido' and f['tipo']=='Documento',422,'Este arquivo não é mostrado aqui')
    if como=='ver' and how=='convertido':f,raw=copia(project,person,porta,id);mime='application/pdf'
    else:mime=F.mime(f['formato']) if como=='ver' else 'application/octet-stream'
    if como=='baixar' or not ranged or start==0:visto(project,person,f,'Baixado' if como=='baixar' else 'Visualizado')
    plain=re.sub(r'[^A-Za-z0-9._ -]','_',f['nome']);head['Content-Disposition']=('attachment' if como=='baixar' else 'inline')+f"; filename=\"{plain}\"; filename*=UTF-8''{quote(f['nome'],safe='')}"
    if como=='ver' and how in ('audio','video'):
        head['Accept-Ranges']='bytes'
        if ranged:head['Content-Range']=f"bytes {start}-{end}/{f['tamanho']}";return Response(raw,206,head,mime)
    return Response(raw,200,head,mime)
