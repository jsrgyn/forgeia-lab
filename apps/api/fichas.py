"""Fichas dos provedores: dado versionado, um arquivo por provedor em provedores/. A ficha declara só o que difere de padrao.json.
Incluir um provedor compatível é incluir a ficha. Nenhum outro arquivo compara nome de provedor."""
import json,re
from pathlib import Path
import destinos

DIR=Path(__file__).with_name('provedores')
FAMILIAS=('chat','responses','anthropic','interactions','midia')
TRATO={'traduzido':'enviado no formato do provedor','avisado':'não é enviado, com aviso no resultado','recusado':'o pedido é recusado antes de sair','filtrado':'só a ferramenta escolhida é enviada'}
TIPOS=('credencial','permissao','saldo','limite','conteudo','contexto','indisponivel','tempo','formato','modelo')
PARAMETROS={'temperatura':'Temperatura','teto_saida':'Teto de saída','parada':'Texto de parada','esforco':'Esforço de raciocínio','escolha_ferramenta':'Escolha de ferramenta'}
CAPACIDADES={'texto':'Texto','ferramentas':'Ferramentas','paralelas':'Duas ferramentas no mesmo pedido','esquema':'Resposta em formato fixo','imagem_entrada':'Entende imagem','partes':'Resposta em partes'}
AJUSTES={'tempo':('Tempo limite em segundos',5,600),'saida':('Teto de saída por pedido, em tokens',16,200000),'simultaneos':('Pedidos ao mesmo tempo',1,4)}


def join(base,own):
    return {**base,**{k:join(base[k],v) if isinstance(v,dict) and isinstance(base.get(k),dict) else v for k,v in own.items()}}
def wrong(d):
    """Motivo de a ficha não valer, ou vazio. Ficha errada derruba a partida, e não o pedido de alguém."""
    if not re.fullmatch('[a-z][a-z0-9-]{1,30}',d['id']) or not 2<=len(d['nome'])<=60:return 'identificação inválida'
    if d['familia'] not in FAMILIAS:return 'família desconhecida'
    if set(d['parametros'])!=set(PARAMETROS) or set(d['parametros'].values())-set(TRATO):return 'parâmetro sem trato'
    if (set(d['erros']['situacoes'].values())|set(d['erros']['codigos'].values()))-set(TIPOS):return 'erro sem tradução'
    if d['capacidades']['esquema'] not in ('json_schema','json_object',''):return 'formato fixo desconhecido'
    if set(d['ajustes'])-set(AJUSTES):return 'ajuste desconhecido'
    if not d.get('informado'):
        c=d.get('conferido') or {}
        if not c.get('paginas') or not re.fullmatch(r'\d{4}-\d\d-\d\d',c.get('em','')):return 'sem página e data da conferência'
        if why:=destinos.wrong(destino(d)):return why
    return ''
def destino(d):
    t=d['destino']
    if d.get('local'):return dict(esquema='http',nome=destinos.MAC,porta=t['porta'],caminhos=list(dict.fromkeys(p for p in t['caminhos'].values() if p)),cabecalho='')
    return dict(esquema='https',nome=t['nome'],porta=t['porta'],caminhos=list(dict.fromkeys(p for p in t['caminhos'].values() if p)),cabecalho=t['cabecalho'])
def load(folder=DIR):
    base=json.loads((DIR/'padrao.json').read_text());out={}
    for p in sorted(Path(folder).glob('*.json')):
        if p.stem=='padrao':continue
        own=json.loads(p.read_text());d=join(base,own);d['proprias']=own;why='nome do arquivo diferente do id' if d['id']!=p.stem else 'nome repetido' if d['nome'] in out else wrong(d)
        if why:raise ValueError(f'Ficha {p.name}: {why}')
        out[d['nome']]=d
    return dict(sorted(out.items(),key=lambda i:(bool(i[1].get('informado')),i[0].casefold())))


FICHAS=load()
# Só no ambiente de simulação. Respostas ensaiadas no próprio processo, sem rede.
SIMULADOR='Simulador'


def rules(d):
    """O que a tela mostra, item a item: segue o padrão ou regra própria."""
    own=d['proprias'];mine=lambda *path:_has(own,path);y=lambda v:'sim' if v else 'não disponível';out=[]
    add=lambda item,text,*path:out.append(dict(item=item,texto=text,regra='regra própria' if mine(*path) else 'segue o padrão'))
    add('Formato do pedido',{'chat':'conversa compatível com OpenAI','responses':'interface Responses','anthropic':'interface Messages','interactions':'interface Interactions','midia':'interface própria de áudio'}[d['familia']],'familia')
    add('Chave',{'bearer':'cabeçalho Authorization'}.get(d['destino']['cabecalho'],'cabeçalho '+(d['destino']['cabecalho'] or 'nenhum')),'destino','cabecalho')
    add('Caminhos',', '.join(p for p in d['destino']['caminhos'].values() if p),'destino','caminhos')
    for k,n in PARAMETROS.items():add(n,TRATO[d['parametros'][k]],'parametros',k)
    for k,n in CAPACIDADES.items():v=d['capacidades'][k];add(n,{'json_schema':'pelo recurso do provedor','json_object':'JSON pedido e conferido aqui'}.get(v,y(v)),'capacidades',k)
    add('Tempo limite',f"{d['limites']['tempo']} segundos",'limites','tempo');add('Tentativas',f"até {d['limites']['tentativas']}, só no que pode dar certo",'limites','tentativas')
    add('Erros','códigos próprios traduzidos' if d['erros']['codigos'] else 'pela situação da resposta','erros','codigos');return out
def _has(d,path):
    for k in path:
        if not isinstance(d,dict) or k not in d:return False
        d=d[k]
    return True
def card(d):
    """Ficha para a tela, sem o que é interno."""
    return dict(id=d['nome'],nome=d['nome'],local=bool(d.get('local')),guia=d.get('guia'),porta=d['destino']['porta'],destino=destinos.address(destino(d)) if d.get('local') else d['destino']['nome'],informado=bool(d.get('informado')),dados=d['dados'],termos=d['termos'],regras=rules(d),conferido=d.get('conferido'),nao_confirmado=d.get('nao_confirmado',[]),
        capacidades=d['capacidades'],midia=_midia(d),lista=not d['modelos'].get('manual'),ajustes=[dict(id=k,nome=AJUSTES[k][0],de=AJUSTES[k][1],ate=AJUSTES[k][2],valor=d['limites'][k]) for k in d['ajustes']],versao=d['versao'])


def _midia(d):
    """O que o provedor faz de mídia, o que não faz e por quê, em frases."""
    M=d.get('midia') or {}
    if not M:return []
    from geradores import COBRA,FAZ
    out=[]
    for k,n in FAZ.items():
        F=M['faz'].get(k)
        if F:out.append(f"{n}: sim, cobrado {COBRA[F['cobra']]}"+(f", de {F['segundos'][0]} a {F['segundos'][1]} segundos" if F.get('segundos') else '')+(f", proporções {', '.join(F['proporcoes'])}" if F.get('proporcoes') else '')+(f", até {F['referencias']} referência(s)" if F['referencias'] else '')+(', demora e continua sozinho' if F['demora'] else '')+'.'+(' '+F['nota'] if F.get('nota') else ''))
        else:out.append(f"{n}: não. {M['sem'].get(k) or 'O provedor não oferece.'}")
    return out


# ---------- Lista de modelos ----------
def _at(v,path):
    """`*` no lugar de um nome: a primeira chave que termina com o que vem depois. O Ollama escreve a família do modelo na chave."""
    if path and '.*.' in path:
        a,b=path.split('.*.');v=_at(v,a);return next((x for k,x in v.items() if k.endswith('.'+b)),None) if isinstance(v,dict) else None
    for k in path.split('.') if path else ():v=v.get(k) if isinstance(v,dict) else None
    return v
def _day(v):
    if isinstance(v,(int,float)) and v>10**9:
        import time
        return time.strftime('%Y-%m-%d',time.gmtime(v))
    return v[:10] if isinstance(v,str) and re.match(r'\d{4}-\d\d-\d\d',v) else ''
def models(d,body):
    """Lista do provedor no formato comum. Erro de formato é ValueError; campo que ele não informa vem vazio."""
    m=d['modelos'];rows=_at(body,m['lista']) if m['lista'] else body
    if not isinstance(rows,list):raise ValueError('sem lista')
    out=[]
    for r in rows[:2000]:
        if not isinstance(r,dict) or not isinstance(i:=_at(r,m['id']),str):continue
        n=lambda k:int(v) if isinstance(v:=_at(r,m[k]) if m[k] else None,(int,float)) and v>0 else None;one=dict(id=i.removeprefix('models/')[:120],nome=str((_at(r,m['nome']) if m['nome'] else '') or '')[:120],contexto=n('contexto'),saida=n('saida'),desliga=_day(_at(r,m['desligamento']) if m['desligamento'] else ''))
        if p:=m.get('preco'):
            try:one['preco']=dict(entrada=round(float(_at(r,p['entrada']))*1e6/p['por'],6),saida=round(float(_at(r,p['saida']))*1e6/p['por'],6),moeda=p['moeda'])
            except (TypeError,ValueError):pass
        if d.get('local'):
            t=_at(r,m.get('tamanho') or '');one.update(tamanho=int(t) if isinstance(t,(int,float)) and t>0 else None,capacidades={k:v for k,p in m.get('capacidades',{}).items() if isinstance(v:=_at(r,p),bool)})
            if e:=m.get('embedding'):one['capacidades']['embedding']=_at(r,e[0])==e[1]
        out.append(one)
    if rows and not out:raise ValueError('sem modelos')
    return out
