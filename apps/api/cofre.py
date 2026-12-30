"""Credencial cifrada e envio pelo serviço de saída. Este lado grava, troca, revoga e manda a referência; nunca decifra.
A chave mestra existe só no serviço de saída. Aqui há apenas a chave que assina o recibo de cada envio."""
import hashlib,hmac,json,re,secrets,socket,struct,time
from datetime import date
from pathlib import Path
from uuid import uuid4
from psycopg.types.json import Jsonb
import ambiente,destinos
from catalog import require

RECEIPT=Path('/run/secrets/saida_recibo')
AGAIN='Credencial precisa ser cadastrada de novo'
TRIAL='A simulação não guarda chave de provedor nem envia pedido para fora. Use a homologação.'
LIFE=30;WAIT=630
zone='America/Sao_Paulo'


def canon(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False)
def absent():
    """Motivo de não haver saída agora, ou vazio."""
    if ambiente.trial():return TRIAL
    if ambiente.up('saida'):return ''
    _,why,fix=ambiente.SERVICES['saida'];return why+' '+fix
def ready():why=absent();require(not why,409,why)


# ---------- Canal ----------
class Refused(Exception):
    """Recusa ou queda do serviço de saída, com frase pronta para a pessoa. `saiu`: o pedido pode ter chegado ao destino."""
    def __init__(e,text,saiu=False):super().__init__(text);e.saiu=saiu


class Answer:
    """Resposta do destino. `parts` entrega os pedaços assim que chegam; `end` traz o fechamento."""
    def __init__(s,sock,head):s.sock=sock;s.file=None;s.status=head['status'];s.headers=head['cabecalhos'];s.end=None
    def exact(s,n):
        data=s.file.read(n)
        if len(data)!=n:raise Refused('A resposta do serviço de saída foi interrompida',True)
        return data
    def parts(s):
        try:
            while size:=struct.unpack('>I',s.exact(4))[0]:yield s.exact(size)
            s.end=json.loads(s.file.readline(4096) or 'null')
            if not s.end:raise Refused('A resposta do serviço de saída foi interrompida',True)
            if not s.end['ok']:raise Refused(s.end['motivo'],True)
        except OSError:raise Refused('O serviço de saída não respondeu a tempo',True) from None
        finally:s.close()
    def read(s,limit=2**20):
        out=b''
        for part in s.parts():
            out+=part
            if len(out)>limit:s.close();raise Refused('Resposta maior que o esperado',True)
        return out
    def recebido(s):
        """Diz ao serviço de saída que o pedaço já está gravado."""
        s.sock.sendall(b'ok\n')
    def close(s):
        for f in (s.file,s.sock):
            try:f.close()
            except OSError:pass


def ask(message,body=b'',stream=False,wait=15):
    sock=socket.socket(socket.AF_UNIX);sock.settimeout(wait)
    try:
        sock.connect(ambiente.SERVICES['saida'][0]);sock.sendall(canon(message).encode()+b'\n'+body);file=sock.makefile('rb');head=json.loads(file.readline(64000) or 'null')
    except (OSError,ValueError) as e:sock.close();raise Refused(ambiente.SERVICES['saida'][1],isinstance(e,(TimeoutError,ValueError))) from None
    if not head:sock.close();raise Refused(ambiente.SERVICES['saida'][1])
    if not head.get('ok'):sock.close();raise Refused(head.get('motivo') or 'Pedido recusado pelo serviço de saída',bool(head.get('saiu',head.get('enviados'))))
    if not stream:sock.close();return head
    answer=Answer(sock,head);answer.file=file;return answer


def master(seen={}):
    """Identificação da chave mestra em uso, guardada por 10 s. Vazia quando o serviço não responde."""
    at,value=seen.get('m',(0,''))
    if time.monotonic()<at:return value
    try:value=ask(dict(op='estado'),wait=2)['mestra']
    except Refused:value=''
    seen['m']=(time.monotonic()+10,value);return value


# ---------- Credencial ----------
def row(c,item,scope='conexao'):
    return c.execute("SELECT s.*,k.wrapped,k.master FROM vault_secrets s JOIN vault_keys k ON k.org=s.org AND k.id=s.key WHERE s.scope=%s AND s.item=%s ORDER BY s.version DESC LIMIT 1",(scope,item)).fetchone()
def situation(r,now=''):
    """Frase da tela. `now` é a mestra em uso; sem ela não dá para conferir."""
    if not r:return 'Sem credencial'
    if r['state']!='Ativa':return 'Credencial revogada'
    if r['until']<date.today():return 'Credencial vencida'
    if not now:return 'Serviço de saída parado'
    return 'Credencial guardada' if r['master']==now else AGAIN
def show(c,items,scope='conexao'):
    """O que a tela pode saber: os quatro últimos caracteres, datas, versão e situação."""
    if ambiente.trial() or not items:return {}
    rows=c.execute(f"SELECT DISTINCT ON (s.item) s.item,s.version,s.tail,s.until,s.state,s.created_by,to_char(s.created AT TIME ZONE '{zone}','DD/MM/YYYY HH24:MI') em,to_char(s.last_used AT TIME ZONE '{zone}','DD/MM/YYYY HH24:MI') usada,k.master FROM vault_secrets s JOIN vault_keys k ON k.org=s.org AND k.id=s.key WHERE s.scope=%s AND s.item=ANY(%s) ORDER BY s.item,s.version DESC",(scope,list(items))).fetchall()
    now=master() if rows else ''
    return {r['item']:dict(final=r['tail'],versao=r['version'],em=r['em'],por=r['created_by'],ate=r['until'].strftime('%d/%m/%Y'),usada=r['usada'],situacao=situation(r,now)) for r in rows}


def store(c,org,actor,item,value,destination,purpose,until,scope='conexao'):
    """Cifra no serviço de saída e grava uma versão nova. O valor não volta, não é registrado e não fica em mensagem de erro."""
    ready();why=destinos.wrong(destination);require(not why,422,why);require(destination['cabecalho'],422,'Este destino não usa chave')
    require(isinstance(value,str) and re.fullmatch(r'[!-~]{8,4096}',value),422,'A chave precisa ter de 8 a 4096 caracteres, sem espaço nem quebra de linha')
    require(not destinos.pair(destination['cabecalho']) or re.fullmatch('[^:]+:.+',value),422,'Informe as duas partes separadas por dois-pontos, como usuario:senha')
    require(until>=date.today(),422,'A validade já passou');old=row(c,item,scope);version=(old['version'] if old else 0)+1;now=master()
    # A chave de dados vigente é a da mestra em uso; de outra instância, nasce uma nova.
    key=c.execute('SELECT id,wrapped cifra,master mestra FROM vault_keys WHERE master=%s ORDER BY created DESC LIMIT 1',(now,)).fetchone()
    try:r=ask(dict(op='guardar',valor=value,chave=dict(key) if key else None,envelope=dict(org=str(org),escopo=scope,item=item,versao=version,destino=destination)))
    except Refused as e:require(False,409,str(e))
    k=r['chave']
    if not key or key['id']!=k['id']:c.execute('INSERT INTO vault_keys(org,id,wrapped,master,created_by) VALUES(%s,%s,%s,%s,%s)',(org,k['id'],k['cifra'],k['mestra'],actor))
    if old and old['state']=='Ativa':end(c,old,actor,'Trocada')
    c.execute("INSERT INTO vault_secrets(org,id,scope,item,version,key,cipher,tail,destination,purpose,until,state,created_by) VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,'Ativa',%s)",
        (org,uuid4(),scope,item,version,k['id'],r['cifra'],value[-4:] if len(value)>=16 and not destinos.pair(destination['cabecalho']) else '',Jsonb(destination),purpose,until,actor))
    return version
def end(c,r,actor,state):c.execute('UPDATE vault_secrets SET state=%s,cipher=NULL,ended_by=%s,ended=now() WHERE org=%s AND id=%s',(state,actor,r['org'],r['id']))
def revoke(c,item,actor,scope='conexao'):
    r=row(c,item,scope)
    if r and r['state']=='Ativa':end(c,r,actor,'Revogada');return True
    return False


# ---------- Recibo e envio ----------
def signed(kind,**k):
    require(RECEIPT.is_file(),409,absent() or 'O serviço de saída ainda não foi preparado neste ambiente. Suba o ambiente de novo com sh lab32 up.')
    now=time.time();text=canon(dict(k,tipo=kind,id=secrets.token_hex(16),emitido=now,vence=now+LIFE))
    return dict(recibo=text,assinatura=hmac.new(RECEIPT.read_bytes(),text.encode(),'sha256').hexdigest())


def ticket(c,org,envio,content,labels):
    """Só `sec97.egress` chama, depois de permitir a saída. Junta destino, credencial e conteúdo em um recibo de uso único."""
    ready();rotulos={k:str(v) for k,v in labels.items() if v}
    if envio.get('dominios'):return signed('navegar',org=str(org),dominios=envio['dominios'],segundos=envio.get('segundos',60),etiquetas=rotulos)
    d=envio['destino'];why=destinos.wrong(d);require(not why,422,why);require(destinos.fits(d,envio['caminho']),422,'Caminho fora da lista deste destino')
    body=b'' if envio.get('metodo') in ('GET','DELETE') else content if isinstance(content,bytes) else content.encode();cred=key=cipher=None
    if d['cabecalho']:
        r=row(c,envio['item']);now=master();state=situation(r,now);require(state=='Credencial guardada',409,state);require(r['destination']==d,409,AGAIN)
        cred=dict(org=str(r['org']),escopo=r['scope'],item=r['item'],versao=r['version'],destino=d);key=dict(id=r['key'],cifra=r['wrapped'],mestra=r['master']);cipher=r['cipher']
        c.execute('UPDATE vault_secrets SET last_used=now() WHERE org=%s AND id=%s',(r['org'],r['id']))
    return dict(op='enviar',chave=key,cifra=cipher,**signed('enviar',org=str(org),destino=d,caminho=envio['caminho'],metodo=envio.get('metodo','POST'),consulta=envio.get('consulta') or '',cabecalhos=envio.get('cabecalhos') or {},tipo_corpo=envio.get('tipo') or '',
        credencial=cred,hash=hashlib.sha256(body).hexdigest(),tamanho=len(body),segundos=envio.get('segundos',60),etiquetas=rotulos)),body


def send(pair):
    """Entrega o recibo ao serviço de saída. Chame depois de confirmar a transação: a espera pode ser longa."""
    message,body=pair;return ask(message,body,stream=True,wait=WAIT)


def halt(org,scope,target=''):
    """Encerra o que está em curso e diz quantos. Sem serviço no ar não há envio em curso; sem resposta dele, volta None: não confirmado."""
    if ambiente.trial() or not RECEIPT.is_file():return 0
    for _ in range(3):
        try:socket.socket(socket.AF_UNIX).connect(ambiente.SERVICES['saida'][0])
        except (FileNotFoundError,ConnectionRefusedError):return 0
        except OSError:pass
        try:return ask(dict(op='parar',**signed('parar',org=str(org),escopo=scope,alvo=target)),wait=3)['encerrados']
        except Refused:pass
    return None
