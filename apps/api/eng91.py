"""Etapa 91 · tecnologias com versões e compiladores, encaminhamento por evidência do projeto, compilação honesta e ADR versionado."""
import json,re
import evo,personas88
from catalog import digest,require

AREA='Engenharia e tecnologias'
# persona, versões catalogadas, compilador, sinais nos arquivos, legado?, compatibilidade
TECH={'Delphi':('dev-delphi',['7','2007','XE','10.4','11','12'],'dcc32 ou dcc64 (licenciado)',r'\.(dpr|dproj|dfm)$',True,'Antes do 2009 o texto é ANSI; não compila com Free Pascal sem ajuste'),
 'Free Pascal':('dev-freepascal',['3.0','3.2'],'fpc',r'\.(lpr|lpi|lfm)$',False,'Modo delphi cobre parte da linguagem; VCL não existe, usa LCL'),
 'Java e Spring':('dev-java',['8','11','17','21'],'javac e Maven ou Gradle',r'(\.java|pom\.xml)$',False,'Spring Boot 3 exige Java 17 e jakarta'),
 'C# e .NET':('dev-dotnet',['.NET Framework 4.8','8','9'],'dotnet',r'\.(cs|csproj|sln)$',False,'.NET Framework só roda em Windows'),
 'Python':('dev-python',['3.10','3.11','3.12','3.13'],'compilador embutido',r'\.py$',False,'Sintaxe verificada na versão deste ambiente'),
 'PHP e Laravel':('dev-php',['7.4','8.1','8.2','8.3'],'php e Composer',r'(\.php|composer\.json)$',False,'Cada Laravel exige uma versão mínima de PHP'),
 'TypeScript':('dev-typescript',['5.x'],'tsc',r'\.tsx?$',False,'Verificação de tipos separada do empacotamento'),
 'React':('dev-react',['17','18','19'],'vite ou equivalente',r'\.[jt]sx$',False,'A versão 19 remove APIs antigas'),
 'Angular':('dev-angular',['15','17','19'],'ng',r'angular\.json$',False,'Atualize uma versão principal por vez'),
 'Vue':('dev-vue',['2','3'],'vite ou equivalente',r'\.vue$',False,'Vue 2 chegou ao fim do suporte'),
 'Node.js':('dev-node',['18','20','22','24'],'node',r'package\.json$',False,'Prefira versão com suporte longo'),
 'JavaScript':('dev-javascript',['ES2017','ES2022'],'node',r'\.m?js$',False,'Confira o navegador mínimo'),
 'C++':('dev-cpp',['C++14','C++17','C++20'],'g++ ou clang++',r'\.(cpp|cc|hpp)$',False,'ABI depende do compilador'),
 'C':('dev-c',['C99','C11','C17'],'gcc ou clang',r'\.(c|h)$',False,'Tamanho de tipo varia por plataforma'),
 'Go':('dev-go',['1.22','1.23'],'go',r'(\.go|go\.mod)$',False,'Compatível para trás na versão 1'),
 'Rust':('dev-rust',['edição 2021','edição 2024'],'cargo',r'(\.rs|Cargo\.toml)$',False,'Declare a versão mínima'),
 'Flutter':('dev-flutter',['3.x'],'flutter',r'(\.dart|pubspec\.yaml)$',False,'Plugins variam por plataforma'),
 'Kotlin':('dev-kotlin',['1.9','2.x'],'kotlinc ou Gradle',r'\.kts?$',False,'Alinhe Kotlin, Gradle e JDK'),
 'Swift':('dev-swift',['5.x','6'],'swiftc ou Xcode',r'\.swift$',False,'Compilar para iOS exige macOS')}
WEB={'React','Angular','Vue','TypeScript','JavaScript'};SERVER={'Java e Spring','C# e .NET','Python','PHP e Laravel','Node.js','Go'}
RISKS={'legado':r'\.dfm$|vendor/|\.bpl$','integração':r'openapi|\.wsdl$|proto$','banco':r'\.sql$|migrations?/'}


def detect(files):
    out={}
    for name,(persona,_,_,pattern,_,_) in TECH.items():
        hits=[f for f in files if re.search(pattern,f,re.I)]
        if hits:out[name]=dict(persona=persona,files=hits[:5],count=len(hits))
    # Unidades .pas sozinhas não dizem qual compilador: sem .dpr ou .lpr a dúvida é registrada, nunca adivinhada.
    pas=[f for f in files if f.lower().endswith('.pas')]
    doubt='Arquivos .pas sem projeto .dpr ou .lpr: confirme se o compilador é Delphi ou Free Pascal' if pas and not ({'Delphi','Free Pascal'}&set(out)) else ''
    return out,doubt


def route(found,files,legacy):
    picks={}
    def add(p,why):picks.setdefault(p,[]).append(why)
    for t,i in found.items():add(i['persona'],f"{t}: {i['count']} arquivo(s), ex. {i['files'][0]}")
    names=set(found)
    if legacy or any(TECH[t][4] for t in names) or any(re.search(RISKS['legado'],f) for f in files):add('especialista-legados','sinais de sistema legado');add('especialista-refatoracao','mudança em código antigo pede passos pequenos')
    if names&WEB:add('engenheiro-frontend','há interface web')
    if names&SERVER:add('engenheiro-backend','há serviço no servidor')
    if names&WEB and names&SERVER:add('engenheiro-fullstack','tela e serviço no mesmo projeto')
    if any(re.search(RISKS['integração'],f) for f in files):add('arquiteto-integracao','há contrato de integração')
    if any(re.search(RISKS['banco'],f) for f in files):add('dba-multiplataforma','há alteração de banco')
    add('revisor-codigo','revisão independente obrigatória')
    return picks


def bases(x):
    import rag81
    return [b['alias'] for b in rag81.states(x.c,x.org,x.project).values() if b['active'] and b['owner']==x.actor]
def stack(x):
    """Liga a tecnologia do projeto a versão, compilador, ferramentas, padrões e base RAG do próprio autor."""
    x.check('Editar');t=x.pick('technology',list(TECH));base=x.args.get('base') or '';require(not base or base in bases(x),403,'Escolha uma base de conhecimento sua e ativa')
    old=x.items('tecnologia').get(t);x.save('tecnologia',dict(id=t,revision=(old or {}).get('revision',0)+1,version=x.pick('version',TECH[t][1]),compiler=x.text('compiler',120,2),tools=x.many('tools'),standards=x.text('standards',800,5),base=base,author=x.actor),'configurar tecnologia')
    return dict(tecnologia=t,versao=x.items('tecnologia')[t]['version'],atencao=TECH[t][5])


def project(x):
    x.check('Editar');files=[f.strip() for f in x.text('files',12000,3).splitlines() if f.strip()][:400];require(all(re.fullmatch(r'[\w .()@+/\\-]{1,200}',f) for f in files),422,'Um caminho por linha')
    found,doubt=detect(files);require(found or doubt,422,'Nenhuma tecnologia do catálogo foi reconhecida');items=personas88.personas(x);picks=route(found,files,bool(x.args.get('legacy')));missing=[p for p in picks if p not in items and not p.startswith('dba-')]
    require(not missing,409,'Instale o pacote Engenharia: faltam '+', '.join(missing))
    d=x.save('projeto',dict(name=x.text('name',80,3),files=files[:60],total=len(files),technologies={k:dict(v,version=x.items('tecnologia').get(k,{}).get('version','a confirmar')) for k,v in found.items()},doubt=doubt,team=[dict(persona=p,name=items[p]['name'] if p in items else 'DBA Multiplataforma',reasons=w) for p,w in picks.items()],builds={}),'encaminhar projeto')
    return dict(id=d['id'],tecnologias=list(found),duvida=doubt or 'nenhuma',equipe=[f"{t['name']}: {'; '.join(t['reasons'])}" for t in d['team']])


def build(x):
    """Só declara compilado o que foi verificado aqui. Sem compilador, a situação é pendente com o motivo."""
    x.check('Executar');d=x.get('projeto',x.text('id',20));tech=x.pick('technology',list(d['technologies']));source=x.args.get('source') or '';require(isinstance(source,str) and len(source)<=100000,413)
    if tech=='Python' and source:
        import sys
        try:compile(source,'<projeto>','exec',dont_inherit=True);r=dict(status='Sintaxe verificada',detail='Python '+sys.version.split()[0]+', sem executar o código')
        except (SyntaxError,ValueError) as e:r=dict(status='Falhou',detail=f"linha {getattr(e,'lineno','?')}: {getattr(e,'msg',e)}")
        r['hash']=digest(source)
    else:r=dict(status='Compilação pendente',detail='Envie o código para verificar a sintaxe' if tech=='Python' else f'{TECH[tech][2]} não está instalado neste ambiente')
    d=x.save('projeto',dict(d,builds={**d['builds'],tech:dict(r,by=x.actor,at=evo.now())}),'compilar');return dict(tecnologia=tech,**{k:v for k,v in r.items() if k!='hash'})
def external(x):
    """Resultado de compilação feita fora: exige evidência e outra pessoa para aceitar."""
    d=x.get('projeto',x.text('id',20));tech=x.pick('technology',list(d['technologies']));x.role('QA','Engenharia');require(d['builds'].get(tech,{}).get('status')=='Compilação pendente',409,'Só há registro externo para compilação pendente');x.independent(d)
    r=dict(status='Compilada fora do ForgeIA' if x.pick('result',['passou','falhou'])=='passou' else 'Falhou',detail=x.text('toolchain',120,3)+' · '+x.text('evidence',400,10),by=x.actor,at=evo.now(),external=True);x.save('projeto',dict(d,builds={**d['builds'],tech:r}),'compilação externa')
def ready(x):
    """Usado pela tela e pelas etapas de qualidade: qualquer pendência impede dizer que está compilado."""
    d=x.get('projeto',x.text('id',20));bad=[f"{t}: {d['builds'].get(t,{}).get('status','não verificada')}" for t in d['technologies'] if d['builds'].get(t,{}).get('status') not in ('Sintaxe verificada','Compilada fora do ForgeIA')];return dict(compilado=not bad,pendencias=bad)


def adr(x):
    x.check('Editar');slug=x.text('slug',40,3);require(re.fullmatch('[a-z][a-z0-9-]+',slug),422,'Identificador em minúsculas e hífen');old=[a for a in x.items('adr').values() if a['slug']==slug];base=max((a['version'] for a in old),default=0);require(x.num('base',0,999,0)==base,409,f'Há versão mais nova: v{base}')
    d=x.save('adr',dict(slug=slug,version=base+1,title=x.text('title',120,5),context=x.text('context',2000,10),decision=x.text('decision',2000,10),options=x.text('options',2000,5),consequences=x.text('consequences',2000,5),rollback=x.text('rollback',800,5),state='Proposta'),'propor ADR');return dict(id=d['id'],versao=d['version'])
def adr_decide(x):
    d=x.get('adr',x.text('id',20));require(d['state']=='Proposta',409);x.role('Engenharia');x.independent(d);ok=x.pick('result',['aceitar','recusar'])=='aceitar'
    if ok:
        for a in list(x.items('adr').values()):
            if a['slug']==d['slug'] and a['state']=='Aceita':x.save('adr',dict(a,state='Substituída',superseded=d['version']),'substituir ADR')
    x.save('adr',dict(d,state='Aceita' if ok else 'Recusada',decided=x.actor,note=x.text('note',400,3)),'decidir ADR')


def view(x):
    F=evo.field;cards=[]
    for d in sorted(x.items('projeto').values(),key=lambda d:d['created'],reverse=True)[:500]:
        e=dict(id=d['id']);techs=list(d['technologies']);cards.append(evo.card(d['name'],f"{d['total']} arquivos · {', '.join(t+' '+i['version'] for t,i in d['technologies'].items()) or 'tecnologia a confirmar'}",d['doubt'],badge='por '+d['author'],key=d['id'],actions=[evo.action('ready','Conferir compilação',**e)],table=evo.table(['Especialista','Motivo'],[[t['name'],'; '.join(t['reasons'])] for t in d['team']]),
            forms=([evo.form('build','Verificar compilação',F('technology','Tecnologia','text',techs),F('source','Código para sintaxe Python (opcional)','textarea',optional=True),extra=e),evo.form('external','Registrar compilação externa',F('technology','Tecnologia','text',techs),F('result','Resultado','text',['passou','falhou']),F('toolchain','Compilador e versão'),F('evidence','Evidência','textarea'),extra=e)] if techs else [])))
        cards[-1]['lines']+=[f"{t}: {b['status']} · {b['detail']}" for t,b in d['builds'].items()]
    return dict(title=AREA,intro='O encaminhamento mostra o arquivo que motivou cada escolha. Sem compilador, a situação fica pendente.',sections=[
        evo.section('Encaminhar projeto',forms=[evo.form('project','Encaminhar projeto',F('name','Nome'),F('files','Lista de arquivos, um caminho por linha','textarea',rows=8),F('legacy','Tratar como legado','checkbox'))]),evo.section(f'Projetos · {len(cards)}',cards=cards),
        evo.section('Decisões arquiteturais (ADR)',open=False,forms=[evo.form('adr','Propor decisão',F('slug','Identificador'),F('base','Versão atual (0 para nova)','number',value=0),F('title','Título'),F('context','Contexto','textarea'),F('decision','Decisão','textarea'),F('options','Alternativas','textarea'),F('consequences','Consequências','textarea'),F('rollback','Como voltar','textarea'))],
            cards=[evo.card(a['title'],a['decision'],'Alternativas: '+a['options'],'Consequências: '+a['consequences'],'Retorno: '+a['rollback'],badge=f"v{a['version']} · {a['state']}",key=a['id'],forms=[evo.form('adr_decide','Decidir',F('result','Decisão','text',['aceitar','recusar']),F('note','Motivo'),extra=dict(id=a['id']))] if a['state']=='Proposta' and x.job=='Engenharia' and a['author']!=x.actor else []) for a in sorted(x.items('adr').values(),key=lambda a:(a['slug'],-a['version']))[:500]]),
        evo.section('Tecnologias deste projeto',open=False,forms=[evo.form('stack','Configurar tecnologia',F('technology','Tecnologia','text',list(TECH)),F('version','Versão, conforme a tabela de compatibilidade'),F('compiler','Compilador ou executável'),F('tools','Ferramentas, separadas por vírgula'),F('standards','Padrões adotados','textarea'),F('base','Base de conhecimento','text',['']+bases(x),optional=True))],table=evo.table(['Tecnologia','Versão','Compilador','Ferramentas','Padrões','Base RAG'],[[t['id'],t['version'],t['compiler'],', '.join(t['tools']),t['standards'],t['base'] or 'sem base'] for t in x.items('tecnologia').values()])),
        evo.section('Tecnologias e compatibilidade','Versões catalogadas para seleção. Confira o suporte na fonte oficial.',open=False,table=evo.table(['Tecnologia','Versões','Compilador','Neste ambiente','Atenção'],[[k,', '.join(v[1]),v[2],'sintaxe' if k=='Python' else 'pendente',v[5]] for k,v in TECH.items()]))])


OPS={'stack':stack,'project':project,'build':build,'external':external,'ready':ready,'adr':adr,'adr_decide':adr_decide}
READS=('ready',)
