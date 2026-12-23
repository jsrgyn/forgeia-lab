"""Código tonal de ensaio. Não reconhece nem imita fala humana."""
from array import array
from base64 import b64encode
from hashlib import sha256
from io import BytesIO
import math,subprocess,wave
import imageio_ffmpeg

RATE=8000
FRAME=240
FREQ=[400+100*i for i in range(16)]
BASIS=[[math.sin(2*math.pi*f*i/RATE) for i in range(FRAME)] for f in FREQ]


def synthesize(text):
    voice=array('h')
    for char in text.encode():
        for n in [char>>4,char&15]:
            voice.extend(int(2300*v) for v in BASIS[n])
    return voice


def transcribe(pcm):
    out=[]
    for start in range(0,len(pcm)-FRAME+1,FRAME):
        frame=pcm[start:start+FRAME]
        strengths=[abs(sum(x*y for x,y in zip(frame,base))) for base in BASIS]
        out.append(max(range(16),key=strengths.__getitem__))
    return bytes(16*a+b for a,b in zip(out[::2],out[1::2])).decode(errors='replace')


def error_rate(source,result):
    a,b=source.split(),result.split()
    row=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        new=[i]
        for j,y in enumerate(b,1):
            new.append(min(row[j]+1,new[-1]+1,row[j-1]+(x!=y)))
        row=new
    return row[-1]/max(len(a),1)


def render(config):
    source=config['text']
    voice=synthesize(source)
    start,end=config['start'],config['end']
    exe=imageio_ffmpeg.get_ffmpeg_exe()
    # Corte alinhado aos símbolos. A trilha e o efeito ocupam frequências abaixo do alfabeto tonal.
    cmd=[exe,'-loglevel','error','-f','s16le','-ar','8000','-ac','1','-i','pipe:0',
         '-f','lavfi','-i','sine=frequency=100:sample_rate=8000',
         '-f','lavfi','-i','sine=frequency=200:sample_rate=8000:duration=0.09',
         '-filter_complex',f'[0]atrim=start_sample={start*480}:end_sample={end*480},asetpts=PTS-STARTPTS[v];'
           '[1]volume=0.08[bg];[2]volume=0.12[fx];[v][bg][fx]amix=inputs=3:duration=first:normalize=0',
         '-ac','1','-ar','8000','-f','s16le','pipe:1']
    mixed=subprocess.run(cmd,input=voice.tobytes(),check=True,capture_output=True,timeout=8).stdout
    peak=max(map(abs,array('h',mixed)))
    scale=20000/peak
    normalized=subprocess.run([exe,'-loglevel','error','-f','s16le','-ar','8000','-ac','1','-i','pipe:0',
        '-af',f'volume={scale}','-f','s16le','pipe:1'],input=mixed,capture_output=True,check=True,timeout=8).stdout
    pcm=array('h',normalized)
    result=transcribe(pcm)
    expected=source.encode()[start:end].decode()
    buf=BytesIO()
    with wave.open(buf,'wb') as out:
        out.setparams((1,2,RATE,0,'NONE','NONE'))
        out.writeframes(normalized)
    return dict(content=b64encode(buf.getvalue()).decode(),ffmpeg=imageio_ffmpeg.get_ffmpeg_version(),
                checks=dict(before=peak,after=max(map(abs,pcm)),transcript=result,wer=error_rate(expected,result),
                            seconds=len(pcm)/RATE,samples=len(pcm),mix='trilha 100 Hz e efeito 200 Hz'))
