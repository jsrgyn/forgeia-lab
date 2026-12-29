"""Caminho único de uma chamada de modelo: confere a conexão, reserva saldo, passa pela porta de saída, envia, lê, acerta o consumo e repete só o que pode dar certo.
Serve à conferência da conexão, à bancada e aos agentes. A espera pelo provedor acontece sempre fora da transação."""
import json,math,time
from fastapi import HTTPException
import ambiente,cofre,connections,conversa,ensaio,evo,fin112,sec97
from conversa import Falha,Pedido


def texts(p):
    """Tudo o que é texto do pedido, para a porta de saída decidir. O corpo do provedor traz códigos que não podem ser alterados."""
    out=[p.instrucao]
    for m in p.mensagens:out+=[m.get('texto') or '',*[json.dumps(t['argumentos'],ensure_ascii=False) for t in m.get('pedidos',[])],*[r['texto'] for r in m.get('resultados',[])]]
    return '\n'.join(filter(None,out+[json.dumps(p.ferramentas,ensure_ascii=False) if p.ferramentas else '',json.dumps(p.esquema,ensure_ascii=False) if p.esquema else '']))
def clean(x,p):
    """Troca identificador pessoal e segredo por marcador em cada texto, antes de montar o corpo."""
    go=lambda t:sec97.minimize(x,t)[0] if t else t;M=[]
    for m in p.mensagens:
        m=dict(m)
        if m.get('texto') and m['papel']!='modelo':m['texto']=go(m['texto'])
        if m.get('resultados'):m['resultados']=[dict(r,texto=go(r['texto'])) for r in m['resultados']]
        M.append(m)
    return Pedido(**{**p.__dict__,'instrucao':go(p.instrucao),'mensagens':M})
def size(p):return math.ceil(len(texts(p))/3)+1600*sum(len(m.get('imagens') or []) for m in p.mensagens)
PROVA=25   # a conferência responde na própria tela, que espera até 30 s
class Recusa(Exception):
    """A plataforma não deixou sair: saldo, fornecedor, credencial ou alcance. Não é falha do provedor."""


def abrir(x,item,p,refs,klass,feature,provando=False):
    """Dentro da transação: tudo o que pode impedir vem antes de reservar. Devolve o que é preciso para enviar depois."""
    r=connections.get(x.c,item);why=connections.blocked(x,r,refs.get('agente',''),provando)
    if why:raise Recusa(why)
    f=connections.ficha(r);teto=min(p.teto,connections.limite(r,'saida'));notes=[] if teto==p.teto else ['Teto de saída reduzido ao da conexão.'];p=Pedido(**{**p.__dict__,'teto':teto});name=connections.vendor(r)
    text=texts(p);limpo=clean(x,p);body,more=conversa.montar(f,limpo);R={**refs,'conexao':r['id']}
    try:h,_=fin112.hold(x,'inferência',name,p.modelo,size(p),teto,0,R,feature=feature)
    # A recusa por saldo volta como resultado: como erro, desfaria também o aviso de 100%.
    except HTTPException as e:return dict(recusa=str(e.detail))
    out=dict(reserva=h['id'],ficha=f,item=r['id'],avisos=notes+more,segundos=min(connections.limite(r,'tempo'),PROVA if provando else 600),simulado=r['provider']=='Simulador',ensaio=r.get('ensaio',''),pedido=p,par=None)
    if out['simulado']:return out
    d=r['destino'];e=sec97.egress(x.of(sec97.AREA),name,'modelo',klass,text,envio=dict(destino=d,caminho=r['caminhos']['conversa'],item=r['id'],cabecalhos=f['destino']['fixos'] or None,segundos=out['segundos'],ferramenta=connections.AREA,agente=refs.get('agente') or None,corpo=json.dumps(body,ensure_ascii=False)),interno=connections.local(r))
    if not e['ok']:
        fin112.release(x.of(fin112.AREA,dict(id=h['id'],note='Recusado pela porta de saída')));out['recusa']='Pedido não enviado. '+e['motivo'];return out
    out['par']=e['envio'];return out
def acertar(project,actor,o,u,seconds):
    evo.within(project,actor,fin112.AREA,lambda x:fin112.settle(x.of(fin112.AREA,dict(id=o['reserva'],input=u['entrada'],output=u['saida'],cached=min(u['cache'],u['entrada']),seconds=round(seconds,3),measure='medido' if u['medido'] else 'estimado',detalhe=u))))
def soltar(project,actor,o,lost,note='O provedor recusou antes de responder'):
    """Recusa do provedor libera a reserva. Sem resposta, ele pode ter cobrado: a estimativa fica."""
    evo.within(project,actor,fin112.AREA,lambda x:(fin112.lose if lost else fin112.release)(x.of(fin112.AREA,dict(id=o['reserva'],note=note))))


def uma(o):
    """Um envio. Devolve a resposta no formato comum ou levanta Falha."""
    if o['simulado']:
        if o['ensaio']:raise Falha(o['ensaio'],espera=0)
        p=o['pedido'];return ensaio.responde(p.mensagens,p.ferramentas,p.escolha,p.esquema,p.instrucao)
    try:
        a=cofre.send(o['par']);raw=a.read(8*2**20)
    except cofre.Refused as e:
        t=str(e);raise Falha('tempo' if 'tempo' in t else 'indisponivel',t,repete='parada' not in t and 'revogada' not in t) from None
    if a.status!=200:raise conversa.failure(o['ficha'],a.status,a.headers,raw)
    try:d=json.loads(raw)
    except ValueError:raise Falha('formato') from None
    return conversa.ler(o['ficha'],d)
def chamar(project,actor,item,p,refs=None,klass='Interna',feature='bancada',provando=False,dormir=time.sleep):
    """Pedido inteiro, com repetição limitada. Cada tentativa tem a sua reserva: só a que respondeu é medida."""
    refs=refs or {};last=None;tries=0
    while True:
        tries+=1;o=evo.within(project,actor,connections.AREA,lambda x:abrir(x,item,p,refs,klass,feature,provando))
        if o.get('recusa'):raise Recusa(o['recusa'])
        t0=time.monotonic()
        try:r=uma(o)
        except Falha as f:
            took=time.monotonic()-t0;soltar(project,actor,o,f.codigo==0 and not o['simulado'] and f.tipo in ('tempo','formato','indisponivel') or f.codigo==200);last=f
            if not f.repete or tries>=(1 if provando else o['ficha']['limites']['tentativas']) or f.espera>30:f.tentativas=tries;raise
            dormir(max(f.espera,2**(tries-1)));continue
        took=time.monotonic()-t0
        if not r['consumo']['medido']:r['consumo'].update(entrada=size(p),saida=math.ceil(len(r['texto'])/3))
        acertar(project,actor,o,r['consumo'],took);r.update(segundos=round(took,2),tentativas=tries,reserva=o['reserva'],simulado=o['simulado']);r['avisos']=o['avisos']+r['avisos'];return r
