"""Fluxo: caminho fixo, desenhado por pessoa, com nós, rotas e estado. Aqui ficam o formato, a conferência e a regra de avanço, sem banco e sem relógio.
O executor (`corridas`) e o teste com respostas fixas usam as mesmas funções: o que o teste mostra é o que a execução faz."""
import re
from datetime import date
import formato
from catalog import digest,require
from formato import APELIDO,L,SAIDA,mapa,mapas,n,sim,t,um

TIPOS={'inicio':'Início','tarefa':'Tarefa de agente','equipe':'Equipe','ferramenta':'Ferramenta','calculo':'Regra de cálculo','decisao':'Decisão','roteador':'Roteador','divisao':'Divisão','juncao':'Junção','espera':'Espera','aprovacao':'Aprovação humana','subfluxo':'Subfluxo','compensacao':'Compensação','fim':'Fim'}
GATILHOS=('manual','demanda','agenda','evento','api');NOME=r'[a-z][a-z0-9_]{0,39}';VOLTAS=20;NOS=60
JUNCOES={'ultimo':'vale a escrita mais recente','somar':'soma os números','juntar':'junta os textos','maior':'fica o maior','menor':'fica o menor'}
VALOR=mapas(dict(nome=t(60,exige=True),campo=t(40,forma=NOME),valor=dict(tipo='valor')),20)
NO=dict(id=t(40,forma=APELIDO,exige=True),tipo=dict(um(*TIPOS),exige=True),nome=t(80,exige=True),depois=L(20),quando=um('todos','qualquer'),le=L(30),escreve=L(20),gatilhos=L(5),hora=t(5,forma=r'([01]\d|2[0-3]):[0-5]\d'),dias_semana=L(7),
    agente=t(120),descricao=t(4000),saida=mapa(SAIDA),persona=t(120),habilidades=L(5),equipe=t(120),tarefa=t(40),fluxo=t(120),ferramenta=t(120),entradas=VALOR,argumentos=VALOR,contas=mapas(dict(campo=t(40,forma=NOME,exige=True),conta=t(500,exige=True)),20),
    se=t(500),rotas=mapas(dict(nome=t(40,forma=APELIDO,exige=True),se=t(500),descricao=t(200),volta_para=t(40,forma=APELIDO),vezes=n(1,VOLTAS)),12),pergunta=t(500),
    minutos=n(1,60),horas=n(1,720),dias=n(1,365),evento=t(60),chave=t(40,forma=NOME),
    pessoa=t(120),funcao=t(40),substituto=t(120),quorum=n(1,2),prazo_horas=n(1,8760),lembrete_horas=n(1,8760),escalada=t(40),mostra=L(20),quem_pediu=sim,volta_para=t(40,forma=APELIDO),vezes=n(1,VOLTAS),
    compensa=t(40,forma=APELIDO),se_falhar=um('parar','continuar','pessoa'),tentativas=n(0,5),gasto=n(0,10**5,decimal=True))
CAMPO=dict(nome=t(40,forma=NOME,exige=True),tipo=um('texto','numero','sim_nao','data'),descricao=t(200),entrada=sim,obrigatoria=sim,exemplo=dict(tipo='valor'),inicial=dict(tipo='valor'),juncao=um(*JUNCOES))
CASO=dict(nome=t(80,exige=True),entradas=mapas(dict(nome=t(40,forma=NOME,exige=True),valor=dict(tipo='valor')),30),respostas=mapas(dict(no=t(40,forma=APELIDO,exige=True),rota=t(40),falha=t(200),valores=mapas(dict(nome=t(40,forma=NOME,exige=True),valor=dict(tipo='valor')),20)),80),passa_por=L(60),nao_passa=L(60),termina=um('Concluída','Recusada','Parada'))
FLUXO=dict(versao=n(1,1,exige=True),nome=t(40,forma=APELIDO,exige=True),titulo=t(80),objetivo=t(1000),campos=mapas(CAMPO,60),limites=mapa(dict(gasto=n(0,10**5,decimal=True),dias=n(1,365),passos=n(5,1000))),nos=mapas(NO,NOS,exige=True),casos=mapas(CASO,30))
PADRAO=dict(gasto=10,dias=90,passos=300);PADRAO_NO=dict(quando='todos',se_falhar='parar');PADRAO_CAMPO=dict(tipo='texto',entrada=False,obrigatoria=True)
AGENTES=('tarefa','roteador');FIM=('Concluída','Pulada','Cancelada')


class Ruim(Exception):
    """A regra não pôde ser calculada com os valores deste caso."""


# ---------- Linguagem das condições ----------
TOKEN=re.compile(r'\s*(?:(\d+(?:[.,]\d+)?)|"([^"]*)"|“([^”]*)”|(<=|>=|!=|<>|==|[=<>+\-*/(),])|([^\W\d]\w*))')
LITERAL={'sim':True,'vazio':None};FUNCOES={'tamanho':(1,lambda a:len(a or '')),'minimo':(2,min),'maximo':(2,max),'arredonda':(2,lambda a,b:round(a,int(b)))}
def _tokens(texto):
    out=[];i=0;texto=texto.strip()
    while i<len(texto):
        m=TOKEN.match(texto,i)
        if not m:raise Ruim(f'não entendi “{texto[i:i+12]}”')
        i=m.end();num,a,b,op,nome=m.groups()
        out.append(('num',float(num.replace(',','.'))) if num else ('txt',a if a is not None else b) if a is not None or b is not None else ('op',{'==':'=','<>':'!='}.get(op,op)) if op else ('nome',{'nao':'não','contem':'contém'}.get(nome.lower(),nome.lower())))
    return out
def arvore(texto):
    """Lê a condição ou a conta. Só há campos, números, textos, comparações, contas e quatro funções: nada é executado."""
    if len(texto)>500:raise Ruim('passa de 500 letras')
    T=_tokens(texto);p=0;fundo=0
    def ve(*v):return p<len(T) and T[p][0] in ('op','nome') and T[p][1] in v
    def anda():
        nonlocal p
        p+=1;return T[p-1][1]
    def nivel(prox,*ops):
        a=prox()
        while ve(*ops):o=anda();a=(o,a,prox())
        return a
    def ou():return nivel(e_,'ou')
    def e_():return nivel(nega,'e')
    def nega():
        if ve('não') and p+1<len(T) and (T[p+1][0] in ('num','txt') or T[p+1][0]=='nome' and T[p+1][1] not in ('e','ou','contém') or T[p+1][1]=='('):anda();return ('não',nega())
        return compara()
    def compara():
        a=soma()
        if ve('=','!=','<','>','<=','>=','contém'):o=anda();return (o,a,soma())
        return a
    def soma():return nivel(vezes,'+','-')
    def vezes():return nivel(fator,'*','/')
    def fator():
        nonlocal fundo
        fundo+=1
        if fundo>60:raise Ruim('é longa demais')
        if p>=len(T):raise Ruim('termina antes da hora')
        k,v=T[p]
        if k=='num':anda();return ('valor',int(v) if v==int(v) else v)
        if k=='txt':anda();return ('valor',v)
        if ve('('):
            anda();a=ou()
            if not ve(')'):raise Ruim('falta fechar parênteses')
            anda();return a
        if ve('-'):anda();return ('-',('valor',0),fator())
        if k=='nome':
            anda()
            if v=='não':return ('valor',False)
            if v in LITERAL:return ('valor',LITERAL[v])
            if v in FUNCOES and ve('('):
                anda();args=[ou()]
                while ve(','):anda();args.append(ou())
                if not ve(')') or len(args)!=FUNCOES[v][0]:raise Ruim(f'{v} pede {FUNCOES[v][0]} valor(es) entre parênteses')
                anda();return ('função',v,*args)
            if v in ('e','ou','contém'):raise Ruim(f'falta um valor antes de “{v}”')
            return ('campo',v)
        raise Ruim(f'“{v}” está fora de lugar')
    if not T:raise Ruim('está vazia')
    a=ou()
    if p<len(T):raise Ruim(f'“{T[p][1]}” está fora de lugar')
    return a
def campos_de(a):return {a[1]} if a[0]=='campo' else set() if a[0]=='valor' else set().union(set(),*(campos_de(i) for i in a[1:] if isinstance(i,tuple)))
def calcula(a,V):
    k=a[0]
    if k=='valor':return a[1]
    if k=='campo':return V.get(a[1])
    if k=='função':
        try:return FUNCOES[a[1]][1](*[calcula(i,V) for i in a[2:]])
        except (TypeError,ValueError):raise Ruim(f'{a[1]} não aceita estes valores') from None
    if k=='não':return not logico(calcula(a[1],V))
    if k=='e':return logico(calcula(a[1],V)) and logico(calcula(a[2],V))
    if k=='ou':return logico(calcula(a[1],V)) or logico(calcula(a[2],V))
    x,y=calcula(a[1],V),calcula(a[2],V)
    if k in ('=','!='):s=(x.casefold()==y.casefold() if isinstance(x,str) and isinstance(y,str) else x==y and (type(x) is bool)==(type(y) is bool));return s if k=='=' else not s
    if k=='contém':return x is not None and y is not None and str(y).casefold() in str(x).casefold()
    numero=lambda v:type(v) in (int,float)
    if k in ('<','>','<=','>='):
        if x is None or y is None:return False
        if not (numero(x) and numero(y) or isinstance(x,str) and isinstance(y,str)):raise Ruim('compara número com texto')
        return {'<':x<y,'>':x>y,'<=':x<=y,'>=':x>=y}[k]
    if k=='+' and isinstance(x,str) and isinstance(y,str):return x+y
    if not (numero(x) and numero(y)):raise Ruim('faz conta com um valor vazio ou que não é número')
    if k=='/' and not y:raise Ruim('divide por zero')
    v={'+':lambda:x+y,'-':lambda:x-y,'*':lambda:x*y,'/':lambda:x/y}[k]()
    if abs(v)>1e15:raise Ruim('dá um número grande demais')
    v=round(v,10);return int(v) if v==int(v) else v
def logico(v):
    if v is None:return False
    if type(v) is not bool:raise Ruim('precisa dar sim ou não')
    return v
def avalia(texto,V):return calcula(arvore(texto),V)
def explica(texto,V):
    """A condição com os valores que a decidiram, para quem lê o registro."""
    C=sorted(campos_de(arvore(texto)));return texto+(', com '+', '.join(f'{c} = {mostra(V.get(c))}' for c in C) if C else '')
def mostra(v):return 'vazio' if v is None else 'sim' if v is True else 'não' if v is False else f'“{v[:80]}{"…" if len(v)>80 else ""}”' if isinstance(v,str) else f'{v:g}'.replace('.',',') if isinstance(v,float) else str(v)


# ---------- Estado compartilhado ----------
def tipa(c,v):
    """O valor no tipo do campo. Recusa em vez de adivinhar."""
    k=c.get('tipo','texto');nome=c.get('descricao') or c['nome']
    if v is None or isinstance(v,str) and not v.strip():return None
    if k=='numero':
        if type(v) is bool:raise Ruim(f'{nome}: use um número')
        try:v=float(str(v).strip().replace(',','.'))
        except ValueError:raise Ruim(f'{nome}: use um número') from None
        if v!=v or abs(v)>1e15:raise Ruim(f'{nome}: use um número')
        return int(v) if v==int(v) else v
    if k=='sim_nao':
        v={'sim':True,'não':False,'nao':False,'true':True,'false':False}.get(v.strip().casefold(),v) if isinstance(v,str) else v
        if type(v) is not bool:raise Ruim(f'{nome}: responda sim ou não')
        return v
    if k=='data':
        try:return date.fromisoformat(str(v).strip()).isoformat()
        except ValueError:raise Ruim(f'{nome}: use uma data válida') from None
    if isinstance(v,(dict,list)):import json;v=json.dumps(v,ensure_ascii=False)
    v=str(v)
    if len(v)>60000:raise Ruim(f'{nome}: passa de 60 mil letras')
    return v
def valores(E):return {k:v['valor'] for k,v in E.items()}
def comeca(q,dados):
    """Estado do início: o que a pessoa informou e o valor inicial dos outros campos."""
    C={c['nome']:c for c in q.get('campos',[])};entra={k for k,c in C.items() if c.get('entrada')};E={}
    if fora:=set(dados)-entra:raise Ruim('O fluxo não pede: '+', '.join(sorted(fora)))
    for k,c in C.items():
        v=tipa(c,dados[k]) if dados.get(k) is not None else tipa(c,c.get('inicial'))
        if v is None and k in entra and c.get('obrigatoria',True):raise Ruim(f"Preencha: {c.get('descricao') or k}")
        if v is not None:E[k]=dict(valor=v,versao=1,de='entrada' if k in entra and dados.get(k) is not None else 'inicial',partes={})
    return E
def escreve(q,E,no,novos,origens=()):
    """Aplica o que um nó escreveu. Com regra de junção o resultado sai das partes, na ordem do desenho: não depende de quem terminou primeiro."""
    C={c['nome']:c for c in q.get('campos',[])};ordem=[i['id'] for i in q['nos']];E=dict(E)
    for k,v in novos.items():
        c=C[k];v=tipa(c,v);old=E.get(k) or dict(valor=None,versao=0,partes={});P={**old.get('partes',{}),no:v};r=c.get('juncao','ultimo');L_=[P[i] for i in sorted(P,key=lambda i:ordem.index(i) if i in ordem else 999) if P[i] is not None]
        if r!='ultimo' and L_:
            try:v=sum(L_) if r=='somar' else '\n\n'.join(map(str,L_)) if r=='juntar' else max(L_) if r=='maior' else min(L_)
            except TypeError:raise Ruim(f'{k}: a junção não aceita estes valores') from None
        E[k]=dict(valor=v,versao=old['versao']+1,de=no,partes=P if r!='ultimo' else {},origens=sorted({*origens,*(old.get('origens',[]) if r!='ultimo' else [])}))
    return E
def retrato(E,nomes):
    """Impressão do que uma pessoa viu: mudou qualquer valor, muda a impressão."""
    return digest([[k,(E.get(k) or {}).get('valor')] for k in sorted(nomes)])


# ---------- Avanço ----------
def saidas(no):
    """Rotas que o nó pode tomar. Vazio: uma saída só."""
    k=no['tipo'];return ['sim','nao'] if k=='decisao' else [*[r['nome'] for r in no.get('rotas',[])],'nenhuma'] if k=='roteador' else ['aprovado','recusado'] if k=='aprovacao' else ['evento','tempo'] if k=='espera' and no.get('evento') else []
def ref(r):a,_,b=r.partition(':');return a,b
def casa(no,s,rota):
    """'sim': o caminho chegou por aqui. 'nunca': não vai mais chegar. 'aberto': ainda não se sabe."""
    if s['estado'] in ('Pulada','Cancelada'):return 'nunca'
    if s['estado']!='Concluída':return 'aberto'
    if rota:return 'sim' if s.get('rota')==rota else 'nunca'
    return 'nunca' if no['tipo']=='aprovacao' and s.get('rota')=='recusado' else 'sim'
def avanca(q,S):
    """(nós que começam, nós que ficam de fora), a partir da situação de cada um. Caminho não escolhido não segura a junção."""
    N={i['id']:i for i in q['nos']};S={k:dict(v) for k,v in S.items()};vao,fora=[],[];mudou=True
    while mudou:
        mudou=False
        for i in q['nos']:
            if S[i['id']]['estado']!='Espera' or i['tipo']=='compensacao' or i['id'] in vao:continue
            R=[casa(N[a],S[a],b) for a,b in map(ref,i.get('depois',[]))]
            if i['tipo']=='inicio':vao.append(i['id'])
            elif i.get('quando')=='qualquer' and 'sim' in R or 'aberto' not in R and 'sim' in R:vao.append(i['id'])
            elif R and set(R)=={'nunca'}:fora.append(i['id']);S[i['id']]['estado']='Pulada';mudou=True
    return vao,fora
def filhos(q):
    F={i['id']:set() for i in q['nos']}
    for i in q['nos']:
        for r in i.get('depois',[]):
            if ref(r)[0] in F:F[ref(r)[0]].add(i['id'])
    return F
def abaixo(q,no):
    """O nó e tudo o que vem depois dele."""
    F=filhos(q);out=set();pilha=[no]
    while pilha:
        k=pilha.pop()
        if k not in out:out.add(k);pilha+=F.get(k,())
    return out
def decide(q,no,V,feitas):
    """(rota, por quê, nó para onde volta). `feitas`: quantas vezes cada rota de volta já foi usada."""
    if no['tipo']=='decisao':v=logico(avalia(no['se'],V));return ('sim' if v else 'nao'),explica(no['se'],V),''
    for r in no.get('rotas',[]):
        if r.get('se') and logico(avalia(r['se'],V)):
            if r.get('volta_para') and feitas.get(r['nome'],0)>=r.get('vezes',1):continue
            return r['nome'],explica(r['se'],V),r.get('volta_para','')
    return 'nenhuma','nenhuma condição foi atendida',''
def contas(no,V):
    """Cada conta já enxerga o resultado da anterior."""
    V=dict(V);out={}
    for c in no.get('contas',[]):
        try:out[c['campo']]=V[c['campo']]=avalia(c['conta'],V)
        except Ruim as e:raise Ruim(f"A conta de {c['campo']} {e}") from None
    return out


# ---------- Conferência ----------
def usados(no):
    """Campos que o nó lê: nos textos, nas condições e nas entradas."""
    U=set(re.findall(r'\{([a-z][a-z0-9_]*)\}',' '.join(str(no.get(k,'')) for k in ('descricao','pergunta'))));U|={e['campo'] for k in ('entradas','argumentos') for e in no.get(k,[]) if e.get('campo')};U|=set(no.get('mostra',[]))
    if no.get('chave'):U.add(no['chave'])
    feito=set()
    for f in [no.get('se'),*[r.get('se') for r in no.get('rotas',[])]]:
        if f:
            try:U|=campos_de(arvore(f))
            except Ruim:pass
    for c in no.get('contas',[]):
        try:U|=campos_de(arvore(c['conta']))-feito
        except Ruim:pass
        feito.add(c['campo'])
    return U
def canonica(d,lines=None):
    """Fluxo na forma única. Recusa só o que não dá para guardar; o que falta para publicar sai em `confere`."""
    err=[];q=formato.confere(dict(tipo='mapa',campos=FLUXO),d,(),err)
    if not err:
        for k,campo in (('nos','id'),('campos','nome'),('casos','nome')):
            L_=[i[campo] for i in q.get(k,[])];err+=[((k,i,campo),f'{x} está repetido') for i,x in enumerate(L_) if x in L_[:i]]
    if err:
        if lines:formato.recusa(sorted({(formato.linha(lines,p),(f'“{p[-1]}”: ' if p and isinstance(p[-1],str) and p[-1] not in x else '')+x) for p,x in err}))
        require(False,422,'; '.join(dict.fromkeys((f"{q_nome(d,p)}" if p else '')+x for p,x in err[:6])))
    enxuta=lambda a,P:{k:v for k,v in a.items() if k not in P or v!=P[k]}
    for i in q['nos']:i['le']=sorted({*i.get('le',[]),*usados(i)});i['escreve']=sorted({*i.get('escreve',[]),*[c['campo'] for c in i.get('contas',[])]})
    q['nos']=[{k:v for k,v in enxuta(i,PADRAO_NO).items() if v!=[]} for i in q['nos']]
    if q.get('campos'):q['campos']=[enxuta(c,PADRAO_CAMPO) for c in q['campos']]
    if lim:=enxuta(q.pop('limites',{}),PADRAO):q['limites']=lim
    return {k:q[k] for k in FLUXO if k in q}
def q_nome(d,p):
    try:return f"{d[p[0]][p[1]].get('nome') or 'item '+str(p[1]+1)}, {p[-1]}: " if len(p)>1 else f'{p[0]}: '
    except (KeyError,IndexError,TypeError,AttributeError):return ''
def ordem(q):
    """Ordem de cima para baixo, ou os nós presos num círculo."""
    from graphlib import CycleError,TopologicalSorter
    ids={i['id'] for i in q['nos']}
    try:return list(TopologicalSorter({i['id']:[ref(r)[0] for r in i.get('depois',[]) if ref(r)[0] in ids] for i in q['nos']}).static_order()),[]
    except CycleError as e:return [],e.args[1]
def antes(q):
    """Nó → tudo o que vem antes dele."""
    O,_=ordem(q);N={i['id']:i for i in q['nos']};A={}
    for k in O:P=[ref(r)[0] for r in N[k].get('depois',[]) if ref(r)[0] in N];A[k]=set(P).union(*(A[p] for p in P))
    return A
def condicoes(q):
    """Nó → rotas que com certeza foram tomadas quando ele começa."""
    O,_=ordem(q);N={i['id']:i for i in q['nos']};C={};ouve={ref(r) for i in q['nos'] for r in i.get('depois',[])}
    for k in O:
        i=N[k];L_=[]
        for r in i.get('depois',[]):
            a,b=ref(r)
            if a in N:L_.append({*C[a],*([(a,b or 'aprovado')] if b or N[a]['tipo']=='aprovacao' else [])})
        C[k]=set.intersection(*L_) if L_ else set()
        # Recusa sem caminho próprio encerra o fluxo: quem espera por todos só começa se a aprovação saiu.
        # Mas a aprovação que ficou fora do caminho não segura ninguém: só conta a que com certeza foi pedida.
        if i.get('quando')!='qualquer':C[k]|={(a,'aprovado') for S in L_ for a,b in S if b=='aprovado' and (a,'recusado') not in ouve and not N[a].get('volta_para') and _corre(N,a,C[k],ouve)}
    return C
def _corre(N,no,K,ouve):
    """Verdadeiro quando esta etapa não tem como ficar de fora, sabendo as rotas K."""
    if N[no]['tipo']=='inicio':return True
    for a,b in map(ref,N[no].get('depois',[])):
        if a not in N or not ((a,b) in K if b else (a,'aprovado') in K or N[a]['tipo']!='aprovacao' or (a,'recusado') not in ouve and not N[a].get('volta_para')):continue
        if b or _corre(N,a,K,ouve):return True
    return False
def confere(q):
    """O que impede de publicar, por nó: [(nó, frase)]. Vazio quando o desenho fecha."""
    out=[];add=lambda no,texto:out.append((no,texto));N={i['id']:i for i in q['nos']};C={c['nome']:c for c in q.get('campos',[])};ini=[i for i in q['nos'] if i['tipo']=='inicio'];ouve={};nome=lambda k:N[k]['nome'] if k in N else k
    if len(ini)!=1:add('','O fluxo precisa de um início só')
    if not any(i['tipo']=='fim' for i in q['nos']):add('','O fluxo precisa de um fim')
    for i in q['nos']:
        for r in i.get('depois',[]):
            a,b=ref(r)
            if a not in N:add(i['id'],f'vem depois de “{a}”, que não existe');continue
            S=saidas(N[a])
            if N[a]['tipo']=='compensacao':add(i['id'],'não pode vir depois de uma compensação')
            if b and b not in [*S,*(['falhou'] if N[a].get('se_falhar')=='continuar' else [])]:add(i['id'],f'espera a rota “{b}”, que “{nome(a)}” não tem')
            if not b and N[a]['tipo'] in ('decisao','roteador'):add(i['id'],f'diga qual rota de “{nome(a)}” leva até aqui')
            ouve.setdefault(a,set()).add(b)
    O,preso=ordem(q)
    if preso:add(preso[0],'há um ciclo sem limite: '+' → '.join(nome(k) for k in preso[::-1])+'. Use uma rota de volta com número de vezes');return out
    A=antes(q);D=condicoes(q)
    if 'agenda' in ini[0].get('gatilhos',[]) and (f:=[c['nome'] for c in C.values() if c.get('entrada') and c.get('obrigatoria',True) and c.get('inicial') is None]) if len(ini)==1 else False:add(ini[0]['id'],'pela agenda ninguém preenche as entradas. Dê um valor inicial a: '+', '.join(f))
    for i in q['nos']:
        k,id_=i['tipo'],i['id']
        if k=='inicio' and i.get('depois'):add(id_,'o início não vem depois de ninguém')
        if k=='compensacao':
            if i.get('compensa') not in N or i.get('compensa')==id_:add(id_,'diga qual etapa ela desfaz')
        elif k!='inicio' and not i.get('depois'):add(id_,'está solto: nada leva até ele')
        if k not in ('fim','compensacao') and id_ not in ouve and not saidas(i):add(id_,'está solto: nada vem depois dele')
        voltam={r['nome'] for r in i.get('rotas',[]) if r.get('volta_para')}
        for r in saidas(i):
            tem=ouve.get(id_,set())
            if r in tem or r in voltam or '' in tem and k in ('espera','aprovacao') and r!='recusado' or r=='recusado':continue
            add(id_,f'a rota “{r}” não tem destino')
        for r in [*i.get('rotas',[]),*([i] if i.get('volta_para') else [])]:
            if v:=r.get('volta_para'):
                if not r.get('vezes'):add(id_,f"há um ciclo sem limite: diga quantas vezes pode voltar para “{nome(v)}”")
                if v not in A.get(id_,()) or v in N and N[v]['tipo']=='inicio':add(id_,f'só pode voltar para uma etapa anterior, e “{nome(v)}” não é')
        for f in [('a condição',i.get('se'))]+[(f"a rota “{r['nome']}”",r.get('se')) for r in i.get('rotas',[])]+[(f"a conta de {c['campo']}",c['conta']) for c in i.get('contas',[])]:
            if f[1]:
                try:arvore(f[1])
                except Ruim as e:add(id_,f'{f[0]} {e}')
        disponivel={c for c in C if C[c].get('entrada') or C[c].get('inicial') is not None}|{c for a in A.get(id_,()) for c in N[a].get('escreve',[])}
        for c in i.get('le',[]):
            if c not in C:add(id_,f'lê o campo “{c}”, que não existe')
            elif c not in disponivel and k!='compensacao':add(id_,f'lê “{c}”, campo sem origem: nenhuma etapa anterior escreve nele')
        for c in i.get('escreve',[]):
            if c not in C:add(id_,f'escreve no campo “{c}”, que não existe')
        out+=[(id_,x) for x in _proprio(i)]
    for x,a in enumerate(q['nos']):
        for b in q['nos'][x+1:]:
            for c in set(a.get('escreve',[]))&set(b.get('escreve',[])):
                if a['id'] in A.get(b['id'],()) or b['id'] in A.get(a['id'],()) or c not in C or C[c].get('juncao'):continue
                if any(r==s and u!=v for r,u in D[a['id']] for s,v in D[b['id']]):continue
                add(b['id'],f"escreve “{c}” ao mesmo tempo que “{a['nome']}”. Dê uma regra de junção ao campo")
    return list(dict.fromkeys(out))
def _proprio(i):
    """O que cada tipo de nó exige."""
    k=i['tipo'];tem=lambda *c:[x for x in c if not i.get(x)]
    if k=='tarefa':
        if not i.get('agente'):yield 'escolha o agente'
        if not i.get('descricao'):yield 'escreva o que o agente faz'
        err=[];formato.tarefa(dict(apelido=i['id'],nome=i['nome'],saida=i.get('saida') or {},agente='agente'),lambda *p:p,lambda p,x:err.append(x),['agente']);yield from err[:4]
        if i.get('escreve') and (i.get('saida') or {}).get('tipo','texto')!='json' and len(i['escreve'])>1:yield 'para escrever mais de um campo, peça a saída em JSON com esses campos'
        if (i.get('saida') or {}).get('tipo')=='json' and (f:=set(i.get('escreve',[]))-{c['nome'] for c in i['saida'].get('campos',[])}):yield 'a saída em JSON não traz: '+', '.join(sorted(f))
    if k=='equipe' and tem('equipe'):yield 'escolha a equipe'
    if k=='subfluxo' and tem('fluxo'):yield 'escolha o fluxo'
    if k in ('ferramenta','compensacao'):
        if tem('ferramenta'):yield 'escolha a ferramenta'
        if tem('agente'):yield 'escolha o agente que tem essa ferramenta'
    if k=='calculo' and tem('contas'):yield 'escreva ao menos uma conta'
    if k=='decisao' and tem('se'):yield 'escreva a condição'
    if k=='roteador':
        if tem('rotas'):yield 'crie ao menos uma rota'
        elif i.get('agente'):
            if not i.get('pergunta'):yield 'escreva a pergunta que o agente responde'
            if any(r.get('se') for r in i['rotas']):yield 'use condição ou agente, e não os dois'
        elif any(not r.get('se') for r in i['rotas']):yield 'cada rota precisa de uma condição'
        if 'nenhuma' in [r['nome'] for r in i.get('rotas',[])]:yield '“nenhuma” já existe em todo roteador'
    if k=='espera' and not any(i.get(x) for x in ('minutos','horas','dias','evento')):yield 'diga quanto tempo ou qual evento espera'
    if k=='aprovacao':
        if tem('mostra'):yield 'diga o que a pessoa vê antes de decidir, em “mostra”'
        if i.get('quorum')==2 and i.get('pessoa') and not i.get('substituto'):yield 'duas aprovações pedem um substituto'
        if i.get('pessoa') and i.get('pessoa')==i.get('substituto'):yield 'o substituto precisa ser outra pessoa'
        if i.get('lembrete_horas',0)>=i.get('prazo_horas',72):yield 'o lembrete vem antes do prazo'
    if k=='inicio':
        if f:=set(i.get('gatilhos',[]))-set(GATILHOS):yield 'não existe começar por '+', '.join(sorted(f))
        if 'agenda' in i.get('gatilhos',[]) and not i.get('hora'):yield 'diga a hora da agenda'
        if 'evento' in i.get('gatilhos',[]) and not i.get('evento'):yield 'diga o nome do evento'
        if set(i.get('dias_semana',[]))-{'seg','ter','qua','qui','sex','sab','dom'}:yield 'use os dias seg, ter, qua, qui, sex, sab e dom'
def texto(q):return '\n'.join(formato.escreve(FLUXO,q))+'\n'
def frases(q,P):
    N={i['id']:i['nome'] for i in q['nos']};return [(f'{N[k]}: ' if k in N else '')+x for k,x in P]


# ---------- Teste com respostas fixas ----------
def ensaia(q,entradas,respostas=()):
    """Percorre o desenho em memória. Agente, equipe, ferramenta, pessoa e espera respondem o que o caso manda; o resto é a mesma regra da execução."""
    S={i['id']:dict(estado='Espera',rota='') for i in q['nos']};N={i['id']:i for i in q['nos']};E=comeca(q,entradas);R={};caminho=[];V={};C={c['nome']:c for c in q.get('campos',[])};L_={**PADRAO,**q.get('limites',{})};fim='Concluída';motivo=''
    for r in respostas:R.setdefault(r['no'],[]).append(r)
    for _ in range(L_['passos']):
        vao,fora=avanca(q,S)
        for k in fora:S[k]['estado']='Pulada'
        if not vao:break
        k=vao[0];i=N[k];got=R.get(k,[]);r=(got.pop(0) if len(got)>1 else got[0]) if got else {};rota=porque=volta='';novos={v['nome']:v.get('valor') for v in r.get('valores',[])}
        try:
            if i['tipo']=='calculo':novos=contas(i,valores(E))
            elif i['tipo']=='decisao' or i['tipo']=='roteador' and not i.get('agente'):rota,porque,volta=decide(q,i,valores(E),V.setdefault(k,{}))
            elif i['tipo']=='roteador':
                rota=r.get('rota') if r.get('rota') in saidas(i) else 'nenhuma';porque='resposta fixa do caso';e=next((o for o in i['rotas'] if o['nome']==rota),{});volta=e.get('volta_para','')
                if volta and V.setdefault(k,{}).get(rota,0)>=e.get('vezes',1):rota,volta='nenhuma',''
            elif i['tipo']=='aprovacao':
                rota=r.get('rota') or 'aprovado';volta=i.get('volta_para','') if rota=='recusado' and V.setdefault(k,{}).get(rota,0)<i.get('vezes',1) else ''
            elif i['tipo']=='espera':rota=(r.get('rota') or 'evento') if i.get('evento') else ''
            elif i['tipo'] in ('tarefa','equipe','ferramenta','subfluxo'):
                if r.get('falha'):
                    if i.get('se_falhar')!='continuar':fim,motivo='Parada',f"{i['nome']}: {r['falha']}";S[k]['estado']='Falhou';caminho.append(k);break
                    rota,novos='falhou',{}
                else:novos={c:novos.get(c,amostra(C[c],i)) for c in i.get('escreve',[])}
            if novos and i['tipo']!='calculo' and (x:=set(novos)-set(i.get('escreve',[]))):raise Ruim('o caso responde um campo que a etapa não escreve: '+', '.join(sorted(x)))
            E=escreve(q,E,k,novos)
        except Ruim as e:fim,motivo='Parada',f"{i['nome']}: {e}";S[k]['estado']='Falhou';caminho.append(k);break
        S[k].update(estado='Concluída',rota=rota);caminho.append(k+(':'+rota if rota else ''))
        if volta:
            V[k][rota]=V[k].get(rota,0)+1
            for j in abaixo(q,volta):S[j]=dict(estado='Espera',rota='')
        elif rota=='recusado' and not any(ref(x)==(k,'recusado') for j in q['nos'] for x in j.get('depois',[])):fim,motivo='Recusada',i['nome'];break
    else:fim,motivo='Parada',f"Passou de {L_['passos']} passos"
    if fim!='Concluída':
        # Como na execução: o que concluiu e tem compensação é desfeito, do último para o primeiro.
        por={i['compensa']:i['id'] for i in q['nos'] if i['tipo']=='compensacao'}
        for k in dict.fromkeys(ref(x)[0] for x in caminho[::-1]):
            if k in por and S[k]['estado']=='Concluída' and S[k]['rota']!='falhou':caminho.append(por[k]);S[por[k]]['estado']='Concluída'
    return dict(caminho=caminho,estado=valores(E),termina=fim,motivo=motivo,etapas={k:s['estado'] for k,s in S.items()})
def amostra(c,i):
    """Valor de ensaio de um campo que o caso não respondeu. É sempre o mesmo."""
    return {'numero':1,'sim_nao':True,'data':'2026-01-01'}.get(c.get('tipo','texto'),c.get('exemplo') or f"Texto de ensaio de {i['nome']}")
def prova(q):
    """Roda os casos guardados. Cada um diz por onde passa, por onde não passa e como termina."""
    out=[]
    for c in q.get('casos',[]):
        try:r=ensaia(q,{e['nome']:e.get('valor') for e in c.get('entradas',[])},c.get('respostas',[]))
        except Ruim as e:out.append(dict(caso=c['nome'],ok=False,falta=str(e),caminho=[]));continue
        tem={*r['caminho'],*[ref(k)[0] for k in r['caminho']]};falta=[f'não passou por {k}' for k in c.get('passa_por',[]) if k not in tem]+[f'passou por {k}' for k in c.get('nao_passa',[]) if k in tem]+([f"terminou como {r['termina']}"+(f" ({r['motivo']})" if r['motivo'] else '')] if r['termina']!=c.get('termina','Concluída') else [])
        out.append(dict(caso=c['nome'],ok=not falta,falta='; '.join(falta),caminho=r['caminho'],estado=r['estado']))
    return out


# ---------- De onde um fluxo pode nascer ----------
def do_processo(p):
    """Processo de aprovações do Designer, no formato do fluxo: cada etapa vira uma aprovação com as mesmas pessoas, prazo, quórum e devoluções."""
    ids={};nos=[dict(id='inicio',tipo='inicio',nome='Início',gatilhos=['manual'])];tem={r for n_ in p['nodes'] for r in n_['after']}
    for n_ in p['nodes']:ids[n_['id']]=formato.apelido('etapa-'+n_['id'],ids.values())
    import designer
    for n_ in p['nodes']:
        i=dict(id=ids[n_['id']],tipo='aprovacao',nome=n_['queue'] if n_['queue']!='Principal' else n_['kind'],depois=[ids[a] for a in n_['after']] or ['inicio'],pessoa=n_['owner'],mostra=['entrega'],prazo_horas=n_['deadline'],quorum=n_['quorum'],quem_pediu=n_['kind'] not in designer.ROLES and n_['kind']!='Documentação')
        if n_['substitute']:i['substituto']=n_['substitute']
        nos.append(i)
    primeiras=[ids[n_['id']] for n_ in p['nodes'] if not n_['after']]
    for n_,i in zip(p['nodes'],nos[1:]):
        if n_['returns'] and len(primeiras)==1 and i['id']!=primeiras[0]:i.update(volta_para=primeiras[0],vezes=n_['returns'])
    nos.append(dict(id='fim',tipo='fim',nome='Fim',depois=[ids[n_['id']] for n_ in p['nodes'] if n_['id'] not in tem]))
    return canonica(dict(versao=1,nome=formato.apelido(p['name']),titulo=p['name'][:80],campos=[dict(nome='entrega',tipo='texto',descricao='O que será entregue',entrada=True,exemplo='Entrega de exemplo')],nos=nos,casos=[dict(nome='Tudo aprovado',entradas=[dict(nome='entrega',valor='Entrega de exemplo')],passa_por=['fim'])]))
def da_equipe(nome,titulo,entradas):
    """Uma equipe pronta dentro de um fluxo: entra, trabalha, uma pessoa confere, termina."""
    E=[dict({k:e[k] for k in ('nome','tipo','descricao','exemplo') if k in e},entrada=True,**({} if e.get('obrigatoria') is not False else dict(obrigatoria=False))) for e in entradas];usada={e['nome'] for e in E};r='resultado' if 'resultado' not in usada else 'resultado_da_equipe'
    ex=lambda e:{'numero':1,'sim_nao':'sim','data':'2026-01-01'}.get(e.get('tipo'),(str(e.get('exemplo') or 'Exemplo'))[:300])
    return canonica(dict(versao=1,nome=formato.apelido('fluxo-'+nome),titulo=('Fluxo de '+titulo)[:80],campos=[*E,dict(nome=r,descricao='O que a equipe entregou')],nos=[dict(id='inicio',tipo='inicio',nome='Início',gatilhos=['manual']),dict(id='equipe',tipo='equipe',nome=titulo[:80],equipe=nome,depois=['inicio'],entradas=[dict(nome=e['nome'],campo=e['nome']) for e in E],escreve=[r]),
        dict(id='conferir',tipo='aprovacao',nome='Conferir a entrega',depois=['equipe'],mostra=[r]),dict(id='fim',tipo='fim',nome='Fim',depois=['conferir'])],casos=[dict(nome='Caminho comum',entradas=[dict(nome=e['nome'],valor=ex(e)) for e in E],passa_por=['equipe','conferir:aprovado','fim'])]))
