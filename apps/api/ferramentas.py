"""Ferramentas que um agente pode usar durante o trabalho: um registro só, uma permissão só. Cada chamada é conferida aqui, no servidor, em sete camadas: o que o modelo pede é só um pedido.
Ferramenta com efeito não o repete: a chamada tem uma chave, e quem retoma acha o que já foi feito."""
import ast,base64,csv,io,json,math,operator,re,time
from dataclasses import dataclass,field,replace
from pathlib import Path
from fastapi import HTTPException
import access,backlog,esquema,evo,kits57,rag81,roster,sec97,skills68
from catalog import digest,require
from psycopg.types.json import Jsonb

AREA='Ferramentas dos agentes'
TEXTO=6000   # letras do resultado que voltam ao modelo
LEITURA,LOCAL,FORA=kits57.RISKS
ACAO={LEITURA:'ler com ferramenta',LOCAL:'gravar com ferramenta',FORA:'agir fora com ferramenta'}
PASTA=Path(__file__).resolve().parent/'proprias'
_obj=lambda **k:dict(type='object',properties=k,required=list(k),additionalProperties=False)
_op=lambda fixos,**k:dict(type='object',properties=k,required=list(fixos),additionalProperties=False)
_s=lambda d,n=2000,**k:dict(type='string',description=d,maxLength=n,**k)


class Negada(Exception):
    """O modelo pediu algo que este agente não pode ou não sabe usar. A frase volta para ele. `regra`: quando é barreira de permissão, vai para a trilha. `camada`: qual das sete negou."""
    def __init__(e,frase,regra='',camada='',incerto=False):super().__init__(frase);e.regra,e.camada,e.incerto=regra,camada,incerto
@dataclass(frozen=True)
class Ferramenta:
    """O contrato de toda ferramenta. `funcao(u,args)` devolve o resultado; se `isolada`, devolve o que rodar fora da transação."""
    nome:str
    rotulo:str
    descricao:str
    entrada:dict
    funcao:object=None
    saida:dict=field(default_factory=lambda:dict(type='object'))
    risco:str=LEITURA
    escopos:tuple=()          # alcance que ela usa, dito para a pessoa
    tempo:int=10              # segundos
    tamanho:int=TEXTO
    custo:str='zero'
    repetivel:bool=True       # repetir não faz efeito duplo
    origem:str='ferramenta'   # de quem é o texto que ela devolve
    fonte:str='Pronta'
    versao:str='1'
    id:str=''                 # como o cadastro do agente a guarda; vazio é o próprio nome
    trabalho:bool=False       # parte de todo trabalho: não precisa ser entregue ao agente
    rascunho:bool=False       # grava só na área da tarefa, como sugestão para uma pessoa
    pessoa:bool=False         # toda chamada espera uma pessoa, seja qual for a política
    limites:dict=field(default_factory=dict)   # argumento → tipo de limite que a fábrica pode pôr
    falta:str=''              # por que ainda não pode ser usada
    prepara:object=None       # escreve o rascunho que a pessoa vai aprovar e devolve o número dele; o conteúdo não vai ao diário
    @property
    def chave(t):return t.id or t.nome
    def oferta(t):return dict(nome=t.nome,rotulo=t.rotulo,descricao=t.descricao,parametros=t.entrada,efeito=t.risco!=LEITURA,origem=t.origem,mostra=[k for k,v in t.entrada.get('properties',{}).items() if k in t.limites or 'enum' in v],**(dict(sigilo=True) if t.prepara else {}))
@dataclass
class Uso:
    """Quem chama, em que trabalho e com que alcance."""
    x:object
    job:dict
    agente:str
    klass:str
    ref:str=''
    origens:tuple=()
    ajustes:dict=field(default_factory=dict)
    aprovou:str=''
    @property
    def tarefa(u):return ((u.job.get('payload') or {}).get('tarefa') or {})
    @property
    def area(u):return u.job['code']+(f"/{t}" if (t:=u.tarefa.get('apelido')) else '')


# ---------- Bases, habilidades e o que é do trabalho ----------
def bases(x,agente,klass):
    """Bases que o agente alcança e que cabem na classe combinada para este trabalho. Devolve também quantas ficaram de fora pela classe."""
    import motor
    pool=rag81.agents(x.c,x.org,x.project);own=[s for s in rag81.states(x.c,x.org,x.project).values() if s['active'] and rag81.allowed(x.actor,s,agente,pool)];top=sec97.CLASSES.index(klass)
    ok=[s for s in own if sec97.CLASSES.index(motor.CLASSE.get(rag81.secrecy(s),'Sensível'))<=top];return ok,len(own)-len(ok)
def texto(args,k,top):
    v=str(args.get(k) or '').strip()[:top]
    if not v:raise Negada(f'Preencha o campo {k}.')
    return v
def _conhecimento(u,a):
    x=u.x;q=texto(a,'pergunta',400);ok,fora=bases(x,u.agente,u.klass);hits=[]
    for s in ok:hits+=[dict(fonte=h['source'],versao=h['version'],texto=h['text'],nota=h['score']) for h in rag81.search(x.c,x.org,x.project,x.actor,s,dict(agent=u.agente,question=rag81.gateway61.consulta(q)))['hits']]
    hits=sorted(hits,key=lambda h:-h.pop('nota'))[:6];A=[*([] if hits else ['Nada encontrado nas suas bases. Diga isso na entrega, sem supor.']),*([f'{fora} base(s) com dado mais reservado não foram consultadas.'] if fora else [])];return dict(trechos=hits,**({'aviso':' '.join(A)} if A else {}))
def _demanda(u,a):
    H=backlog.history(u.x.c)
    if u.job['code'] not in H:return dict(codigo=u.job['code'],aviso='Este trabalho não nasceu de uma demanda.')
    e=H[u.job['code']][-1];t=e['content'];return dict(codigo=u.job['code'],versao=e['version'],situacao=e['state'],objetivo=t['objetivo'],depende_de=[dict(codigo=d,situacao=H[d][-1]['state'],objetivo=H[d][-1]['content']['objetivo']) for d in t['dependencias'] if d in H])
def _nota(u,a):texto(a,'nota',500);return 'Nota registrada para quem revisa.',dict(nota=nota_de(a))
def _alcance(u):
    """O banco só entrega o que o agente alcança, mesmo que quem pediu veja mais."""
    import contextlib,escopos
    return escopos.como_agente(u.x.c,u.agente) if u.agente else contextlib.nullcontext()
def _memoria(u,a):
    import motor
    if not u.ajustes.get('memoria',True):raise Negada('A memória está desligada para este agente.')
    L=motor.lembra(u.x,u.job,u.klass,texto(a,'assunto',300));return dict(memorias=[dict(id=i,assunto=s,texto=t) for s,t,_,i in L],**({} if L else {'aviso':'Nada em memória sobre isso.'}))
def _guardar(u,a):
    import mem107
    if u.tarefa.get('teste'):return ENSAIO
    if not u.ajustes.get('memoria',True):raise Negada('A memória está desligada para este agente.')
    r=mem107.do_agente(u.x,u.job,u.agente,a,u.origens,u.ref,u.ajustes.get('memoria_direta',True))
    return 'Já existia uma memória igual. Esta origem foi somada a ela.' if r.get('unida') else 'Guardada. Vale para você nos próximos trabalhos.' if r['situacao']=='Aprovada' else 'Proposta registrada. Uma pessoa confere antes de valer.'+(' Ela contraria outra que já vale.' if r.get('conflitos') else '')
def _registros(u,a):
    q=texto(a,'texto',120).casefold();out=[]
    with _alcance(u):H=backlog.history(u.x.c)
    for code,L in reversed(H.items()):
        e=L[-1];t=e['content']
        if q in f"{code} {t['objetivo']} {t['problema']}".casefold():out.append(dict(codigo=code,situacao=e['state'],objetivo=t['objetivo'][:300]))
        if len(out)>=10:break
    return dict(demandas=out)


# ---------- Arquivos da tarefa ----------
PARTE=re.compile(r'[\w][\w .\-]{0,59}')
def caminho(v,pasta=False):
    """Caminho dentro da área da tarefa. Não há disco por trás: só o nome escrito assim é aceito."""
    v=str(v or '').strip()
    if pasta and v in ('','/','.'):return ''
    parts=v.strip('/').split('/') if pasta else v.split('/')
    if not v or len(v)>120 or len(parts)>5 or any(not PARTE.fullmatch(p) or p.endswith(('.',' ')) for p in parts):raise Negada('Use um caminho dentro da área da tarefa, como pasta/nome.md, sem “..”, sem barra no começo e sem atalho.','Caminho fora da área da tarefa','argumentos')
    return '/'.join(parts)
def _da_area(u):return u.x.c.execute("SELECT * FROM files WHERE origem->>'area'=%s AND situacao<>'Substituído' ORDER BY criado DESC LIMIT 200",(u.area,)).fetchall()
def _listar(u,a):
    p=caminho(a.get('pasta'),True)
    with _alcance(u):
        mine=_da_area(u);rest=u.x.c.execute("SELECT id,nome,tipo,tamanho,criado FROM files WHERE NOT origem ? 'area' AND situacao<>'Substituído' AND sensibilidade='Interna' ORDER BY criado DESC LIMIT 40").fetchall()
    return dict(area=[dict(caminho=f['origem']['caminho'],versao=f['versao'],letras=f['tamanho']) for f in mine if not p or f['origem']['caminho'].startswith(p+'/')],fabrica=[dict(id='fabrica:'+str(f['id']),nome=f['nome'],tipo=f['tipo'],bytes=f['tamanho']) for f in rest])
def _ler(u,a):
    import arquivos,formatos
    v=texto(a,'arquivo',140)
    with _alcance(u):
        if v.startswith('fabrica:'):
            if not re.fullmatch(r'[0-9a-f-]{36}',v[8:]):raise Negada('Este identificador de arquivo não é válido. Use o que veio na lista.')
            f=u.x.c.execute("SELECT * FROM files WHERE id=%s AND sensibilidade='Interna'",(v[8:],)).fetchone()
        else:p=caminho(v);f=next((f for f in _da_area(u) if f['origem']['caminho']==p),None)
        if not f:raise Negada('Este arquivo não existe ou não está no seu alcance.')
        if f['formato'] not in formatos.TEXTOS and f['formato'] not in ('CSV','TSV'):raise Negada(f"Só leio arquivo de texto. Este é {f['formato']}.")
        raw=arquivos.conteudo(u.x.c,f)
    t=raw.decode(errors='replace');i=a.get('de',0);return dict(arquivo=v,versao=f['versao'],texto=t[i:i+5000],**({'continua_em':i+5000} if len(t)>i+5000 else {}))
def _gravar(u,a):
    import arquivos,formatos
    p=caminho(a['caminho']);nome=formatos.nome_seguro(p);ext=formatos.extensao(nome);raw=a['texto'].encode()
    if ext not in formatos.TEXTOS and ext not in ('CSV','TSV'):raise Negada('Grave só arquivo de texto: '+', '.join(sorted({*formatos.TEXTOS,'CSV'})[:14]).lower()+'.')
    if evo.SECRET.search(a['texto']):raise Negada('O texto tem cara de senha ou chave e não foi gravado.','Senha, chave ou token no arquivo','argumentos')
    x=u.x;fmt=formatos.confere(nome,raw);h=arquivos.guarda(x.c,x.org,raw);code=u.job['code'] if x.c.execute('SELECT 1 FROM demand_events WHERE code=%s LIMIT 1',(u.job['code'],)).fetchone() else None
    i,new=arquivos.registra(x.c,x.org,nome=nome,formato=fmt,tamanho=len(raw),hash=h,origem=dict(de='agente',area=u.area,caminho=p),chave='ferramenta|'+u.ref,agente=u.agente or None,demanda=code,execucao=u.job['id'],node=arquivos.lugar(x.c,x.org,code,u.agente or None,None),grupo=arquivos.ident(x.org,'tarefa',u.area,p))
    v=x.c.execute('SELECT versao FROM files WHERE id=%s',(i,)).fetchone()['versao'];return dict(gravado=p,versao=v)


# ---------- Código e dados ----------
def isolado(linguagem,codigo,entrada,segundos):
    """Roda no contêiner sem rede. Devolve o retrato da execução; falha vira erro útil."""
    import tech67
    try:r=tech67.sidecar('codigo',json.dumps(dict(linguagem=linguagem,codigo=codigo,entrada=entrada,segundos=segundos)))
    except (OSError,ValueError,HTTPException):raise Negada('O serviço que roda código não respondeu. Siga sem ele ou tente mais tarde.') from None
    if r['ok']:return r
    raise Negada(dict(tempo=f'O código passou de {segundos} segundos e foi encerrado.',saida='O código escreveu demais e foi encerrado. Escreva só o resultado.').get(r['motivo'],'O código terminou com erro: '+(r['stderr'].strip()[-600:] or f"código {r['exit']}")))
def _codigo(u,a):
    if len(a['codigo'])>20000:raise Negada('O código pode ter até 20 mil letras.')
    def go():r=isolado(a['linguagem'],a['codigo'],a.get('entrada'),10);return dict(saida=r['stdout'][:5000],segundos=r['seconds'],**({'aviso':'A saída foi cortada.'} if r['cortado'] or len(r['stdout'])>5000 else {}))
    return go
CONTAS={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.Div:operator.truediv,ast.FloorDiv:operator.floordiv,ast.Mod:operator.mod,ast.USub:operator.neg,ast.UAdd:operator.pos}
FUNCOES=dict(soma=lambda *a:sum(a),media=lambda *a:sum(a)/len(a),minimo=min,maximo=max,arredonda=lambda v,n=0:round(v,int(n)),raiz=math.sqrt,absoluto=abs)
def conta(t):
    def go(n,d=0):
        if d>40:raise ValueError
        if isinstance(n,ast.Constant) and type(n.value) in (int,float) and abs(n.value)<1e15:return n.value
        if isinstance(n,ast.BinOp):
            a,b=go(n.left,d+1),go(n.right,d+1)
            if isinstance(n.op,ast.Pow):
                if abs(b)>64 or abs(a)>1e6:raise ValueError
                return a**b
            return CONTAS[type(n.op)](a,b)
        if isinstance(n,ast.UnaryOp):return CONTAS[type(n.op)](go(n.operand,d+1))
        if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id in FUNCOES and not n.keywords and 0<len(n.args)<=200:return FUNCOES[n.func.id](*[go(k,d+1) for k in n.args])
        raise ValueError
    try:v=go(ast.parse(t.strip(),mode='eval').body)
    except ZeroDivisionError:raise Negada('A conta divide por zero.') from None
    except Exception:raise Negada('Não entendi a conta. Use números, + - * / // % **, parênteses e '+', '.join(FUNCOES)+'.') from None
    if isinstance(v,complex) or not math.isfinite(v):raise Negada('O resultado não é um número.')
    return v
def _calcular(u,a):return dict(resultado=conta(a['conta']))
def _converter(u,a):
    try:
        if a['para']=='json':
            rows=list(csv.reader(io.StringIO(a['texto'])));head=rows[0] if rows else [];return dict(linhas=[dict(zip(head,r)) for r in rows[1:501]],total=max(0,len(rows)-1))
        v=json.loads(a['texto']);v=v if isinstance(v,list) else [v]
        if not v or not all(isinstance(r,dict) for r in v):raise ValueError
        head=list(dict.fromkeys(k for r in v for k in r));return dict(csv=evo.to_csv(head,[[r.get(k) if not isinstance(r.get(k),(dict,list)) else json.dumps(r[k],ensure_ascii=False) for k in head] for r in v[:500]]))
    except (ValueError,csv.Error):raise Negada('O texto não está no formato de origem. Para CSV, mande uma lista de objetos em JSON; para JSON, mande um CSV com cabeçalho.') from None
def _validar(u,a):
    if e:=esquema.problema(a['esquema']):raise Negada('O esquema não serve. '+e+'.')
    E=esquema.erros(a['esquema'],a['valor']);return dict(confere=not E,erros=E)


# ---------- Próprias: um arquivo na pasta do projeto ----------
RUN='\n\nif __name__=="__main__":\n    import json as _j,sys as _s\n    _e=_j.load(_s.stdin)\n    print("\\x1e"+_j.dumps(executar(_e),ensure_ascii=False))\n'
def do_arquivo(p):
    """Lê o que o arquivo declara sem executar nada. Devolve (ferramenta, testes, código, impressão) ou o motivo de não servir."""
    raw=p.read_text();h=digest(raw)
    try:
        tree=ast.parse(raw);D={n.targets[0].id:ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id in ('FERRAMENTA','TESTES')};d,tests=D['FERRAMENTA'],D['TESTES']
        assert set(d)<={'nome','rotulo','descricao','entrada','saida','segundos','limites'} and d['nome']==p.stem and re.fullmatch('[a-z][a-z0-9_]{2,40}',d['nome']) and all(isinstance(d[k],str) and 3<=len(d[k])<=600 for k in ('rotulo','descricao')),'nome, rótulo ou descrição'
        assert any(isinstance(n,ast.FunctionDef) and n.name=='executar' for n in tree.body),'falta a função executar'
        for k in ('entrada','saida'):assert not (e:=esquema.problema(d[k],k)) and d[k].get('type')=='object',e or k+' precisa ser um grupo de campos'
        assert isinstance(tests,list) and 0<len(tests)<=20 and all(isinstance(t,dict) and set(t)=={'entrada','saida'} for t in tests),'pelo menos um teste com entrada e saida'
        assert type(d.get('segundos',5)) is int and 1<=d.get('segundos',5)<=20,'segundos de 1 a 20';assert set((d.get('limites') or {}).values())<=set(LIMITES) and set(d.get('limites') or {})<=set(d['entrada'].get('properties',{})),'limites'
    except AssertionError as e:return None,[],raw,h,'O arquivo não segue o modelo: '+str(e)
    except (SyntaxError,ValueError,KeyError,TypeError,RecursionError) as e:return None,[],raw,h,'O arquivo não segue o modelo: '+type(e).__name__
    def roda(u,a):
        def go():
            out=isolado('python',raw+RUN,a,d.get('segundos',5))['stdout'].rpartition('\x1e')[2]
            try:v=json.loads(out)
            except ValueError:raise Negada('A ferramenta não devolveu um resultado que dê para ler.') from None
            if E:=esquema.erros(d['saida'],v):raise Negada('A ferramenta devolveu algo fora do combinado: '+'; '.join(E[:3])+'.')
            return v
        return go
    return Ferramenta(d['nome'],d['rotulo'],d['descricao'],d['entrada'],roda,saida=d['saida'],tempo=d.get('segundos',5),fonte='Própria',versao=h[:12],escopos=('código isolado',),limites=d.get('limites') or {}),tests,raw,h,''
def proprias():
    """Relidas a cada consulta: o arquivo que mudou perde a revisão na hora."""
    return {p.stem:do_arquivo(p) for p in sorted(PASTA.glob('*.py'))} if PASTA.is_dir() else {}
def testa(nome):
    """Roda os testes do arquivo no contêiner isolado. Devolve um retrato por teste."""
    t,tests,raw,h,why=proprias()[nome];require(t,409,why);out=[]
    for n,c in enumerate(tests,1):
        try:v=t.funcao(None,c['entrada'])();ok=v==c['saida'];out.append(dict(teste=n,ok=ok,detalhe='' if ok else 'Devolveu '+json.dumps(v,ensure_ascii=False)[:200]))
        except Negada as e:out.append(dict(teste=n,ok=False,detalhe=str(e)[:300]))
    return h,out


# ---------- Kits e biblioteca ----------
def slug(v):
    import unicodedata
    return re.sub('[^a-z0-9]+','_',unicodedata.normalize('NFKD',v).encode('ascii','ignore').decode().lower()).strip('_')[:40]
def habilidades(x,agente):
    """Habilidades do kit em uso pelo agente que têm função determinística."""
    s=kits57.state(x.c,x.project);e=kits57.effective(s,agente,roster.roster(x.c,x.org,x.project));skills68.load()
    return {f'habilidade_{n+1}':i for n,i in enumerate(s['items']['skill'][k] for k in e['skills']) if i.get('handler') in skills68.HANDLERS}
def _habilidade(i):
    def go(u,a):
        try:return skills68.run(i['handler'],a,i.get('params'))
        except Exception as e:raise Negada('A habilidade recusou os dados: '+str(getattr(e,'detail',type(e).__name__))[:300]) from None
    return go
def _tecnica(i):
    def go(u,a):
        import tech67
        src=a.get('source');src=src if isinstance(src,str) else '';r=tech67.analyze(u.x.c,u.x.org,u.x.project,u.x.actor,i['tech'],dict(source=src),u.x.version,u.x.log);return {k:r.get(k) for k in ('ok','detail','findings')}
    return go
def _biblioteca(i):
    def go(u,a):
        import library
        return library.execute(u.x.c,u.x.org,u.x.project,u.x.actor,i['id'],a['valor'])
    return go
def _imagem(u,a):
    """Só registra o pedido. Uma pessoa vê o custo e confirma na Produção com IA antes de gerar."""
    import midia
    if u.tarefa.get('teste'):return ENSAIO
    y=u.x.of(midia.AREA,dict(faz='imagem',titulo=texto(a,'titulo',80),texto=texto(a,'descricao',2000),proporcao=a.get('proporcao') or '1:1',pessoa='nao',direitos=True,confirma=True));r=midia.pedir(y);return dict(pedido=r['identificadores'][0],situacao='Espera uma pessoa conferir o custo e confirmar. A imagem ainda não existe: não diga que ela foi feita.'),dict(midia=r['identificadores'])
KIT={'interno':'Funciona na tela do kit. Ainda não roda dentro do trabalho de um agente.','runner isolado':'Funciona na tela do kit. Ainda não roda dentro do trabalho de um agente.','API (59)':'Exercício da simulação. Cadastre a API em Sistemas externos.','MCP (60)':'Exercício da simulação. Cadastre o servidor em Sistemas externos.','gateway (61)':'O modelo é chamado pelo próprio motor.'}
TRABALHO=(
    Ferramenta('buscar_conhecimento','Buscar nas bases do agente','Procura trechos nas bases de conhecimento ligadas a você. Use uma pergunta curta.',_obj(pergunta=dict(type='string',description='O que procurar')),_conhecimento,origem='documento',trabalho=True,escopos=('bases ligadas ao agente',)),
    Ferramenta('anotar','Deixar uma nota para quem revisa','Registra uma nota curta para a pessoa que vai revisar a entrega. Use para risco, dúvida ou suposição.',_obj(nota=dict(type='string',description='A nota, em uma ou duas frases')),_nota,risco=LOCAL,origem='plataforma',trabalho=True,rascunho=True,escopos=('este trabalho',)),
    Ferramenta('guardar_memoria','Guardar na memória','Guarda uma lição curta que muda decisão futura. Nunca a conversa nem o resultado do trabalho. Uma pessoa confere quando a regra pede.',_op(('especie','assunto','texto'),especie=dict(type='string',enum=['decisão','preferência confirmada','erro e solução','fato do cliente','limite descoberto'],description='O tipo'),assunto=dict(type='string',minLength=3,maxLength=120,description='Do que trata, em poucas palavras'),texto=dict(type='string',minLength=10,maxLength=600,description='A lição, em uma ou duas frases'),confianca=dict(type='string',enum=['Alta','Média','Baixa']),alcance=dict(type='string',enum=['Agente','Orquestrador','Equipe','Setor','Fábrica'],description='Para quem vale. Sem isto, só para você'),fonte=_s('Documento de onde saiu, se houver',160)),_guardar,risco=LOCAL,origem='plataforma',trabalho=True,rascunho=True,escopos=('a memória do agente',)),
    Ferramenta('ler_demanda','Ler a demanda e o que ela depende','Mostra a demanda deste trabalho e a situação das demandas de que ela depende.',_obj(),_demanda,origem='pessoa',trabalho=True,escopos=('a demanda',)),
)
PRONTAS=(
    Ferramenta('listar_arquivos','Listar arquivos','Mostra os arquivos da área desta tarefa e os arquivos da fábrica que você pode ler.',_op((),pasta=_s('Pasta da área da tarefa. Vazio mostra tudo',120)),_listar,origem='documento',escopos=('área da tarefa','arquivos da fábrica'),limites=dict(pasta='pastas')),
    Ferramenta('ler_arquivo','Ler arquivo','Lê um arquivo de texto da área da tarefa, pelo caminho, ou da fábrica, pelo identificador que veio na lista.',_op(('arquivo',),arquivo=_s('Caminho na área da tarefa ou fabrica:identificador',140),de=dict(type='integer',minimum=0,description='Letra de onde continuar')),_ler,origem='documento',escopos=('área da tarefa','arquivos da fábrica'),limites=dict(arquivo='pastas')),
    Ferramenta('gravar_arquivo','Gravar arquivo','Grava um arquivo de texto na área desta tarefa. Gravar de novo no mesmo caminho cria outra versão.',_obj(caminho=_s('Caminho na área da tarefa, como relatorio/resumo.md',120),texto=dict(type='string',minLength=1,maxLength=200000,description='O conteúdo inteiro')),_gravar,risco=LOCAL,origem='plataforma',rascunho=True,escopos=('área da tarefa',),limites=dict(caminho='pastas')),
    Ferramenta('buscar_memoria','Buscar na memória','Procura memórias aprovadas sobre um assunto, no seu alcance.',_obj(assunto=_s('O assunto',300)),_memoria,origem='memoria',escopos=('memórias aprovadas',)),
    Ferramenta('buscar_registros','Buscar demandas','Procura demandas da fábrica pelo texto, no seu alcance.',_obj(texto=_s('Palavra ou trecho',120)),_registros,origem='pessoa',escopos=('demandas do setor',)),
    Ferramenta('executar_codigo','Executar código','Roda um programa curto em Python ou JavaScript, sem rede, sem biblioteca extra e com até 10 segundos. Leia a entrada em JSON pela entrada padrão e escreva o resultado na saída.',_op(('linguagem','codigo'),linguagem=dict(type='string',enum=['python','javascript']),codigo=_s('O programa inteiro',20000),entrada=dict(description='Dados para o programa, em JSON')),_codigo,tempo=10,escopos=('código isolado',)),
    Ferramenta('calcular','Calcular','Faz uma conta com números. Aceita + - * / // % **, parênteses e '+', '.join(FUNCOES)+'.',_obj(conta=_s('A conta, como (12.5*3)/2',400)),_calcular,origem='plataforma',escopos=('nenhum dado',)),
    Ferramenta('converter_dados','Converter dados','Troca CSV por JSON ou JSON por CSV.',_obj(texto=_s('O conteúdo de origem',60000),para=dict(type='string',enum=['json','csv'])),_converter,escopos=('nenhum dado',)),
    Ferramenta('pedir_imagem','Pedir imagem','Registra o pedido de uma imagem. Uma pessoa confere o custo e confirma antes de gerar. Não use para retratar pessoa real.',_op(('titulo','descricao'),titulo=_s('Nome curto da peça',80),descricao=_s('O que a imagem mostra, com estilo e cores',2000),proporcao=dict(type='string',enum=['1:1','16:9','9:16'],description='O formato')),_imagem,risco=LOCAL,rascunho=True,repetivel=False,escopos=('Produção com IA',)),
    Ferramenta('validar_dados','Validar dados','Confere um valor contra um esquema JSON e diz o que está errado.',_obj(esquema=dict(type='object',description='O esquema'),valor=dict(description='O valor a conferir')),_validar,origem='plataforma',escopos=('nenhum dado',)),
)
EQUIPE=[]   # delegar e perguntar a um colega: quem põe é o módulo de partidas, que sabe quem são os colegas
def registro(x,agente=''):
    """Todas as ferramentas desta fábrica pelo nome que o modelo vê. Cada uma continua cadastrada só no lugar dela."""
    import library
    out={t.nome:t for t in (*TRABALHO,*PRONTAS,*EQUIPE)}
    for t,*_ in proprias().values():
        if t:out.setdefault(t.nome,t)
    def poe(t):
        n=t.nome;i=2
        while t.nome in out:t=replace(t,nome=f'{n}_{i}');i+=1
        out[t.nome]=t
    for i in library.items(x.c).values():
        if i['tab']=='Ferramentas':poe(Ferramenta('biblioteca_'+slug(i['name']),i['name'],(i['about'] or library.SOBRE.get(i['adapter'],i['name']))[:600],_obj(valor=_s('O texto a usar',80)),_biblioteca(i),risco=LEITURA if library.effect(i)=='Lê' else FORA,repetivel=library.effect(i)=='Lê',fonte='Biblioteca',versao=str(i.get('version','')),id=i['id'],origem='ferramenta',escopos=('catálogo da fábrica',),falta='' if i['status']=='Publicado' else 'Está como '+i['status']+' na Biblioteca.'))
    s=kits57.state(x.c,x.project)
    for i in s['items']['tool'].values():poe(Ferramenta('kit_'+slug(i['name']),i['name'],f"{i['name']}. Ferramenta de kit.",i['input'],_tecnica(i) if i.get('tech') else None,saida=i['output'],risco=i['risk'],repetivel=i['risk']!=FORA,escopos=tuple(i['scopes']),tempo=i['limits']['timeout_s'],custo=i['cost'],fonte='Kit',versao=str(i['version']),id=i['id'],falta='' if i.get('tech') and i['status']=='Ativo' else 'Está como '+i['status']+' em Personas e kits.' if i['status']!='Ativo' else KIT[i['executor']]))
    import sistemas
    for t in sistemas.ferramentas_de(x):poe(t)
    for n,i in (habilidades(x,agente) if agente else {}).items():out[n]=Ferramenta(n,i['name'],f"{i['name']}. {i['instructions']}"[:900],dict(type='object',properties={k:{} for k in i.get('inputs') or []},additionalProperties=True),_habilidade(i),fonte='Habilidade',versao=str(i.get('version','')),id=i['id'],escopos=('nenhum dado',))
    return out


# ---------- O que a fábrica liberou ----------
LIMITES={'pastas':'Só nestas pastas','dominios':'Só nestes domínios','tabelas':'Só nestas tabelas','destinatarios':'Só para estes destinatários','maximo':'Valor máximo','opcoes':'Só estes valores'}
def liberacoes(x):return x.items('liberacao',AREA)
def situacao(x,t,L=None):
    """(liberada, frase). Biblioteca e kit já têm a aprovação deles; as prontas e as próprias são liberadas aqui."""
    r=(liberacoes(x) if L is None else L).get(t.chave)
    if r and r['state']=='Suspensa':return False,f'A fábrica suspendeu a ferramenta {t.rotulo}.'
    if t.trabalho or t.fonte in ('Biblioteca','Kit','Habilidade','Equipe','Sistema'):return True,'Faz parte de todo trabalho' if t.trabalho else 'Liberada em '+dict(Biblioteca='Ferramentas',Kit='Personas e kits',Habilidade='Personas e kits',Equipe='Pode delegar',Sistema='Sistemas externos').get(t.fonte,'')
    if t.fonte=='Própria':
        v=x.items('propria',AREA).get(t.nome)
        if not v or v['state']!='Revisada':return False,f'A ferramenta {t.rotulo} ainda não foi revisada.'
        if v['hash'][:12]!=t.versao:return False,f'O arquivo da ferramenta {t.rotulo} mudou depois da revisão. Teste e peça outra.'
        if r and r.get('hash')!=t.versao:return False,f'A ferramenta {t.rotulo} tem versão nova. Libere outra vez.'
    return (True,'Liberada') if r else (False,f'A fábrica não liberou a ferramenta {t.rotulo}.')
def fora_do_limite(tipo,regra,v):
    """Frase quando o argumento passa do limite, ou vazio. É regra da permissão: a descrição da ferramenta não muda nada aqui."""
    if tipo=='maximo':return '' if type(v) in (int,float) and v<=regra else f'o valor máximo é {regra}'
    L=[str(i).strip() for i in regra];t=str(v or '').strip();low=t.casefold();say=', '.join(L[:8])
    if tipo=='pastas':
        if t.startswith('fabrica:'):return '' if 'fabrica' in L else f'só estas pastas: {say}'
        return '' if any(t==p.strip('/') or t.startswith(p.strip('/')+'/') for p in L) else f'só estas pastas: {say}'
    if tipo=='dominios':
        from urllib.parse import urlsplit
        try:host=(urlsplit(t if '://' in t else '//'+t).hostname or '').casefold().rstrip('.')
        except ValueError:host=''
        return '' if host and any(host==d.casefold() or host.endswith('.'+d.casefold()) for d in L) else f'só estes domínios: {say}'
    if tipo=='destinatarios':return '' if any(low==d.casefold() or d.startswith('@') and low.count('@')==1 and low.endswith(d.casefold()) for d in L) else f'só estes destinatários: {say}'
    return '' if any(low==i.casefold() for i in L) else f'só estes valores: {say}'


# ---------- As sete camadas ----------
CAMADAS={'existe':'A ferramenta existe e está ativa','fabrica':'A fábrica liberou','setor':'O setor não bloqueou','agente':'O agente recebeu','tarefa':'A tarefa permite','argumentos':'Os argumentos respeitam os limites','autonomia':'A política deixa fazer, pede pessoa ou só simula'}
class Mesa:
    """O que não muda durante a conferência de várias ferramentas para o mesmo agente."""
    def __init__(m,x,agente,job=None):
        import escopos
        m.x,m.agente,m.job=x,agente,job;m.R=registro(x,agente);m.L=liberacoes(x);m.hoje=roster.roster(x.c,x.org,x.project).get(agente) if agente else None;m.ficha=(job or {}).get('ficha') or m.hoje if agente else None
        m.niveis=[n for n in escopos.effective(x.c,x.org,x.project,access.aberta(x.c,lambda:escopos.chain(x.c,x.org,x.project,'agente',agente)),('ferramentas',))['ferramentas']['niveis'] if n['nivel']!='Agente' and n['ativo'] and n['valor'] is not None] if m.ficha else []
        m.kits=kits57.effective(kits57.state(x.c,x.project),agente,roster.roster(x.c,x.org,x.project)) if agente else dict(tools=[],skills=[]);E=escopos.execucao(x.c,x.org,x.project,agente,m.ficha)[0] if m.ficha else {};m.delega=E.get('delega',False);m.memoria=E.get('memoria',False) and ((job or {}).get('payload') or {}).get('tarefa',{}).get('memoria',True)
def confere(m,nome,args=None,klass='Interna',origens=(),tarefa=None):
    """Confere as camadas na ordem e para na primeira que nega. Sem `args`, só diz se pode ser oferecida. Devolve (ferramenta, o que a política manda)."""
    x=m.x;t=m.R.get(nome);nao=lambda camada,frase,regra:Negada(frase,regra,camada)
    if not t:raise nao('existe','Esta ferramenta não existe ou não está liberada para você.','Ferramenta não liberada para o agente')
    if t.falta:raise nao('existe',f'{t.rotulo}: {t.falta}','Ferramenta indisponível')
    ok,why=situacao(x,t,m.L)
    if not ok:raise nao('fabrica',why,'Ferramenta não liberada pela fábrica')
    if not t.trabalho and t.fonte not in ('Habilidade','Equipe') and (n:=next((n for n in m.niveis if t.chave not in n['valor']),None)):raise nao('setor',f"A ferramenta {t.rotulo} está bloqueada em {n['tipo'].lower()} {n['nome']}.",'Ferramenta bloqueada no setor')
    mine=t.trabalho or t.fonte=='Habilidade' or t.fonte=='Equipe' and (m.delega or t.nome=='mandar_mensagem') or t.fonte=='Kit' and t.id in m.kits['tools'] or bool(m.ficha and m.hoje) and t.chave in m.ficha['tools'] and t.chave in m.hoje['tools']   # retirada do cadastro, para na hora
    if not mine:raise nao('agente',f'A ferramenta {t.rotulo} não foi entregue a este agente.' if t.fonte!='Equipe' else 'Este agente não pode delegar nem perguntar a colegas.','Ferramenta não liberada para o agente')
    lista=((m.job or {}).get('payload') or {}).get('tarefa',{}).get('ferramentas') if tarefa is None else tarefa
    if lista is not None and not t.trabalho and t.fonte!='Equipe' and t.chave not in lista:raise nao('tarefa',f'A tarefa não permite a ferramenta {t.rotulo}.','Ferramenta fora da tarefa')
    if t.nome=='mandar_mensagem':
        if not ((m.job or {}).get('payload') or {}).get('tarefa',{}).get('conversa'):raise nao('tarefa','Esta equipe não troca mensagens.','Mensagem fora do combinado')
    elif t.fonte=='Equipe' and not ((m.job or {}).get('payload') or {}).get('tarefa',{}).get('colegas'):raise nao('tarefa','Só dá para acionar um colega dentro de uma equipe e até a profundidade combinada.','Pedido a colega fora do combinado')
    fixa=((m.job or {}).get('payload') or {}).get('tarefa',{}).get('versoes') or {}
    if t.chave in fixa and fixa[t.chave]!=t.versao:raise nao('tarefa',f'A ferramenta {t.rotulo} mudou depois que a equipe começou. Só vale na próxima partida.','Ferramenta mudou durante a partida')
    if t.nome=='buscar_conhecimento' and args is None and not (m.agente and bases(x,m.agente,klass)[0]):raise nao('agente','Nenhuma base ligada a este agente.','')
    if t.nome=='guardar_memoria' and args is None and not (m.ficha and m.memoria):raise nao('agente','A memória está desligada para este agente.','')
    if args is None:return t,None
    if '_invalido' in args:raise nao('argumentos','Os dados da ferramenta não são um objeto JSON válido.','')
    if E:=esquema.erros(t.entrada,args) if t.fonte not in ('Habilidade','Kit') else []:raise nao('argumentos','Confira os campos. '+'; '.join(E[:4])+'.','')
    for k,r in ((m.L.get(t.chave) or {}).get('limites') or {}).items():
        if k in t.limites and (why:=fora_do_limite(t.limites[k],r,args.get(k))):raise nao('argumentos',f'{t.rotulo}, campo {k}: {why}.','Argumento fora do limite')
    return t,politica(m,t,klass,origens)
def politica(m,t,klass,origens):
    """'fazer', 'pedir' ou 'simular', com o porquê. Ler não é agir: a autonomia do agente não limita leitura."""
    import gov116
    if w:=gov116.blocked(m.x.c,m.x.project,m.x.actor,agent=m.agente,tool=AREA):raise Negada(w,'Parada de emergência','autonomia')
    d=gov116.decide(m.x.of(gov116.AREA),ACAO[t.risco],klass,m.agente,externo=bool(origens));n=gov116.LEVELS.index(d['nivel']);r=m.L.get(t.chave) or {}
    if n>=1 and t.rascunho and n!=2:n=3   # gravar na área da tarefa já é sugerir
    if n==3 and (t.pessoa or r.get('pessoa')):n=2;d=dict(d,motivos=['Esta operação sempre espera uma pessoa' if t.pessoa else 'A fábrica pede uma pessoa nesta ferramenta'])
    return ('simular','simular','pedir','fazer')[n],d
def publica(t):return dict(nome=t['nome'],descricao=t['descricao'],parametros=t['parametros'])
def lista(x,agente,klass,job=None):
    """O que é oferecido ao modelo neste trabalho, já filtrado pelo que o agente pode."""
    m=Mesa(x,agente,job);out=[]
    for n in m.R:
        try:out.append(confere(m,n,klass=klass)[0].oferta())
        except Negada:pass
    return out


# ---------- Uso ----------
ENSAIO='Nada foi feito: esta é uma execução de teste. Escreva na entrega o que você faria.'
def externa(x,job,agente,klass,t,args,origens):
    """Ação para fora da fábrica. Passa pelas políticas de autonomia e, com conteúdo externo no contexto, sempre espera uma pessoa."""
    import gov116
    r=gov116.request(x.of(gov116.AREA,{'action':t['acao'],'details':args,'agent':agente,'class':klass,'key':digest([job['id'],t['nome'],args])[:40],'externo':bool(origens)}))
    return {'Aguardando aprovação':'O pedido foi registrado e espera a aprovação de uma pessoa. Nada foi enviado.','Executando':'Ação autorizada pela política. O resultado aparece em Governança.'}.get(r['situacao'],'Nada foi enviado. O pedido ficou registrado como: '+r['situacao']+'.')
def saida(v,top=TEXTO):
    t=v if isinstance(v,str) else json.dumps(v,ensure_ascii=False,default=str)
    return t if len(t)<=top else t[:top]+'\n[cortado: o resultado era maior]'
def usa(x,job,agente,klass,nome,args,oferta,origens=(),marcas=None,ref='',ajustes=None):
    """Confere e executa. Devolve texto e efeito, ou `rodar` para o que corre fora da transação, ou `espera` quando uma pessoa precisa decidir.
    `origens`: de onde veio o conteúdo externo que o modelo já leu. `marcas`: dado pessoal que ele só conhece por marcador. `ref`: chave desta chamada."""
    import gov116
    o=next((t for t in oferta if t['nome']==nome),None);m=Mesa(x,agente,job)
    ensaio=((job.get('payload') or {}).get('tarefa') or {}).get('teste')
    if o and o.get('acao') and ensaio:return dict(texto=ENSAIO,efeito=None,simulada=True)
    if o and o.get('acao'):access.check(x.c,x.project,x.actor,'Executar');return dict(texto=externa(x,job,agente,klass,o,args,origens),efeito=None)
    t,p=confere(m,nome,args,klass,origens)
    # Quem não apareceu na oferta não vale, mesmo que a permissão tenha chegado depois: o trabalho segue com o que foi combinado no começo.
    if not o:raise Negada('Esta ferramenta não existe ou não está liberada para você.','Ferramenta não liberada para o agente','agente')
    access.check(x.c,x.project,x.actor,'Executar');faz,d=p;info=dict(versao=t.versao,fonte=t.fonte,risco=t.risco,custo=t.custo);u=Uso(x,job,agente,klass,ref,origens,ajustes or {})
    if ensaio and t.risco!=LEITURA and not t.rascunho:return dict(texto=ENSAIO,efeito=None,simulada=True,**info)
    if faz=='simular':return dict(texto='Nada foi feito. A política só deixa simular: '+'; '.join(d['motivos'])+'. Escreva na entrega o que você faria.',efeito=None,simulada=True,**info)
    if faz=='pedir':
        rasc=None
        # O que sai para fora é conferido antes de incomodar uma pessoa, já com o dado no lugar do marcador.
        if t.prepara and not any(q['key']==ref for q in x.items('pedido',gov116.AREA).values()):
            import protecao
            rasc=t.prepara(u,protecao.devolve(args,marcas) if marcas else args)
        q=gov116.de_ferramenta(x.of(gov116.AREA),ref,t,dict(rascunho=rasc) if t.prepara else args,agente,job,d,rasc)
        if q['state']=='Aguardando aprovação':return dict(espera=dict(ref=ref,pedido=q['id'],tipo='aprovar',texto=f'Usar {t.rotulo}'),**info)
        if q['state']!='Aprovado':raise Negada('Uma pessoa não autorizou esta chamada'+(': '+q['note'] if q.get('note') else '')+'. Siga sem ela.','Chamada recusada por uma pessoa','autonomia')
        info['aprovou']=u.aprovou=q['decided']
    # Efeito que não pode acontecer duas vezes: quem retoma acha a marca desta chamada.
    if t.risco!=LEITURA and not t.repetivel:
        old=x.items('chamada',AREA).get(ref)
        if old:
            if old['state']=='Feita':return dict(texto=old['texto'],efeito=None,repetida=True,**info)
            e=Negada('Esta chamada começou antes de uma queda e pode já ter acontecido. Uma pessoa precisa conferir. Não repita.','Efeito incerto depois de queda','autonomia');e.visto=info;raise e
        x.save('chamada',dict(id=ref,ferramenta=t.nome,trabalho=job['id'],state='Em curso',texto=''),'usar ferramenta',area=AREA)
    # A nota vai para o registro do trabalho e guarda o marcador, não o dado.
    if nome!='anotar' and marcas:
        import protecao
        args=protecao.devolve(args,marcas)
    if not t.funcao:raise Negada(f'{t.rotulo} não pode ser usada agora.')
    try:r=t.funcao(u,args)
    except (Negada,HTTPException) as e:e.visto=info;raise   # recusada depois de aprovada: o registro ainda diz quem aprovou
    if isinstance(r,dict) and 'espera' in r and set(r)=={'espera'}:return dict(r,**info)
    if t.fonte=='Equipe':return dict(texto=saida(r['texto'],t.tamanho),efeito=None,interna=r['interna'],**info)
    if callable(r):return dict(rodar=lambda:saida(r(),t.tamanho),fim=lambda y,texto:fecha(y,t,ref,texto),**info)
    r,efeito=r if isinstance(r,tuple) else (r,None);texto_=saida(r,t.tamanho);fecha(x,t,ref,texto_);return dict(texto=texto_,efeito=efeito,fontes=[h['fonte'] for h in r['trechos']] if nome=='buscar_conhecimento' else [],memorias=[dict(id=m_['id'],assunto=m_['assunto'],trecho=m_['texto'][:300]) for m_ in r['memorias']] if nome=='buscar_memoria' else [],**info)
def fecha(x,t,ref,texto_):
    if t.risco!=LEITURA and not t.repetivel:x.save('chamada',dict(x.items('chamada',AREA)[ref],state='Feita',texto=evo.mask(texto_[:2000]) if not t.prepara else 'Esta chamada já foi feita e não se repete.'),'concluir ferramenta',area=AREA)
def resumo(args,top=400,fora=False,mostra=()):
    """Argumentos para o registro: sem segredo e curtos. Dado pessoal já chega aqui como marcador. `fora`: o modelo leu conteúdo externo, que pode ter ditado o valor; o registro guarda só o tamanho, menos nos campos de `mostra`, como caminho e opção da lista."""
    if fora:args={str(k)[:40]:v if k in mostra else f'{len(v if isinstance(v,str) else json.dumps(v,ensure_ascii=False))} letras' for k,v in args.items()}
    corta=lambda v:v if not isinstance(v,str) or len(v)<=120 else f'{v[:80]}… ({len(v)} letras)'
    return evo.mask(json.dumps({k:corta(v if isinstance(v,(str,int,float,bool,type(None))) else json.dumps(v,ensure_ascii=False)) for k,v in list(args.items())[:12]},ensure_ascii=False))[:top] if args else ''
def origem_demanda(c,code):
    """`ler_demanda` mostra também as dependências: basta uma ter vindo de fora."""
    import protecao
    H=backlog.history(c);return 'pessoa' if code not in H else 'ferramenta' if any(protecao.de_fora(H[d][0]) for d in (code,*H[code][-1]['content']['dependencias']) if d in H) else 'pessoa'
def nota_de(args):
    """A nota como ela fica registrada, na trilha e na entrega."""
    return evo.mask(str(args.get('nota') or '').strip()[:500])
def aplica(c,job,efeito):
    """Efeito local de uma ferramenta, na transação que grava o passo."""
    if 'nota' in efeito:c.execute('UPDATE jobs SET audit=audit||%s WHERE id=%s AND token=%s',(Jsonb([efeito]),job['id'],job['token']))
def do_cadastro(c):
    """Ferramentas que entram na escolha do cadastro do agente além das da Biblioteca, na forma que a Biblioteca usa."""
    project=c.execute("SELECT current_setting('lab.project',true) p").fetchone()['p'];x=evo.Ctx.__new__(evo.Ctx);x.c,x.project,x.area,x._cache=c,project,AREA,{};L=liberacoes(x);out={}
    for t in (*PRONTAS,*(t for t,*_ in proprias().values() if t)):
        ok,why=situacao(x,t,L);out[t.nome]=dict(id=t.nome,name=t.rotulo,tab='Ferramentas',status='Publicado' if ok else 'Não liberada',about=t.descricao,functions=[],adapter='agente:'+t.nome,dependency='',efeito='Lê' if t.risco==LEITURA else 'Grava na área da tarefa' if t.rascunho else 'Grava',permission='Executar',version=t.versao)
    import sistemas
    # Sistema desligado continua no cadastro do agente: quem diz por que ele não responde é a chamada.
    for s in sistemas.todos(x).values():
        for o in s['ops'].values():
            if s['estado']!='Revogado' and o['liberada']:k=sistemas.chave(s,o);out[k]=dict(id=k,name=f"{s['nome']}: {o['rotulo']}"[:120],tab='Ferramentas',status='Publicado',about=sistemas.frase(s,o)[:300],functions=[],adapter='agente:'+k,dependency='',efeito='Lê' if o['le'] else 'Grava',permission='Executar',version=o['hash'])
    return out
