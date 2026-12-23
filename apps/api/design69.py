"""Etapa 69 · Kit de Design (persona Lia, designer de produto; não confundir com a pessoa fictícia Lia da Autoria).

Comportamentos de referência, reimplementados sem copiar conteúdo: frontend-design, web-artifacts-builder, canvas-design,
algorithmic-art e theme-factory do repositório anthropics/skills (licença por skill) e ui-ux-pro-max (MIT) apenas como
formato de catálogo. Tudo é local e determinístico: HTML único com política de conteúdo que bloqueia rede, pôster PNG e
PDF pelo Pillow com fontes DejaVu (Bitstream Vera, alterações em domínio público), arte por semente em SVG e Canvas com o
mesmo gerador (mulberry32) em Python e JavaScript, temas com contraste WCAG 2.2 aferido sem arredondar. O navegador é o
Chromium isolado do tools67. Canva fica como adaptador desativado (contrato local), sem rede.
"""
import base64,hashlib,io,json,re,time,uuid
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from types import SimpleNamespace
from catalog import require
import access,design49,devkit68,gateway61,image63,kits57,skills68,tech67,video64
from skills68 import handler

AREA='Kit de Design'
KIT='Design · Lia'
REVIEW_KIT='Revisão de design'
AGENT,REVIEWER='Lia agente','Mila agente'
FIX=Path(__file__).with_name('kit69')
CATALOG=json.loads((FIX/'temas.json').read_text())
GUIDE=json.loads((FIX/'guia.json').read_text())
THEMES={t['id']:t for t in CATALOG['temas']}
FONTS=CATALOG['fontes']
FONT_DIR=Path('/usr/share/fonts/dejavu69')
FONT_FILES={('DejaVu Sans',False):'DejaVuSans.ttf',('DejaVu Sans',True):'DejaVuSans-Bold.ttf',
            ('DejaVu Serif',False):'DejaVuSerif.ttf',('DejaVu Serif',True):'DejaVuSerif-Bold.ttf'}
COLORS=('fundo','superficie','texto','suave','destaque','botao','texto_botao','foco','aviso','borda')
# Pares aferidos (WCAG 2.2): texto 1.4.3 (4,5:1); componentes, bordas e foco 1.4.11 (3:1).
PAIRS=[('texto','fundo',4.5,'1.4.3'),('texto','superficie',4.5,'1.4.3'),('suave','fundo',4.5,'1.4.3'),('suave','superficie',4.5,'1.4.3'),
       ('destaque','fundo',4.5,'1.4.3'),('destaque','superficie',4.5,'1.4.3'),('aviso','fundo',4.5,'1.4.3'),('aviso','superficie',4.5,'1.4.3'),
       ('texto_botao','botao',4.5,'1.4.3'),('foco','fundo',3,'1.4.11'),('foco','superficie',3,'1.4.11'),('borda','fundo',3,'1.4.11'),
       ('borda','superficie',3,'1.4.11')]
LABEL='Gerado por IA (simulação local) · revisão humana obrigatória antes de uso externo'
STAGES=['Briefing','Gerada','Revisada','Aprovada','Devolvida']
BRIEFING=dict(titulo='Mutirão de cuidado da Clínica Aurora',objetivo='Organizar o mutirão de saúde fictício do bairro',
              publico='Equipe de cuidado e voluntários',tom=['acolhedor','saúde','cuidado'],
              entregas=['Confirmar voluntários','Separar materiais de triagem','Montar cartaz da recepção'],semente=6907)
CANVA=dict(adapter='Canva Connect API',level='Contrato local',enabled=False,source='https://www.canva.dev/docs/connect/',
           status='Integração externa não verificada e desativada: exige integração registrada, OAuth 2 com PKCE e autorização em docs/decisoes.md')


# --- Contraste, temas e guia ----------------------------------------------------------------------

def ratio(a,b):
    """Razão de contraste WCAG sem arredondamento (o arredondamento só aparece na exibição)."""
    x,y=sorted((design49.luminance(a),design49.luminance(b)),reverse=True)
    return (x+0.05)/(y+0.05)


def audit_theme(t):
    cores=t.get('cores') or {}
    require(all(isinstance(cores.get(k),str) and re.fullmatch('#[0-9a-fA-F]{6}',cores[k]) for k in COLORS),422,'Tema com cor inválida')
    pares=[dict(frente=a,fundo=b,minimo=m,criterio=c,razao=round(ratio(cores[a],cores[b]),2),ok=ratio(cores[a],cores[b])>=m) for a,b,m,c in PAIRS]
    tipo=t.get('tipografia') or {}
    fontes=[dict(uso=k,familia=tipo.get(k),licenca=FONTS.get(tipo.get(k),{}).get('licenca'),livre=FONTS.get(tipo.get(k),{}).get('livre') is True)
            for k in ('titulo','corpo','mono')]
    worst=min(pares,key=lambda p:p['razao']/p['minimo'])
    return dict(id=t.get('id'),nome=t.get('nome'),modo=t.get('modo'),aprovado=all(p['ok'] for p in pares) and all(f['livre'] for f in fontes),
                menor_razao=worst['razao'],minimo_critico=worst['minimo'],par_critico=f"{worst['frente']}/{worst['fundo']}",pares=pares,fontes=fontes)


def theme(tid):
    t=THEMES.get(tid)
    require(t,404,'Tema inexistente')
    return t


def stack(family):
    return f"'{family}', {FONTS[family]['generica']}"


def tokens(t):
    """Tokens no formato DTCG aceito pela etapa 49 (cores, alvo de toque e famílias tipográficas)."""
    c,tp=t['cores'],t['tipografia']
    col=lambda v:{'$type':'color','$value':v}
    return {'color':{'text':col(c['texto']),'background':col(c['fundo']),'surface':col(c['superficie']),'accent':col(c['destaque']),
                     'focus':col(c['foco']),'muted':col(c['suave']),'border':col(c['borda'])},
            'size':{'target':{'$type':'dimension','$value':'44px'},'base':{'$type':'dimension','$value':f"{tp['base_px']}px"}},
            'font':{'heading':{'$type':'fontFamily','$value':tp['titulo']},'body':{'$type':'fontFamily','$value':tp['corpo']}}}


def portal_css(t):
    """Folha aplicada ao portal. Só cores hexadecimais e famílias do catálogo, validadas antes."""
    c,tp=t['cores'],t['tipografia']
    body,head=stack(tp['corpo']),stack(tp['titulo'])
    return (f":root{{color-scheme:{'light' if t['modo']=='claro' else 'dark'};--ink:{c['texto']};--accent:{c['destaque']};--surface:{c['superficie']};--focus:{c['foco']};--line:{c['borda']}}}"
            f"body{{background:{c['fundo']};color:{c['texto']};font-family:{body}}}"
            f"h1,h2,h3,h4,strong{{font-family:{head}}}"
            f"article,.decision,details,.compare>div,.jobs,.job,.board>div,.cards button,.ticket{{background:{c['superficie']};color:{c['texto']};border-color:{c['borda']}}}"
            f"span,footer,small,.catalog p,.ticket span,.queue li{{color:{c['suave']}}}"
            f"label,b,a,.compare strong,.cards strong,.ok{{color:{c['destaque']}}}"
            f"button,small{{background:{c['botao']};color:{c['texto_botao']};border-color:{c['borda']}}}"
            f"button:hover{{background:{c['botao']};color:{c['texto_botao']};border-color:{c['destaque']}}}"
            f"button[aria-pressed=true],form button,.ticket[aria-pressed=true]{{background:{c['destaque']};color:{c['fundo']};border-color:{c['destaque']}}}"
            f"select,input,textarea{{background:{c['fundo']};color:{c['texto']};border-color:{c['borda']}}}"
            f"em,.notice,[role=status],[role=alert],.ticket .notice,.catalog .notice{{color:{c['aviso']}}}"
            f":focus-visible{{outline-color:{c['foco']}}}")


@handler('fabrica_de_temas','Design','Theme-factory: temas de cor e tipografia com contraste WCAG 2.2 aferido e fontes livres')
def fabrica_de_temas(inp,p):
    if inp.get('tema'):
        a=audit_theme(inp['tema'])
        return dict(total=1,aprovados=int(a['aprovado']),temas=[{k:a[k] for k in ('id','nome','aprovado','menor_razao','par_critico')}],
                    falhas=[x for x in a['pares'] if not x['ok']]+[f for f in a['fontes'] if not f['livre']])
    audits=[audit_theme(t) for t in CATALOG['temas']]
    ok=sum(a['aprovado'] for a in audits)
    return dict(total=len(audits),aprovados=ok,suficiente=ok>=p.get('min_temas',10),pares_por_tema=len(PAIRS),
                temas=[{k:a[k] for k in ('id','nome','modo','aprovado','menor_razao','minimo_critico','par_critico')} for a in audits],
                fontes={k:v['licenca'] for k,v in FONTS.items()})


@handler('guia_de_estilos','Design','Guia de estilos UI/UX: catálogo próprio documentado com contagem verificada')
def guia_de_estilos(inp,p):
    entries=GUIDE['entradas']
    q=devkit68.words(inp.get('consulta',''))
    cat=inp.get('categoria')
    found=[e for e in entries if (not cat or e['categoria']==cat) and
           (not q or q&devkit68.words(' '.join(str(e[k]) for k in ('nome','quando_usar','evitar','verificacao'))))]
    ids=[e['id'] for e in entries]
    per={}
    for e in entries:per[e['categoria']]=per.get(e['categoria'],0)+1
    return dict(contagem=len(entries),declarada=GUIDE['contagem_declarada'],confere=len(entries)==GUIDE['contagem_declarada']==len(set(ids)),
                categorias=per,encontradas=len(found),entradas=[f"{e['id']} {e['nome']}" for e in found[:p.get('limite',8)]],versao=GUIDE['versao'])


@handler('direcao_visual','Design','Frontend-design: direção visual distintiva a partir do briefing, com justificativa verificável')
def direcao_visual(inp,p):
    text=' '.join([str(inp.get(k,'')) for k in ('titulo','objetivo','publico')]+[str(x) for x in inp.get('tom') or []])
    require(text.strip(),422,'Briefing vazio')
    w=devkit68.words(text)
    options=[e for e in GUIDE['entradas'] if e['categoria']=='Direção visual']
    scored=[(len(w&set(e['termos'])),-i,e) for i,e in enumerate(options)]
    score,_,best=max(scored,key=lambda x:x[:2])
    if not score:best=next(e for e in options if e['id']==p.get('padrao','DV-02'))
    t=theme(best['tema'])
    a=audit_theme(t)
    require(a['aprovado'],409,'Tema da direção reprovado no contraste')
    hits=sorted(w&set(best['termos']))
    return dict(direcao=dict(id=best['id'],nome=best['nome']),tema=t['id'],termos=hits,
                justificativa=[f"Briefing cita {', '.join(hits)}: corresponde a {best['nome']} ({best['quando_usar'].lower()})" if hits else
                               f"Nenhum termo do catálogo no briefing; direção padrão {best['nome']}",
                               f"Tema {t['nome']}: par mais próximo do mínimo {a['par_critico']} com {a['menor_razao']}:1 (mínimo {a['minimo_critico']}:1)",
                               f"Tipografia {t['tipografia']['titulo']} e {t['tipografia']['corpo']}, licença livre",
                               f"Regra {best['verificacao']}"],
                evitar=best['evitar'],regras=['LY-01','CR-01','CR-02','AC-01','FM-01'],tokens=tokens(t))


# --- HTML autocontido -----------------------------------------------------------------------------

URL_ATTRS={'src','href','action','formaction','poster','srcset','data','xlink:href','background','cite','ping','manifest'}
EMBEDS={'iframe','object','embed','base','frame','link','portal','applet'}
NETWORK=r'\b(?:fetch|XMLHttpRequest|WebSocket|EventSource|sendBeacon|importScripts|RTCPeerConnection|Worker)\b'
CSS_REMOTE=r'url\(\s*["\']?\s*(?!data:|#)[^)\s]|@import'


class Scan(HTMLParser):
    """Lê a marcação como dado: texto escapado não vira elemento nem referência."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags,self.blocks,self.cur=[],[],None
    def handle_starttag(self,tag,attrs):
        self.tags.append((tag,dict(attrs)))
        self.cur=(tag,dict(attrs).get('type') or '')
    def handle_startendtag(self,tag,attrs):
        self.tags.append((tag,dict(attrs)))
    def handle_endtag(self,tag):
        self.cur=None
    def handle_data(self,data):
        if self.cur and self.cur[0] in ('style','script'):self.blocks.append((self.cur[0],self.cur[1],data))


def audit_html(html):
    s=Scan()
    s.feed(html)
    s.close()
    found=[]
    for tag,attrs in s.tags:
        if tag in EMBEDS:found.append(dict(regra='conteúdo ou folha externa',trecho='<'+tag))
        if tag=='script' and 'src' in attrs:found.append(dict(regra='script externo',trecho=str(attrs['src'])[:80]))
        for k,v in attrs.items():
            v=str(v or '')
            if k in URL_ATTRS and re.match(r'\s*(//|(?!data:)[a-z][a-z0-9+.-]*:)',v,re.I):found.append(dict(regra='recurso remoto',trecho=f'{k}={v[:80]}'))
            if k=='style' and re.search(CSS_REMOTE,v,re.I):found.append(dict(regra='recurso remoto em CSS',trecho=v[:80]))
            if k.startswith('on'):found.append(dict(regra='manipulador inline',trecho=k))
    for kind,typ,data in s.blocks:
        if kind=='style':found+=[dict(regra='recurso remoto em CSS',trecho=m.group(0)[:80]) for m in re.finditer(CSS_REMOTE,data,re.I)]
        if kind=='script' and typ!='application/json' and re.search(NETWORK,data):found.append(dict(regra='API de rede',trecho=re.search(NETWORK,data).group(0)))
    csp=next((a.get('content') for t,a in s.tags if t=='meta' and str(a.get('http-equiv','')).lower()=='content-security-policy'),None)
    return dict(autocontido=not found,achados=found,bytes=len(html.encode()),politica=csp,
                bloqueia_rede=bool(csp and "default-src 'none'" in csp and not re.search(r'(connect|img|font|media|frame)-src[^;]*(https?:|\*)',csp)))


@handler('app_autocontido','Design','Web-artifacts-builder: app completo em um único HTML, sem recurso remoto nem publicação')
def app_autocontido(inp,p):
    t=theme(inp.get('tema',p.get('tema','menta')))
    c,tp=t['cores'],t['tipografia']
    titulo=str(inp.get('titulo','')).strip()[:80]
    require(titulo,422,'Título obrigatório')
    entregas=[str(x).strip()[:80] for x in inp.get('entregas') or [] if str(x).strip()][:p.get('max_itens',12)]
    initial=json.dumps(entregas,ensure_ascii=False).replace('<','\\u003c').replace('/','\\u002f')
    css=(f"*{{box-sizing:border-box}}body{{margin:0;background:{c['fundo']};color:{c['texto']};font:{tp['base_px']}px/1.5 {stack(tp['corpo'])}}}"
         f"main{{max-width:40rem;margin:0 auto;padding:1.25rem}}h1{{font-family:{stack(tp['titulo'])};font-size:{round(tp['base_px']*tp['escala']**2)}px;line-height:1.2;margin:0 0 .5rem}}"
         f"p{{color:{c['suave']}}}form{{display:flex;flex-wrap:wrap;gap:.5rem;align-items:end;background:{c['superficie']};padding:1rem;border-radius:.75rem;border:1px solid {c['borda']}}}"
         f"label{{display:block;flex:1 1 12rem;color:{c['destaque']};font-weight:700}}input[type=text]{{display:block;width:100%;min-height:44px;margin-top:.25rem;padding:.5rem;font:inherit;background:{c['fundo']};color:{c['texto']};border:1px solid {c['borda']};border-radius:.5rem}}"
         f"button{{min-height:44px;padding:.5rem 1rem;font:inherit;font-weight:700;background:{c['botao']};color:{c['texto_botao']};border:1px solid {c['borda']};border-radius:.5rem;cursor:pointer}}"
         f":focus-visible{{outline:3px solid {c['foco']};outline-offset:2px}}ul{{list-style:none;padding:0}}li{{display:flex;gap:.5rem;align-items:center;min-height:44px;border-bottom:1px solid {c['borda']}}}"
         f"li input{{width:24px;height:24px}}#estado{{color:{c['aviso']};font-weight:700}}footer{{margin-top:1.5rem;font-size:.85em;color:{c['suave']}}}"
         "@media (prefers-reduced-motion:reduce){*{transition:none!important}}")
    js=("const lista=document.getElementById('lista'),campo=document.getElementById('nova'),estado=document.getElementById('estado');"
        "function contar(){const n=lista.children.length;estado.textContent=n+(n===1?' tarefa na lista':' tarefas na lista')}"
        "function adicionar(texto){const li=document.createElement('li'),c=document.createElement('input'),l=document.createElement('label');"
        "c.type='checkbox';c.id='t'+lista.children.length;l.htmlFor=c.id;l.textContent=texto;li.append(c,l);lista.append(li);contar()}"
        "document.getElementById('form').addEventListener('submit',e=>{e.preventDefault();const v=campo.value.trim();"
        "if(!v){estado.textContent='Informe a tarefa antes de adicionar';campo.focus();return}adicionar(v);campo.value='';campo.focus()});"
        "JSON.parse(document.getElementById('dados').textContent).forEach(adicionar);")
    html=('<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">'
          '<meta name="viewport" content="width=device-width,initial-scale=1">'
          """<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; img-src data:">"""
          f'<meta name="generator" content="ForgeIA Kit de Design 69 · tema {t["id"]}"><title>{escape(titulo)}</title><style>{css}</style></head>'
          f'<body><main><h1>{escape(titulo)}</h1><p>{escape(str(inp.get("objetivo",""))[:200])}</p>'
          '<form id="form"><label for="nova">Nova tarefa<input id="nova" type="text" autocomplete="off"></label><button type="submit">Adicionar</button></form>'
          '<p id="estado" role="status"></p><ul id="lista" aria-label="Tarefas"></ul>'
          f'<script type="application/json" id="dados">{initial}</script>'
          f'<footer>{escape(LABEL)} · tema {escape(t["nome"])}</footer></main><script>{js}</script></body></html>')
    a=audit_html(html)
    return dict(html=html,sha256=hashlib.sha256(html.encode()).hexdigest(),bytes=a['bytes'],itens=len(entregas),tema=t['id'],
                auditoria={k:a[k] for k in ('autocontido','achados','bloqueia_rede')},css=css)


# --- Arte por código --------------------------------------------------------------------------------

def mulberry32(seed):
    a=seed&0xffffffff
    def nxt():
        nonlocal a
        a=(a+0x6D2B79F5)&0xffffffff
        t=((a^(a>>15))*(1|a))&0xffffffff
        t=((t+(((t^(t>>7))*(61|t))&0xffffffff))&0xffffffff)^t
        return ((t^(t>>14))&0xffffffff)/4294967296
    return nxt


def fnv1a(text):
    h=0x811c9dc5
    for b in text.encode():
        h=((h^b)*0x01000193)&0xffffffff
    return f'{h:08x}'


def geometry(seed,n,w,h):
    r=mulberry32(seed)
    shapes=[]
    for _ in range(n):
        kind='c' if r()<0.6 else 'r'
        x,y=int(r()*w),int(r()*h)
        s=8+int(r()*(w//6))
        color=int(r()*4)
        alpha=35+int(r()*55)
        angle=int(r()*90)
        shapes.append((kind,x,y,s,color,alpha,angle))
    return shapes


def geometry_text(shapes):
    return ''.join(f'{k},{x},{y},{s},{c},{o},{g};' for k,x,y,s,c,o,g in shapes)


def palette(t):
    c=t['cores']
    return [c['destaque'],c['foco'],c['aviso'],c['suave']]


CANVAS_JS=("function m(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}"
           "const P=JSON.parse(document.getElementById('p').textContent),r=m(P.seed),cv=document.getElementById('cv'),x=cv.getContext('2d');"
           "x.fillStyle=P.bg;x.fillRect(0,0,P.w,P.h);let g='';"
           "for(let i=0;i<P.n;i++){const k=r()<0.6?'c':'r',px=Math.floor(r()*P.w),py=Math.floor(r()*P.h),s=8+Math.floor(r()*Math.floor(P.w/6)),"
           "c=Math.floor(r()*4),o=35+Math.floor(r()*55),a=Math.floor(r()*90);g+=k+','+px+','+py+','+s+','+c+','+o+','+a+';';"
           "x.globalAlpha=o/100;x.fillStyle=P.pal[c];if(k==='c'){x.beginPath();x.arc(px,py,s,0,Math.PI*2);x.fill()}"
           "else{x.save();x.translate(px,py);x.rotate(a*Math.PI/180);x.fillRect(-s/2,-s/2,s,s);x.restore()}}"
           "x.globalAlpha=1;let h=0x811c9dc5;for(let i=0;i<g.length;i++){h^=g.charCodeAt(i);h=Math.imul(h,16777619)>>>0}"
           "document.getElementById('h').textContent='Geometria fnv1a-'+h.toString(16).padStart(8,'0');")


@handler('arte_generativa','Design','Algorithmic-art: arte por código com semente reproduzível em SVG e Canvas')
def arte_generativa(inp,p):
    seed=inp.get('semente')
    require(type(seed) is int and 0<=seed<2**32,422,'Semente inteira de 0 a 2³²−1')
    n=min(int(inp.get('formas',p.get('formas',48))),120)
    w=h=int(p.get('lado',360))
    t=theme(inp.get('tema',p.get('tema','menta')))
    shapes=geometry(seed,n,w,h)
    pal=palette(t)
    body=[]
    for k,x,y,s,c,o,g in shapes:
        if k=='c':body.append(f'<circle cx="{x}" cy="{y}" r="{s}" fill="{pal[c]}" opacity="{o/100:.2f}"/>')
        else:body.append(f'<rect x="{x-s/2:g}" y="{y-s/2:g}" width="{s}" height="{s}" fill="{pal[c]}" opacity="{o/100:.2f}" transform="rotate({g} {x} {y})"/>')
    svg=(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Arte generativa semente {seed}">'
         f'<title>Arte generativa · semente {seed}</title><desc>{escape(LABEL)}</desc><rect width="{w}" height="{h}" fill="{t["cores"]["fundo"]}"/>'
         +''.join(body)+'</svg>')
    params=json.dumps(dict(seed=seed,n=n,w=w,h=h,bg=t['cores']['fundo'],pal=pal)).replace('<','\\u003c')
    canvas=('<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">'
            """<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'">"""
            f'<title>Canvas semente {seed}</title><style>body{{margin:0;background:{t["cores"]["fundo"]};color:{t["cores"]["texto"]};font:16px {stack("DejaVu Sans")}}}'
            f'canvas{{display:block}}p{{margin:8px}}</style></head><body><canvas id="cv" width="{w}" height="{h}" aria-label="Arte generativa semente {seed}"></canvas>'
            f'<p id="h"></p><script type="application/json" id="p">{params}</script><script>{CANVAS_JS}</script></body></html>')
    geo=geometry_text(shapes)
    return dict(semente=seed,formas=n,lado=w,tema=t['id'],svg=svg,sha256=hashlib.sha256(svg.encode()).hexdigest(),
                geometria_fnv1a=fnv1a(geo),canvas_html=canvas,auditoria_canvas=audit_html(canvas)['autocontido'])


# --- Pôster PNG e PDF ---------------------------------------------------------------------------------

def font(family,bold,size):
    from PIL import ImageFont
    name=FONT_FILES.get((family,bold)) or FONT_FILES[('DejaVu Sans',bold)]
    path=FONT_DIR/name
    require(path.exists(),503,'Fonte DejaVu ausente na imagem (rode sh prepare69 e reconstrua)')
    return ImageFont.truetype(str(path),size)


def wrap(draw,text,f,width):
    lines,cur=[],''
    for word in text.split():
        nxt=(cur+' '+word).strip()
        if draw.textlength(nxt,font=f)<=width or not cur:cur=nxt
        else:lines.append(cur);cur=word
    return lines+([cur] if cur else [])


def render_poster(inp,p):
    from PIL import Image,ImageDraw
    from datetime import datetime,timezone
    t=theme(inp.get('tema','menta'))
    c,tp=t['cores'],t['tipografia']
    W,H=int(p.get('largura',1240)),int(p.get('altura',1754))
    seed=inp.get('semente')
    require(type(seed) is int and 0<=seed<2**32,422,'Semente inteira de 0 a 2³²−1')
    img=Image.new('RGB',(W,H),c['fundo'])
    art=Image.new('RGBA',(W,W),c['fundo'])
    k=W/360
    pal=palette(t)
    for kind,x,y,s,ci,o,g in geometry(seed,48,360,360):
        layer=Image.new('RGBA',(W,W),(0,0,0,0))
        d=ImageDraw.Draw(layer)
        rgb=tuple(int(pal[ci][i:i+2],16) for i in (1,3,5))+(round(255*o/100),)
        if kind=='c':d.ellipse(((x-s)*k,(y-s)*k,(x+s)*k,(y+s)*k),fill=rgb)
        else:d.regular_polygon(((x*k,y*k),s*k/2**0.5),4,rotation=45-g,fill=rgb)
        art=Image.alpha_composite(art,layer)
    img.paste(art.convert('RGB'),(0,0))
    piece=inp.get('ilustracao_png')
    if piece:
        ill=Image.open(io.BytesIO(base64.b64decode(piece))).convert('RGB')
        ill.thumbnail((W//3,W//3))
        frame=ImageDraw.Draw(img)
        frame.rectangle((W-ill.width-60,36,W-36,ill.height+60),fill=c['superficie'],outline=c['borda'],width=4)
        img.paste(ill,(W-ill.width-48,48))
    d=ImageDraw.Draw(img)
    d.rectangle((0,W,W,H),fill=c['superficie'])
    d.rectangle((0,W,W,W+12),fill=c['destaque'])
    big,mid,small=font(tp['titulo'],True,round(W*0.07)),font(tp['corpo'],False,round(W*0.034)),font(tp['corpo'],False,round(W*0.019))
    y=W+60
    for line in wrap(d,str(inp.get('titulo',''))[:90],big,W-120)[:3]:
        d.text((60,y),line,font=big,fill=c['texto']);y+=round(big.size*1.18)
    y+=20
    for line in wrap(d,str(inp.get('subtitulo',''))[:160],mid,W-120)[:3]:
        d.text((60,y),line,font=mid,fill=c['suave']);y+=round(mid.size*1.4)
    foot=wrap(d,f"{LABEL} · semente {seed} · tema {t['nome']}",small,W-120)
    for i,line in enumerate(foot):
        d.text((60,H-60-(len(foot)-i)*round(small.size*1.4)),line,font=small,fill=c['suave'])
    png=io.BytesIO()
    img.save(png,format='PNG',optimize=False)
    stamp=datetime(2000,1,1,tzinfo=timezone.utc).timetuple()
    pdf=io.BytesIO()
    img.save(pdf,format='PDF',resolution=p.get('ppp',150),quality=95,title=str(inp.get('titulo',''))[:90],author='',creator='ForgeIA 69',
             producer='Pillow',creationDate=stamp,modDate=stamp)
    return png.getvalue(),pdf.getvalue(),t


def verify_png(raw):
    from PIL import Image
    require(raw[:8]==b'\x89PNG\r\n\x1a\n',422,'Assinatura PNG ausente')
    im=Image.open(io.BytesIO(raw))
    im.verify()
    return dict(valido=True,largura=im.width,altura=im.height,modo=im.mode)


def verify_pdf(raw,png=None):
    """Estrutura conferida: cabeçalho, xref apontando para cada objeto, uma página A4 e imagem igual ao PNG."""
    from PIL import Image,ImageChops,ImageStat
    out=dict(valido=False)
    if not raw.startswith(b'%PDF-1.') or not raw.rstrip().endswith(b'%%EOF'):return out
    m=re.findall(rb'startxref\s+(\d+)',raw)
    if not m or not raw[int(m[-1]):].startswith(b'xref'):return out
    table=raw[int(m[-1]):]
    first,count=map(int,re.match(rb'xref\s+(\d+)\s+(\d+)',table).groups())
    rows=re.findall(rb'(\d{10}) (\d{5}) ([nf])',table)[:count]
    objs=0
    for i,(off,_,used) in enumerate(rows):
        if used==b'n':
            if not raw[int(off):].startswith(b'%d 0 obj'%(first+i)):return out
            objs+=1
    pages=len(re.findall(rb'/Type\s*/Page\b(?!s)',raw))
    box=re.search(rb'/MediaBox\s*\[\s*([\d. ]+)\]',raw)
    img=re.search(rb'/Subtype\s*/Image.*?/Width\s+(\d+).*?/Height\s+(\d+).*?/Filter\s*/(\w+).*?/Length\s+(\d+).*?stream\r?\n',raw,re.S)
    out.update(objetos=objs,paginas=pages,mediabox=[float(x) for x in box.group(1).split()] if box else None)
    if img:
        n=int(img.group(4))
        data=raw[img.end():img.end()+n]
        out.update(imagem=[int(img.group(1)),int(img.group(2))],filtro=img.group(3).decode())
        if png is not None and img.group(3)==b'DCTDecode':
            a=Image.open(io.BytesIO(data)).convert('RGB')
            b=Image.open(io.BytesIO(png)).convert('RGB')
            out['diferenca_media']=round(sum(ImageStat.Stat(ImageChops.difference(a,b)).mean)/3,3) if a.size==b.size else None
    out['valido']=pages==1 and bool(img) and objs>=4 and bool(box)
    return out


@handler('poster','Design','Canvas-design: pôster A4 em PNG e PDF com fontes livres e arte da semente')
def poster(inp,p):
    png,pdf,t=render_poster(inp,p)
    vp,vd=verify_png(png),verify_pdf(pdf,png)
    out=dict(tema=t['id'],largura=vp['largura'],altura=vp['altura'],png_sha256=hashlib.sha256(png).hexdigest(),pdf_sha256=hashlib.sha256(pdf).hexdigest(),
             png_bytes=len(png),pdf_bytes=len(pdf),pdf=vd,fontes=sorted({t['tipografia']['titulo'],t['tipografia']['corpo']}),
             fontes_usadas=sorted({FONT_FILES.get((t['tipografia']['titulo'],True),'DejaVuSans-Bold.ttf'),FONT_FILES.get((t['tipografia']['corpo'],False),'DejaVuSans.ttf')}))
    if p.get('arquivos'):out.update(png=base64.b64encode(png).decode(),pdf_base64=base64.b64encode(pdf).decode())
    return out


@handler('revisao_design','Design','Revisão de design por outra persona: contraste, SVG, recursos remotos, semente e formatos')
def revisao_design(inp,p):
    e=inp.get('evidencias') or {}
    checks=[('contraste',e.get('contraste_minimo',0)>=p.get('contraste',4.5),'Contraste de texto abaixo de 4,5:1'),
            ('sem recurso remoto',e.get('remotos')==0,'Recurso remoto no app'),
            ('SVG sanitizado',e.get('svg_removidos')==0,'Sanitizador da 49 removeu conteúdo'),
            ('semente reproduzível',e.get('semente_igual') is True and e.get('semente_diferente_difere') is True,'Arte não reproduzível pela semente'),
            ('Canvas igual ao SVG',e.get('canvas_confere') is True,'Canvas diverge da geometria do SVG'),
            ('PNG e PDF válidos',e.get('png_valido') is True and e.get('pdf_valido') is True,'Pôster inválido'),
            ('rótulo de IA',e.get('rotulo_ia') is True,'Sem rótulo de conteúdo gerado por IA')]
    falhas=[m for _,ok,m in checks if not ok]
    return dict(veredito='aprovar' if not falhas else 'devolver',apontamentos=falhas,verificados=[n for n,ok,_ in checks if ok],total=len(checks))


# --- Persona, skills, ferramentas ---------------------------------------------------------------------

PERSONA=dict(name='Lia',role='designer de produto',tone='claro e propositivo',
    responsibilities='Direção visual com justificativa, app em HTML único, pôsteres, arte por semente, guia de estilos e temas acessíveis',
    limits='Sem publicação externa; sem fontes ou recursos remotos; não aprova a própria entrega; Canva só com autorização registrada',
    excellence='Contraste WCAG 2.2 aferido, SVG sanitizado, semente reproduzível e revisão por outra persona',
    reviewer='Mila (revisora de design e acessibilidade)',human='Ana')
REVIEW_PERSONA=dict(name='Mila',role='revisora de design e acessibilidade',tone='objetivo',
    responsibilities='Revisar entregas de Lia contra contraste, sanitização, ausência de recursos remotos, reprodutibilidade e formatos',
    limits='Não cria o que revisa',excellence='Apontamentos verificáveis por evidência',reviewer='Lia',human='Carla')


def skill(name,h,instructions,tests,params=None,inputs=('briefing',),outputs=('resultado',)):
    return devkit68.skill(name,h,instructions,tests,params=params,inputs=inputs,outputs=outputs)


BAD_THEME=dict(id='cinza',nome='Cinza claro',cores=dict(zip(COLORS,'#ffffff #f7f7f7 #9a9a9a #b0b0b0 #c0c0c0 #dddddd #ffffff #eeeeee #cccccc #eeeeee'.split())),
               tipografia=dict(titulo='Fonte Comercial X',corpo='DejaVu Sans',mono='DejaVu Sans Mono'))
SKILLS=[
 skill('frontend-design','direcao_visual','Escolha uma direção visual do guia próprio pelos termos do briefing, justifique e entregue tokens com contraste aferido.',
       [dict(input=dict(titulo='Mutirão de saúde',tom=['acolhedor','cuidado']),expect=dict(direcao=dict(id='DV-03'),tema='menta')),
        dict(input=dict(titulo='Painel de operação',tom=['dados','monitorar']),expect=dict(direcao=dict(id='DV-02'),justificativa='~par mais próximo do mínimo'))]),
 skill('web-artifacts-builder','app_autocontido','Gere um app completo em um único HTML com CSS e JavaScript embutidos, política que bloqueia rede e nenhum recurso remoto.',
       [dict(input=dict(titulo='Lista do mutirão',entregas=['a','b'],tema='menta'),expect=dict(itens=2,auditoria=dict(autocontido=True,bloqueia_rede=True))),
        dict(input=dict(titulo='Texto com <script src=https://x.invalid/a.js>',entregas=['https://x.invalid']),expect=dict(auditoria=dict(autocontido=True)))]),
 skill('canvas-design','poster','Componha o pôster A4 a partir da semente e do tema, exporte PNG e PDF e confira os dois formatos.',
       [dict(input=dict(titulo='Mutirão de cuidado',subtitulo='Sábado, praça central',tema='menta',semente=6907),
             expect=dict(largura=1240,altura=1754,pdf=dict(valido=True,paginas=1)))]),
 skill('algorithmic-art','arte_generativa','Gere arte por código com a semente informada; a mesma semente produz o mesmo SVG e o mesmo Canvas.',
       [dict(input=dict(semente=6907),expect=dict(formas=48,svg='~<svg',auditoria_canvas=True)),
        dict(input=dict(semente=6907,formas=12),expect=dict(formas=12))]),
 skill('ui-ux-guia-de-estilos','guia_de_estilos','Consulte o guia de estilos próprio; a contagem de entradas precisa conferir com a declarada.',
       [dict(input=dict(consulta=''),expect=dict(contagem=40,declarada=40,confere=True)),
        dict(input=dict(categoria='Formulários'),expect=dict(encontradas=5))]),
 skill('theme-factory','fabrica_de_temas','Liste os temas com cor e tipografia; todos os pares de contraste WCAG 2.2 e as licenças das fontes são aferidos.',
       [dict(input=dict(catalogo='todos'),expect=dict(suficiente=True,aprovados='>=10')),
        dict(input=dict(tema=BAD_THEME),expect=dict(aprovados=0))],params=dict(min_temas=10)),
]
REVIEW_SKILL=skill('revisao-de-design','revisao_design','Revise a entrega de design pelas evidências; qualquer falha devolve com apontamento.',
       [dict(input=dict(evidencias=dict(contraste_minimo=5.1,remotos=0,svg_removidos=0,semente_igual=True,semente_diferente_difere=True,
                                         canvas_confere=True,png_valido=True,pdf_valido=True,rotulo_ia=True)),expect=dict(veredito='aprovar')),
        dict(input=dict(evidencias=dict(contraste_minimo=3.2,remotos=1)),expect=dict(veredito='devolver'))])
SCHEMA=devkit68.SCHEMA
TOOLS=[
 dict(name='design-html',risk='leitura',executor='interno',input=SCHEMA(dict(titulo='string',entregas='array',tema='string')),output=SCHEMA(dict(html='string',sha256='string')),
      scopes=['Editar'],limits=dict(calls_per_minute=30,timeout_s=10),cost='sem custo (local)',origin='ForgeIA · gerador de HTML único (comportamento do web-artifacts-builder)',license='código do ForgeIA'),
 dict(name='design-poster',risk='escrita local',executor='interno',input=SCHEMA(dict(titulo='string',tema='string',semente='integer')),output=SCHEMA(dict(png_sha256='string',pdf_sha256='string')),
      scopes=['Editar'],limits=dict(calls_per_minute=10,timeout_s=30),cost='sem custo (local)',origin='Pillow 13.0.0 + DejaVu 2.37 (fonts-dejavu-core)',license='Pillow MIT-CMU; DejaVu Bitstream Vera'),
 dict(name='design-arte',risk='leitura',executor='interno',input=SCHEMA(dict(semente='integer',formas='integer')),output=SCHEMA(dict(svg='string',geometria_fnv1a='string')),
      scopes=['Editar'],limits=dict(calls_per_minute=30,timeout_s=10),cost='sem custo (local)',origin='ForgeIA · mulberry32 em Python e JavaScript',license='código do ForgeIA'),
 dict(name='design-render',risk='leitura',executor='runner isolado',input=SCHEMA(dict(html='string',steps='array')),output=SCHEMA(dict(screenshot='string',steps='array')),
      scopes=['Executar'],limits=dict(calls_per_minute=6,timeout_s=60),cost='sem custo (local)',origin='Playwright 1.56.1 + Chromium do Debian no tools67',license='Apache-2.0; BSD-3-Clause'),
 dict(name='design-tema-portal',risk='escrita local',executor='interno',input=SCHEMA(dict(tema='string')),output=SCHEMA(dict(css='string')),
      scopes=['Editar'],limits=dict(calls_per_minute=10,timeout_s=5),cost='sem custo (local)',origin='ForgeIA · temas aferidos (comportamento do theme-factory)',license='código do ForgeIA'),
]
CANVA_TOOL=dict(name='canva-connect',risk='efeito externo',executor='API (59)',input=SCHEMA(dict(design_id='string',format='object')),output=SCHEMA(dict(job='object')),
      scopes=['Usar conexão'],limits=dict(calls_per_minute=10,timeout_s=30),cost='conforme plano do fornecedor (não contratado)',
      origin='Canva Connect API: GET /rest/v1/designs, POST /rest/v1/exports (contrato local, desativado)',license='termos da Canva para desenvolvedores')


# --- Operação da área ----------------------------------------------------------------------------------

def render(html,steps):
    r=devkit68.sidecar('webtest',dict(html=html,steps=steps))
    shot=r.get('screenshot') or ''
    raw=base64.b64decode(shot) if shot else b''
    return dict(ok=bool(r['ok']) and raw.startswith(b'\x89PNG'),png=raw,sha256=hashlib.sha256(raw).hexdigest(),size=len(raw),
                blocked=r.get('blocked'),browser=r.get('browser'),findings=r.get('findings'),steps=len(r.get('steps') or []))


def applied(rows):
    cur=[x for x in rows.values() if x.get('kind')=='portal_theme']
    cur=sorted(cur,key=lambda x:x['at'])[-1:] if cur else []
    return cur[0] if cur and cur[0].get('theme') else None


def artifacts(d,piece_png=None):
    """Regenera os artefatos da entrega a partir do briefing gravado (determinístico) e confere os hashes."""
    b=d['briefing']
    app=skills68.run('app_autocontido',dict(titulo=b['titulo'],objetivo=b['objetivo'],entregas=b['entregas'],tema=d['tema']))
    art=skills68.run('arte_generativa',dict(semente=b['semente'],tema=d['tema']))
    post=skills68.run('poster',dict(titulo=b['titulo'],subtitulo=b['objetivo'],tema=d['tema'],semente=b['semente'],
                                    **(dict(ilustracao_png=piece_png) if piece_png else {})),dict(arquivos=True))
    return app,art,post


def piece63(c,org,project,actor,version,log,pid):
    """Ilustração opcional da etapa 63: só peça aprovada, com o conteúdo idêntico ao aprovado."""
    if not pid:return None,None
    view=image63.manage(c,org,project,actor,SimpleNamespace(op='list',args={},expected=version),version,log)
    p=next((x for x in view['pieces'] if x['id']==pid),None)
    require(p and p.get('approved') and p.get('approved_hash')==p.get('hash'),403,'Imagem da etapa 63 sem aprovação vigente')
    out=image63.export(p['spec'],'PNG')
    require(out['hash']==p['approved_hash'],409,'Imagem da etapa 63 divergente da aprovada')
    return out['content'],dict(id=pid,hash=out['hash'],label=p['label'])


def manage(c,org,project,actor,cmd,version,log):
    access.check(c,project,actor,'Ler')
    rows,audit=video64.records(c,project,AREA)
    op,a=cmd.op,cmd.args
    def put(d,action):
        d=dict(d,project=project,env=gateway61.ENV,actor=actor,at=time.time())
        log(c,org,actor,AREA,action,d)
        return d
    cur=applied(rows)
    if op=='theme':  # leitura usada pelo portal ao entrar; nunca grava
        return dict(theme=cur and cur['theme'],name=cur and cur['name'],css=cur and portal_css(theme(cur['theme'])))
    if op=='list':
        audits=[audit_theme(t) for t in CATALOG['temas']]
        return dict(version=version,audit=audit,enabled=gateway61.ENV=='simulation',briefing=BRIEFING,stages=STAGES,
            status=skills68.status(c,org,project,'Design',KIT,AGENT),reviewer=skills68.status(c,org,project,'Design',REVIEW_KIT,REVIEWER),
            deliveries=[x for x in rows.values() if x.get('kind')=='delivery'][::-1][:10],
            themes=[dict(a,cores=THEMES[a['id']]['cores'],tipografia=THEMES[a['id']]['tipografia']) for a in audits],
            fonts=FONTS,guide=dict({k:GUIDE[k] for k in ('nome','versao','origem','contagem_declarada','categorias')},contagem=len(GUIDE['entradas']),entradas=GUIDE['entradas']),
            portal=cur and {k:cur[k] for k in ('theme','name','actor')},canva=CANVA,
            skills={k:v['doc'] for k,v in skills68.describe().items() if v['area']=='Design'})
    require(gateway61.ENV=='simulation',403,'Kit de Design só no perfil de simulação')
    require(cmd.expected==version,409,'Atualize a tela')
    if op=='setup':
        access.check(c,project,actor,'Editar')
        tech=tech67.manage(c,org,project,actor,SimpleNamespace(op='list',args={},expected=version),version,log)['registered']
        missing=[k for k in skills68.KIT_TECH['Design'] if k not in tech]
        if missing:tech67.manage(c,org,project,actor,SimpleNamespace(op='register',args=dict(types=missing),expected=version),version,log)
        main=skills68.seed(c,org,project,actor,'Design',PERSONA,SKILLS,TOOLS,KIT,log,verifier='não vazio')
        review=skills68.seed(c,org,project,actor,'Design',REVIEW_PERSONA,[REVIEW_SKILL],[],REVIEW_KIT,log)
        skills68.upsert(c,org,project,actor,'tool',CANVA_TOOL,log)
        return dict(main=main,review=review,note='Rascunhos criados. Envio, aprovação por outra pessoa e ativação em Personas e kits.')
    if op=='agents':
        access.check(c,project,actor,'Estrutura')
        return dict(lia=skills68.ensure_agent(c,org,project,actor,AGENT,'Designer','Ana',log),
                    mila=skills68.ensure_agent(c,org,project,actor,REVIEWER,'Acessibilidade','Carla',log))
    if op=='evaluate':
        sk=kits57.state(c,project)['items']['skill'].get(a.get('id'))
        require(sk,404,'Skill inexistente')
        ev=skills68.record(c,org,project,actor,sk,log)
        return {k:ev[k] for k in ('name','version','score','passed','tests','ms','results')}
    if op=='guide':
        return skills68.run('guia_de_estilos',dict(categoria=a.get('categoria') or None,consulta=str(a.get('consulta',''))[:120]),dict(limite=40))
    if op=='audit_html':
        src=a.get('html')
        require(isinstance(src,str) and 0<len(src)<=60000,422,'HTML vazio ou grande demais')
        return audit_html(src)
    if op=='tokens':
        t=theme(a.get('theme'))
        return dict(tokens=tokens(t),validated=design49.tokens(tokens(t)))
    if op=='canva':
        d=rows.get(a.get('id'))
        require(d and d.get('kind')=='delivery' and d['stage']=='Aprovada',403,'Somente entrega aprovada gera o contrato')
        return dict(CANVA,requests=image63.contracts(d['briefing']['titulo'],png='<PNG do pôster '+d['poster']['png_sha256'][:12]+'>')['canva'],
                    projection=design49.canva(design49.fixture('Canva')),sent=False)
    if op in ('apply_theme','reset_theme'):
        require(access.ROLES[project].get(actor)=='Produto',403,'Tema do portal aplicado por Produto')
        access.check(c,project,actor,'Editar')
        if op=='reset_theme':
            require(cur,409,'Portal já usa o tema padrão')
            return put(dict(kind='portal_theme',id='portal',theme=None,name='Padrão do portal',previous=cur['theme']),'tema restaurado')
        t=theme(a.get('theme'))
        au=audit_theme(t)
        require(au['aprovado'],409,'Tema reprovado no contraste ou na licença das fontes')
        devkit68.authorize(c,org,project,AGENT,'design-tema-portal')
        return put(dict(kind='portal_theme',id='portal',theme=t['id'],name=t['nome'],previous=cur and cur['theme'],menor_razao=au['menor_razao'],
                        css_sha256=hashlib.sha256(portal_css(t).encode()).hexdigest()),'tema aplicado')
    if op=='briefing':
        access.check(c,project,actor,'Editar')
        require(access.ROLES[project].get(actor)=='Autoria',403,'Briefing pela autoria')
        b=dict(BRIEFING,**{k:a[k] for k in ('titulo','objetivo','publico','tom','entregas','semente') if k in a})
        require(type(b['semente']) is int and 0<=b['semente']<2**32,422,'Semente inteira de 0 a 2³²−1')
        b['titulo']=gateway61.safe(str(b['titulo']))[:80]
        direction=skills68.run('direcao_visual',b)
        code='DSG-'+uuid.uuid4().hex[:6]
        return put(dict(kind='delivery',id=code,stage='Briefing',author=actor,briefing=b,tema=direction['tema'],
                        direction={k:direction[k] for k in ('direcao','termos','justificativa','evitar','regras')},history=[dict(stage='Briefing',actor=actor)]),'briefing')
    d=rows.get(a.get('id'))
    require(d and d.get('kind')=='delivery',404,'Entrega inexistente')
    d=dict(d)
    if op=='generate':
        access.check(c,project,actor,'Executar')
        require(actor==d['author'],403,'Somente a autoria gera a entrega')
        require(d['stage'] in ('Briefing','Devolvida'),409,'Entrega já gerada')
        for tool in ('design-html','design-arte','design-poster','design-render'):devkit68.authorize(c,org,project,AGENT,tool)
        b=d['briefing']
        png63,ref63=piece63(c,org,project,actor,version,log,a.get('piece'))
        app,art,post=artifacts(d,png63)
        require(app['auditoria']['autocontido'],409,'App com recurso remoto')
        again=skills68.run('arte_generativa',dict(semente=b['semente'],tema=d['tema']))
        other=skills68.run('arte_generativa',dict(semente=b['semente']+1,tema=d['tema']))
        clean,removed=design49.svg(art['svg'].encode())
        svg_lint=tech67.analyze(c,org,project,actor,'SVG',dict(source=art['svg']),version,log)
        css_lint=tech67.analyze(c,org,project,actor,'CSS',dict(source=app['css']),version,log)
        n=len(b['entregas'])
        ui=render(app['html'],[dict(action='fill',label='Nova tarefa',value='Conferir acessibilidade'),dict(action='click',name='Adicionar'),
                               dict(action='expectText',text=f'{n+1} tarefas na lista'),dict(action='screenshot')])
        canvas=[render(x['canvas_html'],[dict(action='expectText',text='Geometria fnv1a-'+x['geometria_fnv1a']),dict(action='screenshot')]) for x in (art,again,other)]
        au=audit_theme(theme(d['tema']))
        text_min=min(p['razao'] for p in au['pares'] if p['minimo']==4.5)
        evidence=dict(contraste_minimo=text_min,remotos=len(app['auditoria']['achados'])+(0 if art['auditoria_canvas'] else 1),svg_removidos=removed,
                      semente_igual=art['sha256']==again['sha256'] and canvas[0]['sha256']==canvas[1]['sha256'],
                      semente_diferente_difere=other['sha256']!=art['sha256'] and canvas[2]['sha256']!=canvas[0]['sha256'],
                      canvas_confere=all(x['ok'] for x in canvas),png_valido=verify_png(base64.b64decode(post['png']))['valido'],
                      pdf_valido=post['pdf']['valido'],rotulo_ia=LABEL in app['html'] and LABEL in art['svg'],
                      navegador_ok=ui['ok'],requisicoes_bloqueadas=ui['blocked']+sum(x['blocked'] for x in canvas),
                      svg_lint=svg_lint['ok'],css_lint=css_lint['ok'])
        d.update(stage='Gerada',generator=actor,agent=AGENT,label=LABEL,evidence=evidence,ilustracao63=ref63,
                 app=dict(sha256=app['sha256'],bytes=app['bytes'],achados=app['auditoria']['achados'],bloqueia_rede=app['auditoria']['bloqueia_rede'],
                          render=dict(ok=ui['ok'],png_sha256=ui['sha256'],size=ui['size'],browser=ui['browser'],blocked=ui['blocked'],steps=ui['steps'],findings=ui['findings'])),
                 art=dict(semente=b['semente'],sha256=art['sha256'],repetida=again['sha256'],outra_semente=other['sha256'],geometria_fnv1a=art['geometria_fnv1a'],
                          outra_fnv1a=other['geometria_fnv1a'],sanitizado_igual=clean==design49.svg(clean.encode())[0],removidos=removed,
                          canvas=[{k:x[k] for k in ('ok','sha256','size','blocked')} for x in canvas],svg_lint=svg_lint['detail'],css_lint=css_lint['detail']),
                 poster={k:post[k] for k in ('largura','altura','png_sha256','pdf_sha256','png_bytes','pdf_bytes','pdf','fontes','fontes_usadas')},
                 contrast=dict(theme=au['id'],menor_texto=text_min,menor_geral=au['menor_razao'],par_critico=au['par_critico'],pares=au['pares'],fontes=au['fontes']))
    elif op=='files':
        require(d['stage']!='Briefing',409,'Gere a entrega antes')
        png63=piece63(c,org,project,actor,version,log,(d.get('ilustracao63') or {}).get('id'))[0] if d.get('ilustracao63') else None
        app,art,post=artifacts(d,png63)
        same=app['sha256']==d['app']['sha256'] and art['sha256']==d['art']['sha256'] and post['png_sha256']==d['poster']['png_sha256'] and post['pdf_sha256']==d['poster']['pdf_sha256']
        require(same,409,'Artefato regenerado diverge do registrado')
        ui=render(app['html'],[dict(action='screenshot')]) if a.get('screenshot') else None
        return dict(id=d['id'],label=LABEL,same=same,html=app['html'],svg=art['svg'],canvas_html=art['canvas_html'],png=post['png'],pdf=post['pdf_base64'],
                    screenshot=ui and base64.b64encode(ui['png']).decode())
    elif op=='review':
        require(d['stage']=='Gerada',409,'Revisão depois da geração')
        require(actor not in (d['author'],d['generator']),403,'Revisão por pessoa diferente da autoria e de quem gerou')
        require(access.ROLES[project].get(actor)=='QA',403,'Revisão de design pela Qualidade')
        rev=skills68.status(c,org,project,'Design',REVIEW_KIT,REVIEWER)
        eff=rev['agent'] and rev['agent']['effective']
        require(eff and eff['persona_name']=='Mila',409,'Persona revisora Mila inativa')
        require(eff['persona_name']!=PERSONA['name'],403,'Revisora precisa ser outra persona')
        auto=skills68.run('revisao_design',dict(evidencias=d['evidence']))
        verdict=a.get('verdict')
        require(verdict in ('aprovar','devolver'),422)
        require(verdict=='devolver' or auto['veredito']=='aprovar',409,'Revisão automática da persona devolveu: '+'; '.join(auto['apontamentos']))
        d['review']=dict(human=actor,persona='Mila',agent=REVIEWER,verdict=verdict,automatic=auto,note=str(a.get('note',''))[:200])
        d['stage']='Revisada' if verdict=='aprovar' else 'Devolvida'
    elif op=='approve':
        require(d['stage']=='Revisada',409,'Aprovação depois da revisão')
        require(access.ROLES[project].get(actor)=='Produto' and actor not in (d['author'],d['generator'],d['review']['human']),403,'Aprovação por Produto, diferente da autoria e da revisão')
        d.update(stage='Aprovada',approval=dict(actor=actor,reason=str(a.get('reason','Entrega conferida'))[:200]))
    elif op=='handoff49':
        require(d['stage']=='Aprovada',403,'Somente entrega aprovada vai ao fluxo da 49')
        require(actor==d['author'],403,'Envio ao fluxo da 49 pela autoria')
        b=d['briefing']
        q=lambda op,**args:design49.manage(c,org,project,actor,SimpleNamespace(op=op,args=args,expected=version),version,log)
        did=q('create',title=b['titulo'],goal=b['objetivo'],audience=b['publico'],constraints='Sem publicação externa; Kit de Design 69')['id']
        q('journey',id=did,steps=['Ver tarefas do mutirão','Adicionar tarefa','Conferir lista'])
        q('wireframe',id=did,screens=[dict(state='principal',title=b['titulo'],message=''),dict(state='vazio',title='Sem tarefas',message='Nenhuma tarefa na lista'),
                                      dict(state='erro',title='Tarefa vazia',message='Informe a tarefa antes de adicionar')])
        q('tokens',id=did,tokens=tokens(theme(d['tema'])))
        art=skills68.run('arte_generativa',dict(semente=b['semente'],tema=d['tema']))
        require(art['sha256']==d['art']['sha256'],409,'Arte diverge da aprovada')
        q('asset',id=did,name=f"arte-{b['semente']}.svg",license='Própria',adapter='Mockups',origin=f"Kit de Design 69 · {d['id']} · semente {b['semente']}",
          alt=f"Arte generativa da semente {b['semente']}",data=base64.b64encode(art['svg'].encode()).decode())
        q('responsive',id=did,breakpoints=[320,390,1280],layout='Coluna única até 390 px; largura de leitura em telas largas')
        q('prototype',id=did)
        review=q('review',id=did)
        d['design49']=dict(id=did,review_passed=review['passed'],ratio=review['ratio'],checks={k:v['ok'] for k,v in review['checks'].items()})
    else:
        require(False,404,'Operação inexistente')
    d['history']=d['history']+[dict(stage=d['stage'],actor=actor,op=op)]
    return put(d,op)
