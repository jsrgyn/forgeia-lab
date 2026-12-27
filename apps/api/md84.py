"""Markdown no servidor: texto corrido para o PDF e para o índice de conhecimento.
Quem desenha o Markdown, na tela e no arquivo HTML, é o motor único em apps/web/Markdown.jsx."""
import re

FENCE=re.compile(r'^```([\w+-]{0,20})\s*$')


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


def blocks(md):
    """Divide em blocos: (tipo, dados). Serve ao PDF."""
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
