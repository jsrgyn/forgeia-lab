"""Senha local: regra, resumo com scrypt e conferência. Nada daqui grava em log nem devolve a senha."""
import base64,hashlib,hmac,os,re,unicodedata
from threading import BoundedSemaphore

MIN,MAX=12,128
RULE=f'De {MIN} a {MAX} caracteres. Espaços e acentos valem. Não é preciso usar símbolo. Uma frase curta funciona bem. Não use senha comum, nem seu nome, login ou e-mail.'
# Cada cálculo ocupa 32 MB. Dois por vez cabem no limite de memória do contêiner.
N,R,P=2**15,8,3
_turn=BoundedSemaphore(2)
COMMON='''senha password passw0rd pass admin administrador administrator root usuario user login acesso qwerty qwertyuiop qwertyuiopas asdfgh asdfghjkl
zxcvbn zxcvbnm abc abcd abcdef abcdefgh abcdefghijkl welcome bemvindo letmein iloveyou teamo euteamo changeme mudar mudarsenha trocar trocarsenha minhasenha
novasenha senhanova senhasenha passwordpassword brasil deusefiel flamengo corinthians palmeiras saopaulo dragon monkey football princess sunshine
master shadow superman batman teste test testes forgeia laboratorio senhaforte senhasegura correcthorsebatterystaple'''.split()


def _plain(text):
    return ''.join(ch for ch in unicodedata.normalize('NFKD',text).casefold() if ch.isalnum())


def _core(text):return re.sub(r'^\d+|\d+$','',_plain(text))


def refuse(password,login='',email='',name=''):
    """Motivo da recusa em linguagem comum, ou vazio."""
    if not isinstance(password,str):return 'Informe a senha'
    if '\x00' in password:return 'A senha tem um caractere que não é aceito'
    size=len(unicodedata.normalize('NFKC',password))
    if size<MIN:return f'Use ao menos {MIN} caracteres. Faltam {MIN-size}'
    if size>MAX:return f'Use no máximo {MAX} caracteres'
    plain,core=_plain(password),_core(password)
    if len(set(password))<5:return 'Repete poucos caracteres. Use uma frase mais variada'
    steps={ord(b)-ord(a) for a,b in zip(plain,plain[1:])}
    if len(steps)==1:return 'É uma sequência fácil de adivinhar'
    digits='01234567890'*13
    if plain.isdigit() and (plain in digits or plain in digits[::-1]):return 'É uma sequência fácil de adivinhar'
    if core in COMMON or plain in COMMON or not core and len(set(plain))<7 or any(core==w*k for w in COMMON for k in (2,3,4)):
        return 'É uma senha comum e fácil de adivinhar'
    for label,value in (('login',login),('e-mail',email),('e-mail',(email or '').split('@')[0]),('nome',name)):
        own=_core(value or '')
        if own and own==core or value and _plain(value)==plain:return f'Não use seu {label} como senha'
    return ''


def _compute(password,salt,n,r,p):
    with _turn:
        return hashlib.scrypt(unicodedata.normalize('NFKC',password).encode(),salt=salt,n=n,r=r,p=p,maxmem=128*n*r*2,dklen=32)


def make(password):
    salt=os.urandom(16)
    return '$'.join(['scrypt',str(N),str(R),str(P),base64.b64encode(salt).decode(),base64.b64encode(_compute(password,salt,N,R,P)).decode()])


_NOBODY=f'scrypt${N}${R}${P}$'+base64.b64encode(b'\0'*16).decode()+'$'+base64.b64encode(b'\0'*32).decode()


def verify(password,secret):
    """Sem conta, calcula do mesmo jeito: a resposta demora igual."""
    if not isinstance(password,str) or not password or len(password)>4*MAX:password=''
    _,n,r,p,salt,expected=(secret or _NOBODY).split('$')
    same=hmac.compare_digest(_compute(password,base64.b64decode(salt),int(n),int(r),int(p)),base64.b64decode(expected))
    return same and bool(secret)


def outdated(secret):return secret.split('$')[1:4]!=[str(N),str(R),str(P)]
