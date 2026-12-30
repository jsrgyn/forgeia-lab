"""Contrato único de conversa com um modelo. Aqui só se traduz: pedido interno para a forma de cada família e a volta. Sem rede, sem banco e sem nome de provedor.
Pedido: instrucao, mensagens, ferramentas, escolha, esquema, temperatura, teto, esforco, parada. Resposta: texto, pedidos, estruturado, parada, consumo, id, bruto e avisos.
Mensagem: papel `pessoa` (texto, imagens), `modelo` (texto, pedidos, bruto) ou `ferramenta` (resultados: id, nome, texto, erro)."""
import json,re
from dataclasses import dataclass,field,replace


@dataclass
class Pedido:
    modelo:str
    instrucao:str=''
    mensagens:list=field(default_factory=list)
    ferramentas:list=field(default_factory=list)   # nome, descricao, parametros (esquema JSON)
    escolha:str='auto'                             # auto, obrigatoria, nenhuma ou o nome de uma ferramenta
    esquema:dict|None=None
    temperatura:float|None=None
    teto:int=1024
    esforco:str=''
    parada:list=field(default_factory=list)
    vetores:list=field(default_factory=list)       # textos para busca por significado, no lugar da conversa
    chave:str=''                                   # identificador de repetição: o mesmo pedido não sai nem conta duas vezes


# tipo → situação da conexão, frase, o que fazer e se repetir pode dar certo.
ERROS={
    'credencial':('Recusada','O provedor recusou a chave.','Confira a chave no painel do provedor e cadastre outra.',False),
    'permissao':('Recusada','A chave não tem permissão para este pedido.','Libere o acesso no painel do provedor ou use outro modelo.',False),
    'saldo':('Sem saldo','A conta do provedor está sem saldo ou passou do limite de gasto dela.','Ponha crédito ou aumente o limite no painel do provedor.',False),
    'limite':('Limite atingido','O provedor pediu para esperar: limite de pedidos atingido.','Espere alguns minutos e tente de novo.',True),
    'conteudo':('','O provedor recusou este conteúdo pelas regras dele.','Revise o pedido. A plataforma não tenta contornar a recusa.',False),
    'contexto':('','O pedido é maior do que o modelo aceita.','Reduza o material ou escolha um modelo com contexto maior.',False),
    'indisponivel':('Fora do ar','O provedor não atendeu.','Tente de novo mais tarde. Se continuar, confira a página de situação dele e o nome do modelo.',True),
    'modelo':('','O modelo não está instalado neste servidor.','Confira o nome no programa que serve o modelo e use Conferir conexão para atualizar a lista.',False),
    'tempo':('Fora do ar','O provedor passou do tempo limite.','Tente de novo ou aumente o tempo limite da conexão.',True),
    'suspenso':('','A conexão está em pausa depois de falhas seguidas do provedor.','Espere: um pedido de teste decide quando ela volta. Para seguir antes, escolha um modelo reserva.',False),
    'formato':('Fora do ar','O provedor respondeu fora do formato esperado ou não aceitou o formato do pedido.','Confira o modelo escolhido. Se continuar, a ficha do provedor precisa ser revista.',False),
}
class Falha(Exception):
    """Erro já traduzido. Nunca leva o texto do provedor, que pode repetir conteúdo do pedido."""
    def __init__(f,tipo,texto='',espera=0,codigo=0,repete=None,saiu=True):
        f.tipo,f.espera,f.codigo,f.saiu=tipo,espera,codigo,saiu;f.montagem=f.parcial=None;f.tentativas=1;s=ERROS[tipo];f.situacao,f.fazer=s[0],s[2];f.texto=texto or s[1];f.repete=s[3] if repete is None else repete;super().__init__(f.texto)


def codes(v,depth=0):
    """Códigos de erro em qualquer altura do corpo: cada provedor aninha de um jeito."""
    if depth>4:return
    for k,x in (v.items() if isinstance(v,dict) else enumerate(v[:20]) if isinstance(v,list) else ()):
        if k in ('code','type','status','error_code','reason') and isinstance(x,(str,int)):yield str(x)
        elif isinstance(x,(dict,list)):yield from codes(x,depth+1)
def wait(headers):
    try:return max(0,min(3600,float(headers.get('retry-after',0))))
    except ValueError:return 0
def failure(ficha,status,headers=None,raw=b''):
    try:body=json.loads(raw)
    except ValueError:body={}
    own,by=ficha['erros']['codigos'],ficha['erros']['situacoes'];seen=list(codes(body));kind=next((own[c] for c in seen if c in own),None) or (not status and next((by[c] for c in seen if c in by),None)) or ficha['erros']['situacoes'].get(str(status)) or ('indisponivel' if status>=500 else 'formato')
    return Falha(kind,espera=wait(headers or {}),codigo=status)


# ---------- Parâmetros ----------
def settings(ficha,p):
    """O que vai no pedido e os avisos do que não vai. Nada é descartado em silêncio."""
    out,notes={},[]
    for name,label,value in (('temperatura','Temperatura',p.temperatura),('parada','Texto de parada',p.parada or None),('esforco','Esforço de raciocínio',p.esforco or None),('escolha_ferramenta','Escolha de ferramenta',p.escolha if p.ferramentas and p.escolha!='auto' else None)):
        if value is None:continue
        how=ficha['parametros'][name]
        if how=='recusado':raise Falha('formato',f'{label}: este provedor não aceita. Tire o parâmetro ou escolha outra conexão.')
        if how=='avisado':notes.append(f'{label} não enviada: este provedor pode recusar o parâmetro.')
        else:out[name]=value
    if p.ferramentas and not ficha['capacidades']['ferramentas']:raise Falha('formato','Este provedor não oferece ferramentas.')
    if any(m.get('imagens') for m in p.mensagens) and not ficha['capacidades']['imagem_entrada']:raise Falha('formato','Este provedor não recebe imagem.')
    return out,notes
def native(ficha,p):
    """Formato fixo pelo recurso do provedor, quando ele existe e pode ser usado junto do resto."""
    return ficha['capacidades']['esquema'] if p.esquema and not (p.ferramentas and ficha['capacidades'].get('esquema_com_ferramentas') is False) else ''
def system(ficha,p):
    return p.instrucao+(('\n\n' if p.instrucao else '')+'Responda somente com um objeto JSON que siga este esquema, sem texto antes ou depois:\n'+json.dumps(p.esquema,ensure_ascii=False) if p.esquema and native(ficha,p)!='json_schema' else '')
data=lambda i:f"data:{i['tipo']};base64,{i['dados']}"
args=lambda v:v if isinstance(v,str) else json.dumps(v,ensure_ascii=False)


# ---------- Ida ----------
def _chat(f,p,S,stream):
    M=[dict(role=f['campos']['sistema'],content=t)] if (t:=system(f,p)) else []
    for m in p.mensagens:
        if m['papel']=='pessoa':M.append(dict(role='user',content=[dict(type='text',text=m['texto']),*[dict(type='image_url',image_url=dict(url=data(i))) for i in m['imagens']]] if m.get('imagens') else m['texto']))
        elif m['papel']=='modelo':M.append(dict(role='assistant',content=m.get('texto') or None,**(dict(tool_calls=[dict(id=t['id'],type='function',function=dict(name=t['nome'],arguments=args(t['argumentos']))) for t in m['pedidos']]) if m.get('pedidos') else {}),**(m.get('bruto') or {})))
        else:M+=[dict(role='tool',tool_call_id=r['id'],content=r['texto']) for r in m['resultados']]
    b=dict(model=p.modelo,messages=M,**{f['campos']['teto_saida']:p.teto},**f.get('corpo',{}))
    if p.ferramentas:
        b['tools']=[dict(type='function',function=dict(name=t['nome'],description=t['descricao'],parameters=t['parametros'])) for t in p.ferramentas]
        if c:=S.get('escolha_ferramenta'):b['tool_choice']={'obrigatoria':'required','nenhuma':'none'}.get(c) or dict(type='function',function=dict(name=c))
    kind=native(f,p)
    if kind:b['response_format']=dict(type='json_schema',json_schema=dict(name='resposta',schema=p.esquema)) if kind=='json_schema' else dict(type='json_object')
    if 'temperatura' in S:b['temperature']=S['temperatura']
    if 'parada' in S:b['stop']=S['parada']
    if 'esforco' in S:b['reasoning_effort']=S['esforco']
    if stream:b.update(stream=True,**(dict(stream_options=dict(include_usage=True)) if f['campos']['consumo_em_partes'] else {}))
    return b
def _responses(f,p,S,stream):
    I=[]
    for m in p.mensagens:
        if m['papel']=='pessoa':I.append(dict(role='user',content=[dict(type='input_text',text=m['texto']),*[dict(type='input_image',image_url=data(i)) for i in m.get('imagens',[])]]))
        elif m['papel']=='modelo':I+=m.get('bruto') or [*([dict(role='assistant',content=m['texto'])] if m.get('texto') else []),*[dict(type='function_call',call_id=t['id'],name=t['nome'],arguments=args(t['argumentos'])) for t in m.get('pedidos',[])]]
        else:I+=[dict(type='function_call_output',call_id=r['id'],output=r['texto']) for r in m['resultados']]
    b=dict(model=p.modelo,input=I,store=False,**{f['campos']['teto_saida']:p.teto},**f.get('corpo',{}))
    if t:=system(f,p):b['instructions']=t
    if p.ferramentas:
        b['tools']=[dict(type='function',name=t['nome'],description=t['descricao'],parameters=t['parametros'],strict=False) for t in p.ferramentas]
        if c:=S.get('escolha_ferramenta'):b['tool_choice']={'obrigatoria':'required','nenhuma':'none'}.get(c) or dict(type='function',name=c)
    if native(f,p):b['text']=dict(format=dict(type='json_schema',name='resposta',schema=p.esquema,strict=False))
    if 'temperatura' in S:b['temperature']=S['temperatura']
    if 'esforco' in S:b['reasoning']=dict(effort=S['esforco'])
    if stream:b['stream']=True
    return b
def _anthropic(f,p,S,stream):
    M=[]
    for m in p.mensagens:
        if m['papel']=='pessoa':C=[*[dict(type='image',source=dict(type='base64',media_type=i['tipo'],data=i['dados'])) for i in m.get('imagens',[])],dict(type='text',text=m['texto'])]
        elif m['papel']=='modelo':C=m.get('bruto') or [*([dict(type='text',text=m['texto'])] if m.get('texto') else []),*[dict(type='tool_use',id=t['id'],name=t['nome'],input=t['argumentos']) for t in m.get('pedidos',[])]]
        else:C=[dict(type='tool_result',tool_use_id=r['id'],content=r['texto'],**(dict(is_error=True) if r.get('erro') else {})) for r in m['resultados']]
        role='assistant' if m['papel']=='modelo' else 'user'
        # Resultado de ferramenta e texto da pessoa em seguida formam uma mensagem só, com os resultados primeiro.
        if M and M[-1]['role']==role=='user':M[-1]['content']+=C
        else:M.append(dict(role=role,content=C))
    b=dict(model=p.modelo,messages=M,max_tokens=p.teto,**f.get('corpo',{}))
    if t:=system(f,p):b['system']=[dict(type='text',text=t,**(dict(cache_control=dict(type='ephemeral')) if f['capacidades'].get('cache') and len(t)>=4000 else {}))]
    if p.ferramentas:
        b['tools']=[dict(name=t['nome'],description=t['descricao'],input_schema=t['parametros']) for t in p.ferramentas]
        if c:=S.get('escolha_ferramenta'):b['tool_choice']=dict(type={'obrigatoria':'any','nenhuma':'none'}[c]) if c in ('obrigatoria','nenhuma') else dict(type='tool',name=c)
    out={**(dict(format=dict(type='json_schema',schema=p.esquema)) if native(f,p) else {}),**(dict(effort=S['esforco']) if 'esforco' in S else {})}
    if out:b['output_config']=out
    if 'temperatura' in S:b['temperature']=S['temperatura']
    if 'parada' in S:b['stop_sequences']=S['parada']
    if stream:b['stream']=True
    return b
def _interactions(f,p,S,stream):
    I=[]
    for m in p.mensagens:
        if m['papel']=='pessoa':I.append(dict(type='user_input',content=[dict(type='text',text=m['texto']),*[dict(type='image',mime_type=i['tipo'],data=i['dados']) for i in m.get('imagens',[])]]))
        elif m['papel']=='modelo':I+=m.get('bruto') or [*([dict(type='model_output',content=[dict(type='text',text=m['texto'])])] if m.get('texto') else []),*[dict(type='function_call',id=t['id'],name=t['nome'],arguments=t['argumentos']) for t in m.get('pedidos',[])]]
        else:I+=[dict(type='function_result',name=r['nome'],call_id=r['id'],result=[dict(type='text',text=r['texto'])]) for r in m['resultados']]
    g={f['campos']['teto_saida']:p.teto};b=dict(model=p.modelo,input=I,store=False,generation_config=g,**f.get('corpo',{}))
    if t:=system(f,p):b['system_instruction']=t
    if p.ferramentas:
        b['tools']=[dict(type='function',name=t['nome'],description=t['descricao'],parameters=t['parametros']) for t in p.ferramentas]
        c=S.get('escolha_ferramenta')
        if c:
            if c not in ('obrigatoria','nenhuma'):b['tools']=[t for t in b['tools'] if t['name']==c]
            g['tool_choice']='none' if c=='nenhuma' else 'any'
    if native(f,p):b['response_format']=dict(type='text',mime_type='application/json',schema=p.esquema)
    if 'temperatura' in S:g['temperature']=S['temperatura']
    if 'esforco' in S:g['thinking_level']=S['esforco']
    if stream:b['stream']=True
    return b
IDA=dict(chat=_chat,responses=_responses,anthropic=_anthropic,interactions=_interactions)
def montar(ficha,p,stream=False):
    """Corpo do pedido e avisos."""
    if p.vetores:return dict(model=p.modelo,input=p.vetores),[]
    extra=[]
    if ficha['parametros']['escolha_ferramenta']=='filtrado' and p.ferramentas and p.escolha!='auto':
        # O servidor não recebe a escolha: ela é cumprida pelo que se manda.
        if p.escolha=='obrigatoria':extra=['Escolha de ferramenta não enviada: este servidor não obriga o modelo a usar uma.']
        p=replace(p,escolha='auto',ferramentas=p.ferramentas if p.escolha=='obrigatoria' else [t for t in p.ferramentas if t['nome']==p.escolha])
    S,notes=settings(ficha,p);notes+=extra;return IDA[ficha['familia']](ficha,p,S,stream),notes


# ---------- Volta ----------
n=lambda v:int(v) if isinstance(v,(int,float)) and v>=0 else 0
def usage(entrada=0,saida=0,cache=0,gravado=0,raciocinio=0,medido=True):return dict(entrada=n(entrada),saida=n(saida),cache=n(cache),gravado=n(gravado),raciocinio=n(raciocinio),medido=medido)
def jargs(v):
    """Argumentos da ferramenta. Texto que não é objeto volta como erro para o modelo corrigir, e não como dado vazio."""
    if isinstance(v,dict):return v
    try:o=json.loads(v or '{}')
    except ValueError:o=None
    return o if isinstance(o,dict) else {'_invalido':str(v)[:500]}
def reply(texto,pedidos,parada,consumo,ident,bruto):return dict(texto=texto,pedidos=pedidos,parada=parada,consumo=consumo,id=str(ident or '')[:120],bruto=bruto,estruturado=None,avisos=[])
def u_chat(u):u=u or {};return usage(u.get('prompt_tokens'),u.get('completion_tokens'),(u.get('prompt_tokens_details') or {}).get('cached_tokens') or u.get('prompt_cache_hit_tokens'),0,(u.get('completion_tokens_details') or {}).get('reasoning_tokens'),bool(u))
def u_responses(u):u=u or {};return usage(u.get('input_tokens'),u.get('output_tokens'),(u.get('input_tokens_details') or {}).get('cached_tokens'),0,(u.get('output_tokens_details') or {}).get('reasoning_tokens'),bool(u))
def u_anthropic(u):u=u or {};c,w=n(u.get('cache_read_input_tokens')),n(u.get('cache_creation_input_tokens'));return usage(n(u.get('input_tokens'))+c+w,u.get('output_tokens'),c,w,(u.get('output_tokens_details') or {}).get('thinking_tokens'),bool(u))
def u_interactions(u):u=u or {};t=n(u.get('total_thought_tokens'));return usage(u.get('total_input_tokens'),n(u.get('total_output_tokens'))+t,u.get('total_cached_tokens'),0,t,bool(u))
STOP={'stop':'fim','length':'teto','tool_calls':'ferramenta','content_filter':'conteudo','end_turn':'fim','max_tokens':'teto','stop_sequence':'parada','tool_use':'ferramenta','refusal':'conteudo','model_context_window_exceeded':'teto','pause_turn':'fim','schema_enforcement_failed':'fim'}
def r_chat(d):
    c=d['choices'][0];m=c['message'];calls=[dict(id=t['id'],nome=t['function']['name'],argumentos=jargs(t['function'].get('arguments'))) for t in m.get('tool_calls') or []]
    # Raciocínio que o provedor devolve e pede de volta segue junto da mensagem, como veio.
    extra={k:m[k] for k in ('reasoning_content','reasoning_details') if m.get(k)};return reply(m.get('content') or '',calls,'ferramenta' if calls else 'conteudo' if m.get('refusal') else STOP.get(c.get('finish_reason'),'fim'),u_chat(d.get('usage')),d.get('id'),extra)
def r_responses(d):
    if d.get('status')=='failed':raise ValueError
    out=d['output'];text=''.join(c.get('text','') for o in out if o['type']=='message' for c in o['content'] if c['type']=='output_text');refused=any(c['type']=='refusal' for o in out if o['type']=='message' for c in o['content'])
    calls=[dict(id=o['call_id'],nome=o['name'],argumentos=jargs(o['arguments'])) for o in out if o['type']=='function_call'];why=(d.get('incomplete_details') or {}).get('reason')
    return reply(text,calls,'conteudo' if refused or why=='content_filter' else 'teto' if d.get('status')=='incomplete' else 'ferramenta' if calls else 'fim',u_responses(d.get('usage')),d.get('id'),out)
def r_anthropic(d):
    C=d['content'];calls=[dict(id=c['id'],nome=c['name'],argumentos=jargs(c['input'])) for c in C if c['type']=='tool_use'];return reply(''.join(c['text'] for c in C if c['type']=='text'),calls,STOP.get(d.get('stop_reason'),'fim'),u_anthropic(d.get('usage')),d.get('id'),C)
def r_interactions(d):
    T=d['steps'];state=d.get('status')
    if state in ('failed','cancelled'):raise ValueError
    calls=[dict(id=s['id'],nome=s['name'],argumentos=jargs(s.get('arguments'))) for s in T if s['type']=='function_call'];return reply(''.join(c.get('text','') for s in T if s['type']=='model_output' for c in s.get('content',[]) if c['type']=='text'),calls,'ferramenta' if calls else 'teto' if state=='incomplete' else 'fim',u_interactions(d.get('usage')),d.get('id'),T)
def resumo(bruto):
    """Resumo do raciocínio, só quando o provedor o escreveu na resposta. O que ele esconde fica como não informado."""
    out=[]
    if isinstance(bruto,dict):out=[bruto.get('reasoning_content') or '',*[d.get('summary') or d.get('text') or '' for d in bruto.get('reasoning_details') or [] if isinstance(d,dict)]]
    for i in bruto if isinstance(bruto,list) else []:
        if i.get('type')=='thinking':out.append(i.get('thinking') or '')
        if i.get('type')=='reasoning':out+=[c.get('text','') for c in i.get('summary') or [] if isinstance(c,dict)]
        if i.get('type')=='thought':out+=[c.get('text','') for c in i.get('summary') or [] if isinstance(c,dict)]
    return '\n'.join(filter(None,out))[:6000]
VOLTA=dict(chat=r_chat,responses=r_responses,anthropic=r_anthropic,interactions=r_interactions)
def ler(ficha,d):
    """Resposta inteira no formato comum. Qualquer coisa fora do formato é erro, nunca resposta vazia com cara de certa."""
    try:
        bad=isinstance(d,dict) and d.get('error')
        if bad:raise failure(ficha,0,{},json.dumps(d).encode())
        r=VOLTA[ficha['familia']](d)
        if not isinstance(r['texto'],str) or any(not isinstance(p['nome'],str) or not isinstance(p['id'],str) for p in r['pedidos']):raise ValueError
        return r
    except (KeyError,IndexError,TypeError,ValueError,AttributeError):raise Falha('formato') from None


def ler_vetores(p,d):
    """Um vetor por texto, na ordem pedida e do mesmo tamanho."""
    try:
        V=[r['embedding'] for r in sorted(d['data'],key=lambda r:r.get('index',0))]
        if len(V)!=len(p.vetores) or not V[0] or any(len(v)!=len(V[0]) or not all(isinstance(n_,(int,float)) for n_ in v) for v in V):raise ValueError
    except (KeyError,IndexError,TypeError,ValueError,AttributeError):raise Falha('formato') from None
    u=d.get('usage') or {};return dict(reply('',[],'fim',usage(u.get('prompt_tokens'),medido=bool(u)),d.get('id'),None),vetores=V)


# ---------- Resposta em partes ----------
def eventos(chunks):
    """Dados de cada evento SSE. O corte dos pedaços não coincide com o das linhas, nem com o das letras."""
    rest=b'';data=[]
    for chunk in chunks:
        *lines,rest=(rest+chunk).split(b'\n')
        if len(rest)>8*2**20:raise ValueError('linha grande demais')
        for line in lines:
            line=line.rstrip(b'\r')
            if line.startswith(b'data:'):data.append(line[5:].strip())
            elif not line and data:yield b'\n'.join(data).decode();data=[]
    if data:yield b'\n'.join(data).decode()
class Montagem:
    """Junta as partes até formar o mesmo corpo da resposta inteira. Assim a leitura é uma só, com ou sem partes."""
    def __init__(m):m.texto='';m.corpo={};m.itens={};m.fim=False;m.uso={}
    def item(m,i,novo=None):return m.itens.setdefault(i,novo if novo is not None else {})
    def ordem(m):return [m.itens[i] for i in sorted(m.itens)]
def p_chat(m,e):
    m.corpo.setdefault('id',e.get('id'));m.uso=e.get('usage') or m.uso
    for c in e.get('choices') or []:
        d=c.get('delta') or {};k=m.corpo
        for f in ('content','reasoning_content','refusal'):
            if d.get(f):k[f]=k.get(f,'')+d[f]
        if d.get('reasoning_details'):k.setdefault('reasoning_details',[]).extend(d['reasoning_details'])
        for t in d.get('tool_calls') or []:
            x=m.item(t.get('index',0),dict(id='',function=dict(name='',arguments='')));x['id']=t.get('id') or x['id'];f=t.get('function') or {};x['function']['name']+=f.get('name') or '';x['function']['arguments']+=f.get('arguments') or ''
        if c.get('finish_reason'):k['finish']=c['finish_reason'];m.fim=True
        if d.get('content'):yield d['content']
def j_chat(m):
    k=m.corpo;return dict(id=k.get('id'),choices=[dict(message={**{f:k[f] for f in ('content','reasoning_content','reasoning_details','refusal') if f in k},'tool_calls':m.ordem()},finish_reason=k.get('finish'))],usage=m.uso or None)
def p_responses(m,e):
    t=e.get('type')
    if t=='response.output_text.delta':yield e['delta']
    elif t=='response.output_item.done':m.itens[e['output_index']]=e['item']
    elif t in ('response.completed','response.incomplete'):m.corpo=e['response'];m.fim=True
    elif t in ('response.failed','error'):raise Quebra(e)
def j_responses(m):return dict(m.corpo,output=m.corpo.get('output') or m.ordem())
def p_anthropic(m,e):
    t=e.get('type')
    if t=='message_start':m.corpo=dict(e['message']);m.uso=dict(m.corpo.get('usage') or {})
    elif t=='content_block_start':m.itens[e['index']]=dict(e['content_block'])
    elif t=='content_block_delta':
        b,d=m.itens[e['index']],e['delta']
        for kind,field in (('text_delta','text'),('thinking_delta','thinking'),('signature_delta','signature')):
            if d['type']==kind:b[field]=(b.get(field) or '')+d[field]
        if d['type']=='input_json_delta':b['_args']=b.get('_args','')+d['partial_json']
        if d['type']=='text_delta':yield d['text']
    elif t=='content_block_stop':
        b=m.itens[e['index']]
        if b['type']=='tool_use' and '_args' in b:b['input']=jargs(b.pop('_args'))
    elif t=='message_delta':m.corpo.update({k:v for k,v in (e.get('delta') or {}).items() if v is not None});m.uso.update({k:v for k,v in (e.get('usage') or {}).items() if v is not None})
    elif t=='message_stop':m.fim=True
    elif t=='error':raise Quebra(e)
def j_anthropic(m):return dict(m.corpo,content=m.ordem(),usage=m.uso)
def p_interactions(m,e):
    t=e.get('event_type') or e.get('type')
    if t=='step.start':m.itens[e['index']]=dict(e['step'])
    elif t=='step.delta':
        b,d=m.itens[e['index']],e['delta']
        if d['type']=='text':
            C=b.setdefault('content',[])
            if not C or C[-1].get('type')!='text':C.append(dict(type='text',text=''))
            C[-1]['text']+=d['text']
            if b['type']=='model_output':yield d['text']
        elif d['type']=='arguments_delta':b['_args']=b.get('_args','')+d['arguments']
        elif d['type']=='thought_signature':b['signature']=b.get('signature','')+d['signature']
    elif t=='step.stop':
        b=m.itens[e['index']]
        if '_args' in b:b['arguments']=jargs(b.pop('_args'))
    elif t=='interaction.completed':m.corpo=dict(e['interaction']);m.fim=True
    elif t in ('error','interaction.failed'):raise Quebra(e)
def j_interactions(m):return dict(m.corpo,steps=m.corpo.get('steps') or m.ordem())
class Quebra(Exception):
    """O provedor avisou o erro no meio da resposta."""
PARTES=dict(chat=(p_chat,j_chat),responses=(p_responses,j_responses),anthropic=(p_anthropic,j_anthropic),interactions=(p_interactions,j_interactions))
def em_partes(ficha,chunks,mostra,m):
    """Lê os eventos, mostra cada pedaço de texto e devolve a resposta no formato comum. `m` fica com o que chegou, mesmo se cair."""
    step,join=PARTES[ficha['familia']]
    try:
        for raw in eventos(chunks):
            if raw=='[DONE]':break
            e=json.loads(raw)
            if e.get('error'):raise Quebra(e)
            for t in step(m,e):m.texto+=t;mostra(t)
    except Quebra as q:
        raise failure(ficha,0,{},json.dumps(q.args[0]).encode()) from None
    except (KeyError,IndexError,TypeError,ValueError,AttributeError):raise Falha('formato') from None
    # Sem o aviso de fim, a resposta está cortada: não vale como inteira.
    if not m.fim:raise Falha('indisponivel','A resposta do provedor caiu no meio.')
    return ler(ficha,join(m))
USO=dict(chat=u_chat,responses=u_responses,anthropic=u_anthropic,interactions=u_interactions)
def parcial(ficha,m):
    """Consumo que o provedor já tinha informado quando a resposta caiu. Quase sempre só a entrada, e às vezes nada."""
    u=m.uso or m.corpo.get('usage');return USO[ficha['familia']](u) if u else None


# ---------- Formato fixo ----------
def conferir(texto,esquema):
    """(objeto, '') ou (None, o que está errado). Aceita a resposta dentro de um bloco de código."""
    import esquema as regras
    from jsonschema import Draft202012Validator
    t=texto.strip();t=re.sub(r'^```(?:json)?\s*|\s*```$','',t)
    try:o=json.loads(t)
    except ValueError as e:return None,f'JSON inválido na posição {getattr(e,"pos",0)}'
    if not regras.problema(esquema):return (None,'; '.join(E)) if (E:=regras.erros(esquema,o)[:3]) else (o,'')
    # Esquema com palavra que a casa não conhece: confere pela biblioteca, sem deixar passar.
    wrong=sorted(Draft202012Validator(esquema).iter_errors(o),key=lambda e:list(map(str,e.path)))[:3]
    return (None,'; '.join(f"{'/'.join(map(str,e.path)) or 'raiz'}: {e.message[:160]}" for e in wrong)) if wrong else (o,'')
