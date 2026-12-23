"""Composição geométrica local sem interpretar marcação do usuário."""
from PIL import Image,ImageDraw,ImageFont
from base64 import b64encode
from io import BytesIO
from hashlib import sha256
from html import escape
from datetime import datetime, timezone

SIZES={'Feed quadrado':(1080,1080),'Story vertical':(1080,1920),'Post horizontal':(1200,630)}
FORMATS=('PNG','JPEG','WEBP','SVG','PDF')
PALETTES={'oceano':('#102445','#46D6CB','#FDA45C'),'solar':('#491537','#FF954A','#FFDA67'),
          'floresta':('#103C36','#B8DF69','#F39E7F')}


def compose(spec,fmt):
    w,h=SIZES[spec['size']]
    bg,one,two=PALETTES[spec['palette']]
    img=Image.new('RGBA',(w,h),(0,0,0,0) if spec['clear'] else bg)
    draw=ImageDraw.Draw(img)
    svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">']
    if not spec['clear']:
        svg.append(f'<rect width="{w}" height="{h}" fill="{bg}"/>')
    seed=sha256((spec['brief']+str(spec['variation'])).encode()).digest()
    def circle(x,y,r,color):
        draw.ellipse((x-r,y-r,x+r,y+r),fill=color)
        svg.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>')
    for i in range(15):
        circle(int(w*(.12+.78*seed[2*i]/255)),int(h*(.24+.57*seed[2*i+1]/255)),min(w,h)//(5+i),[one,two,bg][i%3])
    if spec['brand']:
        word=spec['brand']
        draw.rounded_rectangle((50,46,490,130),radius=42,fill='#FFFFFF')
        draw.text((88,66),word,font=ImageFont.load_default(size=42),fill=bg)
        svg.append(f'<rect x="50" y="46" width="440" height="84" rx="42" fill="#FFFFFF"/><text x="88" y="106" font-size="42" fill="{bg}">{escape(word)}</text>')
    if fmt=='SVG':
        raw=(''.join(svg)+'</svg>').encode()
    else:
        out=BytesIO()
        if fmt in ('JPEG','PDF'):
            flat=Image.new('RGB',img.size,'white')
            flat.paste(img,mask=img.getchannel('A'))
            img=flat
        opts={'creationDate':datetime(2000,1,1,tzinfo=timezone.utc).timetuple(),
              'modDate':datetime(2000,1,1,tzinfo=timezone.utc).timetuple()} if fmt=='PDF' else {}
        img.save(out,format=fmt,**opts)
        raw=out.getvalue()
    return dict(content=b64encode(raw).decode(),width=w,height=h)
