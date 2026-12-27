"""Pacotes npm do verificador de React e React Native, travados em pacotes136.lock: grupo, caminho, endereço e SHA-512.
Uso: python3 pacotes136.py baixar PASTA (com rede, só do registro do npm) · python3 pacotes136.py montar PASTA DESTINO (sem rede, na imagem)
Nenhum script de instalação roda: os pacotes são só abertos no lugar que o arquivo de travas diz."""
import base64,hashlib,re,sys,tarfile,urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT=Path(__file__).parent
def travas():
    out=[]
    for l in (ROOT/'pacotes136.lock').read_text().splitlines():
        grupo,caminho,url,trava=l.split()
        if grupo not in ('web','movel') or not re.fullmatch(r'node_modules/[\w@./-]+',caminho) or '..' in caminho or not url.startswith('https://registry.npmjs.org/') or not trava.startswith('sha512-'):sys.exit('linha fora do formato: '+l)
        out.append((grupo,caminho,url,trava))
    return out
def nome(trava):return base64.b64decode(trava[7:]).hex()[:40]+'.tgz'
def confere(dados,trava):return base64.b64encode(hashlib.sha512(dados).digest()).decode()==trava[7:]
def baixar(pasta):
    pasta.mkdir(parents=True,exist_ok=True);quero={nome(t):(u,t) for _,_,u,t in travas()}
    def um(item):
        n,(url,trava)=item;f=pasta/n
        if f.exists() and confere(f.read_bytes(),trava):return 0
        for vez in range(3):
            try:
                with urllib.request.urlopen(url,timeout=60) as r:dados=r.read()
                break
            except OSError:
                if vez==2:raise
        if not confere(dados,trava):sys.exit('hash diferente: '+url)
        f.write_bytes(dados);return 1
    with ThreadPoolExecutor(8) as p:novos=sum(p.map(um,quero.items()))
    for f in pasta.glob('*.tgz'):
        if f.name not in quero:f.unlink()
    print(f'{len(quero)} pacotes conferidos por SHA-512, {novos} baixados agora')
def montar(pasta,destino):
    for grupo,caminho,url,trava in travas():
        f=pasta/nome(trava)
        if not confere(f.read_bytes(),trava):sys.exit('hash diferente: '+url)
        alvo=destino/grupo/caminho;alvo.mkdir(parents=True,exist_ok=True)
        with tarfile.open(f) as t:
            partes=[]
            for m in t.getmembers():
                if not (m.isfile() or m.isdir()) or '/' not in m.name:continue
                m.name=m.name.split('/',1)[1]
                if m.name:partes.append(m)
            t.extractall(alvo,partes,filter='data')
if __name__=='__main__':
    if sys.argv[1:2]==['baixar']:baixar(Path(sys.argv[2]))
    elif sys.argv[1:2]==['montar']:montar(Path(sys.argv[2]),Path(sys.argv[3]))
    else:sys.exit(__doc__)
