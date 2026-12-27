"""Projetos em React e React Native: modelos, quem pode receber a atividade, verificação isolada e evidência presa à revisão.
A verificação roda no serviço tools67, sem rede. O que não rodou aqui aparece como indisponível ou pendente, nunca como aprovado."""
import base64,gzip,io,json,re,time,zipfile
from pathlib import Path
import evo
from catalog import digest,require

PASTA=Path(__file__).parent/'modelos136';CI='Integração e entrega contínuas';ENG='Engenharia e tecnologias'
TIPOS={'React':dict(pasta='react',persona='dev-react',revisor='revisor-interface-web',ferramenta='Verificar projeto React',base='react',profissoes=('desenvolvedor-react','revisor-interface-web')),
       'React Native':dict(pasta='react-native',persona='dev-react-native',revisor='revisor-aplicativo-movel',ferramenta='Verificar projeto React Native',base='react-native',profissoes=('desenvolvedor-react-native','revisor-aplicativo-movel'))}
ETAPAS={'sintaxe':'Lê todos os arquivos de código','tipos':'Confere os tipos do TypeScript','qualidade':'Regras de hooks, acesso, segurança e pacotes','testes':'Testes de componente','compilar':'Monta o pacote','acessibilidade':'Confere a tela pronta','captura':'Fotografa a tela em 390 e 1280 px','nativa':'Compilação para Android e iOS'}
def _(k,*d):return dict(id=k,tipo=k,depende=list(d))
NOS={'React':[_('sintaxe'),_('tipos','sintaxe'),_('qualidade','sintaxe'),_('testes','sintaxe'),_('compilar','sintaxe'),_('acessibilidade','compilar'),_('captura','compilar'),_('pacote','tipos','qualidade','testes','compilar','acessibilidade','captura'),_('aprovacao','pacote')],
     'React Native':[_('sintaxe'),_('tipos','sintaxe'),_('qualidade','sintaxe'),_('testes','sintaxe'),_('compilar','sintaxe'),_('pacote','tipos','qualidade','testes','compilar'),_('nativa'),_('aprovacao','pacote')]}
NATIVA='Compilação nativa pendente. Android pede SDK e assinatura; iOS pede macOS, Xcode e conta de desenvolvedor'
ARQUIVO=re.compile(r'(?:[A-Za-z0-9_-][\w.-]*/){0,6}[A-Za-z0-9_-][\w.-]*\.(?:tsx?|jsx?|json|css|html|md|svg)',re.A)
SEGREDO=re.compile(r'''-----BEGIN [A-Z ]*PRIVATE KEY|\b(?:sk|pk|rk)_(?:live|test)_\w{8,}|\bsk-[\w-]{16,}|\bgh[pousr]_\w{16,}|\bxox[abprs]-[\w-]{10,}|\bAKIA[0-9A-Z]{12,}|\bAIza[\w-]{20,}|\beyJ[\w-]{10,}\.[\w-]{10,}\.|(?i:\b\w*(?:senha|password|passwd|secret|segredo|api_?key|token|private_?key))['"]?\s*(?::\s*string\s*)?[:=]\s*(['"`])[^\s'"`]{8,}\1''')


# ---------- Modelos e arquivos ----------
def modelo(tipo):
    raiz=PASTA/TIPOS[tipo]['pasta'];return {p.relative_to(raiz).as_posix():p.read_text() for p in sorted(raiz.rglob('*')) if p.is_file() and not p.name.startswith('.')}
def limpa(files):
    require(isinstance(files,dict) and 1<=len(files)<=60 and all(isinstance(k,str) and ARQUIVO.fullmatch(k) and '..' not in k and 'node_modules' not in k and isinstance(v,str) and len(v)<=30000 for k,v in files.items()),422,'Envie até 60 arquivos de texto (ts, tsx, js, jsx, json, css, html, md ou svg), com até 30 mil caracteres cada')
    require(sum(map(len,files.values()))<=90000,422,'O projeto passa de 90 mil caracteres');require('package.json' in files,422,'Falta o package.json na raiz')
    bad=next((k for k,v in files.items() if SEGREDO.search(v)),None);require(not bad,422,f'Há um segredo escrito em {bad}. O pacote é público: guarde o segredo no servidor e tire do código');return files


# ---------- Quem pode receber ----------
def falta(c,r,tipo,skills_=None,tools=None):
    """O que impede o agente de receber trabalho desta tecnologia. Vale o cadastro dele, não o nome nem a profissão."""
    import library,skills
    have=skills.records(c) if skills_ is None else skills_;tools=library.items(c) if tools is None else tools;alvo=TIPOS[tipo]['ferramenta'];out=[];certa=lambda i:tools.get(i,{}).get('adapter')==alvo
    if r['status']!='Ativo':out.append('não está ativo')
    if not any((s:=skills.serving(have,i)) and certa(s['tools']) for i in r['skill_ids']):out.append(f'sem habilidade de {tipo} em uso')
    mine=[i for i in r['tools'] if certa(i)]
    if not mine:out.append(f'sem a ferramenta {alvo}')
    elif not any(tools[i]['status']=='Publicado' and (not tools[i]['functions'] or r['function'] in tools[i]['functions']) for i in mine):out.append(f'a ferramenta {alvo} está fora de uso ou não é liberada para a função dele')
    return out
def da_demanda(c,project,code):
    """React ou React Native, conforme o último projeto encaminhado para a demanda."""
    row=c.execute("SELECT info FROM admin_log WHERE area=%s AND info->>'kind'='projeto' AND info->>'project'=%s AND info->>'env'=%s AND info->>'demand'=%s ORDER BY seq DESC LIMIT 1",(ENG,project,evo.ENV,code)).fetchone() if code else None
    return [t for t in TIPOS if row and t in row['info']['technologies']]
def escolhe(c,project,code,pool):
    """Filtro da fila. Devolve só quem tem habilidade e ferramenta; sem ninguém, diz o motivo de cada um."""
    import library,skills
    tipos=da_demanda(c,project,code)
    if not tipos:return pool
    require(len(tipos)==1,409,'A demanda junta página React e aplicativo React Native. Separe em duas, uma para cada agente');have,tools=skills.records(c),library.items(c);why={r['id']:falta(c,r,tipos[0],have,tools) for r in pool};fit=[r for r in pool if not why[r['id']]]
    require(fit,409,f'Nenhum agente pode receber esta demanda de {tipos[0]}. '+'; '.join(f"{r['label']}: {', '.join(why[r['id']])}" for r in pool[:6])+(f'; e mais {len(pool)-6}' if len(pool)>6 else ''));return fit


def sugere(c,p,skills_,tools):
    """O que a profissão sugere no cadastro do agente. Continua sendo sugestão: a pessoa marca."""
    t=next((t for t in TIPOS.values() if p['id'] in t['profissoes']),None)
    if not t:return p
    ids={i['id'] for i in tools.values() if i['adapter']==t['ferramenta']};return dict(p,habilidades=[s['id'] for s in skills_.values() if s['status']=='Ativa' and s['tools'] in ids],ferramentas=[i for i in ids if tools[i]['status']=='Publicado'])


# ---------- Do pedido à revisão ----------
def atividade(c,project,code):
    """A atividade de Programador mais nova da demanda e o agente que a recebeu."""
    import roster
    j=c.execute("SELECT id,version,state,audit FROM jobs WHERE project=%s AND code=%s AND specialty='Programador' ORDER BY id DESC LIMIT 1",(project,code)).fetchone();return (j,roster.owner(j)) if j else (None,None)
def vinculo(x,p):
    """Toda revisão nasce presa à demanda, à atividade e ao agente que pode fazê-la."""
    import roster
    j,key=atividade(x.c,x.project,p['demand']);require(j and key,409,f"Peça primeiro a atividade de Programador da demanda {p['demand']}");require(j['state'] not in ('cancelado','falhas'),409,f"A atividade da demanda {p['demand']} está em {j['state']}")
    r=roster.roster(x.c,x.org,x.project).get(key);require(r,409,'O agente da atividade não existe mais');why=falta(x.c,r,p['technology']);require(not why,409,f"{r['label']} não pode enviar {p['technology']}: {', '.join(why)}")
    return dict(technology=p['technology'],demand=p['demand'],job=j['id'],demand_version=j['version'],agent=dict(id=key,name=r['name'],code=r['code'],version=r['version']))
def comecar(x):
    """Cria o projeto a partir do modelo, encaminha a demanda e prepara a verificação."""
    import backlog,ci93,eng91
    x.check('Editar');tipo=x.pick('technology',list(TIPOS));code=x.text('demand',7,3);require(code in backlog.history(x.c),404,'Demanda não encontrada');y=x.of(CI);old=next((p for p in y.items('projeto').values() if p.get('demand')==code),None);require(not old,409,f'A demanda {code} já tem projeto: {(old or {}).get("name")}')
    files=limpa(modelo(tipo));ci=y.save('projeto',dict(name=x.text('name',60,3),files=files,sha=digest(files),test='',branches=['*'],coverage=dict(projeto=80,alterado=80),runner='tools67',environments=['laboratório'],state='Ativo',technology=tipo,demand=code),'cadastrar projeto',livre=('files',))
    x.args=dict(name=ci['name'],files='\n'.join(files),demand=code,ci=ci['id']);r=eng91.project(x);return dict(projeto=ci['name'],demanda=code,tecnologia=tipo,arquivos=len(files),equipe=r['equipe'],proximo='Peça a atividade de Programador da demanda e envie a primeira revisão em Integração e entrega')
def ultima(x,p):return next((r for r in reversed(list(x.items('execucao',CI).values())) if r['target']==p['id']),None)
def mudar(x):
    """Uma mudança por vez pela tela: troca, cria ou retira um arquivo da última revisão enviada."""
    import ci93
    x.check('Editar');p=x.get('projeto',x.text('id',20));require(p.get('technology'),409,'Este formulário vale para projetos React e React Native');last=ultima(x,p);files=dict((last or p)['files']);path=(x.args.get('path') or '').strip();text=x.args.get('content') or ''
    if path:
        require(ARQUIVO.fullmatch(path),422,'Escreva o caminho como src/telas/Lista.tsx')
        if x.args.get('remove') is True:require(files.pop(path,None) is not None,404,'Este arquivo não existe no projeto')
        else:require(isinstance(text,str) and text.strip(),422,'Escreva o conteúdo do arquivo');files[path]=text
    x.args=dict(id=p['id'],type=x.pick('type',['commit','pr'],'pr'),branch=x.args.get('branch') or 'mudanca',files=files);return ci93.push(x)
def executa(tipo,files):
    """Resultado de cada etapa. Falha do executor vira indisponível; quem decide isso é a integração."""
    import tech67
    o=tech67.sidecar('react',json.dumps(dict(tipo=tipo,arquivos=files)));r={k:o[k] for k in ETAPAS if k in o}
    if tipo=='React Native':r['nativa']=dict(status='pendente',log=NATIVA)
    for v in r.values():v['log']=evo.mask(v['log'])[:1800]
    r['_guarda']=dict(capturas=o.get('capturas') or {},pacote={k:base64.b64encode(gzip.compress(v.encode(),mtime=0)).decode() for k,v in (o.get('pacote') or {}).items()},versoes=o['versoes'],navegador=o.get('navegador',''));return r
def guarda(x,run,dados):
    """Capturas e pacote ficam fora do diário, no mesmo lugar dos anexos."""
    import mem107
    mem107.put(x,run,'anexo',dados,'execucao:'+run)
def motivo(x,code,sha,dig):
    """Portão da qualidade: a evidência precisa ser da última revisão da demanda, com todas as etapas cumpridas."""
    p=next((p for p in x.items('projeto',CI).values() if p.get('demand')==code),None)
    if not p:return ''
    r=ultima(x,p)
    if not r:return f"O projeto {p['technology']} ainda não teve revisão verificada"
    if sha!=r['sha'] or dig!=r.get('digest'):return f"A evidência não é da última revisão enviada ({r['sha'][:12]})" if r.get('digest') else f"A revisão {r['sha'][:12]} não gerou pacote: {resumo(r)}"
    return '' if r['state'] in ('Aguardando aprovação','Pacote aprovado') else f"A revisão {r['sha'][:12]} está {r['state'].lower()}: {resumo(r)}"
def feitas(r):
    """As etapas na ordem em que acontecem: o banco guarda sem ordem."""
    return [(n['id'],r['stages'][n['id']]) for n in r['nodes'] if n['id'] in r['stages']]
def resumo(r):return ', '.join(f"{k} {v['status']}" for k,v in feitas(r) if v['status'] in ('falhou','indisponível','sem teste')) or r['state'].lower()


# ---------- Entrega ----------
def relatorio(r):
    linhas=[f"# {r['name']} · revisão {r['sha'][:12]}",'',f"- Demanda: {r['demand']}, versão {r['demand_version']}",f"- Atividade: {r['job']}",f"- Agente: {r['agent']['name']} ({r['agent']['code']}), cadastro v{r['agent']['version']}",f"- Tecnologia: {r['technology']}",f"- Situação: {r['state']}",f"- Revisão: `{r['sha']}`",*([f"- Pacote: `{r['digest']}`"] if r.get('digest') else []),'','| Etapa | Situação | O que foi visto |','|---|---|---|']
    linhas+=[f"| {k} | {v['status']} | {' / '.join(v['log'].split(chr(10)))[:300].replace('|','/')} |" for k,v in feitas(r)];cases=r['stages'].get('testes',{}).get('cases') or []
    if cases:linhas+=['','## Testes','',*[f"- {c['status']}: {c['name']}" for c in cases]]
    if r['technology']=='React Native':linhas+=['','## O que falta','',NATIVA+'.']
    return '\n'.join(linhas)+'\n'
def arquivos(x):
    """Código, relatório, capturas e pacote em um arquivo só, com a situação real escrita dentro."""
    import mem107
    r=x.get('execucao',x.text('id',20));require(r.get('technology') and r['stages'],409,'Esta execução ainda não tem arquivos');g=mem107.body(x,r['id']) or {};out={'codigo/'+k:v.encode() for k,v in r['files'].items()};out['RELATORIO.md']=relatorio(r).encode()
    out|={f'capturas/{k}.png':base64.b64decode(v) for k,v in (g.get('capturas') or {}).items()}|{'pacote/'+k:gzip.decompress(base64.b64decode(v)) for k,v in (g.get('pacote') or {}).items()}
    out['EVIDENCIA.json']=json.dumps(dict(demanda=r['demand'],atividade=r['job'],agente=r['agent'],revisao=r['sha'],digest=r.get('digest'),situacao=r['state'],versoes=g.get('versoes'),etapas={k:v['status'] for k,v in r['stages'].items()}),ensure_ascii=False,indent=1).encode()
    b=io.BytesIO()
    with zipfile.ZipFile(b,'w',zipfile.ZIP_DEFLATED) as z:
        for k,v in sorted(out.items()):z.writestr(zipfile.ZipInfo(k,(2026,1,1,0,0,0)),v)
    return dict(name=f"{r['demand']}-{r['sha'][:12]}.zip",content=base64.b64encode(b.getvalue()).decode(),info=dict(situacao=r['state'],arquivos=len(out),capturas=len(g.get('capturas') or {})))
def baixar_modelo(x):
    tipo=x.pick('technology',list(TIPOS));b=io.BytesIO()
    with zipfile.ZipFile(b,'w',zipfile.ZIP_DEFLATED) as z:
        for k,v in modelo(tipo).items():z.writestr(zipfile.ZipInfo(k,(2026,1,1,0,0,0)),v)
    return dict(name='modelo-'+TIPOS[tipo]['pasta']+'.zip',content=base64.b64encode(b.getvalue()).decode(),info=dict(tecnologia=tipo,dados='inventados'))


# ---------- Cadastros prontos para conferir ----------
def habilidades(tipo):
    out=[]
    for bloco in (PASTA/f"habilidades-{TIPOS[tipo]['pasta']}.md").read_text().split('=== ')[1:]:
        m=re.fullmatch(r'(.+)\nfinalidade: (.+)\nfontes: (.+)\ninstrucoes:\n(.+?)\nexemplos: (.+)\ntestes: (.+)\n?',bloco,re.S);out.append(dict(name=m[1],purpose=m[2],sources=m[3],instructions=m[4],examples=m[5],tests=m[6].strip()))
    return out
def preparar(x):
    """Deixa ferramenta, fontes, habilidades e base como rascunho. Conferir, publicar e ativar é trabalho de pessoas."""
    import admin,access,library,skills,editor47,rag81
    tipo=x.pick('technology',list(TIPOS));t=TIPOS[tipo];feito,proximo=[],[]
    def op(area,o,**a):return admin.manage(x.c,x.project,x.actor,admin.Operation(area=area,op=o,args=a,expected=access.version(x.c)))
    tools=[i for i in library.items(x.c).values() if i['adapter']==t['ferramenta']];tool=next((i for i in tools if i['status']=='Publicado'),None)
    if not tools:i=op(library.AREA,'draft',name=t['ferramenta'],tab='Ferramentas',adapter=t['ferramenta'],about=library.SOBRE[t['ferramenta']],functions=['Programador','QA'])['id'];op(library.AREA,'validate',id=i);feito.append('Ferramenta '+t['ferramenta'])
    if not tool:proximo.append('Outra pessoa confere e publica a ferramenta em Ferramentas. Depois, prepare de novo para receber as habilidades')
    else:
        have={s['name'] for s in skills.records(x.c).values()};new=[h for h in habilidades(tipo) if h['name'] not in have]
        for h in new:op(skills.AREA,'draft',**h,variables='demanda,projeto',tools=tool['id'],contracts=f'Entrada: demanda aprovada e projeto {tipo}. Saída: revisão verificada, com relatório.',scope='Perfil',target='Desenvolvedor '+tipo)
        if new:feito.append(f'{len(new)} habilidades de {tipo}')
        if any(s['status']=='Rascunho' and s['tools']==tool['id'] for s in skills.records(x.c).values()):proximo.append('Outra pessoa da Engenharia aprova as habilidades e alguém as ativa')
    slug='fontes-'+t['base'];live=slug in editor47.published(x.c)
    if not live and not any(d['slug']==slug for d in editor47.records(x.c).values()):op(editor47.AREA,'draft',document=dict(slug=slug,folder='Fontes oficiais',title=f'{tipo}: fontes oficiais',kind='Manual',priority=3,markdown=(PASTA/f"fontes-{t['base']}.md").read_text(),rag={}),base=0);feito.append('Documento com as fontes oficiais')
    if not live:proximo.append('Outra pessoa publica o documento de fontes. Depois, prepare de novo para criar a base')
    else:
        alias='fontes-'+t['base'];s=rag81.states(x.c,x.org,x.project).get(alias)
        if not s:
            op(rag81.AREA,'wizard',alias=alias,name=f'{tipo}: fontes oficiais',description='Documentação oficial resumida, com página, versão e data',owner=x.actor,sensitivity='Interna',retention=365);r=op(rag81.AREA,'incluir',alias=alias,documento=slug);feito.append('Base de conhecimento com as fontes');x.after.append(lambda p=x.project,a=x.actor,r=r:r.get('ticket') and rag81.schedule(p,a,r))
    if not proximo:proximo.append('Cadastre o agente em Pessoas e agentes, com a profissão, as habilidades, a ferramenta e a base')
    return dict(preparado=feito or ['Nada novo: o que existe foi mantido'],proximo=proximo)


# ---------- Tela ----------
def secao(x):
    import backlog,library,skills
    F=evo.field;tools=library.items(x.c);have=skills.records(x.c);rows=[]
    for tipo,t in TIPOS.items():
        mine=[i for i in tools.values() if i['adapter']==t['ferramenta']];ids={i['id'] for i in mine};k=[s for s in have.values() if s['tools'] in ids];rows.append([tipo,'em uso' if any(i['status']=='Publicado' for i in mine) else 'espera publicação' if mine else 'não preparada',f"{sum(s['status']=='Ativa' for s in k)} de {len(habilidades(tipo))} ativas"])
    limites=[['Regras de código, segurança e acesso','roda aqui','roda aqui'],['Tipos do TypeScript','roda aqui, em modo estrito','roda aqui, em modo estrito'],['Testes de componente','roda aqui, no navegador isolado','roda aqui, sem aparelho'],['Pacote de JavaScript','roda aqui','roda aqui, para Android e iOS'],['Capturas de tela','roda aqui, em 390 e 1280 px','sem prévia no navegador'],['Instalador Android','não se aplica','Compilação nativa pendente: pede SDK e assinatura'],['Aplicativo iOS','não se aplica','Compilação nativa pendente: pede macOS, Xcode e conta de desenvolvedor'],['Publicação em loja','não se aplica','fora do ForgeIA']]
    return evo.section('React e React Native','Uma revisão só chega à aprovação com todas as etapas cumpridas. A verificação roda isolada e sem internet: menos de um minuto por revisão.',
        forms=[evo.form('comecar','Começar projeto pelo modelo',F('technology','Tecnologia','text',list(TIPOS)),F('name','Nome do projeto'),F('demand','Código da demanda',help='Exemplo: D01. A demanda precisa existir.')),evo.form('preparar','Preparar habilidades, ferramenta e fontes',F('technology','Tecnologia','text',list(TIPOS)),confirm='Cria rascunhos. Outra pessoa confere antes de qualquer uso.'),evo.form('baixar_modelo','Baixar modelo',F('technology','Tecnologia','text',list(TIPOS)))],
        cards=[evo.card('O que está preparado','A demanda só vai para agente com habilidade e ferramenta da tecnologia dela.',key='preparo136',table=evo.table(['Tecnologia','Ferramenta','Habilidades'],rows)),evo.card('O que é verificado aqui','Pendente nunca conta como aprovado.',key='limites136',table=evo.table(['Verificação','React','React Native'],limites))])
def situacao(x,d,tipo):
    """Resposta honesta para a conferência de compilação do projeto."""
    p=x.items('projeto',CI).get(d.get('ci') or '');r=p and p['technology']==tipo and ultima(x,p)
    if tipo=='React Native':return dict(status='Compilação nativa pendente',detail=(f"revisão {r['sha'][:12]}: {resumo(r)}. " if r else '')+NATIVA)
    if r and r['state']=='Pacote aprovado':return dict(status='Verificada no ForgeIA',detail=f"revisão {r['sha'][:12]}",hash=r['sha'])
    return dict(status='Compilação pendente',detail=f"revisão {r['sha'][:12]}: {resumo(r)}" if r else 'Nenhuma revisão verificada. Comece pelo modelo e envie a mudança em Integração e entrega')
