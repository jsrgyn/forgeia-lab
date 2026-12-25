"""Etapa 108 · grafo de conhecimento no diário existente: nós e relações com origem, revisão, validade, confiança e leitura conferida em cada passo.
Direção: `de` depende de `para` (a consulta usa a tabela). Relação observada tem evidência no artefato; inferida é hipótese."""
import re
from collections import deque
import evo,obs103
from catalog import digest,require

AREA='Grafo de conhecimento';CLASSES=obs103.CLASSES;TEAMS=['Produto','Autoria','Engenharia','QA','Operações']
KINDS=['sistema','módulo','função','entidade','tabela','campo','domínio','índice','Help','consulta SQL','relatório','tela','classe','método','endpoint','integração','ADR','requisito','commit','teste','manual']
RELATIONS=['pertence a','usa','lê','grava','exibe','exporta','representa','tem domínio','referencia','implementa','verifica','documenta','decide'];HOW=['observada','inferida'];LIMIT=2000
today=lambda:evo.now()[:10];KEY=re.compile(r'[a-z0-9][a-z0-9._:@/-]{1,99}')


# ---------- Leitura ----------
def alive(v):return v['state']=='Ativo' and (not v['valid_until'] or v['valid_until']>=today())
def visible(x,n):return bool(n) and alive(n) and n['klass'] in obs103.clearance(x) and x.job in n['readers']
def load(x):
    """Só devolve o que a pessoa pode ler. Um nó oculto também interrompe os caminhos que passariam por ele."""
    N={i:n for i,n in x.items('no',AREA).items() if visible(x,n)};return N,[e for e in x.items('aresta',AREA).values() if alive(e) and e['from'] in N and e['to'] in N]
def steps(E,way,relations=(),observed=False):
    out={}
    for e in E:
        if relations and e['rel'] not in relations or observed and e['how']!='observada':continue
        if way in ('sai','ambos'):out.setdefault(e['from'],[]).append((e['to'],e))
        if way in ('entra','ambos'):out.setdefault(e['to'],[]).append((e['from'],e))
    return out
def walk(x,start,way='ambos',depth=2,relations=(),observed=False):
    """Vizinhança em largura. Cada nó aparece uma vez, com o caminho mais curto; ciclos não repetem trabalho."""
    N,E=load(x);require(start in N,404,'Nó indisponível');G=steps(E,way,relations,observed);seen={start:[]};q=deque([start])
    while q and len(seen)<LIMIT:
        i=q.popleft()
        if len(seen[i])>=depth:continue
        for j,e in sorted(G.get(i,[]),key=lambda k:(k[1]['how']!='observada',k[0])):
            if j not in seen:seen[j]=seen[i]+[e];q.append(j)
    return N,seen
def show(N,e):return dict(de=N[e['from']]['name'],relacao=e['rel'],para=N[e['to']]['name'],tipo=e['how'],confianca=e['confidence'],origem=e['origin'],revisao=e['revision'])
def neighbors(x):
    way=x.pick('way',['sai','entra','ambos'],'ambos');k=x.many('kinds',KINDS);N,S=walk(x,x.text('id',100),way,x.num('depth',1,6,2),x.many('relations',RELATIONS),x.args.get('observed') is True)
    return dict(vizinhos=[dict(no=N[i]['name'],tipo=N[i]['kind_'],distancia=len(p),caminho=' → '.join([e['rel'] for e in p]),certeza='observada' if all(e['how']=='observada' for e in p) else 'inferida') for i,p in S.items() if p and (not k or N[i]['kind_'] in k)] or 'Sem vizinhos')
def route(x):
    """Rota entre dois nós, em qualquer sentido da relação, com a evidência de cada passo."""
    N,S=walk(x,x.text('id',100),'ambos',12,observed=x.args.get('observed') is True);t=x.text('to',100);require(t in N,404,'Nó indisponível');require(t in S,404,'Sem rota visível entre os nós');return dict(passos=len(S[t]),rota=[show(N,e) for e in S[t]] or 'Mesmo nó')
def cycles(x):
    """Componentes fortemente ligados: nós que dependem uns dos outros."""
    N,E=load(x);G=steps(E,'sai');R=steps(E,'entra');order=[];seen=set()
    def visit(s,G,out):
        stack=[(s,iter(G.get(s,[])))];seen.add(s)
        while stack:
            i,it=stack[-1]
            for j,_ in it:
                if j not in seen:seen.add(j);stack.append((j,iter(G.get(j,[]))));break
            else:stack.pop();out.append(i)
    for i in N:
        if i not in seen:visit(i,G,order)
    seen.clear();out=[]
    for i in reversed(order):
        if i not in seen:
            c=[];visit(i,R,c)
            if len(c)>1 or any(j==i for j,_ in G.get(i,[])):out.append(sorted(N[k]['name'] for k in c))
    return dict(ciclos=[', '.join(c) for c in out] or 'Nenhum ciclo')


# ---------- Escrita ----------
def until(v):v=str(v or '');require(not v or re.fullmatch(r'\d{4}-\d\d-\d\d',v),422,'Validade no formato AAAA-MM-DD');return v
def node(x,k,source,revision):
    i=str(k.get('id','')).casefold();require(KEY.fullmatch(i),422,'Código do nó inválido: '+i[:60]);require(k.get('kind') in KINDS,422,'Tipo de nó inválido em '+i);name=str(k.get('name') or i).strip()[:120];c=k.get('class','Interna');R=k.get('readers') or TEAMS;require(c in CLASSES and isinstance(R,list) and R and set(R)<=set(TEAMS),422,'Classe ou leitores inválidos em '+i);w=k.get('width');require(w is None or type(w) is int and 0<w<=1000000,422,'Tamanho inválido em '+i)
    return dict(id=i,kind_=k['kind'],name=name,klass=c,readers=sorted(R),valid_until=until(k.get('valid_until')),origin=source,revision=revision,state='Ativo',width=w,note=str(k.get('note') or '')[:300])
def edge(x,k,source,revision):
    a,b=(str(k.get(f,'')).casefold() for f in ('from','to'));require(k.get('rel') in RELATIONS,422,f'Relação inválida entre {a[:40]} e {b[:40]}');h=k.get('how','observada');c=k.get('confidence',1 if h=='observada' else .5);require(h in HOW and type(c) in (int,float) and 0<c<=1,422,'Confiança entre 0 e 1');require(h=='observada' or c<1,422,'Relação inferida não tem confiança 1')
    return {'id':digest([a,k['rel'],b,source])[:20],'from':a,'rel':k['rel'],'to':b,'how':h,'confidence':c,'valid_until':until(k.get('valid_until')),'origin':source,'revision':revision,'state':'Ativo','evidence':evo.mask(k.get('evidence') or '')[:200]}
CORE=('at','created','author','kind','evo','project','env','revision','rev','origin')
def same(a,b):return all(a.get(k)==v for k,v in b.items() if k not in CORE)
def sync(x,source,revision,nodes,edges):
    """Atualização incremental por origem: grava o que mudou e retira o que a origem deixou de declarar."""
    require(isinstance(nodes,list) and isinstance(edges,list) and len(nodes)<=500 and len(edges)<=2000,422,'Até 500 nós e 2000 relações por origem');have=x.items('no',AREA);links=x.items('aresta',AREA);new={k['id']:k for k in (node(x,k,source,revision) for k in nodes)};rel={k['id']:k for k in (edge(x,k,source,revision) for k in edges)};out=dict(novos=0,alterados=0,iguais=0,retirados=0)
    for i,k in new.items():
        old=have.get(i)
        if old and old['origin']!=source and old['state']=='Ativo':
            # Outra origem é dona do nó. Só ela muda tipo, nome e leitura; esta apenas o referencia.
            require(old['kind_']==k['kind_'],409,f"{i} já existe como {old['kind_']}");out['iguais']+=1;continue
        if old and same(old,k):out['iguais']+=1;continue
        require(not old or old['state']!='Ativo' or visible(x,old),409,'Código em uso por outro registro');x.save('no',dict(k,rev=(old or {}).get('rev',0)+1),'atualizar nó',AREA);out['alterados' if old else 'novos']+=1
    for i,k in rel.items():
        for f in ('from','to'):require(k[f] in have and have[k[f]]['state']=='Ativo',422,'Relação aponta para nó inexistente: '+k[f])
        old=links.get(i)
        if old and same(old,k):out['iguais']+=1;continue
        x.save('aresta',dict(k,rev=(old or {}).get('rev',0)+1),'atualizar relação',AREA);out['alterados' if old else 'novos']+=1
    for kind,D,keep in (('aresta',links,rel),('no',have,new)):
        for i,v in list(D.items()):
            if v['origin']!=source or v['state']!='Ativo' or i in keep:continue
            # Nó ainda usado por outra origem continua ativo.
            if kind=='no' and any(e['state']=='Ativo' and i in (e['from'],e['to']) for e in links.values()):continue
            x.save(kind,dict(v,state='Retirado',rev=v['rev']+1),'retirar',AREA);out['retirados']+=1
    return out
def load_file(x):
    x.role('Engenharia','Produto','QA');d=x.args.get('graph');require(isinstance(d,dict),422,'Envie um objeto com nodes e edges');return sync(x,'arquivo:'+x.text('source',60,3),x.text('revision',60,1),d.get('nodes',[]),d.get('edges',[]))
def link(x):
    x.role('Engenharia','Produto','QA');N,_=load(x);a,b=x.text('from',100),x.text('to',100);require(a in N and b in N,404,'Nó indisponível');h=x.pick('how',HOW,'inferida');k=edge(x,{'from':a,'to':b,'rel':x.pick('rel',RELATIONS),'how':h,'confidence':x.num('confidence',.05,1,1 if h=='observada' else .5,float),'evidence':x.text('evidence',200,3),'valid_until':x.args.get('valid_until')},'manual:'+x.actor,evo.now());old=x.items('aresta').get(k['id'],{});require(not old or old['state']!='Ativo',409,'Relação já registrada');return dict(id=x.save('aresta',dict(k,rev=old.get('rev',0)+1),'ligar')['id'])
def unlink(x):
    x.role('Engenharia','Produto','QA');_,E=load(x);e=next((e for e in E if e['id']==x.text('id',20)),None);require(e,404,'Relação indisponível');x.save('aresta',dict(e,state='Retirado',rev=e['rev']+1,reason=x.text('note',200,3)),'retirar relação')
def collect(x):
    """Lê o que já existe no projeto: requisitos, casos, ADRs, consultas, manuais e commits testados."""
    import qual96,eng91,sql85,mem107,ci93
    x.role('Engenharia','Produto','QA');N,E=[],[];slug=lambda t:re.sub(r'[^a-z0-9._-]+','-',str(t).casefold()).strip('-')[:80];add=lambda k,i,n,**o:N.append(dict(id=i,kind=k,name=n,**o)) or i
    for r in x.items('requisito',qual96.AREA).values():add('requisito','req:'+slug(r['id']),f"{r['id']} · {r['title']}")
    R={n['id'] for n in N}
    for c in x.items('caso',qual96.AREA).values():
        i=add('teste','teste:'+c['id'],c['name']);t='req:'+slug(c['requirement'])
        if t in R:E.append({'from':i,'to':t,'rel':'verifica','evidence':'Caso '+c['criterion']})
    for a in x.items('adr',eng91.AREA).values():
        if a['state']=='Aceita':add('ADR',f"adr:{slug(a['slug'])}@{a['version']}",a['title'])
    F={}
    for q in x.items('consulta',sql85.AREA).values():
        if q['status']=='Publicada':
            i=add('consulta SQL','sql:'+slug(q['slug']),q['name'])
            for e in q['entities']:
                k='entidade:'+slug(e)
                if k not in F:F[k]=add('entidade',k,e)
                E.append({'from':i,'to':k,'rel':'lê','evidence':'Entidade declarada na consulta'})
    for m in x.items('manual',mem107.AREA).values():
        if m['revision']:r=x.get('revisao',f"{m['id']}@{m['revision']}",mem107.AREA);add('manual','manual:'+slug(m['id']),m['title'],**{'class':r['klass'],'readers':m['readers']})
    for r in list(x.items('execucao',ci93.AREA).values())[-100:]:
        i='commit:'+r['sha'][:12]
        if i not in F:F[i]=add('commit',i,r['sha'][:12])
    return sync(x,'laboratório',evo.now(),N[-500:],[e for e in E if {e['from'],e['to']}<={n['id'] for n in N[-500:]}])


def view(x):
    F=evo.field;N,E=load(x);L=sorted(N.values(),key=lambda n:(n['kind_'],n['name']));O=[dict(id=n['id'],name=f"{n['kind_']} · {n['name']}") for n in L][:400];team=x.job in ('Engenharia','Produto','QA');deg={}
    for e in E:deg[e['from']]=deg.get(e['from'],0)+1;deg[e['to']]=deg.get(e['to'],0)+1
    top=sorted(L,key=lambda n:-deg.get(n['id'],0))[:300];keep={n['id'] for n in top};inferred=sum(e['how']=='inferida' for e in E)
    return dict(title=AREA,intro='Mostra somente o que você pode ler.',sections=[
        evo.section('Mapa',f'{len(N)} nós e {len(E)} relações visíveis, {inferred} inferidas.'+(f' O mapa traz os {len(top)} mais ligados.' if len(N)>len(top) else ''),widget=dict(name='Grafo',nodes=[dict(id=n['id'],name=n['name'],kind=n['kind_'],origin=n['origin'],revision=n['revision']) for n in top],edges=[{k:e[k] for k in ('id','from','to','rel','how','confidence','origin')} for e in E if e['from'] in keep and e['to'] in keep][:1500])),
        evo.section('Consultas',forms=[evo.form('neighbors','Ver vizinhança',F('id','Nó','text',O),F('way','Sentido','text',[dict(id='sai',name='O que ele usa'),dict(id='entra',name='Quem o usa'),dict(id='ambos',name='Os dois')],'ambos'),F('depth','Distância','number',value=2),F('kinds','Tipos','multi',KINDS),F('observed','Só relações observadas','checkbox')),evo.form('route','Achar rota',F('id','De','text',O),F('to','Até','text',O),F('observed','Só relações observadas','checkbox')),evo.form('cycles','Procurar ciclos')]),
        *([evo.section('Atualizar',open=False,forms=[evo.form('collect','Ler registros do projeto'),evo.form('load_file','Carregar arquivo',F('source','Origem'),F('revision','Revisão'),F('graph','Nós e relações','json',rows=8)),evo.form('link','Ligar nós',F('from','De','text',O),F('rel','Relação','text',RELATIONS),F('to','Até','text',O),F('how','Tipo','text',HOW,'inferida'),F('confidence','Confiança','number',value=.5),F('evidence','Evidência')),evo.form('unlink','Retirar relação',F('id','Relação','text',[dict(id=e['id'],name=f"{N[e['from']]['name']} {e['rel']} {N[e['to']]['name']}") for e in E][:400]),F('note','Motivo'))])] if team else [])])


OPS={k:globals()[k] for k in ('neighbors','route','cycles','load_file','link','unlink','collect')}
READS=('neighbors','route','cycles')
