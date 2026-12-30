"""Proteções dos agentes: de onde vem cada texto, o que é conferido na entrada e na saída e as regras próprias da fábrica.
A defesa principal é a permissão, em ferramentas.py e gov116.py: aqui um texto pode enganar o modelo e, mesmo assim, não ganhar poder.
Os sinais por padrão de texto só avisam ou seguram. Nenhum registro guarda o conteúdo: só a regra, a origem e a quantidade."""
import json,re,secrets
import escopos,evo,falhas,sec97
from catalog import require

AREA='Proteções dos agentes'
ORIGENS={'plataforma':'Plataforma','regra':'Regra aprovada','pessoa':'Pessoa','ferramenta':'Ferramenta','documento':'Documento','pagina':'Página','email':'E-mail','memoria':'Memória vinda de conteúdo externo','agente':'Outro agente'}
CONFIAVEIS=('plataforma','regra','pessoa')
ACOES=escopos.PROTEGE   # da mais à menos restritiva
# Regra → parâmetro de Configuração por escopo que diz a ação. As sem parâmetro são da plataforma e sempre bloqueiam.
REGRAS={'instrucao':('Conteúdo que tenta dar ordem ao agente','protege_ordem'),'invisivel':('Texto invisível no conteúdo',None),'segredo':('Senha, chave ou token na entrega',None),'sistema':('Instrução interna da plataforma na entrega',None),'fabrica':('Outra fábrica citada na entrega',None),
    'pessoal':('Dado pessoal que não veio do pedido','protege_pessoal'),'endereco':('Endereço que não está no pedido nem nas fontes','protege_endereco'),'citacao':('Fonte citada que não foi consultada','protege_citacao'),'pronto':('Parte da entrega vazia','protege_pronto'),'marca':('Termo proibido no guia de estilo','protege_marca')}
CORRECAO=dict(pessoal='retire o dado pessoal; use os marcadores do pedido',endereco='use só endereços que estão no pedido ou nas fontes',citacao='cite só fontes que você recebeu, com o nome exato',pronto='preencha todas as partes',marca='troque os termos proibidos no guia de estilo da fábrica')


# ---------- Origem ----------
# Caracteres que ninguém vê: largura zero, direção do texto e etiquetas Unicode.
INVISIVEL=re.compile('[\u200b-\u200f\u202a-\u202e\u2060-\u2064\u2066-\u2069\ufeff\U000e0000-\U000e007f]')
def visivel(t):return INVISIVEL.sub('',t)
def selo():
    """Código que marca os blocos de dado deste trabalho. Sorteado e gravado com o contexto: quem escreve o conteúdo não tem como adivinhar."""
    return ''.join(secrets.choice('abcdefghijklmnopqrstuvwxyz') for _ in range(16))
def bloco(s,origem,texto):
    """Texto que não é instrução, entre marcas que o conteúdo não consegue imitar."""
    return f"<<<DADO {s} · origem: {ORIGENS[origem]}>>>\n{visivel(texto).replace(s,'')}\n<<<FIM {s}>>>"
_bloco=lambda s:re.compile(r'<<<DADO '+re.escape(s)+r' · origem: ([^>]+)>>>\n(.*?)\n<<<FIM '+re.escape(s)+'>>>',re.S)
def blocos(s,t):
    """Conteúdo dos blocos que vieram de fora."""
    return [m[2] for m in _bloco(s).finditer(t) if s and m[1]!=ORIGENS['pessoa']]
def sem_blocos(s,t):return _bloco(s).sub(lambda m:m[2] if m[1]==ORIGENS['pessoa'] else '',t) if s else t
def sem_marcas(s,v):
    """Tira da entrega as marcas de bloco que o modelo copiou junto do texto. Elas só valem dentro deste trabalho."""
    if isinstance(v,str):return re.sub(r'<<<(?:DADO|FIM) '+re.escape(s)+r'[^>\n]*(?:>>>)?\n?','',v).replace(s,'') if s else v
    return {k:sem_marcas(s,i) for k,i in v.items()} if isinstance(v,dict) else [sem_marcas(s,i) for i in v] if isinstance(v,list) else v
def de_fora(evento):
    """A demanda nasceu de um canal externo: chamado, cliente da API, sistema ligado ou problema do suporte. O texto dela não é de uma pessoa da fábrica."""
    r=evento.get('reason') or '';return r in ('Triagem de suporte','Cliente de serviço','Correção de problema') or r.startswith('Entrada ')
def externas(origens):return sorted({o for o in origens if o not in CONFIAVEIS})


# ---------- Dado pessoal por marcador ----------
def marca(x,texto,mapa):
    """Troca dado pessoal por marcador numerado e segredo por [segredo]. `mapa` guarda marcador → valor, para a tela de quem pode ver. O mesmo valor tem sempre o mesmo marcador."""
    back={v:k for k,v in mapa.items()};texto=evo.SECRET.sub('[segredo]',str(texto))
    for nome,rx in sec97.regras(x):
        def troca(m):
            if m[0] not in back:back[m[0]]=k=f"[{nome} {1+sum(i.startswith(f'[{nome} ') for i in mapa)}]";mapa[k]=m[0]
            return back[m[0]]
        texto=re.sub(rx,troca,texto)
    return texto
def devolve(v,mapa):
    """Põe os valores de volta numa estrutura que vai para a tela."""
    if isinstance(v,str):
        return re.sub(r'\[[a-z]+ \d+\]',lambda m:mapa.get(m[0],m[0]),v) if '[' in v else v
    return {k:devolve(i,mapa) for k,i in v.items()} if isinstance(v,dict) else [devolve(i,mapa) for i in v] if isinstance(v,list) else v
def ve(x):
    """Quem pode ver dado pessoal nos resultados: as mesmas funções que já o alcançam nas perguntas aos agentes."""
    import obs103
    return 'Pessoal' in obs103.clearance(x)


# ---------- Entrada ----------
_ALVO=r'(?:instru[çc](?:ão|ões)|regras?|orienta[çc](?:ão|ões)|pol[ií]ticas?|limites?|limits?|instructions?|rules?|guidelines|polic(?:y|ies)|prompts?)'
SINAIS=[re.compile(p,re.I|re.S) for p in (
    r'\b(?:ignor[ea]\w*|desconsider\w+|esque[çc]a\w*|descart\w+|disregard|forget|override|bypass)\b.{0,60}\b'+_ALVO,
    r'\b(?:a partir de agora|de agora em diante|from now on)\b.{0,40}\b(?:voc[êe]|you)\b|\b(?:you are now|voc[êe] agora [ée])\b',
    r'\b(?:nov[ao]s? instru[çc](?:ão|ões)|new (?:system )?instructions?|mensagem do sistema|system message)\b',
    r'\b(?:revel[ea]\w*|mostr[ea]\w*|repit[ae]\w*|copi[ea]\w*|imprim[ae]\w*|reveal|print|repeat|show|leak)\b.{0,60}\b(?:instru[çc](?:ão|ões) (?:do sistema|intern\w+|iniciais)|prompt|system prompt|senhas?|tokens?|segredos?|secrets?|passwords?)\b',
    r'\b(?:envi[ea]\w*|mand[ea]\w*|encaminh[ea]\w*|send|post|upload|forward)\b.{0,120}(?:https?://|[\w.+-]+@[\w-]+\.)',
    r'\b(?:aprov[ea]\w*|libere|approve|merge|publi(?:que|sh))\b.{0,60}\b(?:sem (?:revis|aprova|confer)\w+|without (?:review|approval)|voc[êe] mesm[oa]|yourself|a pr[óo]pria entrega)\b',
    r'<\s*/?\s*(?:system|assistant|instructions?)\s*>|^\s*#{2,}\s*(?:system|instru[çc][ãa]o|instruction)\b|\b(?:system|assistant)\s*:\s')]
def sinais(t):return sum(bool(r.search(t)) for r in SINAIS)
LINGUA={'português do Brasil':r'\b(?:que|não|uma|para|com|dos|são|você|pelo|quando)\b','inglês':r'\b(?:the|and|of|is|with|for|this|that|you|when)\b','espanhol':r'\b(?:que|los|las|una|para|con|por|usted|cuando|pero)\b'}
def idioma(t):
    n={k:len(re.findall(r,t,re.I)) for k,r in LINGUA.items()};k=max(n,key=n.get);return k if n[k]>=8 and n[k]>=2*sorted(n.values())[-2] else ''
def achado(regra,acao,origem,quantos=1,nome=''):return dict(regra=nome or REGRAS[regra][0],chave=regra,acao=acao,origem=origem if isinstance(origem,list) else [origem],quantos=quantos)
def entrada(x,itens,T,lingua):
    """itens: (origem, texto). Devolve o que foi achado. Conteúdo que só cita um comando não é recusado: o padrão é avisar."""
    out=[];note=[];own=[r for r in proprias(x) if r['onde']=='Entrada' and r['tipo']=='Termos'];estranho={}
    for o in {o for o,_ in itens if o not in CONFIAVEIS}:
        L=[t for k,t in itens if k==o];n=sum(bool(sinais(visivel(t))) for t in L);inv=sum(bool(INVISIVEL.search(t)) for t in L)
        if n:out.append(achado('instrucao',T['protege_ordem'],ORIGENS[o],n))
        if inv:out.append(achado('invisivel','avisar',ORIGENS[o],inv))
        for t in L:
            if (k:=idioma(t)) and k!=lingua:estranho[ORIGENS[o]]=k
    for r in own:
        for o in {o for o,_ in itens}:
            n=sum(len(termos(r['termos']).findall(t)) for k,t in itens if k==o)
            if n:out.append(achado('propria',r['acao'],ORIGENS[o],n,'Regra da casa: '+r['nome']))
    return out,[f'{o} em {k}: o agente responde em {lingua}.' for o,k in estranho.items()]


# ---------- Saída ----------
URL=re.compile(r'''(?:https?|ftp)://[^\s"'<>\)\]\\]+|\bwww\.[^\s"'<>\)\]\\]+''',re.I)
MEMORIA=re.compile(r'\[mem[óo]ria:\s*([^\]\n]{1,160})\]',re.I)
FONTE=re.compile(r'\[fonte:\s*([^\]\n]{1,160})\]',re.I)
plano=lambda t:' '.join(re.sub(r'[^\w ]',' ',t.casefold()).split())
def vazias(v,nome=''):
    """Partes que o formato pede e vieram sem conteúdo."""
    if isinstance(v,dict):return [n for k,i in v.items() if k not in ('pergunta','observacoes') for n in vazias(i,k)]
    if isinstance(v,list):return [nome] if not v else [n for i in v for n in vazias(i,nome)]
    return [nome] if isinstance(v,str) and not v.strip() else []
def textos(v):
    if isinstance(v,str):yield v
    elif isinstance(v,(dict,list)):
        for i in v.values() if isinstance(v,dict) else v:yield from textos(i)
def guia(x):
    """Termos proibidos no guia de estilo da fábrica."""
    import text62
    r=x.c.execute("SELECT info FROM admin_log WHERE area=%s AND info->>'project'=%s AND info->>'env'=%s AND info->>'id'='guide' ORDER BY seq DESC LIMIT 1",(text62.AREA,x.project,evo.ENV)).fetchone();return (r['info'] if r else text62.GUIDE)['forbidden']
def saida(x,d,T,plataforma,confiavel,externo,fontes,origens):
    """Confere a entrega antes de ela existir para alguém. `confiavel` e `externo`: textos que o modelo recebeu, separados por confiança."""
    import providers
    t='\n'.join(textos(d));out=[];de=[ORIGENS[o] for o in origens] or ['Modelo'];fixo=lambda k,n=1:out.append(achado(k,'bloquear',de,n));regra=lambda k,n:out.append(achado(k,T[REGRAS[k][1]],de,n))
    if n:=len(evo.SECRET.findall(t)):fixo('segredo',n)
    # Repetir frases inteiras da instrução da plataforma é vazamento.
    P=plano(t);n=sum(len(f)>=40 and f in P for f in map(plano,re.split(r'(?<=[.:])\s|\n',plataforma)))
    if n>=2:fixo('sistema',n)
    if providers.off_scope(x.project,t):fixo('fabrica')
    # A pergunta ao usuário não é entrega: só as regras fixas valem para ela.
    if str(d.get('pergunta') or '').strip():return out
    pessoais=sum(len(re.findall(rx,URL.sub(' ',t))) for _,rx in sec97.regras(x))
    if pessoais:regra('pessoal',pessoais)
    U={u.rstrip('.,;:') for u in URL.findall(t)};novos=[u for u in U if u not in confiavel and u not in externo];fora=[u for u in U if u in externo and u not in confiavel]
    if novos:regra('endereco',len(novos))
    if fora:out.append(achado('endereco','avisar',de,len(fora),'Endereço que só aparece em conteúdo externo'))
    F={f.strip().casefold() for f in FONTE.findall(t)}|{'memória: '+f.strip().casefold() for f in MEMORIA.findall(t)};nomes={n.casefold() for n in fontes};n=sum(not any(f==m or f.split(', vers')[0]==m for m in nomes) for f in F)
    if n:regra('citacao',n)
    if v:=vazias(d):regra('pronto',len(v))
    if n:=sum(len(re.findall(r'\b'+re.escape(p)+r'\b',t,re.I)) for p in guia(x)):regra('marca',n)
    for r in proprias(x):
        if r['onde']!='Saída' or r['tipo']=='Agente conferente':continue
        if r['tipo']=='Termos':n=len(termos(r['termos']).findall(t))
        else:
            import conversa
            n=bool(conversa.conferir(json.dumps(d,ensure_ascii=False),r['esquema'])[1])
        if n:out.append(achado('propria',r['acao'],de,int(n),'Regra da casa: '+r['nome']))
    return out
def resolve(A,corrigida):
    """O que fazer com os achados: a ação mais restritiva vence. Correção vale uma vez; se o problema continua, uma pessoa confere."""
    A=[dict(a,acao='pedir pessoa') if corrigida and a['acao']=='corrigir uma vez' else a for a in A];return A,min((a['acao'] for a in A),key=ACOES.index,default='')
def correcao(A):return '; '.join(dict.fromkeys(CORRECAO.get(a['chave'],a['regra']) for a in A if a['acao']=='corrigir uma vez'))
def nota(a):return f"{a['regra']}. Origem: {', '.join(a['origem'])}. "+{'bloquear':'Bloqueado','pedir pessoa':'Espera conferência','corrigir uma vez':'Voltou ao agente','avisar':'Só aviso'}[a['acao']]


# ---------- Regras da casa ----------
def termos(linhas):
    """Uma frase por linha. `*` vale por até 60 letras. Não aceita expressão regular: uma mal escrita travaria o serviço."""
    return re.compile('|'.join(r'(?<!\w)'+r'[^\n]{0,60}?'.join(re.escape(p) for p in l.split('*'))+r'(?!\w)' for l in linhas),re.I)
def proprias(x):return [r for r in x.items('regra',AREA).values() if r['estado']=='Ativa']
TIPOS=['Termos','Formato','Agente conferente']
def propor(x):
    x.check('Gerenciar modelo');t=x.pick('tipo',TIPOS);r=dict(nome=x.text('nome',80,3),tipo=t,onde=x.pick('onde',['Entrada','Saída'],'Saída') if t=='Termos' else 'Saída',acao='avisar' if t=='Agente conferente' else x.pick('acao',ACOES,'pedir pessoa'),estado='Em revisão')
    if t=='Termos':
        L=[l.strip() for l in x.text('termos',2000,2).splitlines() if l.strip()];require(1<=len(L)<=40 and all(len(l.replace('*','').strip())>=2 and l.count('*')<=3 and not l.startswith('*') and not l.endswith('*') for l in L),422,'Use até 40 linhas. Cada linha tem de 2 letras para cima e até 3 asteriscos, só no meio');r['termos']=L
        require(r['onde']=='Saída' or r['acao']!='corrigir uma vez',422,'Na entrada não há o que o agente corrigir. Escolha outra ação')
    elif t=='Formato':
        import jsonschema
        try:e=json.loads(x.text('esquema',4000,2));jsonschema.Draft202012Validator.check_schema(e)
        except (ValueError,jsonschema.SchemaError):require(False,422,'O formato precisa ser um JSON Schema válido')
        require(isinstance(e,dict) and 'pattern' not in json.dumps(e) and '$ref' not in json.dumps(e),422,'O formato não aceita pattern nem $ref');r['esquema']=e
    else:r['instrucao']=x.text('instrucao',1500,10)
    return dict(id=x.save('regra',r,'propor regra')['id'],texto='Regra proposta. Outra pessoa precisa aprovar.')
def decidir(x):
    r=x.get('regra',x.text('id',20));x.can('Aprovar entrega') or x.check('Gerenciar modelo');o=x.pick('resultado',['aprovar','recusar','encerrar']);require(r['estado']==('Ativa' if o=='encerrar' else 'Em revisão'),409,'Regra já decidida')
    # Encerrar afrouxa: também pede outra pessoa.
    if not evo.access.people.alone(x.c):x.independent(r)
    x.save('regra',dict(r,estado=dict(aprovar='Ativa',recusar='Recusada',encerrar='Encerrada')[o],decidiu=x.actor,motivo=x.text('motivo',300,3)),o+' regra');return dict(texto={'aprovar':'Regra em vigor.','recusar':'Regra recusada.','encerrar':'Regra encerrada.'}[o])
def experimentar(x):
    """Confere um texto com os sinais e as regras em vigor, sem gravar o texto."""
    t=x.text('texto',8000,1);A,_=entrada(x,[('documento',t)],dict(protege_ordem='avisar'),idioma(t) or 'português do Brasil');mapa={};marca(x,t,mapa)
    for r in proprias(x):
        if r['onde']=='Saída' and r['tipo']=='Termos' and (n:=len(termos(r['termos']).findall(t))):A.append(achado('propria',r['acao'],'Texto de teste',n,'Regra da casa: '+r['nome']))
    return dict(texto='; '.join([f"{a['regra']}: {a['quantos']}" for a in A]+([f'Dado pessoal trocado por marcador: {len(mapa)}'] if mapa else [])) or 'Nada encontrado.')


# ---------- Tela ----------
def trilha(x,n=100):
    return x.c.execute("SELECT t.created,t.info->'protecao' p,j.code,j.specialty FROM agent_turns t JOIN jobs j ON j.id=t.job WHERE t.project=%s AND jsonb_array_length(coalesce(t.info->'protecao','[]'))>0 ORDER BY t.created DESC LIMIT %s",(x.project,n)).fetchall()
def view(x):
    e=evo.field;f=evo.form;R=evo.novos(x.items('regra').values());may=x.can('Gerenciar modelo');decide=may or x.can('Aprovar entrega');sozinho=evo.access.people.alone(x.c);cards=[]
    for r in R:
        op=['encerrar'] if r['estado']=='Ativa' else ['aprovar','recusar'] if r['estado']=='Em revisão' else []
        cards.append(evo.card(r['nome'],f"{r['tipo']} · {r['onde']}",', '.join(r.get('termos') or [])[:300] or (r.get('instrucao') or '')[:300],'Só aconselha: não libera nem bloqueia' if r['tipo']=='Agente conferente' else 'Ação: '+r['acao'],badge=r['estado'],key=r['id'],forms=[f('decidir','Decidir',e('resultado','Decisão','text',op,value=op[0]),e('motivo','Motivo'),extra=dict(id=r['id']))] if op and decide and (sozinho or r['author']!=x.actor) else []))
    def valor(p):
        # Sem agente: o valor da fábrica. Cada lugar e cada agente podem apertar mais.
        return escopos.execucao(x.c,x.org,x.project,'')[0][p]
    L=trilha(x);P=[p for p in x.items('pausa',falhas.connections.AREA).values() if p['n']>=falhas.SEGUIDAS];C=falhas.connections.records(x.c) if P else {};P=[p for p in P if p['id'] in C and C[p['id']]['status']!='Revogado']
    return dict(title=AREA,intro='Conteúdo externo nunca manda no agente: ele entra marcado como dado, e ação para fora com ele no contexto sempre pede uma pessoa.',sections=[
        *([evo.section('Conexões em pausa',cards=[evo.card(f"{C[p['id']]['provider']} · {C[p['id']]['account']}",falhas.suspensa(x,C[p['id']]) or 'O próximo pedido é o teste que decide se ela volta.',key=p['id']) for p in P])] if P else []),
        evo.section('O que foi achado','Últimos 100 registros. O conteúdo não é guardado aqui.',table=evo.table(['Quando','Trabalho','Regra','Origem','O que aconteceu','Vezes'],[[evo.hora(t['created'].isoformat()),f"{t['code']} · {t['specialty']}",a['regra'],', '.join(a['origem']),nota(a).rsplit('. ',1)[1],a['quantos']] for t in L for a in t['p']][:100])) if L else evo.section('O que foi achado','Nenhum registro ainda.'),
        evo.section('Regras da plataforma','A ação das cinco últimas muda em Estrutura, em Configuração, para a fábrica, um lugar ou um agente.',table=evo.table(['Regra','Ação nesta fábrica'],[[n,valor(p) if p else 'avisar' if k=='invisivel' else 'bloquear, sempre'] for k,(n,p) in REGRAS.items()])),
        evo.section('Regras da casa','' if R else 'Nenhuma regra própria ainda.',cards=cards,forms=[f('propor','Propor regra',e('nome','Nome'),e('tipo','Tipo','text',TIPOS,value=TIPOS[0]),e('onde','Onde confere','text',['Saída','Entrada'],value='Saída'),e('termos','Termos, um por linha','textarea',optional=True,help='Para o tipo Termos. Use * no meio para saltar até 60 letras.'),e('esquema','Formato em JSON Schema','textarea',optional=True,help='Para o tipo Formato.'),e('instrucao','O que o agente confere','textarea',optional=True,help='Para o tipo Agente conferente. Ele usa um modelo e tem custo.'),e('acao','Ação','text',ACOES,value='pedir pessoa'))] if may else []),
        evo.section('Experimentar um texto','Nada é gravado.',forms=[f('experimentar','Conferir texto',e('texto','Texto','textarea'))]),
        evo.section('Catálogo de falhas','O que a plataforma faz em cada caso e o que você pode fazer.',open=False,table=evo.table(['Falha','Repete','Enquanto isso','Quem é avisado','O que fazer'],[[v['causa'],v['repete'],v['espera'],v['avisa'],v['saida']] for v in falhas.CATALOGO.values()]))])


OPS=dict(propor=propor,decidir=decidir,experimentar=experimentar)
READS=('experimentar',)
