"""Regra de destino, a mesma na tela, na API e no serviço de saída. Sem rede e sem banco."""
import re

# Servidor de modelos do próprio Mac: única exceção ao HTTPS, só nestas portas.
MAC='mac'
MAC_PORTS={11434:'Ollama',1234:'LM Studio',9931:'llama.cpp',8080:'Outro programa',8000:'Outro programa'}
# Forma do cabeçalho de autenticação. O valor só é montado dentro do serviço de saída.
AUTH={'bearer':('Authorization','Bearer '),'x-api-key':('x-api-key',''),'x-goog-api-key':('x-goog-api-key',''),'xi-api-key':('xi-api-key','')}
# Além dos fixos: `basic` guarda usuario:senha; `oauth` troca id:segredo por um token curto, dentro do serviço de saída; `chave:Nome` manda a chave no cabeçalho informado; `senha` é a conta de um banco.
CUSTOM=re.compile(r'chave:[A-Za-z][A-Za-z0-9-]{1,39}')
NEVER={'host','cookie','connection','content-type','content-length','content-encoding','transfer-encoding','accept','accept-encoding','upgrade','te','trailer','expect','forwarded','via','idempotency-key'}
HOST=re.compile(r'(?=.{4,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}')
# {id} no caminho cadastrado aceita um identificador do próprio destino, como o de uma voz ou de um arquivo.
PATH=re.compile(r'/(?:[A-Za-z0-9._~:/-]|\{id\}){0,199}(?:\?alt=media)?')
IDENT=r'[A-Za-z0-9_-]{1,160}'
INSIDE=('.local','.internal','.localhost','.lan','.intranet','.corp','.home','.localdomain','.arpa','.onion')
FIELDS={'esquema','nome','porta','caminhos','cabecalho'}
QUERY=re.compile(r"[A-Za-z0-9%=&._~+-]{0,4000}")
EMAIL=['/conferir','/enviar','/ler']
BANK=re.compile(r'/[A-Za-z_][A-Za-z0-9_-]{0,62}')


def auth(name):
    """(cabeçalho, começo do valor) de quem manda a chave direto. O resto é montado no serviço de saída."""
    return AUTH.get(name) or (name[6:],'')
def pair(name):return name in ('basic','oauth','senha')   # credencial em duas partes: usuario:senha ou id:segredo
def public(name):return isinstance(name,str) and bool(HOST.fullmatch(name)) and not name.endswith(INSIDE)


def wrong(d):
    """Motivo da recusa, ou vazio. Endereço por número nunca passa: a última parte do nome precisa ser de letras."""
    if not isinstance(d,dict) or set(d)-{'token','imap'}!=FIELDS:return 'Destino incompleto'
    paths=d['caminhos']
    if not isinstance(paths,list) or not 1<=len(paths)<=60:return 'Informe de 1 a 60 caminhos'
    if any(not isinstance(p,str) or not PATH.fullmatch(p) or '//' in p or '/.' in p for p in paths):return 'Caminho inválido: comece com / e não use endereço, espaço ou parâmetro'
    h=d['cabecalho']
    if not isinstance(h,str) or h not in ('',*AUTH,'basic','oauth','senha') and not CUSTOM.fullmatch(h):return 'Forma de autenticação desconhecida'
    if h[:6]=='chave:' and (h[6:].lower() in NEVER or h[6:].lower().startswith(('proxy-','sec-','mcp-'))):return 'Este cabeçalho não pode levar a chave'
    if type(d['porta']) is not int:return 'Porta inválida'
    if (h=='oauth')!=('token' in d):return 'O endereço do token só vale, e é obrigatório, com OAuth de cliente'
    if h=='oauth':
        t=d['token']
        if not isinstance(t,dict) or set(t)!={'nome','porta','caminho','escopo'} or not public(t['nome']) or type(t['porta']) is not int or t['porta']!=443 and not 1024<=t['porta']<=65535 or not isinstance(t['caminho'],str) or not PATH.fullmatch(t['caminho']) or '//' in t['caminho'] or '/.' in t['caminho'] or '{' in t['caminho'] or not isinstance(t['escopo'],str) or not re.fullmatch(r'[!#-\[\]-~ ]{0,300}',t['escopo']):return 'Endereço do token inválido'
    if (h=='senha')!=(d['esquema'] in ('postgresql','email')):return 'Conta e senha juntas só valem para banco de dados e e-mail'
    if ('imap' in d)!=(d['esquema']=='email'):return 'A leitura por IMAP só vale, e é obrigatória, no e-mail'
    if d['esquema']=='email':
        i=d['imap']
        if not isinstance(i,dict) or set(i)!={'nome','porta'} or not public(d['nome']) or not public(i['nome']):return 'Informe o nome público dos dois servidores, sem endereço por número'
        return '' if d['porta'] in (465,587) and i['porta']==993 and paths==EMAIL else 'E-mail só com TLS: envio na porta 465 ou 587 e leitura na 993'
    if d['esquema']=='slack':return '' if d['nome']=='slack.com' and d['porta']==443 and h=='bearer' and paths==['/escutar'] else 'A escuta do Slack só vale em slack.com'
    if d['esquema']=='postgresql':
        if not public(d['nome']):return 'Informe o nome público do servidor, sem endereço por número'
        return '' if 1024<=d['porta']<=65535 and len(paths)==1 and BANK.fullmatch(paths[0]) else 'Confira a porta e o nome do banco'
    if d['nome']==MAC:return '' if d['esquema']=='http' and d['porta'] in MAC_PORTS else 'O servidor deste Mac só atende nas portas '+', '.join(map(str,MAC_PORTS))
    if d['esquema']!='https':return 'O destino precisa usar HTTPS'
    if not public(d['nome']):return 'Informe o nome público do servidor, sem https:// e sem endereço por número'
    if d['porta']!=443 and not 1024<=d['porta']<=65535:return 'Porta fora da faixa: 443 ou de 1024 a 65535'
    return ''


def fits(d,path):
    """O caminho pedido está entre os cadastrados."""
    return isinstance(path,str) and any(re.fullmatch(IDENT.join(map(re.escape,p.split('{id}'))),path) for p in d['caminhos'])


def address(d):
    """Como a pessoa lê o destino."""
    return f"servidor de modelos deste Mac, porta {d['porta']}" if d['nome']==MAC else d['nome']+('' if d['porta']==443 else f":{d['porta']}")
