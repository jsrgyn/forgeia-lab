"""Etapa 84 · renderização Markdown segura no servidor (exportação HTML higienizada e texto para PDF).
Todo texto é escapado antes de qualquer marcação; só geramos um conjunto fechado de tags. HTML embutido aparece como texto,
links externos não viram âncoras, imagens só vêm de anexos PNG do próprio documento e Mermaid é limitado a fluxogramas
desenhados aqui em SVG (nenhum script, nenhum recurso remoto)."""
import base64,re
from html import escape

FENCE=re.compile(r'^```([\w+-]{0,20})\s*$')
EDGE=re.compile(r'^\s*([A-Za-z][\w-]{0,30})(?:\[([^\]\n]{1,60})\])?\s*--[->]\s*(?:\|([^|\n]{1,40})\|\s*)?([A-Za-z][\w-]{0,30})(?:\[([^\]\n]{1,60})\])?\s*;?\s*$')
CSP="default-src 'none'; img-src data:; style-src 'unsafe-inline'"


def front_matter(text):
    """Front matter YAML tratado como dado: só pares chave: valor de uma linha; nada é avaliado."""
    if not text.startswith('---\n'):return {},text
    end=text.find('\n---',4)
    if end<0:return {},text
    meta={}
    for line in text[4:end].splitlines():
        m=re.match(r'^([\w -]{1,40}):\s*(.{0,200})$',line)
        if m:meta[m.group(1).strip()]=m.group(2).strip().strip('"\'')
    return meta,text[end+4:].lstrip('\n')


def anchor(text):
    s=re.sub(r'[^\w\s-]','',text.lower(),flags=re.UNICODE).strip()
    return re.sub(r'[\s]+','-',s)[:60] or 'secao'


def mermaid(src):
    """Subconjunto seguro: graph/flowchart TD|LR com arestas A[Texto] --> B[Texto]. Outro conteúdo: não renderizado."""
    lines=[x for x in src.strip().splitlines() if x.strip()]
    if not lines or not re.match(r'^\s*(graph|flowchart)\s+(TD|TB|LR)\s*$',lines[0]):return None
    horizontal='LR' in lines[0]
    labels,edges=dict(),[]
    for line in lines[1:]:
        m=EDGE.match(line)
        if not m:return None
        a,la,lab,b,lb=m.groups()
        labels.setdefault(a,la or a);labels.setdefault(b,lb or b)
        if la:labels[a]=la
        if lb:labels[b]=lb
        edges.append((a,b,lab or ''))
    if not edges or len(labels)>24:return None
    rank={k:0 for k in labels}
    for _ in range(len(labels)):
        for a,b,_l in edges:
            if rank[b]<=rank[a] and rank[a]<len(labels):rank[b]=rank[a]+1
    lanes={}
    pos={}
    for k in labels:
        n=lanes.get(rank[k],0);lanes[rank[k]]=n+1
        pos[k]=(rank[k],n)
    W,H=150,44
    def xy(k):
        r,n=pos[k]
        return (20+r*(W+50),20+n*(H+30)) if horizontal else (20+n*(W+30),20+r*(H+50))
    out=[]
    for a,b,lab in edges:
        (x1,y1),(x2,y2)=xy(a),xy(b)
        sx,sy=(x1+W,y1+H/2) if horizontal else (x1+W/2,y1+H)
        ex,ey=(x2,y2+H/2) if horizontal else (x2+W/2,y2)
        out.append(f'<line x1="{sx}" y1="{sy}" x2="{ex}" y2="{ey}" stroke="#333" marker-end="url(#seta)"/>')
        if lab:out.append(f'<text x="{(sx+ex)/2}" y="{(sy+ey)/2-4}" font-size="11">{escape(lab)}</text>')
    for k,label in labels.items():
        x,y=xy(k)
        out.append(f'<rect x="{x}" y="{y}" width="{W}" height="{H}" rx="6" fill="#fff" stroke="#333"/>'
                   f'<text x="{x+W/2}" y="{y+H/2+4}" text-anchor="middle" font-size="12">{escape(label[:22])}</text>')
    w=max(xy(k)[0] for k in labels)+W+20
    h=max(xy(k)[1] for k in labels)+H+20
    return (f'<svg role="img" aria-label="Diagrama de fluxo" xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            '<defs><marker id="seta" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#333"/></marker></defs>'
            +''.join(out)+'</svg>')


def inline(text,files):
    s=escape(text,quote=True)
    codes=[]
    def keep(m):
        codes.append('<code>'+m.group(1)+'</code>');return f'\x00{len(codes)-1}\x00'
    s=re.sub(r'`([^`]+)`',keep,s)
    def image(m):
        alt,src=m.group(1),m.group(2)
        name=src[7:] if src.startswith('anexos/') else None
        if name and name in files and name.lower().endswith('.png'):
            return f'<img alt="{alt}" src="data:image/png;base64,{files[name]}">'
        return f'[imagem bloqueada: {alt}]'
    s=re.sub(r'!\[([^\]]*)\]\(([^)\s]*)\)',image,s)
    def link(m):
        label,href=m.group(1),m.group(2)
        internal=re.fullmatch(r'([a-z][a-z0-9-]{1,39})\.md(#[\w-]+)?',href)
        if internal:return f'<a href="{internal.group(1)}.html{internal.group(2) or ""}">{label}</a>'
        if re.fullmatch(r'#[\w-]+',href):return f'<a href="{href}">{label}</a>'
        if href.startswith('anexos/'):return f'{label} (anexo {href[7:]})'
        return f'{label} ({href}, externo não seguido)'
    s=re.sub(r'\[([^\]]+)\]\(([^)\s]*)\)',link,s)
    s=re.sub(r'\*\*([^*]+)\*\*',r'<strong>\1</strong>',s)
    s=re.sub(r'(?<![*\w])\*([^*\s][^*]*)\*(?!\*)',r'<em>\1</em>',s)
    s=re.sub(r'~~([^~]+)~~',r'<del>\1</del>',s)
    return re.sub('\x00(\\d+)\x00',lambda m:codes[int(m.group(1))],s)


def blocks(md):
    """Divide em blocos: (tipo, dados). Compartilhado por HTML, PDF e seções."""
    lines=md.replace('\r\n','\n').split('\n')
    i,out=0,[]
    while i<len(lines):
        line=lines[i]
        f=FENCE.match(line)
        if f:
            j=i+1
            while j<len(lines) and not lines[j].startswith('```'):j+=1
            out.append(('code',(f.group(1).lower(),'\n'.join(lines[i+1:j]))));i=j+1;continue
        h=re.match(r'^(#{1,6})\s+(.+)$',line)
        if h:out.append(('h',(len(h.group(1)),h.group(2).strip())));i+=1;continue
        if re.match(r'^\s*(-{3,}|\*{3,})\s*$',line):out.append(('hr',None));i+=1;continue
        if line.startswith('|') and i+1<len(lines) and re.match(r'^\|?\s*:?-{2,}',lines[i+1]):
            rows=[]
            j=i
            while j<len(lines) and lines[j].startswith('|'):
                if j!=i+1:rows.append([x.strip() for x in lines[j].strip().strip('|').split('|')])
                j+=1
            out.append(('table',rows));i=j;continue
        if line.startswith('>'):
            j=i
            while j<len(lines) and lines[j].startswith('>'):j+=1
            out.append(('quote',' '.join(x[1:].strip() for x in lines[i:j])));i=j;continue
        if re.match(r'^\s*([-*+]|\d+\.)\s+',line):
            items=[]
            ordered=bool(re.match(r'^\s*\d+\.',line))
            while i<len(lines) and re.match(r'^\s*([-*+]|\d+\.)\s+',lines[i]):
                t=re.sub(r'^\s*([-*+]|\d+\.)\s+','',lines[i])
                task=re.match(r'^\[([ xX])\]\s+(.*)$',t)
                items.append((None if not task else task.group(1)!=' ',task.group(2) if task else t))
                i+=1
            out.append(('list',(ordered,items)));continue
        if not line.strip():i+=1;continue
        j=i
        while j<len(lines) and lines[j].strip() and not re.match(r'^(#{1,6}\s|```|>|\||\s*([-*+]|\d+\.)\s)',lines[j]):j+=1
        out.append(('p',' '.join(lines[i:max(j,i+1)])));i=max(j,i+1)
    return out


def html(title,md,files):
    meta,body=front_matter(md)
    parts=[]
    toc=[]
    for kind,data in blocks(body):
        if kind=='h':
            n,t=data
            toc.append((n,t))
            parts.append(f'<h{n} id="{anchor(t)}">{inline(t,files)}</h{n}>')
        elif kind=='code':
            lang,src=data
            svg=mermaid(src) if lang=='mermaid' else None
            if svg:parts.append(f'<figure>{svg}</figure>')
            elif lang=='mermaid':parts.append(f'<p>Diagrama não renderizado (fora do subconjunto seguro).</p><pre><code>{escape(src)}</code></pre>')
            else:parts.append(f'<pre><code class="language-{escape(lang or "texto")}">{escape(src)}</code></pre>')
        elif kind=='hr':parts.append('<hr>')
        elif kind=='table':
            head,*rows=data
            parts.append('<table><thead><tr>'+''.join(f'<th>{inline(x,files)}</th>' for x in head)+'</tr></thead><tbody>'+
                ''.join('<tr>'+''.join(f'<td>{inline(x,files)}</td>' for x in r)+'</tr>' for r in rows)+'</tbody></table>')
        elif kind=='quote':parts.append(f'<blockquote>{inline(data,files)}</blockquote>')
        elif kind=='list':
            ordered,items=data
            tag='ol' if ordered else 'ul'
            parts.append(f'<{tag}>'+''.join('<li>'+('' if done is None else f'<input type="checkbox" disabled{" checked" if done else ""}> ')+inline(t,files)+'</li>' for done,t in items)+f'</{tag}>')
        else:parts.append(f'<p>{inline(data,files)}</p>')
    fm=''.join(f'<tr><th>{escape(k)}</th><td>{escape(v)}</td></tr>' for k,v in meta.items())
    nav=''.join(f'<li style="margin-left:{(n-1)*12}px"><a href="#{anchor(t)}">{escape(t)}</a></li>' for n,t in toc)
    return ('<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8">'
            f'<meta http-equiv="Content-Security-Policy" content="{CSP}"><title>{escape(title)}</title>'
            '<style>body{font:16px/1.6 system-ui,sans-serif;max-width:860px;margin:auto;padding:16px;color:#111}'
            'table{border-collapse:collapse}td,th{border:1px solid #999;padding:4px 8px}pre{background:#f3f3f3;padding:8px;overflow:auto}'
            'blockquote{border-left:4px solid #999;margin:0;padding-left:12px}</style></head><body>'
            +(f'<table aria-label="Metadados">{fm}</table>' if fm else '')+(f'<nav aria-label="Índice"><ul>{nav}</ul></nav>' if nav else '')
            +''.join(parts)+'</body></html>')


def plain(md):
    """Linhas de texto (sem marcação) para o PDF gerado no serviço isolado."""
    meta,body=front_matter(md)
    out=[f'{k}: {v}' for k,v in meta.items()]
    strip=lambda t:re.sub(r'[*_`~]|!?\[([^\]]*)\]\([^)]*\)',lambda m:m.group(1) or '',t)
    for kind,data in blocks(body):
        if kind=='h':out.append(strip(data[1]))
        elif kind=='code':out+= [('[diagrama] ' if data[0]=='mermaid' else '')+x for x in data[1].splitlines() if x.strip()]
        elif kind=='table':out+=[' | '.join(strip(c) for c in r) for r in data]
        elif kind=='list':out+=[('[x] ' if d else '[ ] ' if d is False else '• ')+strip(t) for d,t in data[1]]
        elif kind in ('p','quote'):out.append(strip(data))
    return [x[:600] for x in out if x.strip()][:80]


def text_for_index(slug,revision,md):
    """Texto indexado: fonte e versão no cabeçalho; front matter vira dado, não instrução."""
    meta,body=front_matter(md)
    head=f'Fonte: {slug}.md v{revision}'+''.join(f'\n{k}: {v}' for k,v in meta.items())
    return head+'\n\n'+body
