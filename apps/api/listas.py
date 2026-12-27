"""Contrato comum das listas: página, tamanho, busca, filtros, ordem e total. O máximo por página é imposto aqui.
Três fontes: consulta ao banco (`consulta`), registros já montados em memória (`recorte`) e diário por cursor (`diario`)."""
import re,unicodedata
from datetime import date
from functools import lru_cache
from fastapi import HTTPException
from catalog import require

SIZES=(10,25,50,100)
SIZE=25
FIELDS=('pagina','tamanho','busca','filtros','ordem')
PLAIN="translate(lower({}),'áàâãäéèêëíìîïóòôõöúùûüçñ','aaaaaeeeeiiiiooooouuuucn')"
# Situação atual de cada registro do diário: a última versão gravada. Usa o índice por área e sequência.
LATEST="SELECT DISTINCT ON (info->>'id') info,seq,created FROM admin_log WHERE area=%s AND info->>'kind'=%s AND info->>'project'=%s AND info->>'env'=%s ORDER BY info->>'id',seq DESC"


def wrong(**fields):
    """Recusa com a mensagem de cada campo, para a tela mostrar no lugar certo."""
    raise HTTPException(422,dict(campos=fields))
def folded(text):return _folded(str(text))
# As listas comparam os mesmos nomes milhares de vezes. A memória é curta e guarda só o texto dobrado.
@lru_cache(20000)
def _folded(text):return ''.join(ch for ch in unicodedata.normalize('NFKD',text.casefold()) if not unicodedata.combining(ch)).strip()
def like(text):return '%'+re.sub(r'([%_\\])',r'\\\1',folded(text))+'%'


class Pedido:
    """Consulta conferida. `orders` diz por onde se pode ordenar; `filters`, os filtros aceitos e, quando fechados, os valores."""
    def __init__(p,args,orders,filters=None,default=''):
        args=args or {};filters=filters or {}
        require(isinstance(args,dict) and set(args)<=set(FIELDS),422,'Verifique os campos da consulta')
        p.page=args.get('pagina',1);p.size=args.get('tamanho',SIZE);p.search=args.get('busca','')
        require(type(p.page) is int and 1<=p.page<=1000000,422,'Página inválida')
        require(type(p.size) is int and p.size in SIZES,422,'Escolha 10, 25, 50 ou 100 itens por página')
        require(isinstance(p.search,str) and len(p.search)<=80,422,'Use até 80 caracteres na busca')
        p.search=' '.join(p.search.split());wanted=args.get('filtros') or {}
        require(isinstance(wanted,dict) and set(wanted)<=set(filters) and all(isinstance(v,str) and len(v)<=150 for v in wanted.values()),422,'Filtro inválido')
        p.filters={k:v for k,v in wanted.items() if v}
        for k,v in p.filters.items():
            if filters[k] is date:
                try:date.fromisoformat(v)
                except ValueError:require(False,422,'Use uma data válida')
            else:require(filters[k] is None or v in filters[k],422,'Filtro inválido')
        order=args.get('ordem') or default or next(iter(orders))
        require(isinstance(order,str) and order.lstrip('-') in orders and not order.startswith('--'),422,'Não é possível ordenar por este campo')
        p.order=order;p.by=order.lstrip('-');p.down=order.startswith('-')
    def answer(p,items,total):
        first=(p.page-1)*p.size
        return dict(itens=items,total=total,pagina=p.page,tamanho=p.size,paginas=max(1,-(-total//p.size)),de=first+1 if items else 0,ate=first+len(items),ordem=p.order)


def consulta(c,p,base,args,key,orders,search=(),where=()):
    """Página de uma consulta ao banco. `key` desempata: a ordem é a mesma em toda leitura.
    `where` traz pares (trecho, valores). Página além do fim devolve a última."""
    parts,values=['true'],[]
    if p.search and search:
        parts.append('('+' OR '.join(PLAIN.format(s)+' LIKE %s' for s in search)+')');values+=[like(p.search)]*len(search)
    for text,more in where:parts.append('('+text+')');values+=more
    sql=f"FROM ({base}) base WHERE {' AND '.join(parts)}";args=[*args,*values]
    way=' DESC NULLS LAST' if p.down else ' NULLS LAST'
    def page():return c.execute(f"SELECT base.*,count(*) OVER() total_geral {sql} ORDER BY {orders[p.by]}{way},{key} LIMIT %s OFFSET %s",(*args,p.size,(p.page-1)*p.size)).fetchall()
    rows=page()
    if not rows and p.page>1:
        total=c.execute('SELECT count(*) n '+sql,args).fetchone()['n'];p.page=max(1,-(-total//p.size));rows=page()
    total=rows[0]['total_geral'] if rows else 0
    for r in rows:del r['total_geral']
    return p.answer(rows,total)


def recorte(p,items,key,orders,search=(),filters=None):
    """O mesmo contrato para registros montados pelo módulo. `filters`: nome → teste(registro, valor)."""
    text=folded(p.search)
    found=[x for x in items if (not text or any(text in folded(x.get(s) or '') for s in search)) and all((filters or {})[k](x,v) for k,v in p.filters.items())]
    def rank(x):
        v=orders[p.by](x) if callable(orders[p.by]) else x.get(orders[p.by]);return folded(v) if isinstance(v,str) else v
    found.sort(key=lambda x:str(x[key]));full=[x for x in found if rank(x) is not None];full.sort(key=rank,reverse=p.down)
    found=full+[x for x in found if rank(x) is None];total=len(found);p.page=min(p.page,max(1,-(-total//p.size)))
    return p.answer(found[(p.page-1)*p.size:p.page*p.size],total)


def diario(c,args,where,values,columns='seq,actor,action,created'):
    """Registros que só crescem: do mais novo ao mais antigo, por cursor. Registro novo não repete nem empurra linha."""
    args=args or {};size=args.get('tamanho',SIZE);before=args.get('antes')
    require(type(size) is int and size in SIZES,422,'Escolha 10, 25, 50 ou 100 itens por página')
    require(before is None or type(before) is int and before>0,422,'Posição inválida')
    rows=c.execute(f"SELECT {columns} FROM admin_log WHERE {where} AND (%s::bigint IS NULL OR seq<%s) ORDER BY seq DESC LIMIT %s",(*values,before,before,size+1)).fetchall()
    return dict(itens=rows[:size],proximo=rows[size-1]['seq'] if len(rows)>size else None)


def repetido(c,area,actor,key):
    """Resultado já gravado com a mesma chave de envio. Clique duplo ou reenvio não duplica."""
    if not key:return None
    row=c.execute("SELECT info->'result' result FROM admin_log WHERE area=%s AND actor=%s AND info->'values'->>'chave'=%s ORDER BY seq LIMIT 1",(area,actor,key)).fetchone()
    return row and row['result']
