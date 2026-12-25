"""PDF próprio, sem dependência: A4, Helvetica, texto quebrado por medida, cabeçalho de tabela repetido e página n de m."""
import zlib
W=[278,278,355,556,556,889,667,191,333,333,389,584,278,333,278,278]+[556]*10+[278,278,584,584,584,556,1015,667,667,722,722,667,611,778,722,278,500,667,556,833,722,778,667,778,722,667,611,722,667,944,667,667,611,278,278,278,469,556,333,556,556,500,556,556,278,556,556,222,222,500,222,833,556,556,556,556,333,500,278,556,500,722,500,500,500,334,260,334,584]
import unicodedata
def clean(t):return str(t).replace('\n',' ').replace('\t',' ').encode('cp1252','replace').decode('cp1252')
def width(t,size,bold=False):
    n=0
    for c in t:b=unicodedata.normalize('NFD',c)[0];n+=W[ord(b)-32] if 32<=ord(b)<127 else 600
    return n*size/1000*(1.09 if bold else 1)
def wrap(t,size,room,bold=False):
    """Quebra por palavra; palavra maior que a coluna quebra por letra. Nada é cortado."""
    out=[''];
    for w in clean(t).split(' '):
        trial=(out[-1]+' '+w).strip()
        if width(trial,size,bold)<=room:out[-1]=trial;continue
        if out[-1]:out.append('')
        for c in w:
            if out[-1] and width(out[-1]+c,size,bold)>room:out.append('')
            out[-1]+=c
    return out
class Doc:
    def __init__(d,title,header='',footer='',logo=True,landscape=False):
        d.w,d.h=(842,595) if landscape else (595,842);d.m=42;d.title,d.header,d.footer,d.logo=clean(title),clean(header),clean(footer),logo;d.pages=[];d.boxes=[];d.new()
    def new(d):
        d.ops=[];d.pages.append(d.ops);y=d.h-d.m;x=d.m
        if d.logo:
            # Marca do laboratório desenhada em vetor.
            d.rect(x,y-14,14,14,(.07,.45,.40));d.rect(x+4,y-10,6,6,(1,1,1));x+=20
        d.text(x,y-11,'ForgeIA Lab' if d.logo else '',9,True);d.right(y-11,wrap(d.header,9,d.w/2-d.m)[0] if d.header else '',9);d.rect(d.m,y-20,d.w-2*d.m,.6,(.7,.75,.8));d.y=y-34
    def rect(d,x,y,w,h,rgb):d.ops.append('%.3f %.3f %.3f rg %.2f %.2f %.2f %.2f re f'%(*rgb,x,y,w,h))
    def text(d,x,y,t,size=9,bold=False,rgb=(.1,.13,.18)):
        t=clean(t)
        if not t:return
        d.boxes.append((len(d.pages),x,y,x+width(t,size,bold),t));e=t.encode('cp1252').replace(b'\\',b'\\\\').replace(b'(',b'\\(').replace(b')',b'\\)').decode('latin-1');d.ops.append('%.3f %.3f %.3f rg BT /F%d %g Tf %.2f %.2f Td (%s) Tj ET'%(*rgb,2 if bold else 1,size,x,y,e))
    def right(d,y,t,size=9,bold=False,edge=None):t=clean(t);d.text((edge or d.w-d.m)-width(t,size,bold),y,t,size,bold)
    def need(d,h):
        if d.y-h<d.m+22:d.new();return True
    def para(d,t,size=9,bold=False,gap=4):
        for l in wrap(t,size,d.w-2*d.m,bold):d.need(size+3);d.y-=size+3;d.text(d.m,d.y,l,size,bold)
        d.y-=gap
    def bars(d,data,unit=''):
        top=max((abs(v) for _,v in data),default=0) or 1;room=d.w-2*d.m;lab=room*.3
        for k,v in data:
            L=wrap(k,8,lab-6);h=max(14,len(L)*10+4);d.need(h);y=d.y
            for i,l in enumerate(L):d.text(d.m,y-9-i*10,l,8)
            d.rect(d.m+lab,y-11,max(.8,(room-lab-70)*abs(v)/top),8,(.22,.53,.90));d.text(d.m+lab+max(.8,(room-lab-70)*abs(v)/top)+5,y-10,num(v),8);d.y-=h
        d.y-=6
    def table(d,cols,rows,total=None):
        size=8;room=d.w-2*d.m;S=[[num(v) for v in r] for r in rows+([total] if total else [])];need=[max([width(clean(c),size,True)]+[width(clean(r[i]),size) for r in S])+8 for i,c in enumerate(cols)];least=[min(n,46) for n in need]
        while sum(need)>room+.01:
            # Reduz as colunas mais largas primeiro; o texto quebra em linhas.
            j=max(range(len(need)),key=lambda i:need[i]-least[i]);cut=min(max(need[j]-least[j],0),max(4,(sum(need)-room)/2))
            if cut<=0:need=[room/len(need)]*len(need);break
            need[j]-=min(cut,sum(need)-room)
        if sum(need)<room:k=room/sum(need);need=[n*min(k,1.6) for n in need]
        right=[all(type(r[i]) in (int,float) or r[i] is None for r in rows) and bool(rows) for i in range(len(cols))]
        def line(vals,bold=False,fill=None):
            L=[wrap(v,size,n-8,bold) for v,n in zip(vals,need)];h=max(map(len,L))*10+5
            if d.need(h) and vals is not head:line(head,True,(.86,.91,.95))
            if fill:d.rect(d.m,d.y-h,sum(need),h,fill)
            x=d.m
            for i,(c,n) in enumerate(zip(L,need)):
                for k,t in enumerate(c):
                    y=d.y-10-k*10;d.right(y,t,size,bold,x+n-4) if right[i] else d.text(x+4,y,t,size,bold)
                x+=n
            d.y-=h;d.rect(d.m,d.y,sum(need),.4,(.8,.84,.88))
        head=[clean(c) for c in cols];d.need(40);line(head,True,(.86,.91,.95))
        for r in S[:len(rows)]:line(r)
        if total:line(S[-1],True,(.93,.95,.97))
        d.y-=10
    def bytes(d):
        n=len(d.pages)
        for i,o in enumerate(d.pages,1):
            d.ops=o;y=d.m-6;t=f'Página {i} de {n}';d.right(y,t,8)
            if d.footer:d.text(d.m,y,wrap(d.footer,8,d.w-2*d.m-90)[0],8)
        out=bytearray(b'%PDF-1.4\n%\xe2\xe3\xcf\xd3\n');at=[];add=lambda b:(at.append(len(out)),out.extend(b'%d 0 obj\n'%len(at)+b+b'\nendobj\n'))
        add(b'<</Type/Catalog/Pages 2 0 R/Lang(pt-BR)>>');add(b'<</Type/Pages/Count %d/Kids[%s]>>'%(n,b' '.join(b'%d 0 R'%(6+2*i) for i in range(n))));add(b'<</Type/Font/Subtype/Type1/BaseFont/Helvetica/Encoding/WinAnsiEncoding>>');add(b'<</Type/Font/Subtype/Type1/BaseFont/Helvetica-Bold/Encoding/WinAnsiEncoding>>');add(b'<</Title(%s)>>'%d.title.encode('cp1252').replace(b'\\',b'').replace(b'(',b'').replace(b')',b''))
        for i,o in enumerate(d.pages):
            s=zlib.compress('\n'.join(o).encode('latin-1'));add(b'<</Type/Page/Parent 2 0 R/MediaBox[0 0 %d %d]/Resources<</Font<</F1 3 0 R/F2 4 0 R>>>>/Contents %d 0 R>>'%(d.w,d.h,7+2*i));add(b'<</Length %d/Filter/FlateDecode>>stream\n'%len(s)+s+b'\nendstream')
        x=len(out);out.extend(b'xref\n0 %d\n0000000000 65535 f \n'%(len(at)+1)+b''.join(b'%010d 00000 n \n'%a for a in at)+b'trailer<</Size %d/Root 1 0 R/Info 5 0 R>>\nstartxref\n%d\n%%%%EOF'%(len(at)+1,x));return bytes(out)
def num(v):
    """Número em português com até duas casas, igual na tela e no PDF."""
    if v is None:return 'sem dado'
    if type(v) is int:return f'{v:,}'.replace(',','.')
    if type(v) is float:return f'{v:,.2f}'.replace(',','_').replace('.',',').replace('_','.')
    return str(v)
