"""Limite único do que uma tela de módulo recebe. O módulo monta a leitura inteira; daqui só sai a primeira parte de cada lista,
com o total. O resto vem por página, com busca e filtro, pela operação `colecao`."""
import re
from datetime import datetime
import listas
from catalog import require

TETO=100      # registros de uma lista comum e opções de um campo
FICHAS=10     # registros por seção nas telas descritas pelo servidor
LINHAS=25     # linhas de tabela
DESENHO=400   # nós, ligações e blocos de um desenho
# Listas que o módulo já entrega da mais nova à mais antiga, e que não trazem data.
PRONTAS={'Áudio local':('jobs',),'Vídeo local':('jobs',),'Gateway de IA':('jobs',),'Notificações':('jobs',),'Webhooks de saída':('jobs',),'Entrada de incidentes':('items',),
    'Clientes da API':('proposals',),'Documentos locais':('documents',),'Biblioteca SQL':('records',),'Programação':('records',),'Ferramentas técnicas':('events',),
    'Kit de Direção':('plans',),'Kit de Dados':('reports',),'Kit de Finanças':('reports',),'Kit Jurídico':('cases',),'Kit de Operações':('cases',),'Kit de Vendas':('deals',),
    'Kit de Design':('deliveries',),'Kit de Programação':('demands','memories'),'Kit de Marketing':('deliveries','refusals'),'Kit de Social & Conteúdo':('deliveries','refusals','sequences','pieces63')}
CHAVES=('id','key','title','titulo','name','nome','alias')
CAMPOS={'caminho','pagina','tamanho','busca','ordem','filtros','facetas','id','chave','junto','contexto'}


def nome(x):
    """Como um item é achado dentro da lista: pelo primeiro identificador que ele tiver."""
    return next((str(x[k]) for k in CHAVES if isinstance(x,dict) and isinstance(x.get(k),(str,int)) and str(x[k])),None)
def quando(x):return next((x[k] for k in ('created','at','criado') if isinstance(x,dict) and isinstance(x.get(k),(str,datetime,int,float)) and x.get(k)),None)
def recentes(items,pronta=False):
    """Do mais novo ao mais antigo. Sem data, vale a ordem de chegada."""
    if items and all(quando(x) is not None for x in items) and len({type(quando(x)) for x in items})==1:return sorted(items,key=quando,reverse=True)
    return items if pronta else items[::-1]


def limite(path,view):
    if 'widget' in path:return DESENHO,False
    if view and path[-1]=='cards':return FICHAS,False
    if path[-1]=='rows':return LINHAS,False
    return TETO,not view and path[-1]!='options'


def recortar(data,area=None):
    """Troca cada lista grande pela primeira parte e anota o total em `cortes`, pelo caminho."""
    view,cuts='sections' in data,{};prontas=PRONTAS.get(area,())
    def walk(v,path):
        if isinstance(v,list):
            if path:
                top,newest=limite(path,view)
                if len(v)>top:
                    cuts['/'.join(path)]=len(v);v=(recentes(v,path[0] in prontas) if newest else v)[:top]
            out=[]
            for i,x in enumerate(v):out.append(walk(x,[*path,nome(x) or str(i)]) if isinstance(x,(dict,list)) else x)
            return out
        if isinstance(v,dict):
            if len(v)>TETO:
                cuts['/'.join(path)]=len(v);keep=list(v)[-TETO:];v={k:v[k] for k in keep}
            out={k:walk(x,[*path,str(k)]) if isinstance(x,(dict,list)) else x for k,x in v.items()}
            if isinstance(v.get('options'),list) and len(v['options'])>TETO and 'name' in v:out['opcoes_total']=len(v['options'])
            return out
        return v
    # Mapas por identificador acompanham os registros que ficaram.
    out={k:walk(v,[str(k)]) for k,v in data.items()};seen={x['id'] for v in out.values() if isinstance(v,list) for x in v if isinstance(x,dict) and isinstance(x.get('id'),str)}
    for k in [k for k,v in data.items() if isinstance(v,dict) and k in cuts]:out[k]={**{i:walk(data[k][i],[k,i]) for i in seen&set(data[k])},**dict(list(out[k].items())[:TETO-len(seen&set(data[k]))] if len(seen&set(data[k]))<TETO else [])}
    out['cortes']=cuts
    if prontas:out['prontas']=prontas
    return out


def textos(v,deep=0):
    if isinstance(v,(str,int,float)) and not isinstance(v,bool):yield str(v)
    elif deep<3 and isinstance(v,dict):
        for k,x in v.items():
            if k not in ('forms','actions'):yield from textos(x,deep+1)
    elif deep<3 and isinstance(v,(list,tuple)):
        for x in v[:60]:yield from textos(x,deep+1)


def achar(data,path):
    require(isinstance(path,list) and 1<=len(path)<=12 and all(isinstance(k,str) and len(k)<=300 for k in path),422,'Lista desconhecida')
    v=data
    for k in path:
        if isinstance(v,dict) and k in v:v=v[k]
        elif isinstance(v,list):v=next((x for i,x in enumerate(v) if (nome(x) or str(i))==k),None)
        else:v=None
        require(v is not None,404,'Esta lista mudou. Atualize a tela.')
    require(isinstance(v,(list,dict)),422,'Lista desconhecida')
    return v if isinstance(v,list) else [dict(id=k,**x) if isinstance(x,dict) and 'id' not in x else x if isinstance(x,dict) else dict(id=k,itens=x) if isinstance(x,list) else dict(id=k,name=str(x)) for k,x in v.items()]


def pagina(data,args,names=None,area=None):
    """Uma página de qualquer lista do módulo, com o mesmo contrato das listas de cadastro."""
    items=achar(data,args.get('caminho'));key=args.get('chave','id');facets=args.get('facetas') or [];near=args.get('junto') or []
    require(isinstance(key,str) and all(isinstance(x,list) and len(x)<=6 and all(isinstance(k,str) for k in x) for x in (facets,near)),422,'Verifique os campos da consulta')
    if args.get('id') is not None:
        found=next((x for x in items if isinstance(x,dict) and str(x.get(key))==str(args['id'])),None)
        items=[found] if found else [];args=dict(args,busca='',filtros={},pagina=1)
    p=listas.Pedido({k:args[k] for k in ('pagina','tamanho','busca','filtros','ordem') if k in args},dict(natural=1,recentes=1),{k:None for k in [*facets,*(args.get('filtros') or {})][:12]},'natural')
    options={f:sorted({str(x[f]) for x in items if isinstance(x,dict) and isinstance(x.get(f),(str,bool,int)) and x[f]!=''})[:TETO] for f in facets}
    word=listas.folded(p.search);who=re.compile('|'.join(re.escape(k) for k in names) or '(?!)') if names else None
    # A pessoa procura pelo nome; o registro guarda o identificador.
    def text(x):
        t=' '.join(textos(x));return listas.folded(who.sub(lambda m:names[m[0]],t) if who else t)
    found=[x for x in items if (not word or word in text(x)) and all(str(x.get(k))==v for k,v in p.filters.items())]
    names=[str(x.get('name','') if isinstance(x,dict) else x) for x in found[:200]]
    # Opções de um campo: as mais novas primeiro, salvo quando a lista já vem em ordem alfabética.
    if p.by=='recentes' or args['caminho'][-1]=='options' and names!=sorted(names):found=recentes(found,args['caminho'][0] in PRONTAS.get(area,()))
    p.page=min(p.page,max(1,-(-len(found)//p.size)));page=found[(p.page-1)*p.size:p.page*p.size]
    out=dict(p.answer([recortar({'item':x})['item'] if isinstance(x,(dict,list)) else x for x in page],len(found)),opcoes=options)
    ids={str(x.get(key)) for x in page if isinstance(x,dict)}
    out['junto']={n:{i:v for i,v in data[n].items() if i in ids} for n in near if isinstance(data.get(n),dict)}
    return out
