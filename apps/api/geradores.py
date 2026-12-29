"""Do pedido comum de mídia para o formato de cada provedor, e de volta. Sem rede e sem banco: o que cada um aceita está na ficha dele."""
import base64,json,re,secrets
from dataclasses import dataclass,field
from conversa import Falha

FAZ={'imagem':'Imagem','edicao':'Edição de imagem','video':'Vídeo','fala':'Fala','transcricao':'Transcrição'}
TIPO={'imagem':'imagem','edicao':'imagem','video':'vídeo','fala':'áudio'}
# Unidade de cobrança → como a tela escreve.
COBRA={'imagem':'por imagem','segundo':'por segundo','mil letras':'por mil letras','minuto':'por minuto'}
PROPORCOES=('16:9','9:16','1:1')
# O que o Simulador sabe fazer, no mesmo formato da ficha de um provedor.
SIMULADO=dict(formato='ensaio',sem={},faz={
    'imagem':dict(proporcoes={p:p for p in PROPORCOES},referencias=0,demora=False,cobra='imagem'),'edicao':dict(proporcoes={p:p for p in PROPORCOES},referencias=1,demora=False,cobra='imagem'),
    'video':dict(proporcoes={p:p for p in PROPORCOES[:2]},segundos=[3,15],referencias=1,demora=True,cobra='segundo',medida='720p'),'fala':dict(vozes=['Voz de ensaio'],referencias=0,demora=False,cobra='mil letras'),'transcricao':dict(referencias=1,demora=False,cobra='minuto')},
    modelos={'ensaio-imagem':dict(faz=['imagem','edicao']),'ensaio-video':dict(faz=['video']),'ensaio-voz':dict(faz=['fala','transcricao'])})
ANDA=('in_progress','queued','requires_action')
@dataclass
class Pedido:
    faz:str;modelo:str;texto:str;proporcao:str='';segundos:int=0;voz:str='';arquivos:list=field(default_factory=list)   # [(tipo, bytes)]


def b64(raw):return base64.b64encode(raw).decode()
def abre(v):
    try:return base64.b64decode(v,validate=True)
    except (ValueError,TypeError):raise Falha('formato','O provedor devolveu um arquivo que não abre.') from None
def corpo(d):return json.dumps(d,ensure_ascii=False).encode()
def formulario(campos,arquivos):
    """Formulário com arquivo. A divisória é sorteada e não pode estar no conteúdo."""
    mark='forgeia'+secrets.token_hex(16);out=b''
    for k,v in campos.items():out+=f'--{mark}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    for k,nome,tipo,raw in arquivos:out+=f'--{mark}\r\nContent-Disposition: form-data; name="{k}"; filename="{nome}"\r\nContent-Type: {tipo}\r\n\r\n'.encode()+raw+b'\r\n'
    return out+f'--{mark}--\r\n'.encode(),'multipart/form-data; boundary='+mark
EXT={'image/png':'png','image/jpeg':'jpg','image/webp':'webp','audio/wav':'wav','audio/mpeg':'mp3','audio/ogg':'ogg','video/mp4':'mp4','video/webm':'webm'}
def nomes(k,L):return [(k,f'arquivo-{i+1}.{EXT.get(t,"bin")}',t,raw) for i,(t,raw) in enumerate(L)]


# ---------- Ida: (rota, identificador no caminho, corpo, tipo do corpo) ----------
def i_openai(f,p,F):
    size=F.get('proporcoes',{}).get(p.proporcao)
    if p.faz=='imagem':return 'imagem','',corpo(dict(model=p.modelo,prompt=p.texto,size=size,n=1)),''
    if p.faz=='edicao':return 'edicao','',*formulario(dict(model=p.modelo,prompt=p.texto,size=size,n=1),nomes('image[]',p.arquivos))
    return 'transcricao','',*formulario(dict(model=p.modelo),nomes('file',p.arquivos))
def i_gemini(f,p,F):
    kind=lambda t:t.split('/')[0];parts=[*[dict(type=kind(t),mime_type=t,data=b64(raw)) for t,raw in p.arquivos],dict(type='text',text=p.texto or 'Transcreva a fala deste áudio, sem comentar.')]
    b=dict(model=p.modelo,input=[dict(type='user_input',content=parts)],store=False)
    if p.faz in ('imagem','edicao'):b['response_format']=dict(type='image',mime_type='image/png',aspect_ratio=p.proporcao)
    # Sem guardar no provedor não há como retomar depois de reiniciar. Só o vídeo é guardado lá.
    if p.faz=='video':b.update(store=True,background=True,response_format=dict(type='video',aspect_ratio=p.proporcao,duration=f'{p.segundos}s',resolution=F['medida'],delivery='uri'))
    if p.faz=='fala':b.update(response_format=dict(type='audio'),generation_config=dict(speech_config=[dict(voice=p.voz)]))
    return 'conversa','',corpo(b),''
def i_elevenlabs(f,p,F):
    if p.faz=='fala':return 'fala',p.voz,corpo(dict(text=p.texto,model_id=p.modelo)),''
    return 'transcricao','',*formulario(dict(model_id=p.modelo),nomes('file',p.arquivos))


# ---------- Volta: dict(estado, remoto, arquivos, texto, endereco) ----------
def pronto(arquivos=(),texto='',**k):return dict(dict(estado='pronto',remoto='',arquivos=list(arquivos),texto=texto,endereco=''),**k)
def le(raw):
    try:d=json.loads(raw)
    except ValueError:raise Falha('formato') from None
    if not isinstance(d,dict):raise Falha('formato')
    return d
def v_openai(p,raw,tipo):
    d=le(raw)
    if p.faz=='transcricao':return pronto(texto=str(d.get('text') or ''))
    return pronto([abre(x['b64_json']) for x in d.get('data') or [] if x.get('b64_json')])
def v_gemini(p,raw,tipo):
    d=le(raw);state=d.get('status') or 'completed';ident=str(d.get('id') or '')
    if state in ANDA:
        if not re.fullmatch('[A-Za-z0-9_-]{1,160}',ident):raise Falha('formato','O provedor aceitou o pedido sem dizer o número dele.',codigo=200)
        return pronto(estado='andamento',remoto=ident)
    if state=='cancelled':raise Falha('indisponivel','O provedor cancelou o pedido.',codigo=200)
    e=d.get('error') or {}
    if state not in ('completed','incomplete'):raise Falha('conteudo' if motivo_conteudo(e) else 'indisponivel','' if motivo_conteudo(e) else 'O provedor não conseguiu gerar a peça.',codigo=200)
    C=[c for s in d.get('steps') or [] if s.get('type')=='model_output' for c in s.get('content') or []];want=dict(imagem='image',edicao='image',video='video',fala='audio').get(p.faz)
    if not want:return pronto(texto=''.join(c.get('text','') for c in C if c.get('type')=='text'))
    found=[c for c in C if c.get('type')==want];files=[abre(c['data']) for c in found if c.get('data')];uri=next((str(c['uri']) for c in found if c.get('uri')),'')
    # Só o código do arquivo é aproveitado: o destino continua sendo o da conexão.
    m=re.search(r'/files/([A-Za-z0-9_-]{1,160}):download',uri);text=''.join(c.get('text','') for c in C if c.get('type')=='text')
    if not files and not m:raise Falha('conteudo','O provedor respondeu sem a peça.'+(f' Disse: {text[:300]}' if text else ' Costuma ser recusa pelas regras de conteúdo dele.'),codigo=200)
    return pronto(files,text,remoto=ident,endereco=m.group(1) if m and not files else '')
def v_elevenlabs(p,raw,tipo):return pronto(texto=str(le(raw).get('text') or '')) if p.faz=='transcricao' else pronto([raw])
def motivo_conteudo(e):return bool(re.search('safety|prohibited|policy|blocked|moderation',json.dumps(e).lower()))
IDA=dict(openai=i_openai,gemini=i_gemini,elevenlabs=i_elevenlabs);VOLTA=dict(openai=v_openai,gemini=v_gemini,elevenlabs=v_elevenlabs)
def montar(f,p):return IDA[f['midia']['formato']](f,p,f['midia']['faz'][p.faz])
def ler(f,p,raw,tipo=''):
    r=VOLTA[f['midia']['formato']](p,raw,tipo)
    if r['estado']=='pronto' and not r['endereco'] and not (r['texto'].strip() if p.faz=='transcricao' else r['arquivos']):raise Falha('formato','O provedor respondeu sem a peça.',codigo=200)
    return r


# ---------- O que a ficha sabe de um modelo ----------
def sabe(f,modelo):return ((f.get('midia') or {}).get('modelos') or {}).get(modelo)
def rotas(f,faz):
    """Caminhos que a conexão precisa ter para este trabalho."""
    k={'openai':[faz],'elevenlabs':[faz],'gemini':['conversa']}[f['midia']['formato']];return k+(['consulta','arquivo'] if f['midia']['faz'][faz]['demora'] else [])
def impede(f,faz,modelo=''):
    """Motivo de este provedor ou modelo não fazer a peça, ou vazio."""
    M=f.get('midia') or {}
    if faz not in M.get('faz',{}):return (M.get('sem') or {}).get(faz) or f"{f['nome']} não oferece {FAZ[faz].lower()}."
    known=sabe(f,modelo) if modelo else None;return f'O modelo {modelo} não faz {FAZ[faz].lower()}.' if known is not None and faz not in known['faz'] else ''
def desliga(f,modelo,informado=''):
    """A data mais próxima entre a da lista do provedor e a da ficha."""
    return min(filter(None,(informado,(sabe(f,modelo) or {}).get('desliga',''))),default='')
