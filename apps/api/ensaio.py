"""Respostas ensaiadas do tipo Simulador. Determinísticas, sem rede. O servidor de contrato dos testes usa as mesmas regras, para o resultado esperado ser um só."""
import json,math

CASOS={'':'Funciona','credencial':'Chave recusada','permissao':'Sem permissão','saldo':'Sem saldo','limite':'Limite atingido','conteudo':'Conteúdo recusado','contexto':'Pedido grande demais','indisponivel':'Fora do ar','tempo':'Demora demais','formato':'Resposta fora do formato'}
MODELOS=[dict(id='ensaio-rapido',nome='Ensaio rápido',contexto=8000,saida=1000,desliga=''),dict(id='ensaio-completo',nome='Ensaio completo',contexto=64000,saida=8000,desliga=''),dict(id='ensaio-imagem',nome='Ensaio de imagem',contexto=None,saida=None,desliga=''),dict(id='ensaio-video',nome='Ensaio de vídeo',contexto=None,saida=None,desliga=''),dict(id='ensaio-voz',nome='Ensaio de voz',contexto=None,saida=None,desliga='')]


def fill(s,text):
    """Valor que cumpre o esquema."""
    if not isinstance(s,dict):return text
    if 'const' in s:return s['const']
    if s.get('enum'):return s['enum'][0]
    t=s.get('type');t=t[0] if isinstance(t,list) else t
    if t=='object' or 'properties' in s:return {k:fill(v,text) for k,v in s.get('properties',{}).items()}
    if t=='array':return [fill(s.get('items',{}),text) for _ in range(max(1,s.get('minItems',1)))]
    return {'integer':max(1,s.get('minimum',1)),'number':max(1,s.get('minimum',1)),'boolean':True,'null':None}.get(t,text[:s.get('maxLength',400)])
def responde(mensagens,ferramentas,escolha,esquema,instrucao=''):
    """mensagens no formato comum. Primeiro pede até duas ferramentas; com o resultado delas, conclui."""
    ask=next((m['texto'] for m in reversed(mensagens) if m['papel']=='pessoa'),'');done=[r for m in mensagens if m['papel']=='ferramenta' for r in m['resultados']];entrada=sum(len(json.dumps(m,ensure_ascii=False)) for m in mensagens)+len(instrucao);calls=[];text=''
    if ferramentas and escolha!='nenhuma' and not done:
        use=[t for t in ferramentas if t['nome']==escolha] or ferramentas[:2];calls=[dict(id=f'pedido_{i+1}',nome=t['nome'],argumentos=fill(dict(t['parametros'],type='object'),ask[:80])) for i,t in enumerate(use)]
    else:
        base='Resposta de ensaio para: '+ask[:200]+(' · com '+', '.join(f"{r['nome']}: {r['texto'][:80]}" for r in done) if done else '');text=json.dumps(fill(esquema,base),ensure_ascii=False) if esquema else base
    out=text or json.dumps(calls,ensure_ascii=False)
    return dict(texto=text,pedidos=calls,parada='ferramenta' if calls else 'fim',consumo=dict(entrada=math.ceil(entrada/4),saida=math.ceil(len(out)/4),cache=0,gravado=0,raciocinio=0,medido=True),id='ensaio',bruto=None,estruturado=None,avisos=[])


# Sinônimos que o ensaio conhece: bastam para provar o mecanismo da busca por significado. Não medem a qualidade de modelo nenhum.
GRUPOS=[('prazo','tempo','demora','quando','dias'),('troca','devolver','devolucao','trocar'),('preco','valor','custo','quanto','tarifa'),('entrega','envio','frete','chegar','despacho'),('senha','acesso','entrar','login'),('muda','planta','plantas','mudas'),('garantia','cobertura','defeito','quebrou'),('nota','fiscal','recibo','comprovante')]
def vetores(textos,dim=64):
    """Um vetor por texto. Cada grupo de sinônimos tem o próprio eixo; as outras palavras se espalham com menos peso."""
    import hashlib,re,unicodedata
    out=[]
    for t in textos:
        v=[0.]*dim
        for w in re.findall(r'[a-z0-9]{3,}',unicodedata.normalize('NFKD',t.casefold()).encode('ascii','ignore').decode()):
            g=next((n for n,G in enumerate(GRUPOS) if w in G),None)
            if g is None:v[len(GRUPOS)+int(hashlib.sha256(w.encode()).hexdigest()[:8],16)%(dim-len(GRUPOS))]+=.15
            else:v[g]=1.
        n=math.sqrt(sum(i*i for i in v)) or 1;out.append([round(i/n,6) for i in v] if any(v) else [1/math.sqrt(dim)]*dim)
    e=math.ceil(sum(map(len,textos))/4);return dict(texto='',pedidos=[],parada='fim',consumo=dict(entrada=e,saida=0,cache=0,gravado=0,raciocinio=0,medido=True),id='ensaio',bruto=None,estruturado=None,avisos=[],vetores=out)
