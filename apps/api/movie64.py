"""Montagem de cartões e narração tonal sintética. Executar apenas na ponte isolada."""
from base64 import b64encode, b64decode
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import math,struct,subprocess,textwrap,wave
import imageio_ffmpeg
from PIL import Image,ImageDraw,ImageFont,ImageOps
from art63 import compose

PROFILES={'9:16':(270,480),'1:1':(360,360),'16:9':(480,270)}


def captions(lines,seconds,vtt=False):
    def stamp(t):
        return f'00:00:{t:02d}'+('.000' if vtt else ',000')
    return ('WEBVTT\n\n' if vtt else '')+''.join(
        f'{i+1}\n{stamp(i*seconds)} --> {stamp((i+1)*seconds)}\n{line}\n\n' for i,line in enumerate(lines))


def card(line,index,profile):
    w,h=PROFILES[profile]
    spec=dict(size='Feed quadrado',palette=['oceano','solar','floresta'][index%3],clear=False,brand='',brief=line,variation=index)
    raw=b64decode(compose(spec,'PNG')['content'])
    image=ImageOps.fit(Image.open(BytesIO(raw)).convert('RGB'),(w,h))
    draw=ImageDraw.Draw(image)
    font=ImageFont.load_default(size=17)
    draw.rectangle((0,0,100,34),fill='#101927')
    draw.text((10,7),f'IA  /  {index+1:02d}',font=font,fill='white')
    lines=textwrap.wrap(line, max(12,int((w-40)/11)))
    y=h-20-23*len(lines)
    draw.rectangle((0,y-10,w,h),fill='#101927')
    for i,part in enumerate(lines):
        draw.text((15,y+i*23),part,font=font,fill='white')
    return image


def soundtrack(path,lines,seconds):
    with wave.open(str(path),'wb') as stream:
        stream.setparams((1,2,8000,0,'NONE','NONE'))
        for index,line in enumerate(lines):
            samples=bytearray()
            for n in range(8000*seconds):
                t=n/8000
                freq=320+ord(line[int(t*len(line)/seconds)])%24*10
                syllable=math.sin(math.pi*(t*4%1))**2
                voice=2700*syllable*math.sin(2*math.pi*freq*t)
                track=800*math.sin(2*math.pi*[110,147,165][index%3]*t)
                samples.extend(struct.pack('<h',int(voice+track)))
            stream.writeframes(samples)


def render(job):
    lines,seconds,profile=job['scenes'],job['seconds'],job['profile']
    w,h=PROFILES[profile]
    exe=imageio_ffmpeg.get_ffmpeg_exe()
    with TemporaryDirectory() as folder:
        root=Path(folder)
        for i,line in enumerate(lines):
            card(line,i,profile).save(root/f'{i}.png')
        if job.get('audio'):
            import sound65, hashlib
            wav=b64decode(sound65.render(job['audio'])['content'])
            if hashlib.sha256(wav).hexdigest()!=job['audio_hash']:
                raise ValueError('Narração divergente')
            (root/'track.wav').write_bytes(wav)
        else:
            soundtrack(root/'track.wav',lines,seconds)
        target=root/'video.mp4'
        subprocess.run([exe,'-loglevel','error','-framerate',f'1/{seconds}','-i',str(root/'%d.png'),
            '-i',str(root/'track.wav'),'-vf','fps=12,format=yuv420p','-c:v','libx264','-threads','1',
            '-af','apad','-c:a','aac','-b:a','48k','-t',str(len(lines)*seconds),'-movflags','+faststart',str(target)],
            check=True,timeout=20,capture_output=True)
        raw=target.read_bytes()
        probe=subprocess.run([exe,'-i',str(target),'-map','0:v','-map','0:a','-f','null','-'],capture_output=True,
                             check=True,timeout=15).stderr.decode()
        if f'{w}x{h}' not in probe or f'Duration: 00:00:{len(lines)*seconds:02d}.' not in probe:
            raise ValueError('Formato ou duração divergente')
        return dict(content=b64encode(raw).decode(),thumbnail=b64encode((root/'0.png').read_bytes()).decode(),
            srt=captions(lines,seconds),vtt=captions(lines,seconds,True),width=w,height=h,
            checks={'legendas':True,'faixa de áudio':True,'contraste':'branco em #101927','voz':job.get('audio_hash','simulação tonal sem fala')},
            ffmpeg=imageio_ffmpeg.get_ffmpeg_version())
