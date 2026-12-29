"""Regra de destino, a mesma na tela, na API e no serviço de saída. Sem rede e sem banco."""
import re

# Servidor de modelos do próprio Mac: única exceção ao HTTPS, só nestas portas.
MAC='mac'
MAC_PORTS={11434:'Ollama',1234:'LM Studio',9931:'llama.cpp',8080:'Outro programa',8000:'Outro programa'}
# Forma do cabeçalho de autenticação. O valor só é montado dentro do serviço de saída.
AUTH={'bearer':('Authorization','Bearer '),'x-api-key':('x-api-key',''),'x-goog-api-key':('x-goog-api-key',''),'xi-api-key':('xi-api-key','')}
HOST=re.compile(r'(?=.{4,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}')
# {id} no caminho cadastrado aceita um identificador do próprio destino, como o de uma voz ou de um arquivo.
PATH=re.compile(r'/(?:[A-Za-z0-9._~:/-]|\{id\}){0,199}(?:\?alt=media)?')
IDENT=r'[A-Za-z0-9_-]{1,160}'
INSIDE=('.local','.internal','.localhost','.lan','.intranet','.corp','.home','.localdomain','.arpa','.onion')
FIELDS={'esquema','nome','porta','caminhos','cabecalho'}


def wrong(d):
    """Motivo da recusa, ou vazio. Endereço por número nunca passa: a última parte do nome precisa ser de letras."""
    if not isinstance(d,dict) or set(d)!=FIELDS:return 'Destino incompleto'
    paths=d['caminhos']
    if not isinstance(paths,list) or not 1<=len(paths)<=12:return 'Informe de 1 a 12 caminhos'
    if any(not isinstance(p,str) or not PATH.fullmatch(p) or '//' in p or '/.' in p for p in paths):return 'Caminho inválido: comece com / e não use endereço, espaço ou parâmetro'
    if d['cabecalho'] not in ('',*AUTH):return 'Forma de autenticação desconhecida'
    if type(d['porta']) is not int:return 'Porta inválida'
    if d['nome']==MAC:return '' if d['esquema']=='http' and d['porta'] in MAC_PORTS else 'O servidor deste Mac só atende nas portas '+', '.join(map(str,MAC_PORTS))
    if d['esquema']!='https':return 'O destino precisa usar HTTPS'
    if not isinstance(d['nome'],str) or not HOST.fullmatch(d['nome']) or d['nome'].endswith(INSIDE):return 'Informe o nome público do servidor, sem https:// e sem endereço por número'
    if d['porta']!=443 and not 1024<=d['porta']<=65535:return 'Porta fora da faixa: 443 ou de 1024 a 65535'
    return ''


def fits(d,path):
    """O caminho pedido está entre os cadastrados."""
    return isinstance(path,str) and any(re.fullmatch(IDENT.join(map(re.escape,p.split('{id}'))),path) for p in d['caminhos'])


def address(d):
    """Como a pessoa lê o destino."""
    return f"servidor de modelos deste Mac, porta {d['porta']}" if d['nome']==MAC else d['nome']+('' if d['porta']==443 else f":{d['porta']}")
