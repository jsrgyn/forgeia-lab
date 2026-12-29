"""Ponte pessoal: o Claude Code que a própria pessoa abriu no Mac dela. Existe só enquanto o comando `sh lab32 ponte-ia` está aberto.
Aqui fica o lado da plataforma. Dono, origem, tamanho e vez são conferidos de novo no Mac. O login é da pessoa e nunca passa por aqui."""
import json,socket,time
import ambiente,conversa,evo,people
from catalog import require

ID,NOME='ponte','Claude Code'
SOQUETE='/tmp/ponte-ia.sock'
CUSTO='assinatura pessoal, sem valor informado'
CONEXAO=dict(id=ID,provider=NOME,account='ponte pessoal',destino=None)
MODELO=dict(id=ID,model=NOME,context=65000,output=4000)   # contexto que cabe no limite de texto da ponte
FECHADA='A ponte pessoal está fechada. Abra com sh lab32 ponte-ia e ligue de novo para continuar com ela. Retomar segue com o modelo da fábrica, que pode ter custo'
TERMOS=dict(em='2026-12-29',pode='A pessoa pode usar a própria assinatura no Claude Code oficial, sem modificação. Os limites supõem uso individual comum.',
    nao='Um produto não pode encaminhar pedidos pela assinatura em nome de usuários, nem guardar ou repassar o login. Por isso a ponte serve só a quem a abriu e só para o próprio trabalho.',
    pagina='https://code.claude.com/docs/en/legal-and-compliance',codex='Sem ponte. Os termos da OpenAI proíbem extrair respostas por programa, e a documentação recomenda chave de API para automação. Cadastre a OpenAI com chave.',codex_pagina='https://openai.com/policies/row-terms-of-use/')


def fala(m,segundos=3,parada=None):
    """Uma mensagem ao Mac. None quando a ponte está fechada."""
    if ambiente.trial():return None
    s=socket.socket(socket.AF_UNIX)
    try:
        s.settimeout(2);s.connect(SOQUETE);s.sendall(json.dumps(m,ensure_ascii=False).encode()+b'\n');s.settimeout(.5);raw=b'';fim=time.monotonic()+segundos
        while True:
            if parada and parada.pedida:return dict(ok=False,tipo='parada',texto='Parado.')
            if time.monotonic()>fim:return dict(ok=False,tipo='tempo',texto='A ponte passou do tempo limite.')
            try:part=s.recv(65536)
            except TimeoutError:continue
            if not part:break
            raw+=part
        return json.loads(raw) if raw else None
    except (OSError,ValueError):return None
    finally:s.close()
def estado(project,person):
    """O que esta pessoa vê. A conta de outra pessoa não aparece."""
    r=fala(dict(op='estado',project=project,person=person))
    return dict(aberta=bool(r),ligada=bool(r and r['ligada']),de_outra=bool(r and r['de_outra']),trabalhos=bool(r and r['trabalhos']),versao=r['versao'] if r else '')
def tela(project,person):return None if ambiente.trial() else dict(estado(project,person),termos=TERMOS,producao=not ambiente.trial() and ambiente.PROD==ambiente.ENV,custo=CUSTO)
def ligar(x,d):
    require(d.get('aceite') is True,409,'Confirme que leu os termos e que o uso é só seu')
    if ambiente.ENV==ambiente.PROD:require((x.c.execute('SELECT owner FROM people WHERE person=%s',(x.actor,)).fetchone() or {}).get('owner'),403,'Em produção, só o dono da instalação liga a ponte pessoal')
    r=fala(dict(op='ligar',project=x.project,person=x.actor,nome=people.label(x.project,x.actor),codigo=d.get('codigo'),trabalhos=d.get('trabalhos') is True));require(r,409,'A ponte está fechada. Abra com sh lab32 ponte-ia');require(r['ok'],409,r.get('texto',''))
    x.log(x.c,x.org,x.actor,x.area,'ligar ponte pessoal',dict(ponte=dict(programa=r['versao'],trabalhos=d.get('trabalhos') is True,termos=TERMOS['em'])));return dict(ok=True,texto='Ponte ligada à sua conta.')
def desligar(x):
    r=fala(dict(op='desligar',project=x.project,person=x.actor));require(r and r['ok'],409,'A ponte não está ligada à sua conta');x.log(x.c,x.org,x.actor,x.area,'desligar ponte pessoal',dict(ponte=dict()));return dict(ok=True,texto='Ponte desligada da sua conta.')


def achatar(p):
    """Texto puro: a ponte não leva imagem, ferramenta nem formato próprio do provedor."""
    if p.ferramentas or p.vetores or any(m.get('imagens') or m.get('pedidos') or m.get('resultados') for m in p.mensagens):raise conversa.Falha('formato','A ponte pessoal só leva texto.')
    quem=dict(pessoa='Pedido',modelo='Sua resposta anterior');T='\n\n'.join(f"## {quem.get(m['papel'],'Pedido')}\n{m['texto']}" for m in p.mensagens)
    return p.instrucao+('\n\nResponda só com um JSON que siga este esquema, sem texto antes nem depois:\n'+json.dumps(p.esquema,ensure_ascii=False) if p.esquema else ''),T
def uma(project,actor,p,refs,klass,parada=None):
    """Uma pergunta, na mesma forma de resposta dos outros provedores."""
    import chamada
    if klass not in ('Pública','Interna'):raise chamada.Recusa(f'Dado classificado como {klass} não passa pela ponte pessoal')
    def abre(x):
        # A ponte não passa pela porta de saída: a parada de emergência é conferida aqui.
        import connections,gov116
        if why:=gov116.blocked(x.c,project,actor,tool=connections.AREA,vendor='Ponte pessoal',**(dict(agent=refs['agente']) if refs.get('agente') else {})):raise chamada.Recusa(why)
        return chamada.clean(x,p)
    limpo=evo.within(project,actor,'Segurança e privacidade',abre);instrucao,texto=achatar(limpo);t0=time.monotonic()
    r=fala(dict(op='perguntar',project=project,person=actor,origem=refs.get('origem',''),trabalho=bool(refs.get('demanda')),texto=texto,instrucao=instrucao),330,parada)
    if parada and parada.pedida:raise chamada.Cancelado()
    if not r:raise conversa.Falha('indisponivel',FECHADA)
    if not r['ok']:
        if r['tipo']=='recusa':raise chamada.Recusa(r['texto'])
        if r['tipo']=='ocupada':raise chamada.Ocupado(r['texto'])
        raise conversa.Falha(r['tipo'],r['texto'])
    took=round(time.monotonic()-t0,2);u=conversa.usage(r['entrada'],r['saida'],r['cache'],medido=r['medido']) if r['medido'] else conversa.usage(chamada.size(p),len(r['texto'])//3+1,medido=False)
    import connections
    evo.within(project,actor,connections.AREA,lambda x:x.log(x.c,x.org,x.actor,connections.AREA,'usar ponte pessoal',dict(ponte=dict(tokens=u,segundos=took,custo=CUSTO,demanda=refs.get('demanda',''),agente=refs.get('agente','')))))
    return dict(texto=r['texto'],pedidos=[],bruto=None,parada='fim',consumo=u,estruturado=None,avisos=[],segundos=took,tentativas=1,reserva='',simulado=False,valor=None,poupado={},pessoal=True)
