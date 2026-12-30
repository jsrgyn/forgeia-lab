"""Caminho único de uma chamada de modelo: confere a conexão, reserva saldo, passa pela porta de saída, envia, lê, acerta o consumo e repete só o que pode dar certo.
Serve à conferência da conexão, à bancada e aos agentes. A espera pelo provedor acontece sempre fora da transação."""
import json,math,time
from dataclasses import replace
from fastapi import HTTPException
import ambiente,cofre,connections,conversa,ensaio,evo,falhas,fin112,pessoal,sec97
from conversa import Falha,Pedido


def texts(p):
    """Tudo o que é texto do pedido, para a porta de saída decidir. O corpo do provedor traz códigos que não podem ser alterados."""
    out=[p.instrucao,*p.vetores]
    for m in p.mensagens:out+=[m.get('texto') or '',*[json.dumps(t['argumentos'],ensure_ascii=False) for t in m.get('pedidos',[])],*[r['texto'] for r in m.get('resultados',[])]]
    return '\n'.join(filter(None,out+[json.dumps(p.ferramentas,ensure_ascii=False) if p.ferramentas else '',json.dumps(p.esquema,ensure_ascii=False) if p.esquema else '']))
def troca(v,go):
    """A mesma estrutura, com `go` em cada texto."""
    return go(v) if isinstance(v,str) and v else {k:troca(i,go) for k,i in v.items()} if isinstance(v,dict) else [troca(i,go) for i in v] if isinstance(v,list) else v
def fala_do_modelo(x,p):
    """O que o modelo escreveu volta para ele. Texto e argumento vão com marcador: um dado pessoal que ele inventou não muda a classe do pedido nem sai em claro."""
    go=lambda t:sec97.minimize(x,t)[0];return replace(p,mensagens=[dict(m,**troca({k:m[k] for k in ('texto','pedidos') if m.get(k)},go)) if m['papel']=='modelo' else m for m in p.mensagens])
def clean(x,p):
    """Troca identificador pessoal e segredo por marcador em cada texto, antes de montar o corpo."""
    go=lambda t:sec97.minimize(x,t)[0] if t else t;M=[]
    for m in fala_do_modelo(x,p).mensagens:
        m=dict(m)
        if m.get('texto') and m['papel']!='modelo':m['texto']=go(m['texto'])
        if m.get('resultados'):m['resultados']=[dict(r,texto=go(r['texto'])) for r in m['resultados']]
        M.append(m)
    return replace(p,instrucao=go(p.instrucao),mensagens=M,vetores=[go(t) for t in p.vetores],ferramentas=[dict(t,descricao=go(t['descricao'])) for t in p.ferramentas])
def size(p):return math.ceil(len(texts(p))/3)+1600*sum(len(m.get('imagens') or []) for m in p.mensagens)
PROVA=25   # a conferência responde na própria tela, que espera até 30 s
class Recusa(Exception):
    """A plataforma não deixou sair: saldo, fornecedor, credencial ou alcance. Não é falha do provedor."""


class Ocupado(Exception):
    """O servidor deste Mac já atende o número de pedidos combinado, e a espera pela vez acabou."""
class Cancelado(Exception):
    """A pessoa ou a parada interrompeu. O que já tinha sido usado foi lançado."""
class Parada:
    """Cancelamento de um pedido, também com o provedor em silêncio: o serviço de saída fecha a conexão com ele."""
    def __init__(s):s.pedida=False;s.org=s.alvo=''
    def __call__(s):
        s.pedida=True
        if s.alvo:cofre.halt(s.org,'Pedido',s.alvo)


# ---------- Dentro da transação ----------
def vez(x,r):
    """Servidor deste Mac atende um pedido por vez, ou o que a pessoa ajustar. Reserva que passou do prazo não segura a fila."""
    if not connections.local(r):return False
    top=connections.limite(r,'simultaneos');same={k for k,v in connections.records(x.c).items() if connections.local(v) and v['destino']['porta']==r['destino']['porta']}
    now=time.time();return sum(h['state']=='Reservada' and h['scope'].get('Conexão') in same and now-h['ts']<connections.limite(r,'tempo')+30 for h in x.items('reserva',fin112.AREA).values())>=top
def capaz(x,r,p):
    """O que o modelo liberado não faz é recusado antes de gastar tempo."""
    m=next((m for m in connections.models(x.c,r['id']) if m['model']==p.modelo),None);C=(m or {}).get('capacidades') or {};no=lambda k:C.get(k,{}).get('tem') is False
    if p.ferramentas and no('ferramentas'):raise Recusa('Este modelo não usa ferramentas. Escolha outro.')
    if any(i.get('imagens') for i in p.mensagens) and no('imagem'):raise Recusa('Este modelo não entende imagem. Escolha outro.')
    if p.vetores and r['provider']!=connections.SIMULADOR and not r['caminhos'].get('vetores'):raise Recusa('Esta conexão não faz busca por significado.')
def abrir(x,item,p,refs,klass,feature,provando=False,partes=False,volta=1,lote=False):
    """Tudo o que pode impedir vem antes de reservar. Devolve o que é preciso para enviar depois."""
    r=connections.get(x.c,item);why=connections.blocked(x,r,refs.get('agente',''),provando)
    if why:raise Recusa(why)
    if why:=falhas.suspensa(x,r,provando):return dict(suspensa=why)
    if vez(x,r):return dict(ocupado=True,tempo=connections.limite(r,'tempo'))
    f=connections.ficha(r);capaz(x,r,p);teto=min(p.teto,connections.limite(r,'saida'));notes=[] if teto==p.teto else ['Teto de saída reduzido ao da conexão.'];p=replace(p,teto=teto);name=connections.vendor(r);partes=partes and f['capacidades']['partes']
    text=texts(fala_do_modelo(x,p));limpo=clean(x,p);body,more=conversa.montar(f,limpo,partes);R={**refs,'conexao':r['id']}
    # A recusa por saldo volta como resultado: como erro, desfaria também o aviso de 100%.
    try:h,again=fin112.hold(x,'embeddings' if p.vetores else 'inferência',name,p.modelo,size(p),teto,0,R,key=p.chave and f'{p.chave}:{volta}',feature=feature,plataforma=True)
    except HTTPException as e:return dict(recusa=str(e.detail))
    if lote and not again:h=x.of(fin112.AREA).save('reserva',dict(h,lote=f['lote_custo']),'pedido em lote',area=fin112.AREA);body=dict(requests=[dict(custom_id=h['id'],params=body)])
    if again:raise Recusa('Este pedido já foi enviado. Ele não sai nem conta duas vezes.')
    out=dict(reserva=h['id'],org=x.org,ficha=f,item=r['id'],avisos=notes+more,segundos=min(connections.limite(r,'tempo'),PROVA if provando and not connections.local(r) else 600),simulado=r['provider']=='Simulador',ensaio=r.get('ensaio',''),pedido=p,partes=partes,par=None,idade=connections.age(x.c,r['id']))
    falhas.suspensa(x,r,provando,True);out.update(conexao=r,falhas=(falhas.estado(x,r['id']) or {}).get('n',0))
    if out['simulado']:return out
    d=r['destino'];e=sec97.egress(x.of(sec97.AREA),name,'modelo',klass,text,envio=dict(destino=d,caminho=r['caminhos']['lote' if lote else 'vetores' if p.vetores else 'conversa'],item=r['id'],cabecalhos=f['destino']['fixos'] or None,segundos=out['segundos'],ferramenta=connections.AREA,agente=refs.get('agente') or None,pedido=h['id'],corpo=json.dumps(body,ensure_ascii=False)),interno=connections.local(r))
    if not e['ok']:
        fin112.release(x.of(fin112.AREA,dict(id=h['id'],note='Recusado pela porta de saída')));out['recusa']='Pedido não enviado. '+e['motivo'];return out
    out['par']=e['envio'];return out
def acertar(project,actor,o,u,seconds):
    """Lança o uso e devolve o que ficou no razão: valor por moeda e desconto do cache do provedor."""
    def go(x):
        # Resposta muito atrasada, já conciliada por uma pessoa: vale o que ela lançou.
        if (r:=x.get('reserva',o['reserva']))['state']=='Conciliada':return r['used']
        y=x.of(fin112.AREA,dict(id=o['reserva'],input=u['entrada'],output=u['saida'],cached=min(u['cache'],u['entrada']),gravado=u['gravado'],fator=o['ficha'].get('cache_gravacao',1),seconds=round(seconds,3),measure='medido' if u['medido'] else 'estimado',detalhe=u))
        fin112.settle(y);return y.get('reserva',o['reserva'])['used']
    return evo.within(project,actor,fin112.AREA,go)
def soltar(project,actor,o,lost,note='O provedor recusou antes de responder'):
    """Recusa do provedor libera a reserva. Sem resposta, ele pode ter cobrado: a estimativa fica."""
    evo.within(project,actor,fin112.AREA,lambda x:(fin112.lose if lost else fin112.release)(x.of(fin112.AREA,dict(id=o['reserva'],note=note))) if x.get('reserva',o['reserva'])['state']=='Reservada' else None)


# ---------- Fora da transação ----------
def uma(o,mostra=None,parada=None):
    """Um envio. Devolve a resposta no formato comum ou levanta Falha, com o que já tinha chegado em `montagem`."""
    p,f=o['pedido'],o['ficha'];m=conversa.Montagem()
    if o['simulado']:
        if o['ensaio']:raise Falha(o['ensaio'],espera=0)
        if p.vetores:return ensaio.vetores(p.vetores)
        r=ensaio.responde(p.mensagens,p.ferramentas,p.escolha,p.esquema,p.instrucao)
        if mostra:
            for i in range(0,len(r['texto']),24):
                if parada and parada.pedida:raise _com(Falha('indisponivel',repete=False),m)
                m.texto+=r['texto'][i:i+24];mostra(r['texto'][i:i+24]);time.sleep(.03)
        return r
    if parada:
        parada.org,parada.alvo=o['org'],o['reserva']
        if parada.pedida:raise Falha('indisponivel',repete=False,saiu=False)
    got=False
    try:
        a=cofre.send(o['par'])
        if a.status!=200:raise conversa.failure(f,a.status,a.headers,a.read(2**20))
        got=True
        if o['partes']:
            try:return conversa.em_partes(f,a.parts(),mostra or (lambda t:None),m)
            finally:a.close()
        raw=a.read(8*2**20)
    except cofre.Refused as e:
        t=str(e);raise _com(Falha('tempo' if 'tempo' in t else 'indisponivel',t,repete=not any(k in t for k in ('parada','revogada','cancelado')),saiu=e.saiu or got),m) from None
    except Falha as e:raise _com(e,m) from None
    try:d=json.loads(raw)
    except ValueError:raise Falha('formato') from None
    return conversa.ler_vetores(p,d) if p.vetores else conversa.ler(f,d)
def _com(f,m):f.montagem=m;return f
def uma_vez(project,actor,item,p,refs,klass,feature,provando,dormir,mostra,parada,base):
    """Uma resposta, com repetição limitada. Cada tentativa tem a sua reserva: só a que respondeu é medida."""
    if item==pessoal.ID:return pessoal.uma(project,actor,p,refs,klass,parada)
    tries=0;fim=None
    while True:
        tries+=1;o=evo.within(project,actor,connections.AREA,lambda x:abrir(x,item,p,refs,klass,feature,provando,bool(mostra),base+tries))
        if o.get('ocupado'):
            # Espera a vez fora da transação, até o tempo limite da conexão.
            tries-=1;fim=fim or time.monotonic()+o['tempo']
            if parada and parada.pedida:raise Cancelado()
            if time.monotonic()>=fim:raise Ocupado('O modelo deste Mac está atendendo outro pedido. Tente de novo quando ele terminar.')
            time.sleep(1);continue
        if o.get('suspensa'):raise Falha('suspenso',o['suspensa'],saiu=False)
        if o.get('recusa'):raise Recusa(o['recusa'])
        t0=time.monotonic()
        try:r=uma(o,mostra,parada)
        except Falha as f:
            took=time.monotonic()-t0;m=f.montagem;stop=parada and parada.pedida
            if m and (m.texto or m.itens):
                # Caiu no meio: o provedor cobra o que já escreveu. Fica lançado como estimado.
                known=conversa.parcial(o['ficha'],m);u=known or conversa.usage(size(p));u.update(saida=max(u['saida'],math.ceil(len(m.texto)/3)),medido=False);acertar(project,actor,o,u,took);f.parcial=dict(texto=m.texto,consumo=u)
                if m.texto:f.repete=False   # o que já apareceu na tela não pode ser escrito duas vezes
            else:soltar(project,actor,o,not o['simulado'] and (f.codigo==200 or f.codigo==0 and f.saiu),'Cancelado antes de responder' if stop else 'O provedor recusou antes de responder')
            if stop:raise Cancelado() from f
            falhas.anota(project,actor,o['conexao'],f.tipo)
            if f.tipo in ('credencial','saldo'):connections.verdict(project,actor,item,o['idade'],f.tipo,False,f.texto)
            f.tentativas=tries
            # Trabalho de agente não segura a vaga à espera do limite do provedor: devolve e volta depois.
            if not f.repete or tries>=(1 if provando else o['ficha']['limites']['tentativas']) or f.espera>30 or feature=='agente' and f.tipo=='limite' and f.espera>2:raise
            end=time.monotonic()+max(f.espera,2**(tries-1));
            while (left:=end-time.monotonic())>0 and not (parada and parada.pedida):
                dormir(min(left,.5))
                if dormir is not time.sleep:break
            if parada and parada.pedida:raise Cancelado() from f
            continue
        took=time.monotonic()-t0
        if o['falhas']:falhas.anota(project,actor,o['conexao'])
        if not r['consumo']['medido']:r['consumo'].update(entrada=size(p),saida=math.ceil(len(r['texto'])/3))
        s=acertar(project,actor,o,r['consumo'],took);r.update(segundos=round(took,2),tentativas=tries,reserva=o['reserva'],simulado=o['simulado'],valor=s['money'],poupado=s['saved']);r['avisos']=o['avisos']+r['avisos'];return r
def correcao(why):return 'A resposta precisa de correção: '+why+'. Responda de novo, só com o JSON corrigido.'
CORRIGE=2   # vezes que a resposta fora do formato volta ao modelo
def chamar(project,actor,item,p,refs=None,klass='Interna',feature='bancada',provando=False,dormir=time.sleep,mostra=None,parada=None,corrige=CORRIGE):
    """Pedido inteiro. Com formato fixo, a resposta é conferida aqui e volta ao modelo com o erro, até `corrige` vezes. Com zero, quem chama recebe o erro em `fora` e decide."""
    refs=refs or {};total=None;q=p;valor={};poupado={}
    for n in range(corrige+1):
        r=uma_vez(project,actor,item,q,refs,klass,feature,provando,dormir,mostra,parada,n*10);c=r['consumo'];total={k:(total[k]+v if k!='medido' else total[k] and v) for k,v in c.items()} if total else dict(c);r['consumo']=total;r['correcoes']=n;valor=None if valor is None or r['valor'] is None else {k:round(valor.get(k,0)+r['valor'].get(k,0),8) for k in {*valor,*r['valor']}};poupado={k:round(poupado.get(k,0)+r['poupado'].get(k,0),8) for k in {*poupado,*r['poupado']}};r.update(valor=valor,poupado=poupado,custo=pessoal.CUSTO if r.get('pessoal') else fin112.shown(valor),economia=fin112.shown(poupado) if poupado else '')
        if p.vetores or not p.esquema or r['pedidos']:return r
        if r['parada'] in ('conteudo','teto'):raise Falha('conteudo' if r['parada']=='conteudo' else 'formato','' if r['parada']=='conteudo' else 'A resposta parou no teto de saída antes de completar o formato. Aumente o teto.',codigo=200)
        r['estruturado'],why=conversa.conferir(r['texto'],p.esquema)
        if not why:return r
        if not corrige:r['fora']=why;return r
        q=replace(p,mensagens=[*q.mensagens,dict(papel='modelo',texto=r['texto'],bruto=r['bruto']),dict(papel='pessoa',texto=correcao(why))])
    raise Falha('formato',f'O modelo respondeu fora do formato pedido {corrige+1} vezes.',codigo=200)


# ---------- Lote com desconto ----------
def aceita_lote(r,p=None):return bool(r['provider']!='Simulador' and connections.ficha(r).get('lote_custo') and all((r.get('caminhos') or {}).get(k) for k in ('lote','lote_ver','lote_ler')) and not connections.local(r))
def _pega(project,actor,g,rota,metodo='GET'):
    """Consulta do lote, pela mesma saída e com o mesmo registro de qualquer chamada."""
    def go(x):
        r=connections.get(x.c,g['item']);f=connections.ficha(r);e=sec97.egress(x.of(sec97.AREA),connections.vendor(r),'modelo','Pública','',envio=dict(destino=r['destino'],caminho=r['caminhos'][rota].replace('{id}',g['lote']),metodo=metodo,item=r['id'],cabecalhos=f['destino']['fixos'] or None,segundos=60,ferramenta=connections.AREA,agente=g.get('agente') or None,pedido=g['reserva']))
        if not e['ok']:raise Recusa('Lote não consultado. '+e['motivo'])
        return e['envio'],f
    par,f=evo.within(project,actor,connections.AREA,go)
    try:
        a=cofre.send(par);raw=a.read(8*2**20 if a.status==200 else 2**20)
    except cofre.Refused as e:raise Falha('indisponivel',str(e)) from None
    if a.status!=200:raise conversa.failure(f,a.status,a.headers,raw)
    return raw,f
def lote_envia(project,actor,item,p,refs,klass):
    """Manda o pedido para o lote do provedor. Volta em segundos: a resposta chega depois, em até um dia."""
    o=evo.within(project,actor,connections.AREA,lambda x:abrir(x,item,p,refs,klass,'agente',lote=True))
    if o.get('suspensa'):raise Falha('suspenso',o['suspensa'],saiu=False)
    if o.get('recusa'):raise Recusa(o['recusa'])
    try:
        a=cofre.send(o['par']);raw=a.read(2**20)
        if a.status!=200:raise conversa.failure(o['ficha'],a.status,a.headers,raw)
        ident=json.loads(raw)['id'];assert isinstance(ident,str) and 0<len(ident)<=100
    except cofre.Refused as e:soltar(project,actor,o,e.saiu);raise Falha('indisponivel',str(e),saiu=e.saiu) from None
    except Falha:soltar(project,actor,o,False);raise
    except (ValueError,KeyError,TypeError,AssertionError):soltar(project,actor,o,True);raise Falha('formato') from None
    return dict(lote=ident,reserva=o['reserva'],item=item,agente=refs.get('agente',''),avisos=o['avisos'],desde=time.time())
def lote_pronto(project,actor,g):return json.loads(_pega(project,actor,g,'lote_ver')[0]).get('processing_status')=='ended'
def lote_busca(project,actor,g,p):
    """A resposta do lote no mesmo formato de `chamar`, com o custo já pela metade. Vazio enquanto não terminou."""
    if not lote_pronto(project,actor,g):return None
    raw,f=_pega(project,actor,g,'lote_ler');r=next((d['result'] for l in raw.splitlines() if l.strip() and (d:=json.loads(l)).get('custom_id')==g['reserva']),dict(type='errored'));o=dict(reserva=g['reserva'],ficha=f)
    if r['type']!='succeeded':
        soltar(project,actor,o,False,'O lote terminou sem resposta')
        raise Falha('tempo' if r['type'] in ('expired','canceled') else 'indisponivel','O lote terminou sem resposta para este pedido.')
    r=conversa.ler(f,r['message']);c=r['consumo']
    if not c['medido']:c.update(entrada=size(p),saida=math.ceil(len(r['texto'])/3))
    s=acertar(project,actor,o,c,0);r.update(segundos=round(time.time()-g['desde'],2),tentativas=1,reserva=g['reserva'],simulado=False,valor=s['money'],poupado=s['saved'],avisos=[*g['avisos'],*r['avisos'],'Pedido em lote, com desconto do provedor.'],correcoes=0,custo=fin112.shown(s['money']),economia=fin112.shown(s['saved']) if s['saved'] else '')
    if p.esquema and not r['pedidos']:
        if r['parada'] in ('conteudo','teto'):raise Falha('conteudo' if r['parada']=='conteudo' else 'formato',codigo=200)
        r['estruturado'],why=conversa.conferir(r['texto'],p.esquema)
        if why:r['fora']=why
    return r
