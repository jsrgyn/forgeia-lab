"""Etapa 98 · registro local de artefatos imutáveis. O mesmo digest percorre os canais; nada é recompilado nem executado."""
import base64,hashlib,io,json,re,struct,zipfile
import evo,ci93,qual96,sec97
from catalog import digest,require

AREA='Artefatos e versões';STORE=AREA+' · conteúdo'
TYPES=['Pacote Python','Pacote npm','Pacote Java','Imagem OCI','Executável','DLL','Instalador','SQL','Documentação','Manual','Relatório de teste','Pacote semanal']
CHANNELS=['laboratório','homologação','produção'];MAX=400_000
SEMVER=re.compile(r'(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z.-]+))?(?:\+[0-9A-Za-z.-]+)?')
CONNECTORS={'Harbor':(['Imagem OCI'],'GET /api/v2.0/projects/{projeto}/repositories/{repo}/artifacts/{digest}','PUT /v2/{projeto}/{repo}/manifests/{versao}'),'Nexus Repository':(['Pacote npm','Pacote Python','Pacote Java','Imagem OCI','Instalador'],'GET /service/rest/v1/search?sha256={digest}','POST /service/rest/v1/components?repository={repo}'),'GitHub Packages':(['Pacote npm','Pacote Java','Imagem OCI'],'GET /orgs/{org}/packages/{tipo}/{nome}/versions','conforme o cliente do formato'),'Repositório interno':(TYPES,'GET {base}/{nome}/{versao}','PUT {base}/{nome}/{versao}')}


def inspect(kind,raw,name):
    """Lê só cabeçalhos. Binário nunca é carregado nem executado."""
    out=dict(size=len(raw))
    if raw[:2]==b'MZ' and len(raw)>=64:
        off=struct.unpack_from('<I',raw,60)[0]
        if raw[off:off+4]==b'PE\0\0':
            m,_,_,_,_,_,ch=struct.unpack_from('<HHIIIHH',raw,off+4);out.update(format='PE',platform={0x14c:'Windows 32 bits',0x8664:'Windows 64 bits',0xaa64:'Windows ARM64'}.get(m,hex(m)),dll=bool(ch&0x2000))
    elif raw[:8]==b'\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1':out['format']='MSI (documento composto)'
    elif raw[:4]==b'\x7fELF':out['format']='ELF'
    elif raw[:2]==b'PK':
        try:
            with zipfile.ZipFile(io.BytesIO(raw)) as z:
                n=z.infolist();require(len(n)<=2000 and sum(i.file_size for i in n)<=50_000_000 and not any(i.filename.startswith('/') or '..' in i.filename.split('/') for i in n),422,'Pacote compactado inseguro');out.update(format='ZIP',files={i.filename:hashlib.sha256(z.read(i)).hexdigest()[:16] for i in n[:300]})
        except zipfile.BadZipFile:require(False,422,'Pacote compactado inválido')
    if kind=='DLL':require(out.get('dll'),422,'O arquivo não é uma DLL')
    if kind=='Executável':require(out.get('format') in ('PE','ELF') and not out.get('dll'),422,'O arquivo não é um executável reconhecido')
    if kind=='Instalador':require(out.get('format','').startswith(('PE','MSI')),422,'Instalador precisa ser PE ou MSI')
    return out
def content(x,ident):
    r=x.c.execute("SELECT info->>'body' b FROM admin_log WHERE area=%s AND info->>'id'=%s AND info->>'project'=%s AND info->>'env'=%s ORDER BY seq LIMIT 1",(STORE,ident,x.project,evo.ENV)).fetchone();require(r,404,'Conteúdo fora do registro local');return base64.b64decode(r['b'])
def key(v):m=SEMVER.fullmatch(v);return (*map(int,m.groups()[:3]),m[4] is None,m[4] or '')


def store(x,raw,name,version,kind,platform,**meta):
    require(re.fullmatch('[a-z0-9][a-z0-9._-]{1,60}',name),422,'Nome: minúsculas, números, ponto e hífen');require(SEMVER.fullmatch(version),422,'Versão semântica, como 1.4.0 ou 1.4.0-rc.1');dig='sha256:'+hashlib.sha256(raw).hexdigest();old=next((a for a in x.items('artefato').values() if (a['name'],a['version'],a['platform'])==(name,version,platform)),None)
    if old:require(old['digest']==dig,409,f"A versão {version} já existe com outro digest. Publique uma versão nova");return dict(id=old['id'],digest=dig,repetido=True)
    info=inspect(kind,raw,name);a=x.save('artefato',dict(name=name,version=version,type=kind,platform=platform,digest=dig,info=info,channel=CHANNELS[0],promotions=[],protected=False,archived=False,readers=['Produto','Autoria','Engenharia','QA','Operações'],**meta),'publicar artefato')
    x.log(x.c,x.org,x.actor,STORE,'guardar conteúdo',dict(evo=1,project=x.project,env=evo.ENV,kind='conteudo',id=a['id'],digest=dig,body=base64.b64encode(raw).decode()));return dict(id=a['id'],digest=dig,repetido=False)
def from_ci(x):
    x.check('Executar');r=x.get('execucao',x.text('run',20),ci93.AREA);require(r['state']=='Pacote aprovado',409,'Só pacote aprovado na integração');p=x.get('projeto',r['target'],ci93.AREA);d,raw=ci93.package(r['files'],p['name'],r['sha'][:12]);require(d==r['digest'],409,'Digest divergente da aprovação')
    return store(x,raw,x.text('name',60,2),x.text('version',40,5),'Pacote npm' if r.get('technology') else 'Pacote Python','qualquer',commit=r['sha'],provenance=dict(origem='Integração contínua',execucao=r['id'],pipeline=r['pipeline'],autor=r['author'],aprovador=r['decided']),deps=x.many('deps'),retention=x.num('retention',30,3650,365))
def upload(x):
    x.check('Editar')
    try:raw=base64.b64decode(x.args.get('file') or '',validate=True)
    except ValueError:require(False,422,'Arquivo inválido')
    require(0<len(raw)<=MAX,413,'Arquivo até 400 KB no registro local');return store(x,raw,x.text('name',60,2),x.text('version',40,5),x.pick('type',TYPES),x.text('platform',60,2),commit=x.args.get('commit') or '',provenance=dict(origem='Envio manual',autor=x.actor),deps=x.many('deps'),retention=x.num('retention',30,3650,365))
def verify(x,a):
    raw=content(x,a['id']);d='sha256:'+hashlib.sha256(raw).hexdigest();require(d==a['digest'],409,'Conteúdo divergente do digest registrado: uso bloqueado');return raw
def download(x):a=x.get('artefato',x.text('id',20));require(x.job in a['readers'],403,'Sem leitura deste artefato');raw=verify(x,a);return dict(name=f"{a['name']}-{a['version']}",content=base64.b64encode(raw).decode(),info=dict(digest=a['digest'],conferido=True))
def blockers(x,a,demands):
    why=[]
    for d in demands:
        ok,m=qual96.cleared(x,d,a['commit'],a['digest']);why+=[] if ok else [f'{d}: {m}']
    return why+([] if demands else ['Informe ao menos uma demanda com decisão de qualidade'])+sec97.assess(x,a['digest'],'imagem' if a['type']=='Imagem OCI' else True)[1]
def promote(x):
    """Mesmo digest, próximo canal. Produção só é liberada pela publicação autorizada na etapa 100."""
    x.role('QA','Operações');a=x.get('artefato',x.text('id',20));x.independent(a);i=CHANNELS.index(a['channel']);require(i<1,409,'Produção exige publicação autorizada em Publicações');verify(x,a);why=blockers(x,a,x.many('demands'));require(not why,409,'Promoção bloqueada: '+'; '.join(why[:5]))
    x.save('artefato',dict(a,channel=CHANNELS[i+1],demands=x.many('demands'),promotions=a['promotions']+[dict(to=CHANNELS[i+1],by=x.actor,at=evo.now(),digest=a['digest'])]),'promover');return dict(canal=CHANNELS[i+1],digest=a['digest'])
def compare(x):
    a,b=x.get('artefato',x.text('id',20)),x.get('artefato',x.text('other',20));f,g=a['info'].get('files',{}),b['info'].get('files',{});return dict(mesmo_conteudo=a['digest']==b['digest'],versoes=[a['version'],b['version']],tamanho=[a['info']['size'],b['info']['size']],incluidos=sorted(set(g)-set(f)),removidos=sorted(set(f)-set(g)),alterados=sorted(k for k in f if k in g and f[k]!=g[k]),dependencias_novas=sorted(set(b['deps'])-set(a['deps'])),dependencias_retiradas=sorted(set(a['deps'])-set(b['deps'])))
def protect(x):x.role('Operações');a=x.get('artefato',x.text('id',20));x.save('artefato',dict(a,protected=x.args.get('protected') is True),'proteger para retorno')
def archive(x):
    """Arquivar esconde da seleção. O conteúdo permanece; o que serve ao retorno não pode ser arquivado."""
    x.role('Operações');a=x.get('artefato',x.text('id',20));same=sorted((k for k in x.items('artefato').values() if k['name']==a['name'] and k['platform']==a['platform'] and k['channel']!=CHANNELS[0] and not k['archived']),key=lambda k:key(k['version']))[-2:];require(not a['protected'] and a['id'] not in [k['id'] for k in same],409,'Artefato necessário ao retorno');x.save('artefato',dict(a,archived=True),'arquivar')
def readers(x):x.role('Operações','Produto');a=x.get('artefato',x.text('id',20));r=x.many('readers',['Produto','Autoria','Engenharia','QA','Operações']);require('Operações' in r,422,'Operações precisa manter a leitura');x.save('artefato',dict(a,readers=r),'definir leitores')
def contract(x):n=x.pick('connector',list(CONNECTORS));t=x.pick('type',TYPES);f=CONNECTORS[n];require(t in f[0],409,f'{n} não atende {t} neste mapeamento');return dict(consultar=f[1],publicar=f[2],situacao='Contrato local: nada foi enviado')


def view(x):
    F=evo.field;A=sorted((a for a in x.items('artefato').values() if not a['archived']),key=lambda a:a['created'],reverse=True)[:500];runs=[r for r in x.items('execucao',ci93.AREA).values() if r['state']=='Pacote aprovado'][-20:];sel=[dict(id=a['id'],name=a['name']+' '+a['version']) for a in A];cards=[]
    for a in A:
        e=dict(id=a['id']);signed=any(s['digest']==a['digest'] for s in x.items('assinatura',sec97.AREA).values());forms=[evo.form('compare','Comparar',F('other','Com','text',sel),extra=e)]
        if a['channel']==CHANNELS[0] and x.job in ('QA','Operações') and a['author']!=x.actor:forms.append(evo.form('promote','Promover para homologação',F('demands','Demandas, separadas por vírgula'),extra=e))
        if x.job=='Operações':forms.append(evo.form('protect','Proteção para retorno',F('protected','Manter protegido','checkbox',value=a['protected']),extra=e))
        cards.append(evo.card(f"{a['name']} {a['version']}",f"{a['type']} · {a['info'].get('platform',a['platform'])} · {a['info']['size']} bytes",a['digest'],f"Origem: {a['provenance']['origem']} · {a['commit'][:12] or 'sem commit'}",'Dependências: '+', '.join(a['deps']) if a['deps'] else '',('Assinado' if signed else 'Sem assinatura')+(' · protegido para retorno' if a['protected'] else ''),badge=a['channel'],key=a['id'],actions=[evo.action('download','Conferir e baixar',**e)]+([evo.action('archive','Arquivar',True,**e)] if x.job=='Operações' else []),forms=forms))
    return dict(title=AREA,intro='Uma versão publicada não muda. A promoção leva o mesmo arquivo, sem recompilar.',sections=[evo.section('Publicar',forms=[evo.form('from_ci','Publicar pacote aprovado',F('run','Execução','text',[dict(id=r['id'],name=f"{r['name']} · {r['sha'][:8]}") for r in runs]),F('name','Nome'),F('version','Versão semântica',value='1.0.0'),F('deps','Dependências',optional=True)),evo.form('upload','Enviar arquivo',F('name','Nome'),F('version','Versão semântica'),F('type','Tipo','text',TYPES),F('platform','Plataforma'),F('deps','Dependências',optional=True),F('file','Arquivo (até 400 KB)','file'))]),evo.section(f'Catálogo · {len(cards)}',cards=cards),
        evo.section('Repositórios externos','Nenhuma conta foi conectada.',open=False,forms=[evo.form('contract','Ver pedido',F('connector','Repositório','text',list(CONNECTORS)),F('type','Tipo','text',TYPES))],table=evo.table(['Repositório','Formatos','Situação'],[[k,', '.join(v[0]) if len(v[0])<len(TYPES) else 'todos','contrato local'] for k,v in CONNECTORS.items()]))])


OPS={k:globals()[k] for k in ('from_ci','upload','download','promote','compare','protect','archive','readers','contract')}
READS=('download','compare','contract')
