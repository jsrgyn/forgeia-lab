"""Serviço de montagem: abre, confere e junta arquivos de mídia num contêiner sem rede, sem banco e sem segredo. O arquivo que veio de fora só é decodificado aqui.
Um pedido por conexão: uma linha JSON com `op` e `tamanhos`, seguida dos arquivos. A resposta tem a mesma forma."""
import io,json,math,re,socket,socketserver,struct,subprocess,sys,tempfile,textwrap,threading,wave
from pathlib import Path

PATH='/montagem/service.sock'
LINE=100_000;TUDO=60_000_000;SAIDA=20_000_000
MEDIDAS={'16:9':(1280,720),'9:16':(720,1280),'1:1':(720,720)}
SELO='Gerado por IA'
FORMATOS={'imagem':('PNG','JPG','WEBP'),'áudio':('WAV','MP3','OGG'),'vídeo':('MP4','WEBM')}
MAXIMO=dict(segundos=180,cenas=8)
FONTE=Path('/usr/share/fonts/dejavu69/DejaVuSans-Bold.ttf')


class Recusa(Exception):
    """Frase pronta para a pessoa. Nunca traz o texto do programa que falhou."""


# ---------- Cliente, dentro da API e do worker ----------
def pede(op,arquivos=(),espera=170,**k):
    """(informações, arquivos). Levanta Recusa com a frase da tela."""
    import ambiente
    path,why,fix=ambiente.SERVICES['montagem'];s=socket.socket(socket.AF_UNIX);s.settimeout(espera)
    try:
        with s:
            s.connect(path);s.sendall(json.dumps(dict(k,op=op,tamanhos=[len(a) for a in arquivos])).encode()+b'\n')
            for a in arquivos:s.sendall(a)
            with s.makefile('rb') as f:
                r=json.loads(f.readline(LINE) or 'null')
                if not r:raise OSError
                out=[f.read(n) for n in r.pop('tamanhos',[])]
                if not r.pop('ok'):raise Recusa(r['motivo'])
                return r,out
    except (OSError,ValueError):raise Recusa(why+' '+fix) from None


# ---------- Leitura ----------
def programa():
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()
def roda(args,prazo=120):
    """FFmpeg sem rede e sem abrir outro arquivo além dos citados."""
    p=subprocess.run([programa(),'-hide_banner','-nostdin','-y','-protocol_whitelist','file,pipe','-threads','2',*args],capture_output=True,timeout=prazo);return p.returncode,p.stderr.decode('utf8','replace')
def formato(raw):
    h=raw[:16]
    return 'PNG' if h[:8]==b'\x89PNG\r\n\x1a\n' else 'JPG' if h[:3]==b'\xff\xd8\xff' else {b'WEBP':'WEBP',b'WAVE':'WAV'}.get(raw[8:12]) if h[:4]==b'RIFF' else 'MP4' if h[4:8]==b'ftyp' else 'WEBM' if h[:4]==b'\x1a\x45\xdf\xa3' else 'OGG' if h[:4]==b'OggS' else 'MP3' if h[:3]==b'ID3' or len(raw)>1 and h[0]==0xff and raw[1]&0xe6==0xe2 else ''
def confere(raw,tipo,pasta):
    """Abre o arquivo inteiro. Formato certo com conteúdo quebrado também é recusado."""
    fmt=formato(raw);nome=next((t for t,L in FORMATOS.items() if fmt in L),'')
    if not fmt:raise Recusa('O arquivo não abre: o conteúdo não é de imagem, áudio nem vídeo.')
    if nome!=tipo:raise Recusa(f'O arquivo veio com o tipo trocado: era para ser {tipo} e é {nome}.')
    if tipo=='imagem':
        from PIL import Image
        Image.MAX_IMAGE_PIXELS=40_000_000
        try:
            with Image.open(io.BytesIO(raw)) as i:i.load();w,h=i.size
        except Exception:raise Recusa('A imagem está corrompida e não abre inteira.') from None
        return dict(formato=fmt,largura=w,altura=h,segundos=0)
    p=pasta/('entrada.'+fmt.lower());p.write_bytes(raw);code,err=roda(['-v','info','-xerror','-err_detect','explode','-i',str(p),'-map','0:v:0' if tipo=='vídeo' else '0:a:0','-f','null','-'])
    if code:raise Recusa(('O vídeo' if tipo=='vídeo' else 'O áudio')+' está corrompido e não abre inteiro.')
    # O tempo é o que foi decodificado, e não o que o cabeçalho diz.
    T=re.findall(r'time=(\d+):(\d\d):(\d\d(?:\.\d+)?)',err);s=round(sum(float(v)*m for v,m in zip(T[-1],(3600,60,1))),2) if T else 0;size=re.search(r'Video:.*?\b(\d{2,5})x(\d{2,5})\b',err)
    # Cortado no meio, o cabeçalho promete mais do que há para tocar.
    D=re.search(r'Duration: (\d+):(\d\d):(\d\d(?:\.\d+)?)',err);dito=sum(float(v)*m for v,m in zip(D.groups(),(3600,60,1))) if D else 0
    if s<dito-max(1,dito*.05):raise Recusa(('O vídeo' if tipo=='vídeo' else 'O áudio')+' está corrompido e não abre inteiro.')
    if s<=0:raise Recusa('O arquivo não tem nenhum segundo para tocar.')
    return dict(formato=fmt,largura=int(size[1]) if tipo=='vídeo' and size else 0,altura=int(size[2]) if tipo=='vídeo' and size else 0,segundos=s)


# ---------- Desenho ----------
def letra(n):
    from PIL import ImageFont
    return ImageFont.truetype(str(FONTE),n)
def cobre(w,h,selo,legenda=''):
    """Camada por cima da cena: selo no alto e legenda embaixo, branco sobre fundo escuro."""
    from PIL import Image,ImageDraw
    i=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(i);f=letra(22);b=d.textbbox((0,0),selo,font=f);d.rounded_rectangle((20,20,20+b[2]+28,62),10,fill=(16,25,39,235));d.text((34,28),selo,font=f,fill='white')
    if legenda:
        f=letra(28);L=textwrap.wrap(legenda,int((w-80)/16.5))[:4];y=h-34-38*len(L);d.rectangle((0,y-14,w,h),fill=(16,25,39,225))
        for n,t in enumerate(L):d.text(((w-d.textlength(t,font=f))/2,y+38*n),t,font=f,fill='white')
    return i
def ajusta(raw,w,h):
    from PIL import Image,ImageOps
    with Image.open(io.BytesIO(raw)) as i:return ImageOps.fit(ImageOps.exif_transpose(i).convert('RGB'),(w,h))
def png(i):
    b=io.BytesIO();i.save(b,'PNG');return b.getvalue()
def hora(s):return f'{int(s//3600):02d}:{int(s%3600//60):02d}:{s%60:06.3f}'
def vtt(falas,tempos):
    out='WEBVTT\n\n';t=0
    for n,(f,s) in enumerate(zip(falas,tempos),1):out+=f"{n}\n{hora(t)} --> {hora(t+s)}\n{' '.join(f.split()).replace('-->','→')}\n\n";t+=s
    return out


# ---------- Gerador de ensaio, só para o Simulador ----------
def ensaio(m,F,pasta):
    """Peça sintética. O selo diz que é simulada: ninguém a confunde com a de um provedor."""
    import base64
    from PIL import Image
    from art63 import PALETTES,compose
    faz=m['faz'];w,h=MEDIDAS.get(m.get('proporcao') or '16:9');seed=sum(m.get('texto','').encode())+m.get('ordem',0)
    if faz in ('imagem','edicao','video'):
        base=ajusta(F[0],w,h) if F else ajusta(base64.b64decode(compose(dict(size='Feed quadrado',palette=list(PALETTES)[seed%3],clear=False,brand='',brief=m['texto'],variation=seed%50),'PNG')['content']),w,h)
        if faz=='edicao':base=Image.blend(base,Image.new('RGB',(w,h),'#FDA45C'),.25)
        base=base.convert('RGBA');base.alpha_composite(cobre(w,h,'IA simulada'));raw=png(base.convert('RGB'))
        if faz!='video':return {},[raw]
        (pasta/'q.png').write_bytes(raw);out=pasta/'v.mp4';code,_=roda(['-v','error','-loop','1','-framerate','12','-i',str(pasta/'q.png'),'-t',str(m['segundos']),'-vf',f"zoompan=z='1+0.0008*on':d=1:s={w}x{h}:fps=12,format=yuv420p",'-c:v','libx264','-preset','ultrafast','-movflags','+faststart',str(out)])
        if code:raise Recusa('O gerador de ensaio falhou.')
        return {},[out.read_bytes()]
    import sound65
    if faz=='fala':
        pcm=sound65.synthesize(m['texto'][:1200]);b=io.BytesIO()
        with wave.open(b,'wb') as o:o.setparams((1,2,sound65.RATE,0,'NONE','NONE'));o.writeframes(pcm.tobytes())
        return {},[b.getvalue()]
    try:
        from array import array
        with wave.open(io.BytesIO(F[0])) as i:text=sound65.transcribe(array('h',i.readframes(i.getnframes()))) if i.getparams()[:3]==(1,2,sound65.RATE) else ''
    except (wave.Error,EOFError):text=''
    return dict(texto=text if text and text.isprintable() else 'Transcrição de ensaio: o Simulador não entende fala.'),[]


# ---------- Montagem ----------
def monta(m,F,pasta):
    """Cenas em ordem, narração por último na lista. O tempo de cada cena segue o tamanho da fala dela."""
    falas,(w,h),raws,voz=m['falas'],MEDIDAS[m['proporcao']],F[:-1],F[-1]
    if not 1<=len(raws)==len(falas)<=MAXIMO['cenas']:raise Recusa('A montagem precisa de uma imagem ou um vídeo por cena.')
    som=confere(voz,'áudio',pasta);total=som['segundos']+.6
    if total>MAXIMO['segundos']:raise Recusa(f"A narração passa de {MAXIMO['segundos']//60} minutos.")
    peso=[max(12,len(f)) for f in falas];tempos=[round(total*p/sum(peso),2) for p in peso];tempos[-1]=round(total-sum(tempos[:-1]),2);(pasta/'voz').write_bytes(voz);lista=''
    for n,(raw,fala,s) in enumerate(zip(raws,falas,tempos)):
        tipo=next((t for t,L in FORMATOS.items() if formato(raw) in L),'');confere(raw,tipo if tipo in ('imagem','vídeo') else 'imagem',pasta);png_=pasta/'camada.png';cobre(w,h,m['selo'],fala).save(png_)
        if tipo=='imagem':(pasta/'cena').write_bytes(png(ajusta(raw,w,h)));fonte=['-f','image2','-loop','1','-framerate','24','-i',str(pasta/'cena')]
        else:(pasta/'cena').write_bytes(raw);fonte=['-i',str(pasta/'cena')]
        # Vídeo mais curto que a cena segura o último quadro.
        code,_=roda(['-v','error',*fonte,'-i',str(png_),'-filter_complex',f'[0:v]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},fps=24,tpad=stop_mode=clone:stop_duration={math.ceil(s)}[a];[a][1:v]overlay=0:0,format=yuv420p[v]','-map','[v]','-t',str(s),'-c:v','libx264','-preset','veryfast','-crf','25','-video_track_timescale','12288',str(pasta/f'{n}.mp4')])
        if code:raise Recusa(f'A cena {n+1} não pôde ser montada.')
        lista+=f"file '{n}.mp4'\n"
    (pasta/'lista').write_text(lista);out=pasta/'final.mp4'
    code,_=roda(['-v','error','-f','concat','-safe','1','-i',str(pasta/'lista'),'-i',str(pasta/'voz'),'-map','0:v','-map','1:a:0','-c:v','copy','-af','apad','-c:a','aac','-b:a','128k','-ar','44100','-t',str(total),'-metadata','title='+m['titulo'][:120],'-metadata','comment='+m['origem'][:400],'-movflags','+faststart',str(out)])
    if code:raise Recusa('As cenas não puderam ser juntadas.')
    raw=out.read_bytes()
    if len(raw)>SAIDA:raise Recusa('O vídeo final passou de 20 MB. Use menos cenas ou textos menores.')
    info=confere(raw,'vídeo',pasta);assert (info['largura'],info['altura'])==(w,h) and abs(info['segundos']-total)<1.5
    return dict(info,vtt=vtt(falas,tempos),provas={'Selo de IA em todas as cenas':True,'Legenda em todas as cenas':all(f.strip() for f in falas),'Narração inteira':info['segundos']>=som['segundos']-.2,'Origem gravada no arquivo':m['origem'][:40] in roda(['-i',str(out)])[1]}),[raw]


def faz(m,F):
    with tempfile.TemporaryDirectory() as d:
        d=Path(d)
        if m['op']=='conferir':return confere(F[0],m['tipo'],d),[]
        if m['op']=='ensaio':return ensaio(m,F,d)
        if m['op']=='montar':return monta(m,F,d)
    raise Recusa('Pedido desconhecido.')


class Handler(socketserver.StreamRequestHandler):
    def handle(s):
        s.connection.settimeout(30);out=[]
        try:
            m=json.loads(s.rfile.readline(LINE) or 'null')
            if not m:return
            if m['op']=='estado':r=dict(ok=True)
            else:
                sizes=m['tamanhos']
                if any(type(n) is not int or n<1 for n in sizes) or sum(sizes)>TUDO:raise Recusa('Arquivos demais para uma montagem.')
                # Um trabalho por vez: a memória é medida para um.
                with VEZ:F=[s.rfile.read(n) for n in sizes];info,out=faz(m,F);r=dict(info,ok=True)
        except Recusa as e:r,out=dict(ok=False,motivo=str(e)),[]
        except subprocess.TimeoutExpired:r,out=dict(ok=False,motivo='O arquivo levou tempo demais para abrir.'),[]
        except OSError:return
        except Exception as e:print(json.dumps(dict(falha=type(e).__name__)),flush=True);r,out=dict(ok=False,motivo='O arquivo não pôde ser aberto.'),[]
        try:
            s.wfile.write(json.dumps(dict(r,tamanhos=[len(o) for o in out])).encode()+b'\n')
            for o in out:s.wfile.write(o)
        except OSError:pass
VEZ=threading.Lock()
class Server(socketserver.ThreadingUnixStreamServer):daemon_threads=True


if __name__=='__main__':
    Path(PATH).unlink(missing_ok=True)
    with Server(PATH,Handler) as s:print('no ar',flush=True);s.serve_forever()
