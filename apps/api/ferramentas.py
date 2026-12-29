"""Ferramentas que um agente pode usar durante o trabalho. Cada uma confere a permissão aqui, no servidor: o que o modelo pede é só um pedido.
Ferramenta com efeito grava o efeito e o passo na mesma transação, para não acontecer duas vezes."""
import json
import access,backlog,evo,kits57,rag81,roster,sec97,skills68
from psycopg.types.json import Jsonb

TEXTO=6000   # letras do resultado que voltam ao modelo
_obj=lambda **k:dict(type='object',properties=k,required=list(k),additionalProperties=False)
BASE={
    'buscar_conhecimento':dict(rotulo='Buscar nas bases do agente',descricao='Procura trechos nas bases de conhecimento ligadas a você. Use uma pergunta curta.',parametros=_obj(pergunta=dict(type='string',description='O que procurar')),efeito=False,origem='documento'),
    'anotar':dict(rotulo='Deixar uma nota para quem revisa',descricao='Registra uma nota curta para a pessoa que vai revisar a entrega. Use para risco, dúvida ou suposição.',parametros=_obj(nota=dict(type='string',description='A nota, em uma ou duas frases')),efeito=True,origem='plataforma'),
    'ler_demanda':dict(rotulo='Ler a demanda e o que ela depende',descricao='Mostra a demanda deste trabalho e a situação das demandas de que ela depende.',parametros=_obj(),efeito=False,origem='pessoa'),
}


class Negada(Exception):
    """O modelo pediu algo que este agente não pode ou não sabe usar. A frase volta para ele. `regra`: quando é barreira de permissão, vai para a trilha."""
    def __init__(e,frase,regra=''):super().__init__(frase);e.regra=regra


def bases(x,agente,klass):
    """Bases que o agente alcança e que cabem na classe combinada para este trabalho. Devolve também quantas ficaram de fora pela classe."""
    import motor
    pool=rag81.agents(x.c,x.org,x.project);own=[s for s in rag81.states(x.c,x.org,x.project).values() if s['active'] and rag81.allowed(x.actor,s,agente,pool)];top=sec97.CLASSES.index(klass)
    ok=[s for s in own if sec97.CLASSES.index(motor.CLASSE.get(rag81.secrecy(s),'Sensível'))<=top];return ok,len(own)-len(ok)
def habilidades(x,agente):
    """Habilidades do kit em uso pelo agente que têm função determinística."""
    s=kits57.state(x.c,x.project);e=kits57.effective(s,agente,roster.roster(x.c,x.org,x.project));skills68.load()
    return {f'habilidade_{n+1}':i for n,i in enumerate(s['items']['skill'][k] for k in e['skills']) if i.get('handler') in skills68.HANDLERS}
def lista(x,agente,klass):
    """O que é oferecido ao modelo neste trabalho, já filtrado pelo que o agente pode."""
    out=[dict(nome=k,**v) for k,v in BASE.items() if k!='buscar_conhecimento' or agente and bases(x,agente,klass)[0]]
    for n,i in (habilidades(x,agente) if agente else {}).items():
        out.append(dict(nome=n,rotulo=i['name'],descricao=f"{i['name']}. {i['instructions']}"[:900],parametros=dict(type='object',properties={k:{} for k in i.get('inputs') or []},additionalProperties=True),efeito=False,origem='ferramenta'))
    return out
def publica(t):return dict(nome=t['nome'],descricao=t['descricao'],parametros=t['parametros'])


def externa(x,job,agente,klass,t,args,origens):
    """Ação para fora da fábrica. Passa pelas políticas de autonomia e, com conteúdo externo no contexto, sempre espera uma pessoa."""
    import gov116
    from catalog import digest
    r=gov116.request(x.of(gov116.AREA,{'action':t['acao'],'details':args,'agent':agente,'class':klass,'key':digest([job['id'],t['nome'],args])[:40],'externo':bool(origens)}))
    return {'Aguardando aprovação':'O pedido foi registrado e espera a aprovação de uma pessoa. Nada foi enviado.','Executando':'Ação autorizada pela política. O resultado aparece em Governança.'}.get(r['situacao'],'Nada foi enviado. O pedido ficou registrado como: '+r['situacao']+'.'),None
def usa(x,job,agente,klass,nome,args,oferta,origens=(),marcas=None):
    """Executa sem efeito colateral e devolve (texto, efeito). O efeito é o que o motor grava junto do passo.
    `origens`: de onde veio o conteúdo externo que o modelo já leu. `marcas`: dado pessoal que ele só conhece por marcador."""
    if nome not in {t['nome'] for t in oferta}:raise Negada('Esta ferramenta não existe ou não está liberada para você.','Ferramenta não liberada para o agente')
    t=next(t for t in oferta if t['nome']==nome)
    access.check(x.c,x.project,x.actor,'Executar')
    if '_invalido' in args:raise Negada('Os dados da ferramenta não são um objeto JSON válido.')
    if t.get('acao'):return externa(x,job,agente,klass,t,args,origens)
    # A nota vai para o registro do trabalho e guarda o marcador, não o dado.
    if nome!='anotar' and marcas:
        import protecao
        args=protecao.devolve(args,marcas)
    text=lambda k,top:str(args.get(k) or '').strip()[:top] or (_ for _ in ()).throw(Negada(f'Preencha o campo {k}.'))
    if nome=='buscar_conhecimento':
        q=text('pergunta',400);ok,fora=bases(x,agente,klass);hits=[]
        for s in ok:hits+=[dict(fonte=h['source'],versao=h['version'],texto=h['text'],nota=h['score']) for h in rag81.search(x.c,x.org,x.project,x.actor,s,dict(agent=agente,question=rag81.gateway61.consulta(q)))['hits']]
        hits=sorted(hits,key=lambda h:-h.pop('nota'))[:6];return json.dumps(dict(trechos=hits,**({'aviso':f'{fora} base(s) com dado mais reservado não foram consultadas.'} if fora else {})),ensure_ascii=False),None
    if nome=='anotar':text('nota',500);n=nota_de(args);return 'Nota registrada para quem revisa.',dict(nota=n)
    if nome=='ler_demanda':
        H=backlog.history(x.c);e=H[job['code']][-1];t=e['content'];return json.dumps(dict(codigo=job['code'],versao=e['version'],situacao=e['state'],objetivo=t['objetivo'],depende_de=[dict(codigo=d,situacao=H[d][-1]['state'],objetivo=H[d][-1]['content']['objetivo']) for d in t['dependencias'] if d in H]),ensure_ascii=False),None
    i=habilidades(x,agente).get(nome)
    if not i:raise Negada('Esta habilidade saiu de uso.')
    try:return json.dumps(skills68.run(i['handler'],args,i.get('params')),ensure_ascii=False,default=str),None
    except Exception as e:raise Negada('A habilidade recusou os dados: '+str(getattr(e,'detail',type(e).__name__))[:300]) from None
def origem_demanda(c,code):
    """`ler_demanda` mostra também as dependências: basta uma ter vindo de fora."""
    import protecao
    H=backlog.history(c);return 'ferramenta' if any(protecao.de_fora(H[d][0]) for d in (code,*H[code][-1]['content']['dependencias']) if d in H) else 'pessoa'
def nota_de(args):
    """A nota como ela fica registrada, na trilha e na entrega."""
    return evo.mask(str(args.get('nota') or '').strip()[:500])
def aplica(c,job,efeito):
    """Efeito local de uma ferramenta, na transação que grava o passo."""
    if 'nota' in efeito:c.execute('UPDATE jobs SET audit=audit||%s WHERE id=%s AND token=%s',(Jsonb([efeito]),job['id'],job['token']))
