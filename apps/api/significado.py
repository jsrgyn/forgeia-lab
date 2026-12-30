"""Busca por significado: o vetor de cada trecho, feito pelo modelo que a base escolheu, e a troca de modelo sem parar a busca.
Quem lê o vetor é quem lê a base: a mesma regra do banco. A classe da base decide se o texto pode sair, pela mesma porta de saída de qualquer chamada.
Sem modelo, ou com ele fora do ar, a busca por palavras continua sozinha e a resposta avisa."""
import json,uuid
from contextlib import contextmanager
from contextvars import ContextVar
import access,backlog,chamada,connections,conversa,escolha,evo,gateway61,rag81,sec97
from catalog import connect,dict_row,digest,require

LOTE,MINIMO,PISO=32,3,.35   # trechos por pedido, perguntas para avaliar, semelhança mínima antes de medir
_vazio=dict(vetores={},avisos={})
PERGUNTA=ContextVar('pergunta em números',default=_vazio);GUARDADA={}
# Letras por token só para a estimativa mostrada antes de começar.
LETRAS=3


def classe(s):
    import motor
    return motor.CLASSE.get(rag81.secrecy(s),'Sensível')
def estado(s):return dict(dict(ativo=None,novo=None,perguntas=[]),**(s.get('sentido') or {}))
def indices(s):e=estado(s);return [i for i in (e['ativo'],e['novo']) if i]
def modelos(x,klass=None):
    """Modelos liberados para busca por significado e o motivo de não servirem para esta classe."""
    import model_profiles
    R=connections.records(x.c);out=[]
    for k,m in model_profiles.records(x.c).items():
        r=R.get(m['connection'])
        if m['embeddings'] and r:out.append(dict(id=k,nome=f"{m['model']} · {r['provider']} {r['account']}",modelo=m['model'],conexao=r['id'],local=connections.local(r),simulado=r['provider']==connections.SIMULADOR,preco=None if connections.free(r) else m.get('price'),moeda=r['moeda'],impede=escolha.recusa(x,m,r,klass) if klass else ''))
    return out
def trechos(s):
    """(título, parte) → (texto que vira vetor, resumo dele), do que está no índice em uso e continua valendo."""
    out={}
    for t,d in rag81.current(s).items():
        g=(s.get('generation') or {}).get('items',{}).get(t)
        if g and g['hash']==d['hash'] and g['version']==d['version']:
            for n,p in enumerate(g['parts']):text=f"{t.removeprefix('md:')} · {p['section']}\n{p['text']}";out[t,n]=(text,digest(text))
    return out


# ---------- Guardar e apagar ----------
def alinha(c,org,project,s):
    """Roda a cada gravação da base: documento retirado e índice abandonado não deixam vetor para trás."""
    c.execute('DELETE FROM knowledge_vectors WHERE org=%s AND project=%s AND env=%s AND base=%s AND NOT (titulo=ANY(%s) AND indice=ANY(%s))',(org,project,evo.ENV,s['alias'],list(s['docs']),[i['id'] for i in indices(s)]))
def tem(c,org,project,alias,ident):return {(r['titulo'],r['parte']):r['hash'] for r in c.execute('SELECT titulo,parte,hash FROM knowledge_vectors WHERE org=%s AND project=%s AND env=%s AND base=%s AND indice=%s',(org,project,evo.ENV,alias,ident))}
def _na(project,actor,fn):
    """Transação curta, com a trava da organização."""
    def go(x):
        access.check(x.c,project,actor,'Gerenciar modelo');return fn(x)
    return evo.within(project,actor,rag81.AREA,go)
def _muda(x,alias,ident,**novo):
    s=rag81.states(x.c,x.org,x.project).get(alias);e=estado(s) if s else {}
    for k in ('ativo','novo'):
        if e.get(k) and e[k]['id']==ident:e[k]=dict(e[k],**novo);s['sentido']=e;rag81.store(x.c,x.org,x.project,s);return s
def construir(project,actor,alias,ident):
    """Faz os vetores que faltam, em lotes e fora da transação. O índice em uso continua respondendo. Ao fim, o novo é avaliado e espera uma pessoa."""
    def falta(x):
        s=rag81.states(x.c,x.org,x.project).get(alias);i=next((i for i in indices(s) if i['id']==ident),None) if s else None
        if not i:return None
        T=trechos(s);H=tem(x.c,x.org,x.project,alias,ident);L=[(k,*v) for k,v in T.items() if H.get(k)!=v[1]]
        if i.get('feito')!=len(T)-len(L) or i.get('total')!=len(T):_muda(x,alias,ident,feito=len(T)-len(L),total=len(T),erro='',**({'estado':'Preparando'} if L or i['estado']=='Falhou' else {}))
        return i,L[:LOTE],classe(s)
    try:
        while True:
            got=_na(project,actor,falta)
            if not got:return
            i,L,klass=got
            if not L:break
            a=chamada.chamar(project,actor,i['conexao'],conversa.Pedido(i['modelo'],vetores=[t for _,t,_ in L]),dict(base=alias),klass,'conhecimento');V=a['vetores']
            def grava(x):
                # O documento pode ter saído enquanto o provedor respondia.
                s=rag81.states(x.c,x.org,x.project).get(alias)
                if not s or ident not in [j['id'] for j in indices(s)]:return
                T=trechos(s);require(not i.get('dim') or i['dim']==len(V[0]),409,'O modelo mudou o tamanho da resposta. Prepare outro índice')
                for (k,_,h),v in zip(L,V,strict=True):
                    if T.get(k,('',''))[1]==h:x.c.execute("""INSERT INTO knowledge_vectors(org,project,env,base,indice,titulo,parte,hash,vetor) VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s::vector)
                        ON CONFLICT(org,project,env,base,indice,titulo,parte) DO UPDATE SET hash=excluded.hash,vetor=excluded.vetor""",(x.org,x.project,evo.ENV,alias,ident,k[0],k[1],h,json.dumps(v)))
                _muda(x,alias,ident,dim=len(V[0]),simulado=bool(a.get('simulado')))
            _na(project,actor,grava)
        avaliar(project,actor,alias,ident)
    except Exception as e:
        why=str(getattr(e,'detail','') or getattr(e,'texto','') or (e if isinstance(e,(chamada.Recusa,chamada.Ocupado)) else 'Falha ao preparar'))[:300]
        _na(project,actor,lambda x:_muda(x,alias,ident,estado='Falhou',erro=why))
def agenda(project,actor,alias,ids):
    for i in ids:gateway61.POOL.submit(construir,project,actor,alias,i)


# ---------- Avaliar ----------
def avaliar(project,actor,alias,ident):
    """As perguntas da base, com o documento que deveria responder, medem o acerto antes e depois. Daqui sai também a semelhança mínima."""
    s,i=_na(project,actor,lambda x:(s:=rag81.states(x.c,x.org,x.project)[alias],next(i for i in indices(s) if i['id']==ident)));Q=[q for q in estado(s)['perguntas'] if q['documento'] in rag81.current(s)]
    if not Q:_na(project,actor,lambda x:_muda(x,alias,ident,estado='Pronto',avaliacao=None));return
    V=chamada.chamar(project,actor,i['conexao'],conversa.Pedido(i['modelo'],vetores=[q['pergunta'] for q in Q]),dict(base=alias),classe(s),'conhecimento')['vetores']
    def mede(x):
        s=rag81.states(x.c,x.org,x.project)[alias];certo,errado=[],[]
        for q,v in zip(Q,V):
            N=perto(x.c,x.org,project,alias,ident,v);certo.append(max((n for (t,_),n in N.items() if t==q['documento']),default=0));errado.append(max((n for (t,_),n in N.items() if t!=q['documento']),default=0))
        # Fica no meio do caminho entre o pior acerto e o melhor erro, sem passar do pior acerto.
        piso=round(min(.9,max(.2,min((min(certo)+max(errado))/2,min(certo)))),3) if min(certo)>0 else PISO
        def conta(sentido,vetor=None):
            t=dict(s,sentido=sentido);ok=0
            for n,q in enumerate(Q):
                tok=PERGUNTA.set(dict(vetores={ident:vetor[n]} if vetor else {},avisos={}))
                try:ok+=q['documento'] in [h['source'] for h in rag81.search(x.c,x.org,project,actor,t,dict(question=q['pergunta']))['hits']]
                finally:PERGUNTA.reset(tok)
            return ok
        _muda(x,alias,ident,piso=piso,estado='Pronto',erro='',avaliacao=dict(perguntas=len(Q),palavras=conta({}),significado=conta(dict(ativo=dict(i,piso=piso)),V),em=evo.now()))
    _na(project,actor,mede)


# ---------- Consultar ----------
def perto(c,org,project,alias,ident,vetor):
    """Semelhança de cada trecho com a pergunta. Conta exata: a base tem até 40 documentos e 128 trechos em cada um."""
    return {(r['titulo'],r['parte']):float(r['n']) for r in c.execute('SELECT titulo,parte,1-(vetor<=>%s::vector) n FROM knowledge_vectors WHERE org=%s AND project=%s AND env=%s AND base=%s AND indice=%s AND vector_dims(vetor)=%s',(json.dumps(vetor),org,project,evo.ENV,alias,ident,len(vetor)))}
def notas(c,org,project,s):
    """(semelhanças, mínimo, aviso) para a pergunta desta consulta. Vazio quando a base não usa modelo."""
    i=estado(s)['ativo']
    if not i:return {},0,''
    p=PERGUNTA.get();v=p['vetores'].get(i['id'])
    if not v:return {},0,p['avisos'].get(i['id'],'A busca por significado não respondeu. Valeram só as palavras.')
    H=tem(c,org,project,s['alias'],i['id']);T=trechos(s);return {k:n for k,n in perto(c,org,project,s['alias'],i['id'],v).items() if T.get(k,('',''))[1]==H.get(k)},i.get('piso',PISO),''
def antes(project,actor,pergunta,agente='',alias=''):
    """O vetor da pergunta, pedido antes de abrir a transação da busca: o provedor pode demorar. Um pedido por modelo, com a classe mais alta das bases que o usam."""
    import escopos
    out=dict(vetores={},avisos={})
    with connect() as db:
        c=db.cursor(row_factory=dict_row);backlog.context(c,project,actor);org=c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id'];access.check(c,project,actor,'Usar conexão');S=rag81.states(c,org,project)
        if not any(estado(s)['ativo'] for s in S.values()):return out
        pool=rag81.agents(c,org,project);G={}
        if agente:
            with escopos.como_agente(c,agente):S=rag81.states(c,org,project)
        for s in S.values():
            i=estado(s)['ativo'];processo=any(b.get('wide') and b['approved'] and b['scope']=='Processo' for b in s.get('bindings',[]))
            if not i or not s['active'] or alias and s['alias']!=alias:continue
            if agente and not (rag81.allowed(actor,s,agente,pool) or processo) or not agente and not (actor==s['owner'] or rag81.secrecy(s)!='Restrita'):continue
            G.setdefault((i['conexao'],i['modelo']),[]).append((i['id'],classe(s)))
    for (con,modelo),L in G.items():
        k=(str(org),con,modelo,digest(pergunta));v=GUARDADA.get(k)
        if not v:
            try:v=chamada.chamar(project,actor,con,conversa.Pedido(modelo,vetores=[pergunta]),dict(agente=agente) if agente else {},max((q for _,q in L),key=sec97.CLASSES.index),'conhecimento')['vetores'][0]
            except (chamada.Recusa,chamada.Ocupado,conversa.Falha) as e:
                out['avisos'].update({i:'Busca por significado indisponível: '+(getattr(e,'texto','') or str(e))[:200]+' Valeram só as palavras.' for i,_ in L});continue
            # Quem retoma o trabalho não paga de novo pela mesma pergunta.
            if len(GUARDADA)>200:GUARDADA.clear()
            GUARDADA[k]=v
        out['vetores'].update({i:v for i,_ in L})
    return out
@contextmanager
def perguntando(project,actor,pergunta,agente='',alias=''):
    tok=PERGUNTA.set(antes(project,actor,pergunta,agente,alias) if pergunta else _vazio)
    try:yield
    finally:PERGUNTA.reset(tok)
def da_tela(request,project,person,command):
    """Consulta feita na tela: confere quem pede antes de gastar uma chamada."""
    import bindings82,catalog,contextlib
    a=command.args
    if not (command.area==rag81.AREA and command.op=='search' or command.area==bindings82.AREA and command.op in ('mostrar','try')) or not str(a.get('question') or '').strip():return contextlib.nullcontext()
    with connect() as db:catalog.authorize(db.cursor(row_factory=dict_row),request,project,person,'Ler')
    try:q=gateway61.safe(str(a['question']).strip())
    except Exception:return contextlib.nullcontext()   # a própria operação diz o que há de errado
    return perguntando(project,person,q,str(a.get('agent') or ''),str(a.get('alias') or '') if command.op!='mostrar' else '')


# ---------- Tela da base ----------
OPS=('sentido_perguntar','sentido_tirar','sentido_preparar','sentido_repetir','sentido_usar','sentido_desistir','sentido_desligar')
def mostra(x,s,cuida):
    e=estado(s);L=sum(len(t) for t,_ in trechos(s).values());ver=lambda i:i and {k:i.get(k) for k in ('id','nome','estado','feito','total','erro','avaliacao','piso','simulado','perfil')}
    M=modelos(x,classe(s)) if cuida else []
    return dict(ativo=ver(e['ativo']),novo=ver(e['novo']),perguntas=e['perguntas'],minimo=MINIMO,letras=L,classe=classe(s),modelos=[dict(id=m['id'],nome=m['nome'],impede=m['impede'],sobre=m['impede'] or ('Roda neste Mac, sem cobrança' if m['local'] else 'Simulado, sem cobrança real' if m['simulado'] else f"O texto da base sai para o provedor. Estimativa: {m['moeda']} {L/LETRAS*m['preco']/1e6:.6f}".replace('.',',') if m['preco'] is not None else 'Preço não informado')) for m in M])
def opera(c,org,project,actor,op,s,a,log):
    """Quem cuida da base escolhe. Preparar gasta; por isso é sempre um pedido de pessoa."""
    x=evo.Ctx(c,org,project,actor,rag81.AREA,a,0,log);e=estado(s);run=[]
    if op=='sentido_perguntar':
        q=gateway61.safe(str(a.get('pergunta') or ''));require(a.get('documento') in rag81.current(s),422,'Escolha o documento que responde a pergunta');require(len(e['perguntas'])<50,409,'Até 50 perguntas por base');require(all(p['pergunta']!=q for p in e['perguntas']),409,'Esta pergunta já está na lista')
        e['perguntas']=[*e['perguntas'],dict(id=uuid.uuid4().hex[:12],pergunta=q,documento=a['documento'],por=actor)]
    elif op=='sentido_tirar':e['perguntas']=[p for p in e['perguntas'] if p['id']!=a.get('id')]
    elif op=='sentido_preparar':
        m=next((m for m in modelos(x,classe(s)) if m['id']==a.get('modelo')),None);require(m,422,'Escolha um modelo liberado para busca por significado');require(not m['impede'],409,m['impede']);require(trechos(s),409,'A base ainda não tem documento no índice');require(not e['novo'] or e['novo']['estado']!='Preparando',409,'Já há um índice em preparo')
        require(len([p for p in e['perguntas'] if p['documento'] in rag81.current(s)])>=MINIMO,409,f'Escreva pelo menos {MINIMO} perguntas com o documento que responde. São elas que dizem se o modelo melhora a busca')
        e['novo']=dict(id=uuid.uuid4().hex,perfil=m['id'],modelo=m['modelo'],conexao=m['conexao'],nome=m['nome'],estado='Preparando',feito=0,total=len(trechos(s)),erro='',por=actor);run=[e['novo']['id']]
    elif op=='sentido_repetir':
        i=next((i for i in (e['novo'],e['ativo']) if i and i['id']==a.get('id')),None);require(i and i['estado']!='Preparando',409,'Nada a repetir');i['estado']='Preparando';run=[i['id']]
    elif op=='sentido_usar':
        n=e['novo'];require(n and n['id']==a.get('id') and n['estado']=='Pronto',409,'O índice ainda não está pronto');v=n.get('avaliacao');require(v and v['perguntas']>=MINIMO,409,'Avalie o índice antes de usar');require(set(trechos(s))<=set(tem(c,org,project,s['alias'],n['id'])),409,'Há documento novo fora deste índice. Avalie de novo')
        agora=((e['ativo'] or {}).get('avaliacao') or {}).get('significado',v['palavras']);require(v['significado']>=max(agora,v['palavras']) or a.get('mesmo_assim') is True,409,f"Este índice acertou {v['significado']} de {v['perguntas']}, menos que a busca de hoje. Confirme se quer usar mesmo assim")
        e.update(ativo=n,novo=None)
    elif op=='sentido_desistir':e['novo']=None
    else:require(op=='sentido_desligar',422);e['ativo']=None
    s['sentido']=e;rag81.store(c,org,project,s);log(c,org,actor,rag81.AREA,op,dict(alias=s['alias'],id=s['id'],modelo=((e['novo'] or e['ativo'] or {}).get('nome') or '')))
    return dict(alias=s['alias'],preparar=run,runner=actor)
