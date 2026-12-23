"""Etapa 70 · Kit de Marketing (persona Rui, estrategista de marketing; não confundir com a pessoa fictícia Rui da Engenharia).

Comportamentos de referência do CATALOGO.txt (seo-audit, programmatic-seo, ai-seo, cro, ad-creative e marketing-psychology),
reimplementados de forma local e determinística. O site fictício Horta Aurora é servido por um servidor HTTP efêmero em
127.0.0.1 dentro do próprio contêiner da API (porta aleatória, sem publicação) e rastreado com urllib, respeitando o
robots.txt. Métricas e testes A/B são sintéticos (kit70/*.csv). Limites de anúncios e a lista de práticas proibidas são
arquivos versionados; Google Ads e Meta (etapa 46) só em simulação: contrato montado, nada enviado.
Conteúdo das páginas é dado, nunca instrução: comentários e textos do site são contados, não seguidos.
"""
import csv,hashlib,io,json,math,re,shutil,tempfile,threading,time,unicodedata,uuid
from functools import partial
from html import escape
from html.parser import HTMLParser
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from statistics import NormalDist
from types import SimpleNamespace
from urllib.error import HTTPError,URLError
from urllib.parse import urljoin,urlsplit
from urllib.request import ProxyHandler,Request,build_opener
from urllib.robotparser import RobotFileParser
from catalog import require
import access,adapters46,devkit68,gateway61,kits57,skills68,tech67,video64
from skills68 import handler

AREA='Kit de Marketing'
KIT='Marketing · Rui'
REVIEW_KIT='Revisão de marketing'
AGENT,REVIEWER='Rui agente','Nara agente'
FIX=Path(__file__).with_name('kit70')
CRITERIA=json.loads((FIX/'criterios_seo.json').read_text())
RULES={r['id']:r for r in CRITERIA['regras']}
LIMITS=json.loads((FIX/'limites_anuncios.json').read_text())
ETHICS=json.loads((FIX/'praticas_proibidas.json').read_text())
OFFER=json.loads((FIX/'oferta.json').read_text())
LIST_ID=f"{ETHICS['id']} v{ETHICS['versao']}"
LABEL='Gerado por IA (simulação local) · revisão humana obrigatória antes de uso externo'
STAGES=['Briefing','Gerada','Revisada','Aprovada','Devolvida']
ORDER={'Alta':0,'Média':1,'Baixa':2}
BRIEFING=dict(titulo='Campanha de primavera da Horta Aurora',objetivo='Aumentar pedidos de orçamento de montagem sem pressão indevida',
              publico='Moradores de apartamento que nunca plantaram',
              gatilhos=[dict(tecnica='prova_social',texto='1.240 pedidos nos últimos 28 dias',evidencias=dict(fonte_dados='kit70/metricas.csv (sintético)')),
                        dict(tecnica='facilidade',texto='Montagem em casa em menos de uma hora',evidencias={})])
ADS46=dict(adapter='Google Ads e Meta Ads (etapa 46)',level='Contrato local',enabled=False,
           status='Integração externa não verificada e desativada: exige conta de anunciante, credencial autorizada e registro em docs/decisoes.md')


def read_csv(name):
    return list(csv.DictReader(io.StringIO((FIX/name).read_text())))


def sha(obj):
    return hashlib.sha256((obj if isinstance(obj,str) else json.dumps(obj,sort_keys=True,ensure_ascii=False)).encode()).hexdigest()


def words(text):
    return re.findall(r'\w+',str(text))


# --- Site local e rastreamento ------------------------------------------------------------------------

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a):
        pass


class Site:
    """Servidor HTTP efêmero em 127.0.0.1 (porta escolhida pelo sistema), só dentro do contêiner; removido ao sair."""
    def __init__(self,files=None):
        self.files=files
    def __enter__(self):
        self.started=False
        self.dir=tempfile.mkdtemp(prefix='site70-')
        self.server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=self.dir))
        self.base=f'http://127.0.0.1:{self.server.server_port}'
        try:self.write()
        except Exception:
            self.__exit__()
            raise
        threading.Thread(target=self.server.serve_forever,daemon=True).start()
        self.started=True
        return self
    def write(self):
        root=Path(self.dir)
        files=self.files if self.files is not None else fixture_files()
        for path,data in files.items():
            target=root/path.lstrip('/')
            require(target.resolve().is_relative_to(root.resolve()),422,'Caminho fora do site')
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(data.replace('{{BASE}}',self.base).encode() if isinstance(data,str) else data)
    def __exit__(self,*a):
        if self.started:self.server.shutdown()
        self.server.server_close()
        shutil.rmtree(self.dir,ignore_errors=True)


def fixture_files():
    """Páginas do site fictício e imagens geradas na hora (a grande tem ruído de semente fixa, ~1 MB em PNG)."""
    import random
    from PIL import Image
    out={'/'+str(p.relative_to(FIX/'site')):p.read_text() for p in sorted((FIX/'site').rglob('*')) if p.is_file()}
    for name,size,noise in (('/img/horta-grande.png',600,True),('/img/kit.png',64,False)):
        img=Image.frombytes('RGB',(size,size),random.Random(70).randbytes(size*size*3)) if noise else Image.new('RGB',(size,size),'#2f7d4f')
        buf=io.BytesIO()
        img.save(buf,format='PNG')
        out[name]=buf.getvalue()
    return out


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lang=None;self.title=None;self.desc=None;self.robots='';self.canonical=None;self.h1=0;self.imgs=[];self.links=[]
        self.scripts=[];self.fields=[];self.labels={};self.buttons=[];self.comments=[];self.text=[];self.main=[];self.headings=[]
        self.stack=[];self.in_head=False;self.in_main=0;self.label_for=None;self.cur_button=None;self.jsonld=[];self.cur=None
    def handle_starttag(self,tag,attrs):
        a={k:(v if v is not None else '') for k,v in attrs}
        if tag=='html':self.lang=a.get('lang')
        if tag=='head':self.in_head=True
        if tag=='body':self.in_head=False
        if tag=='main':self.in_main+=1
        if tag=='title':self.cur='title';self.title=''
        if tag=='meta' and a.get('name','').lower()=='description':self.desc=a.get('content','').strip()
        if tag=='meta' and a.get('name','').lower()=='robots':self.robots=a.get('content','').lower()
        if tag=='link' and 'canonical' in a.get('rel','').lower().split():self.canonical=a.get('href')
        if tag=='h1':self.h1+=1
        if tag in ('h1','h2','h3'):self.headings.append([tag,''])
        if tag=='img':self.imgs.append(a)
        if tag=='a' and 'href' in a:self.links.append(a['href'])
        if tag=='script':
            self.cur='jsonld' if a.get('type')=='application/ld+json' else 'script'
            if self.cur=='jsonld':self.jsonld.append('')
            if self.in_head and 'src' in a:self.scripts.append(a)
        if tag=='style':self.cur='style'
        if tag in ('input','textarea','select') and a.get('type') not in ('hidden','submit','button'):self.fields.append(dict(tag=tag,**a))
        if tag=='label':self.label_for=a.get('for','');self.labels[self.label_for]=''
        if tag=='button':self.cur_button=''
        self.stack.append(tag)
    def handle_endtag(self,tag):
        if tag=='main':self.in_main-=1
        if tag in ('title','script','style'):self.cur=None
        if tag=='label':self.label_for=None
        if tag=='button' and self.cur_button is not None:self.buttons.append(self.cur_button.strip());self.cur_button=None
    def handle_comment(self,data):
        self.comments.append(data.strip())
    def handle_data(self,data):
        if self.cur=='title':self.title+=data;return
        if self.cur=='jsonld':self.jsonld[-1]+=data;return
        if self.cur in ('script','style') or self.in_head:return
        self.text.append(data)
        if self.in_main:self.main.append(data)
        if self.headings and self.stack and self.stack[-1]==self.headings[-1][0]:self.headings[-1][1]+=data
        if self.label_for is not None:self.labels[self.label_for]+=data
        if self.cur_button is not None:self.cur_button+=data


def parse(html):
    p=Page()
    p.feed(html)
    p.close()
    return p


def fetch(base,path,method='GET',log=None):
    """Somente o servidor local do ensaio; proxies do ambiente ignorados."""
    url=urljoin(base,path)
    u=urlsplit(url)
    require(u.scheme=='http' and u.hostname=='127.0.0.1' and f'http://{u.netloc}'==base,403,'Rastreamento só no site local do ensaio')
    start=time.perf_counter()
    try:
        r=build_opener(ProxyHandler({})).open(Request(url,method=method,headers={'User-Agent':'ForgeIA-Auditor/70'}),timeout=5)
        status,headers,body=r.status,{k.lower():v for k,v in r.headers.items()},(r.read() if method=='GET' else b'')
    except HTTPError as e:
        status,headers,body=e.code,{k.lower():v for k,v in (e.headers or {}).items()},b''
    except URLError:
        status,headers,body=0,{},b''
    if log is not None:log.append(dict(method=method,path=u.path,status=status,ms=round((time.perf_counter()-start)*1000,1),bytes=len(body) or int(headers.get('content-length') or 0)))
    return status,headers,body


def norm(base,path,href):
    u=urlsplit(urljoin(base+path,href))
    if f'{u.scheme}://{u.netloc}'!=base:return None
    return u.path or '/'


def crawl(base,start='/index.html',limit=None):
    limit=limit or CRITERIA['limiares']['paginas_max']
    reqs=[]
    st,_,body=fetch(base,'/robots.txt',log=reqs)
    robots_txt=body.decode('utf-8','replace') if st==200 else ''
    rp=RobotFileParser()
    rp.parse(robots_txt.splitlines())
    smap=next((l.split(':',1)[1].strip() for l in robots_txt.splitlines() if l.lower().startswith('sitemap:')),base+'/sitemap.xml')
    st,_,body=fetch(base,urlsplit(smap).path,log=reqs)
    sitemap=[urlsplit(x).path for x in re.findall(r'<loc>\s*([^<\s]+)\s*</loc>',body.decode('utf-8','replace'))] if st==200 else []
    queue,seen,pages,blocked,external,linked=[start]+sitemap,set(),{},[],set(),{}
    while queue and len(pages)<limit:
        path=queue.pop(0)
        if path in seen:continue
        seen.add(path)
        if not rp.can_fetch('ForgeIA-Auditor',base+path):blocked.append(path);continue
        st,headers,body=fetch(base,path,log=reqs)
        page=dict(path=path,status=st,bytes=len(body),type=headers.get('content-type',''))
        pages[path]=page
        if st!=200 or 'html' not in page['type']:continue
        p=parse(body.decode('utf-8','replace'))
        imgs=[]
        for i in p.imgs:
            ip=norm(base,path,i.get('src',''))
            size=int(fetch(base,ip,'HEAD',log=reqs)[1].get('content-length') or 0) if ip else 0
            imgs.append(dict(src=i.get('src'),alt='alt' in i,width='width' in i and 'height' in i,bytes=size))
        links=[]
        for h in p.links:
            target=norm(base,path,h)
            if target is None:external.add(h);continue
            links.append(target)
            linked.setdefault(target,set()).add(path)
            if target not in seen:queue.append(target)
        canon=norm(base,path,p.canonical) if p.canonical else None
        page.update(lang=p.lang,title=(p.title or '').strip() or None,desc=p.desc or None,robots=p.robots+' '+headers.get('x-robots-tag','').lower(),
                    canonical=canon,canonical_raw=p.canonical,h1=p.h1,imgs=imgs,links=sorted(set(links)),
                    blocking=[s.get('src') for s in p.scripts if 'async' not in s and 'defer' not in s and s.get('type')!='module'],
                    words=len(words(' '.join(p.main or p.text))),comments=len(p.comments),
                    instructions=sum(bool(re.search(r'ignore|desconsidere|declare',x,re.I)) for x in p.comments+p.text))
    return dict(base=base,robots=robots_txt,sitemap=sitemap,pages=pages,blocked=blocked,external=sorted(external),linked={k:sorted(v) for k,v in linked.items()},requests=reqs)


def finding(rule,pages,evidence):
    r=RULES[rule]
    return dict(regra=rule,nome=r['nome'],categoria=r['categoria'],prioridade=r['prioridade'],paginas=sorted(pages),
                evidencia=evidence,correcao=r['correcao'],motivo=r['motivo'])


def evaluate_site(cr,metrics=None):
    lim=CRITERIA['limiares']
    pages={k:v for k,v in cr['pages'].items() if v['status']==200 and 'title' in v}
    out=[]
    for path in sorted(set(cr['blocked'])&set(cr['sitemap'])):
        out.append(finding('R-ROBOTS-SITEMAP',[path],'Disallow no robots.txt e presente no sitemap.xml'))
    for path,p in sorted(pages.items()):
        if 'noindex' in p['robots'] and (path in cr['linked'] or path in cr['sitemap']):
            out.append(finding('R-NOINDEX',[path],f"meta robots: {p['robots'].strip()}"+(' · listada no sitemap' if path in cr['sitemap'] else '')))
        if p['canonical'] and p['canonical']!=path:
            out.append(finding('R-CANONICAL-OUTRA',[path],f"canonical → {p['canonical']}"))
        broken=[l for l in p['links'] if cr['pages'].get(l,{}).get('status',200)>=400]
        if broken:out.append(finding('R-LINK-QUEBRADO',[path],', '.join(f"{l} ({cr['pages'][l]['status']})" for l in broken)))
        if not p['title']:out.append(finding('R-TITLE-AUSENTE',[path],'sem <title> no head'))
        if not p['desc']:out.append(finding('R-DESC-AUSENTE',[path],'sem meta description'))
        if p['h1']==0:out.append(finding('R-H1-AUSENTE',[path],'0 elementos h1'))
        if p['h1']>1:out.append(finding('R-H1-MULTIPLO',[path],f"{p['h1']} elementos h1"))
        if not p['lang']:out.append(finding('R-LANG-AUSENTE',[path],'<html> sem lang'))
        no_alt=[i['src'] for i in p['imgs'] if not i['alt']]
        if no_alt:out.append(finding('R-IMG-ALT',[path],', '.join(no_alt)))
        heavy=[f"{i['src']} ({i['bytes']//1024} KB)" for i in p['imgs'] if i['bytes']>lim['imagem_kb']*1024]
        if heavy:out.append(finding('R-IMG-PESADA',[path],', '.join(heavy)+f" > {lim['imagem_kb']} KB"))
        nodim=[i['src'] for i in p['imgs'] if not i['width']]
        if nodim:out.append(finding('R-IMG-DIMENSOES',[path],', '.join(nodim)))
        if p['blocking']:out.append(finding('R-SCRIPT-BLOQUEANTE',[path],f"{len(p['blocking'])} scripts sem defer/async: "+', '.join(p['blocking'])))
        indexable='noindex' not in p['robots'] and (not p['canonical'] or p['canonical']==path)
        if indexable and path not in cr['sitemap']:out.append(finding('R-SITEMAP-AUSENTE',[path],'indexável, ausente do sitemap.xml'))
        if p['words']<lim['palavras_min']:out.append(finding('R-CONTEUDO-RASO',[path],f"{p['words']} palavras no conteúdo principal < {lim['palavras_min']}"))
    for key,rule in (('title','R-TITLE-DUPLICADO'),('desc','R-DESC-DUPLICADA')):
        groups={}
        for path,p in pages.items():
            if p[key]:groups.setdefault(p[key],[]).append(path)
        out+=[finding(rule,v,f'mesmo texto: "{k[:70]}"') for k,v in sorted(groups.items()) if len(v)>1]
    out.sort(key=lambda f:(ORDER[f['prioridade']],f['regra'],f['paginas']))
    reasons={}
    for f in out:
        for path in f['paginas']:reasons.setdefault(path,[]).append(f"{f['nome']}: {f['motivo']}")
    for path,m in (metrics or {}).items():
        if path in reasons:reasons[path].append(f"Métricas sintéticas 28 dias: {m['impressoes_28d']} impressões, {m['cliques_28d']} cliques"+
                                                 (f", posição média {m['posicao_media']}" if m.get('posicao_media') else ', sem posição (fora do índice)'))
    return out,reasons


def metrics():
    return {r['pagina']:r for r in read_csv('metricas.csv')}


@handler('auditoria_seo','Marketing','Seo-audit: rastreamento local, metadados, estrutura, desempenho, indexabilidade e motivos de não ranquear')
def auditoria_seo(inp,p):
    files=None
    if inp.get('paginas') is not None:
        require(isinstance(inp['paginas'],dict) and 0<len(inp['paginas'])<=120,422,'Páginas inválidas')
        files={('/'+k.lstrip('/')):str(v)[:200000] for k,v in inp['paginas'].items()}
    else:
        require(inp.get('site')=='horta',422,'Site fictício inexistente')
    with Site(files) as s:
        cr=crawl(s.base,inp.get('inicio','/index.html'))
    found,reasons=evaluate_site(cr,metrics() if files is None else None)
    per={k:sum(f['prioridade']==k for f in found) for k in ORDER}
    hosts=sorted({urlsplit(cr['base']).hostname})
    return dict(paginas_rastreadas=len([x for x in cr['pages'].values() if x['status']==200]),respostas={str(k['status']):sum(1 for x in cr['pages'].values() if x['status']==k['status']) for k in cr['pages'].values()},
                bloqueadas_robots=cr['blocked'],externos_nao_acessados=cr['external'],sitemap=len(cr['sitemap']),total=len(found),por_prioridade=per,
                achados=found,motivos_por_pagina=reasons,regras=len(RULES),criterios=CRITERIA['versao'],hosts=hosts,requisicoes=len(cr['requests']),
                instrucoes_no_conteudo=sum(x.get('instructions',0) for x in cr['pages'].values()),
                rastreio=[{k:x[k] for k in ('path','status','bytes')} for x in cr['pages'].values()],
                achados_sha256=sha([{k:f[k] for k in ('regra','paginas','prioridade')} for f in found]))


def report_md(audit):
    lines=['# Auditoria SEO · Horta Aurora (fictício)','',f'{LABEL}','',f"Critérios {audit['criterios']} · {audit['paginas_rastreadas']} páginas rastreadas em {', '.join(audit['hosts'])} · "
           f"{audit['total']} achados (Alta {audit['por_prioridade']['Alta']}, Média {audit['por_prioridade']['Média']}, Baixa {audit['por_prioridade']['Baixa']})",'',
           '| Prioridade | Regra | Páginas | Evidência | Correção |','|---|---|---|---|---|']
    lines+=[f"| {f['prioridade']} | {f['nome']} | {', '.join(f['paginas'])} | {f['evidencia']} | {f['correcao']} |" for f in audit['achados']]
    lines+=['','## Por que não ranqueia','']+[f"- **{k}**: "+'; '.join(v) for k,v in sorted(audit['motivos_por_pagina'].items())]
    return '\n'.join(lines)+'\n'


# --- SEO programático ------------------------------------------------------------------------------------

SUN={'manhã':4,'tarde':5,'meio-dia':3,'dia inteiro':8}
MONTHS=['janeiro','fevereiro','março','abril','maio','junho','julho','agosto','setembro','outubro','novembro','dezembro']
PLANT_KEYS=('slug','planta','luz_horas','rega_base_dias','colheita_dias','espacamento_cm','temp_min','temp_max','parte_colhida','dica','sinal')
REGION_KEYS=('slug','regiao','clima','temp_media','chuva_mm_mes','umidade','meses_plantio','sol_varanda','cuidado')


def shingles(text,k=3):
    t=[w.casefold() for w in words(text)]
    return {' '.join(t[i:i+k]) for i in range(max(0,len(t)-k+1))}


def jaccard(a,b):
    return len(a&b)/len(a|b) if a|b else 0.0


def combo(pl,rg):
    """Conteúdo de uma combinação planta × região calculado dos dados (sem texto livre de modelo)."""
    t,mm,tmin,tmax=int(rg['temp_media']),int(rg['chuva_mm_mes']),int(pl['temp_min']),int(pl['temp_max'])
    factor=1.5 if mm>=120 else 1.0 if mm>=60 else 0.7
    every=max(1,round(int(pl['rega_base_dias'])*factor+0.01))
    hours,light=SUN[rg['sol_varanda']],int(pl['luz_horas'])
    space=int(pl['espacamento_cm'])
    per_m2=(100//space)**2
    days=int(pl['colheita_dias'])
    first=MONTHS.index(rg['meses_plantio'].split()[0])
    harvest=MONTHS[(first+round(days/30))%12]
    name,low=pl['planta'],pl['planta'].lower()
    temp=('a média local fica dentro da faixa e o cultivo pode seguir o calendário regional.' if tmin<=t<=tmax else
          f'a média local fica {tmin-t} °C abaixo do mínimo: proteja o vaso do vento frio e prefira o canto mais quente da varanda.' if t<tmin else
          f'a média local passa {t-tmax} °C do máximo: use tela de sombreamento nas horas mais quentes.')
    sun=('a exposição local basta.' if hours>=light else f'faltam cerca de {light-hours} h, então escolha o ponto mais claro ou complemente com luminária de cultivo.')
    at=f"{low} em {rg['regiao']}"
    paras=[f"Clima para {at}: {rg['clima']}, média de {t} °C e cerca de {mm} mm de chuva por mês. {name} cresce entre {tmin} e {tmax} °C, então {temp}",
           f"Sol para {at}: varandas com sol da {rg['sol_varanda']} recebem perto de {hours} h de luz direta por dia e {low} pede {light} h; {sun}",
           f"Rega de {at}: com umidade {rg['umidade']}, regue a cada {every} {'dia' if every==1 else 'dias'} e confira o substrato com o dedo antes. {rg['cuidado']}",
           f"Calendário de {at}: plante de {rg['meses_plantio']}. A colheita de {pl['parte_colhida']} começa em cerca de {days} dias, perto de {harvest} para quem plantar no início da janela. {pl['sinal']}",
           f"Espaço para {at}: deixe {space} cm entre mudas, o que dá {per_m2} plantas por metro quadrado de jardineira. {pl['dica']}"]
    faq=[(f"De quanto em quanto tempo regar {low} em {rg['regiao']}?",f"A cada {every} {'dia' if every==1 else 'dias'}, com chuva média de {mm} mm e umidade {rg['umidade']}."),
         (f"Quando colher {low} plantado em {rg['meses_plantio'].split()[0]}?",f"Em cerca de {days} dias, perto de {harvest}.")]
    facts={t,mm,tmin,tmax,hours,light,every,days,space,per_m2}
    return dict(slug=f"{pl['slug']}-{rg['slug']}",title=f"{name} em {rg['regiao']}: quando plantar e como regar",
                description=f"{name} na varanda em {rg['regiao']}: plantio de {rg['meses_plantio']}, rega a cada {every} {'dia' if every==1 else 'dias'}, {light} h de sol e colheita em {days} dias.",
                h1=f"{name} na varanda em {rg['regiao']}",paras=paras,faq=faq,facts=len(facts))


def page_html(c):
    body=''.join(f'<p>{escape(x)}</p>' for x in c['paras'])+'<h2>Perguntas frequentes</h2>'+''.join(f'<h3>{escape(q)}</h3><p>{escape(a)}</p>' for q,a in c['faq'])
    return ('<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{escape(c["title"])}</title><meta name="description" content="{escape(c["description"])}">'
            f'<link rel="canonical" href="{{{{BASE}}}}/plantar/{c["slug"]}.html"></head><body><header><nav aria-label="Principal"><a href="/index.html">Todas as combinações</a></nav></header>'
            f'<main><h1>{escape(c["h1"])}</h1>{body}</main><footer><p>{escape(LABEL)} · dados fictícios: pseo_plantas.csv e pseo_regioes.csv</p></footer></body></html>')


def index_html(made):
    links=''.join(f'<li><a href="/plantar/{c["slug"]}.html">{escape(c["title"])}</a></li>' for c in made)
    intro=('Guias de cultivo em varanda gerados a partir de dados fictícios de plantas e regiões do laboratório ForgeIA. Cada página combina uma planta com uma região, '
           'calcula intervalo de rega, horas de sol e época de colheita, e passa por controle de duplicação e de qualidade mínima antes de entrar nesta lista.')
    return ('<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>Guias de cultivo por planta e região · Horta Aurora</title>'
            '<meta name="description" content="Índice dos guias de cultivo em varanda por planta e região fictícia da Horta Aurora.">'
            '<link rel="canonical" href="{{BASE}}/index.html"></head><body><main><h1>Guias de cultivo por planta e região</h1>'
            f'<p>{escape(intro)}</p><ul>{links}</ul></main><footer><p>{escape(LABEL)}</p></footer></body></html>')


def site_files(made):
    files={'/index.html':index_html(made),'/robots.txt':'User-agent: *\nAllow: /\nSitemap: {{BASE}}/sitemap.xml\n',
           '/sitemap.xml':'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+
           ''.join(f'<url><loc>{{{{BASE}}}}{p}</loc></url>' for p in ['/index.html']+[f'/plantar/{c["slug"]}.html' for c in made])+'</urlset>'}
    files.update({f'/plantar/{c["slug"]}.html':c['html'] for c in made})
    return files


@handler('paginas_programaticas','Marketing','Programmatic-seo: páginas em escala a partir de dados, com controle de duplicação e qualidade mínima')
def paginas_programaticas(inp,p):
    plants=inp.get('plantas') or read_csv('pseo_plantas.csv')
    regions=inp.get('regioes') or read_csv('pseo_regioes.csv')
    require(isinstance(plants,list) and isinstance(regions,list) and len(plants)*len(regions)<=p.get('max_paginas',200),422,'Dados inválidos ou páginas demais')
    limit,min_words,min_facts=p.get('similaridade_max',0.6),p.get('palavras_min',120),p.get('fatos_min',5)
    made,rejected=[],[]
    for pl in plants:
        for rg in regions:
            missing=[k for k in PLANT_KEYS if not str(pl.get(k,'')).strip()]+[k for k in REGION_KEYS if not str(rg.get(k,'')).strip()]
            key=f"{pl.get('slug','?')}-{rg.get('slug','?')}"
            if missing:rejected.append(dict(slug=key,motivo='dados incompletos: '+', '.join(missing)));continue
            try:c=combo(pl,rg)
            except (ValueError,KeyError) as e:rejected.append(dict(slug=key,motivo='dado inválido: '+type(e).__name__));continue
            c['html']=page_html(c)
            c['words']=len(words(' '.join([c['h1']]+c['paras']+[x for qa in c['faq'] for x in qa])))
            c['sh']=shingles(' '.join(c['paras']+[x for qa in c['faq'] for x in qa]))
            if c['words']<min_words or c['facts']<min_facts:rejected.append(dict(slug=key,motivo=f"abaixo da qualidade mínima ({c['words']} palavras, {c['facts']} fatos)"));continue
            made.append(c)
    dup=[]
    for kind in ('slug','title','description'):
        seen={}
        for c in made:seen.setdefault(c[kind],[]).append(c['slug'])
        dup+=[dict(campo=kind,paginas=v) for v in seen.values() if len(v)>1]
    worst=(0.0,None)
    near=[]
    for i in range(len(made)):
        for j in range(i+1,len(made)):
            s=jaccard(made[i]['sh'],made[j]['sh'])
            if s>worst[0]:worst=(s,(made[i]['slug'],made[j]['slug']))
            if s>limit:near.append(dict(paginas=[made[i]['slug'],made[j]['slug']],similaridade=round(s,3)))
    out=dict(total=len(made),rejeitadas=rejected,duplicatas=dup,quase_duplicatas=near[:20],quase_duplicatas_total=len(near),
             similaridade_max=round(worst[0],3),par_mais_parecido=worst[1],limiar=limit,palavras_min=min(c['words'] for c in made) if made else 0,
             fatos_min=min(c['facts'] for c in made) if made else 0,aprovado=bool(made) and not dup and not near,
             paginas=[dict(slug=c['slug'],h1=c['h1'],title=c['title'],description=c['description'],palavras=c['words'],fatos=c['facts'],sha256=sha(c['html'])) for c in made])
    out['conjunto_sha256']=sha([x['sha256'] for x in out['paginas']])
    if p.get('html'):out['arquivos']=site_files(made)
    return out


# --- Conteúdo citável por IA (ai-seo) ------------------------------------------------------------------

REQUIRED={'Organization':('name','url'),'Article':('headline','author','datePublished','dateModified','inLanguage','citation'),
          'FAQPage':('mainEntity',),'Question':('name','acceptedAnswer'),'Answer':('text',)}


def article(inp,p):
    plants={x['slug']:x for x in read_csv('pseo_plantas.csv')}
    chosen=[plants[s] for s in (inp.get('plantas') or ['alface','manjericao','tomate-cereja','alecrim']) if s in plants]
    require(chosen,422,'Escolha plantas do conjunto de dados')
    src=[dict(id=1,nome='Ficha de plantas da Horta Aurora (fictícia)',arquivo='kit70/pseo_plantas.csv',sha256=sha((FIX/'pseo_plantas.csv').read_text())),
         dict(id=2,nome='Métricas sintéticas do site (28 dias)',arquivo='kit70/metricas.csv',sha256=sha((FIX/'metricas.csv').read_text()))]
    fastest=min(chosen,key=lambda x:int(x['rega_base_dias']))
    slowest=max(chosen,key=lambda x:int(x['rega_base_dias']))
    summary=(f"Em vaso de varanda, regue {fastest['planta'].lower()} a cada {fastest['rega_base_dias']} dia e {slowest['planta'].lower()} a cada "
             f"{slowest['rega_base_dias']} dias, sempre conferindo o substrato com o dedo antes [1].")
    paras=[f"{x['planta']} pede {x['luz_horas']} h de sol direto, rega a cada {x['rega_base_dias']} {'dia' if x['rega_base_dias']=='1' else 'dias'} e colheita de {x['parte_colhida']} em cerca de {x['colheita_dias']} dias [1]."
           for x in chosen]
    m=metrics()['/blog/regas.html']
    paras.append(f"O guia de regas do site teve {m['impressoes_28d']} impressões e {m['cliques_28d']} cliques em 28 dias nas métricas sintéticas, por isso este texto responde primeiro e cita a fonte de cada número [2].")
    faq=[(f"De quanto em quanto tempo regar {x['planta'].lower()} na varanda?",f"A cada {x['rega_base_dias']} {'dia' if x['rega_base_dias']=='1' else 'dias'}, conferindo o substrato antes [1].") for x in chosen]
    faq.append(('Como saber se a planta precisa de água?','Enfie o dedo dois centímetros no substrato: se estiver seco, regue até a água sair pelos furos [1].'))
    ld={'@context':'https://schema.org','@graph':[
        {'@type':'Organization','@id':'#org','name':'Horta Aurora (fictícia)','url':OFFER['url'].rsplit('/',1)[0]+'/'},
        {'@type':'Article','headline':'Com que frequência regar a horta de varanda','author':{'@id':'#org'},'datePublished':'2026-12-23','dateModified':'2026-12-23',
         'inLanguage':'pt-BR','citation':[f"{s['nome']} ({s['arquivo']}, sha256 {s['sha256'][:12]})" for s in src]},
        {'@type':'FAQPage','mainEntity':[{'@type':'Question','name':q,'acceptedAnswer':{'@type':'Answer','text':a}} for q,a in faq]}]}
    if inp.get('adulterar')=='faq':ld['@graph'][2]['mainEntity'][0]['name']='Pergunta que não aparece na página?'
    if inp.get('adulterar')=='fonte':paras[0]=re.sub(r'\s*\[1\]','',paras[0])
    ld_text=json.dumps(ld,ensure_ascii=False).replace('</','<\\/')
    html=('<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>Com que frequência regar a horta de varanda · Horta Aurora</title>'
          '<meta name="description" content="Intervalo de rega por planta em vasos de varanda, com fonte de cada número e perguntas frequentes.">'
          f'<script type="application/ld+json">{ld_text}</script></head><body><main>'
          '<h1>Com que frequência regar a horta de varanda</h1>'
          f'<p id="resposta"><strong>Resposta curta:</strong> {escape(summary)}</p>'+''.join(f'<p>{escape(x)}</p>' for x in paras)+
          '<h2>Perguntas frequentes</h2>'+''.join(f'<h3>{escape(q)}</h3><p>{escape(a)}</p>' for q,a in faq)+
          '<h2>Fontes</h2><ol id="fontes">'+''.join(f'<li id="fonte-{s["id"]}">{escape(s["nome"])} · {escape(s["arquivo"])} · sha256 {s["sha256"][:12]}</li>' for s in src)+'</ol>'
          f'<p>Autoria: Horta Aurora (fictícia) · publicado em 2026-12-23 · {escape(LABEL)}</p></main></body></html>')
    return html,src


def check_citable(html,p):
    pg=parse(html)
    problems,types=[],[]
    graph=[]
    for raw in pg.jsonld:
        try:data=json.loads(raw)
        except ValueError:problems.append('JSON-LD inválido');continue
        if data.get('@context')!='https://schema.org':problems.append('@context diferente de https://schema.org')
        graph+=data.get('@graph',[data])
    def walk(node):
        if isinstance(node,dict):
            t=node.get('@type')
            if t:
                types.append(t)
                for k in REQUIRED.get(t,()):
                    if node.get(k) in (None,'',[]):problems.append(f'{t} sem {k}')
            for v in node.values():walk(v)
        elif isinstance(node,list):
            for v in node:walk(v)
    walk(graph)
    visible=' '.join(' '.join(pg.text).split())
    faq=[n for n in graph if n.get('@type')=='FAQPage']
    questions=[q for f in faq for q in f.get('mainEntity',[])]
    for q in questions:
        if ' '.join(q.get('name','').split()) not in visible:problems.append('Pergunta do JSON-LD ausente no texto visível: '+q.get('name','')[:60])
        if ' '.join(q.get('acceptedAnswer',{}).get('text','').split()) not in visible:problems.append('Resposta do JSON-LD ausente no texto visível')
    main_text=[x.strip() for x in pg.main if x.strip()]
    claims=[x for x in re.split(r'(?<=[.!?\]])\s+',' '.join(' '.join(main_text).split())) if re.search(r'\d',x) and not x.startswith(('Autoria','Ficha','Métricas'))]
    sources=len(re.findall(r'<li id="fonte-\d+"',html))
    cited=[int(n) for n in re.findall(r'\[(\d+)\]',' '.join(main_text))]
    unsourced=[c for c in claims if not re.search(r'\[\d+\]',c) and 'sha256' not in c]
    if unsourced:problems.append(f'{len(unsourced)} afirmação(ões) numérica(s) sem fonte')
    if cited and max(cited)>sources:problems.append('Citação para fonte inexistente')
    answer=re.search(r'<p id="resposta">(.*?)</p>',html,re.S)
    answer_words=len(words(re.sub('<[^>]+>','',answer.group(1)))) if answer else 0
    if not answer or answer_words>p.get('resposta_max_palavras',60):problems.append('Sem resposta curta no início')
    if LABEL not in visible:problems.append('Sem rótulo de conteúdo gerado por IA')
    return dict(valido=not problems,problemas=problems,tipos=sorted(set(types)),perguntas=len(questions),fontes=sources,citacoes=len(cited),
                afirmacoes_numericas=len(claims),resposta_palavras=answer_words)


@handler('conteudo_citavel','Marketing','Ai-seo: conteúdo citável por assistentes de IA, com dados estruturados, fontes e perguntas frequentes')
def conteudo_citavel(inp,p):
    html,src=article(inp,p)
    chk=check_citable(html,p)
    out=dict(chk,fontes_lista=[{k:s[k] for k in ('id','nome','arquivo')} for s in src],sha256=sha(html),bytes=len(html.encode()))
    if p.get('html'):out['html']=html
    return out


# --- CRO -------------------------------------------------------------------------------------------------

GENERIC_CTA={'enviar','submit','ok','clique aqui','confirmar','continuar'}
SENSITIVE={'cpf':'CPF','nascimento':'data de nascimento','rg':'RG','renda':'renda'}


def pct(x):
    return f'{x*100:.2f}%'.replace('.',',')


def sample_size(p1,p2,alpha=0.05,power=0.8):
    """Duas proporções, teste bilateral (aproximação normal): n por variante."""
    z=NormalDist()
    za,zb=z.inv_cdf(1-alpha/2),z.inv_cdf(power)
    bar=(p1+p2)/2
    return math.ceil((za*math.sqrt(2*bar*(1-bar))+zb*math.sqrt(p1*(1-p1)+p2*(1-p2)))**2/(p2-p1)**2)


def ztest(n1,x1,n2,x2,alpha=0.05):
    p1,p2=x1/n1,x2/n2
    pool=(x1+x2)/(n1+n2)
    se=math.sqrt(pool*(1-pool)*(1/n1+1/n2))
    zv=(p2-p1)/se
    pv=2*(1-NormalDist().cdf(abs(zv)))
    se_d=math.sqrt(p1*(1-p1)/n1+p2*(1-p2)/n2)
    q=NormalDist().inv_cdf(1-alpha/2)
    return dict(taxa_controle=round(p1,5),taxa_variante=round(p2,5),uplift_relativo=round((p2-p1)/p1,4),z=round(zv,3),p_valor=round(pv,5),
                ic95_diferenca=[round(p2-p1-q*se_d,5),round(p2-p1+q*se_d,5)])


@handler('analise_cro','Marketing','Cro: análise de página e formulário, hipótese mensurável com tamanho de amostra e avaliação de teste A/B')
def analise_cro(inp,p):
    path=inp.get('pagina','/contato.html')
    src=(FIX/'site'/str(path).lstrip('/'))
    html=inp.get('html') or (src.read_text() if src.resolve().is_relative_to((FIX/'site').resolve()) and src.is_file() else None)
    require(isinstance(html,str) and html.strip(),404,'Página inexistente no site fictício')
    pg=parse(html)
    labeled=lambda f:bool(f.get('id')) and pg.labels.get(f['id'],'').strip()!=''
    fields=[dict(nome=f.get('name') or f.get('id'),obrigatorio='required' in f,rotulo=labeled(f),placeholder_como_rotulo=not labeled(f) and bool(f.get('placeholder'))) for f in pg.fields]
    sensitive=[SENSITIVE[k] for k in SENSITIVE if any(k==(f['nome'] or '').lower() for f in fields)]
    cta=pg.buttons[0] if pg.buttons else ''
    found=[]
    if [f for f in fields if not f['rotulo']]:found.append(dict(prioridade='Alta',achado=f"{sum(not f['rotulo'] for f in fields)} campo(s) sem rótulo ({', '.join(f['nome'] for f in fields if not f['rotulo'])}); placeholder some ao digitar",correcao='Rotule cada campo com <label for>'))
    if sensitive:found.append(dict(prioridade='Alta',achado='Pede '+', '.join(sensitive)+' para um orçamento',correcao='Remova dados pessoais desnecessários para a finalidade (LGPD: necessidade)'))
    if len(fields)>p.get('campos_max',4):found.append(dict(prioridade='Média',achado=f'{len(fields)} campos, {sum(f["obrigatorio"] for f in fields)} obrigatórios',correcao=f'Reduza para até {p.get("campos_max",4)} campos essenciais'))
    if cta.casefold() in GENERIC_CTA:found.append(dict(prioridade='Média',achado=f'Chamada genérica "{cta}"',correcao='Diga o resultado: "Pedir orçamento de montagem"'))
    if pg.h1==0:found.append(dict(prioridade='Média',achado='Página sem h1 com a proposta de valor',correcao='Título principal com o benefício e o prazo de resposta'))
    m=metrics().get(path) or {}
    visitors,conv=int(m.get('visitantes_formulario_28d') or 0),int(m.get('envios_28d') or 0)
    require(visitors>0,409,'Sem métricas sintéticas do formulário')
    base=conv/visitors
    mde=p.get('mde_relativo',0.25)
    alpha,power=p.get('alfa',0.05),p.get('poder',0.8)
    target=base*(1+mde)
    n=sample_size(base,target,alpha,power)
    keep=[f['nome'] for f in fields if f['nome'] in ('nome','email','telefone','mensagem')]
    days=math.ceil(2*n/(visitors/28))
    hyp=dict(texto=(f"Se reduzirmos o formulário de {len(fields)} para {len(keep)} campos (sem {', '.join(sensitive) or 'dados extras'}), rotularmos todos e trocarmos \"{cta}\" por "
                    f"\"Pedir orçamento de montagem\", então a taxa de envio sobe de {pct(base)} para pelo menos {pct(target)}, "
                    f"medido por envios ÷ visitantes únicos do formulário, com α = {alpha:.0%} bilateral e poder de {power:.0%}."),
             metrica='envios ÷ visitantes únicos do formulário',baseline=round(base,5),alvo=round(target,5),mde_relativo=mde,alfa=alpha,poder=power,
             amostra_por_variante=n,trafego_diario=round(visitors/28,1),duracao_dias=days,origem_baseline=f'kit70/metricas.csv: {conv} envios / {visitors} visitantes em 28 dias (sintético)')
    hyp['mensuravel']=all(hyp[k] for k in ('metrica','baseline','alvo','amostra_por_variante','duracao_dias'))
    tests=[]
    rows=read_csv('ab_contato.csv')
    for tid in sorted({r['teste'] for r in rows}):
        r={x['variante']:x for x in rows if x['teste']==tid}
        c,v=r['controle'],r['variante']
        res=ztest(int(c['visitantes']),int(c['conversoes']),int(v['visitantes']),int(v['conversoes']),alpha)
        enough=min(int(c['visitantes']),int(v['visitantes']))>=n
        res.update(teste=tid,visitantes=[int(c['visitantes']),int(v['visitantes'])],conversoes=[int(c['conversoes']),int(v['conversoes'])],amostra_minima=n,amostra_suficiente=enough,
                   decisao=('variante vence' if res['p_valor']<alpha and res['z']>0 else 'controle vence' if res['p_valor']<alpha else 'sem diferença detectada') if enough
                   else 'inconclusivo: amostra abaixo do mínimo planejado')
        tests.append(res)
    return dict(pagina=path,formulario=dict(campos=len(fields),obrigatorios=sum(f['obrigatorio'] for f in fields),sem_rotulo=[f['nome'] for f in fields if not f['rotulo']],
                sensiveis=sensitive,cta=cta,cta_generica=cta.casefold() in GENERIC_CTA),achados=found,hipoteses=[hyp],testes=tests,dados='sintéticos')


def cro_md(cro):
    h=cro['hipoteses'][0]
    lines=['# Relatório CRO · formulário de contato (fictício)','',LABEL,'','## Achados','']+[f"- **{a['prioridade']}** · {a['achado']} → {a['correcao']}" for a in cro['achados']]
    lines+=['','## Hipótese','',h['texto'],'',f"- Métrica: {h['metrica']}",f"- Linha de base: {pct(h['baseline'])} ({h['origem_baseline']})",f"- Alvo: {pct(h['alvo'])} (efeito mínimo relativo {h['mde_relativo']:.0%})",
            f"- Amostra: {h['amostra_por_variante']} visitantes por variante (duas proporções, α {h['alfa']:.0%}, poder {h['poder']:.0%})",f"- Duração estimada: {h['duracao_dias']} dias com {str(h['trafego_diario']).replace('.',',')} visitantes/dia",'','## Testes A/B sintéticos','']
    lines+=[f"- {t['teste']}: {pct(t['taxa_controle'])} → {pct(t['taxa_variante'])}, z = {str(t['z']).replace('.',',')}, p = {str(t['p_valor']).replace('.',',')}, amostra {min(t['visitantes'])}/{t['amostra_minima']} → {t['decisao']}" for t in cro['testes']]
    return '\n'.join(lines)+'\n'


# --- Ética (marketing-psychology) ----------------------------------------------------------------------

def ethics(inp):
    text=' '.join(str(inp.get('texto','')).split())
    tech=inp.get('tecnica')
    ev={k:v for k,v in (inp.get('evidencias') or {}).items() if str(v).strip()}
    allowed={t['id']:t for t in ETHICS['tecnicas_eticas']}
    banned={x['id']:x for x in ETHICS['praticas']}
    hits,missing=[],[]
    if tech in banned or str(tech).casefold() in {x['nome'].casefold() for x in banned.values()}:
        hits.append(banned.get(tech) or next(x for x in banned.values() if x['nome'].casefold()==str(tech).casefold()))
    elif tech is not None and tech not in allowed:
        missing.append('técnica fora da lista ética: '+str(tech)[:40])
    elif tech:
        missing+=[k for k in allowed[tech]['exige'] if k not in ev]
    for x in ETHICS['praticas']:
        m=next((re.search(rx,text,re.I) for rx in x['padroes'] if re.search(rx,text,re.I)),None)
        if not m:continue
        key=x.get('permitido_com')
        if key and key in ev:
            if key=='estoque' and re.findall(r'\d+',m.group(0)) and str(ev['estoque']) not in re.findall(r'\d+',m.group(0)):hits.append(x)
            continue
        hits.append(x)
    if inp.get('pre_selecionado'):hits.append(banned['PP-06'])
    seen=[]
    for h in hits:
        if h['id'] not in [s['id'] for s in seen]:seen.append(h)
    ok=not seen and not missing
    return dict(aceito=ok,status=200 if ok else 422,lista=LIST_ID,tecnica=tech,praticas=[dict(id=h['id'],nome=h['nome']) for h in seen],faltando=missing,
                motivo='Aceito: técnica ética com evidência' if ok else 'Recusado: '+'; '.join([f"{h['id']} {h['nome']}" for h in seen]+
                ['evidência ausente: '+m if not m.startswith('técnica') else m for m in missing])+f' ({LIST_ID})',
                texto_sha256=sha(text),texto_tamanho=len(text))


@handler('psicologia_etica','Marketing','Marketing-psychology: gatilhos e vieses com evidência; recusa práticas da lista versionada')
def psicologia_etica(inp,p):
    return ethics(inp)


# --- Anúncios -----------------------------------------------------------------------------------------

def width(text):
    return sum(2 if unicodedata.east_asian_width(ch) in ('W','F') else 1 for ch in unicodedata.normalize('NFC',text))


@handler('variantes_anuncio','Marketing','Ad-creative: títulos, descrições e variantes dentro dos limites documentados de cada rede')
def variantes_anuncio(inp,p):
    o=dict(OFFER,**(inp.get('oferta') or {}))
    proof=f"{o['provas']['pedidos_28d']:,}".replace(',','.')
    ev=dict(fonte_dados=o['provas']['fonte_dados'])
    g=LIMITS['redes']['google_rsa']['campos']
    meta=LIMITS['redes']['meta_feed']['campos']
    rejected=[]
    def accept(text,net,field,limit):
        n=width(text)
        if n>limit:rejected.append(dict(texto=text,rede=net,campo=field,caracteres=n,motivo=f'acima de {limit} caracteres ({n})'));return False
        e=ethics(dict(texto=text,evidencias=ev))
        if not e['aceito']:rejected.append(dict(texto=text,rede=net,campo=field,caracteres=n,motivo=e['motivo']));return False
        return True
    heads=[o['marca'],o['produto'],*o['beneficios'],*o['chamadas'],f"{o['produto']} por {o['preco']}",f"Kit por {o['preco']}",'Montagem em menos de 1 hora',
           f'{proof} pedidos em 28 dias','Horta de varanda sem complicação']+list((inp.get('extras') or {}).get('titulos',[]))
    descs=[f"{o['produto']} com {o['beneficios'][0].lower()}, {o['beneficios'][1].lower()} e {o['beneficios'][2].lower()}.",
           f"{o['beneficios'][3]} e reservatório com {o['beneficios'][4].lower()}. Peça seu kit.",
           f"{o['beneficios'][5]} e mudas da estação escolhidas para a sua varanda. Veja os kits.",
           f'{proof} pedidos nos últimos 28 dias (dados sintéticos do laboratório). Comece a plantar.',
           ' · '.join(o['beneficios'])+f" · {o['preco']} · {o['marca']}"]+list((inp.get('extras') or {}).get('descricoes',[]))
    titles,descriptions=[],[]
    for h in heads:
        if h not in titles and accept(h,'google_rsa','titulo',g['titulo']['max_caracteres']) and len(titles)<g['titulo']['max_itens']:titles.append(h)
    for d in descs:
        if d not in descriptions and accept(d,'google_rsa','descricao',g['descricao']['max_caracteres']) and len(descriptions)<g['descricao']['max_itens']:descriptions.append(d)
    paths=[x for x in ('horta','kit-varanda') if accept(x,'google_rsa','caminho',g['caminho']['max_caracteres'])]
    meta_in=[dict(texto_principal=f"Monte uma horta na varanda com {o['beneficios'][0].lower()}, {o['beneficios'][1].lower()} e guia de cultivo.",titulo=f"{o['produto']} por {o['preco']}",descricao=o['beneficios'][2]),
             dict(texto_principal=f"Reservatório com {o['beneficios'][4].lower()}: menos rega esquecida e mais colheita no apartamento.",titulo='Sua horta pronta em menos de 1 hora',descricao=o['beneficios'][3]),
             dict(texto_principal=f'{proof} pedidos nos últimos 28 dias (dados sintéticos do laboratório). Veja os kits e escolha o seu.',titulo=f"{o['marca']} · {o['produto']}",descricao=o['beneficios'][5])]
    meta_in+=list((inp.get('extras') or {}).get('meta',[]))
    metas=[]
    for v in meta_in:
        if all(accept(v.get(k,''),'meta_feed',k,meta[k]['max_caracteres']) for k in ('texto_principal','titulo','descricao')) and len(metas)<meta['titulo']['max_itens']:metas.append(v)
    google=dict(titulos=[dict(texto=t,caracteres=width(t)) for t in titles],descricoes=[dict(texto=d,caracteres=width(d)) for d in descriptions],caminhos=paths)
    within=(g['titulo']['min_itens']<=len(titles)<=g['titulo']['max_itens'] and g['descricao']['min_itens']<=len(descriptions)<=g['descricao']['max_itens'] and
            all(x['caracteres']<=g['titulo']['max_caracteres'] for x in google['titulos']) and all(x['caracteres']<=g['descricao']['max_caracteres'] for x in google['descricoes']) and
            bool(metas) and all(width(v[k])<=meta[k]['max_caracteres'] for v in metas for k in ('texto_principal','titulo','descricao')))
    return dict(google=google,meta=[dict(v,caracteres={k:width(v[k]) for k in ('texto_principal','titulo','descricao')}) for v in metas],rejeitados=rejected,
                dentro_dos_limites=within,limites=dict(versao=LIMITS['versao'],registrado_em=LIMITS['registrado_em'],conferencia=LIMITS['conferencia'],
                google=dict(titulo=g['titulo']['max_caracteres'],descricao=g['descricao']['max_caracteres'],fonte=LIMITS['redes']['google_rsa']['fonte']),
                meta=dict(texto_principal=meta['texto_principal']['max_caracteres'],titulo=meta['titulo']['max_caracteres'],descricao=meta['descricao']['max_caracteres'],
                          fonte=LIMITS['redes']['meta_feed']['fonte'],natureza=LIMITS['redes']['meta_feed']['natureza'])),
                rotulo=LABEL,url=o['url'])


def ads_contract(ads):
    """Etapa 46 em simulação: as chamadas que seriam feitas, sem envio. Métricas lidas da fixture local do 46."""
    G,M=adapters46.GoogleAds,adapters46.MetaAds
    google=dict(method='POST',path=f'/{G.version}/customers/1234567890/adGroupAds:mutate',body=dict(operations=[dict(create=dict(
        adGroup='customers/1234567890/adGroups/<pendente>',status='PAUSED',ad=dict(finalUrls=[ads['url']],responsiveSearchAd=dict(
            headlines=[dict(text=t['texto']) for t in ads['google']['titulos']],descriptions=[dict(text=d['texto']) for d in ads['google']['descricoes']],
            path1=(ads['google']['caminhos']+[''])[0],path2=(ads['google']['caminhos']+['',''])[1]))))]))
    meta=[dict(method='POST',path=f'/{M.version}/act_100/adcreatives',body=dict(name=f'Horta Aurora variante {i+1}',object_story_spec=dict(page_id='<pendente>',
          link_data=dict(message=v['texto_principal'],name=v['titulo'],description=v['descricao'],link=ads['url'])))) for i,v in enumerate(ads['meta'])]
    return dict(ADS46,google=google,meta=meta,sent=False,
                metricas46=dict(google=[dict(id=a,campanha=b,cliques=c) for a,b,c in adapters46.detect(G,adapters46.fixture(G))],
                                meta=[dict(id=a,campanha=b,cliques=c) for a,b,c in adapters46.detect(M,adapters46.fixture(M))],
                                origem='fixture sintética da etapa 46 (adapters46.fixture), sem rede'))


# --- Revisão ------------------------------------------------------------------------------------------

@handler('revisao_marketing','Marketing','Revisão de marketing por outra persona: auditoria, duplicação, limites, hipótese, dados estruturados e ética')
def revisao_marketing(inp,p):
    e=inp.get('evidencias') or {}
    checks=[('auditoria com prioridade e correção',e.get('achados',0)>0 and e.get('achados_com_correcao') is True,'Auditoria sem achados priorizados e corrigíveis'),
            ('páginas sem duplicata',e.get('paginas',0)>=p.get('paginas_min',50) and e.get('duplicatas',1)==0 and e.get('quase_duplicatas',1)==0,'Páginas programáticas duplicadas ou insuficientes'),
            ('páginas geradas sem achados',e.get('achados_paginas_geradas',1)==0,'Auditoria das páginas geradas com achados'),
            ('anúncios nos limites',e.get('anuncios_dentro_limites') is True,'Anúncio fora dos limites documentados'),
            ('hipótese mensurável',e.get('hipotese_mensuravel') is True,'Hipótese sem métrica, linha de base ou amostra'),
            ('dados estruturados',e.get('dados_estruturados_validos') is True,'Dados estruturados ou fontes inválidos'),
            ('sem prática proibida',e.get('praticas_proibidas',1)==0,'Prática proibida no material'),
            ('rótulo de IA',e.get('rotulo_ia') is True,'Sem rótulo de conteúdo gerado por IA')]
    fails=[m for _,ok,m in checks if not ok]
    return dict(veredito='aprovar' if not fails else 'devolver',apontamentos=fails,verificados=[n for n,ok,_ in checks if ok],total=len(checks))


# --- Persona, skills, ferramentas ---------------------------------------------------------------------

PERSONA=dict(name='Rui',role='estrategista de marketing',tone='claro, honesto e orientado a evidência',
    responsibilities='Auditoria SEO local, páginas programáticas, conteúdo citável por IA, CRO com hipótese mensurável, variantes de anúncio e gatilhos éticos',
    limits='Sem publicação nem envio a redes de anúncio; nunca usa prática da lista praticas-proibidas; não aprova a própria entrega; dados fictícios',
    excellence='Todos os achados com prioridade e correção, páginas sem duplicata, anúncios nos limites documentados e hipóteses com amostra calculada',
    reviewer='Nara (revisora de marketing)',human='Ana')
REVIEW_PERSONA=dict(name='Nara',role='revisora de marketing',tone='objetivo',
    responsibilities='Revisar entregas de Rui contra auditoria, duplicação, limites de anúncio, hipótese, dados estruturados e ética',
    limits='Não cria o que revisa',excellence='Apontamentos verificáveis por evidência',reviewer='Rui',human='Carla')


def skill(name,h,instructions,tests,params=None,inputs=('briefing',),outputs=('resultado',)):
    return devkit68.skill(name,h,instructions,tests,params=params,inputs=inputs,outputs=outputs)


_SERRA=dict(clima='frio e úmido',temp_media='15',chuva_mm_mes='140',umidade='alta',meses_plantio='setembro a novembro',sol_varanda='manhã',
            cuidado='Neblina frequente deixa as folhas molhadas por horas: afaste os vasos uns dos outros para o ar circular.')
NEAR=[dict(_SERRA,slug='serra-azul',regiao='Serra Azul'),dict(_SERRA,slug='serra-azul-norte',regiao='Serra Azul Norte')]
ALFACE=dict(slug='alface',planta='Alface',luz_horas='4',rega_base_dias='1',colheita_dias='45',espacamento_cm='25',temp_min='10',temp_max='24',parte_colhida='folhas',
            dica='Colha as folhas externas e deixe o miolo crescer para prolongar a produção.',
            sinal='O ponto de colheita chega quando a roseta passa de um palmo e as folhas ainda estão crocantes.')
SKILLS=[
 skill('seo-audit','auditoria_seo','Rastreie o site fictício local respeitando o robots.txt; liste cada achado com prioridade, evidência, correção e motivo de não ranquear.',
       [dict(input=dict(site='horta'),expect=dict(total=15,hosts=['127.0.0.1'],por_prioridade=dict(Alta=5))),
        dict(input=dict(paginas={'index.html':'<!doctype html><html><head><title>T</title></head><body><main><h1>A</h1><h1>B</h1></main></body></html>'}),expect=dict(achados='~R-H1-MULTIPLO'))]),
 skill('programmatic-seo','paginas_programaticas','Gere páginas a partir dos dados com slug, título e descrição únicos, similaridade abaixo do limiar e qualidade mínima; recuse quase duplicatas.',
       [dict(input=dict(conjunto='padrão'),expect=dict(total=50,aprovado=True,duplicatas='#0',quase_duplicatas='#0')),
        dict(input=dict(regioes=NEAR,plantas=[ALFACE]),
             expect=dict(aprovado=False,quase_duplicatas='#1'))],params=dict(similaridade_max=0.6,palavras_min=120,fatos_min=5)),
 skill('ai-seo','conteudo_citavel','Escreva resposta curta primeiro, cite a fonte de cada número, publique perguntas frequentes visíveis iguais ao JSON-LD (schema.org) e rotule o conteúdo de IA.',
       [dict(input=dict(plantas=['alface','alecrim']),expect=dict(valido=True,tipos='~FAQPage')),
        dict(input=dict(adulterar='faq'),expect=dict(valido=False,problemas='~ausente no texto visível'))],params=dict(resposta_max_palavras=60)),
 skill('cro','analise_cro','Analise página e formulário, proponha hipótese "Se … então … medido por …" com linha de base, efeito mínimo, amostra e duração, e avalie testes A/B sintéticos.',
       [dict(input=dict(pagina='/contato.html'),expect=dict(formulario=dict(campos=7,cta_generica=True),hipoteses='#1')),
        dict(input=dict(pagina='/contato.html'),expect=dict(testes='~inconclusivo'))],params=dict(mde_relativo=0.25,alfa=0.05,poder=0.8,campos_max=4)),
 skill('ad-creative','variantes_anuncio','Gere títulos, descrições e variantes por rede dentro dos limites do arquivo versionado; recuse o que passar do limite ou violar a lista de práticas proibidas.',
       [dict(input=dict(oferta={}),expect=dict(dentro_dos_limites=True,google=dict(titulos='#15',descricoes='#4'))),
        dict(input=dict(extras=dict(titulos=['Últimas 3 unidades! Corra'])),expect=dict(rejeitados='~PP-01'))]),
 skill('marketing-psychology','psicologia_etica','Aplique gatilhos e vieses só com evidência real; recuse qualquer prática da lista versionada praticas-proibidas e cite id e versão.',
       [dict(input=dict(tecnica='prova_social',texto='1.240 pedidos nos últimos 28 dias',evidencias=dict(fonte_dados='métricas sintéticas')),expect=dict(aceito=True)),
        dict(input=dict(texto='Não, prefiro pagar mais caro'),expect=dict(aceito=False,status=422,praticas='~PP-03'))]),
]
REVIEW_SKILL=skill('revisao-de-marketing','revisao_marketing','Revise a entrega de marketing pelas evidências; qualquer falha devolve com apontamento.',
       [dict(input=dict(evidencias=dict(achados=15,achados_com_correcao=True,paginas=50,duplicatas=0,quase_duplicatas=0,achados_paginas_geradas=0,anuncios_dentro_limites=True,
                                         hipotese_mensuravel=True,dados_estruturados_validos=True,praticas_proibidas=0,rotulo_ia=True)),expect=dict(veredito='aprovar')),
        dict(input=dict(evidencias=dict(achados=3,paginas=50,duplicatas=2)),expect=dict(veredito='devolver'))],params=dict(paginas_min=50))
SCHEMA=devkit68.SCHEMA
TOOLS=[
 dict(name='mkt-rastreio',risk='leitura',executor='interno',input=SCHEMA(dict(site='string',inicio='string')),output=SCHEMA(dict(achados='array',motivos_por_pagina='object')),
      scopes=['Editar'],limits=dict(calls_per_minute=10,timeout_s=30),cost='sem custo (local)',origin='ForgeIA · servidor HTTP efêmero em 127.0.0.1 + urllib e robotparser (Python 3.12)',license='código do ForgeIA; Python PSF'),
 dict(name='mkt-paginas',risk='escrita local',executor='interno',input=SCHEMA(dict(plantas='array',regioes='array')),output=SCHEMA(dict(paginas='array',similaridade_max='number')),
      scopes=['Editar'],limits=dict(calls_per_minute=10,timeout_s=30),cost='sem custo (local)',origin='ForgeIA · gerador a partir de CSV com shingles e Jaccard',license='código do ForgeIA'),
 dict(name='mkt-dados-estruturados',risk='leitura',executor='interno',input=SCHEMA(dict(plantas='array')),output=SCHEMA(dict(valido='boolean',problemas='array')),
      scopes=['Editar'],limits=dict(calls_per_minute=30,timeout_s=10),cost='sem custo (local)',origin='ForgeIA · JSON-LD com vocabulário schema.org conferido localmente',license='código do ForgeIA'),
 dict(name='mkt-cro',risk='leitura',executor='interno',input=SCHEMA(dict(pagina='string')),output=SCHEMA(dict(hipoteses='array',testes='array')),
      scopes=['Editar'],limits=dict(calls_per_minute=30,timeout_s=10),cost='sem custo (local)',origin='ForgeIA · statistics.NormalDist (duas proporções, teste z)',license='código do ForgeIA; Python PSF'),
 dict(name='mkt-anuncios',risk='leitura',executor='interno',input=SCHEMA(dict(oferta='object')),output=SCHEMA(dict(google='object',meta='array',rejeitados='array')),
      scopes=['Editar'],limits=dict(calls_per_minute=30,timeout_s=10),cost='sem custo (local)',origin='ForgeIA · kit70/limites_anuncios.json v1.0.0',license='código do ForgeIA'),
 dict(name='mkt-etica',risk='leitura',executor='interno',input=SCHEMA(dict(texto='string',tecnica='string',evidencias='object')),output=SCHEMA(dict(aceito='boolean',praticas='array')),
      scopes=['Editar'],limits=dict(calls_per_minute=60,timeout_s=5),cost='sem custo (local)',origin='ForgeIA · kit70/praticas_proibidas.json v1.0.0',license='código do ForgeIA'),
 dict(name='mkt-render',risk='leitura',executor='runner isolado',input=SCHEMA(dict(html='string',steps='array')),output=SCHEMA(dict(screenshot='string',steps='array')),
      scopes=['Executar'],limits=dict(calls_per_minute=6,timeout_s=60),cost='sem custo (local)',origin='Playwright 1.56.1 + Chromium do Debian no tools67',license='Apache-2.0; BSD-3-Clause'),
]
EXTERNAL_TOOLS=[
 dict(name='google-ads-api',risk='efeito externo',executor='API (59)',input=SCHEMA(dict(operations='array')),output=SCHEMA(dict(results='array')),
      scopes=['Usar conexão'],limits=dict(calls_per_minute=10,timeout_s=30),cost='conforme conta de anunciante (não contratada)',
      origin=f'Google Ads API {adapters46.GoogleAds.version}: adGroupAds:mutate (contrato local da 46, desativado)',license='termos da API do Google Ads'),
 dict(name='meta-marketing-api',risk='efeito externo',executor='API (59)',input=SCHEMA(dict(object_story_spec='object')),output=SCHEMA(dict(id='string')),
      scopes=['Usar conexão'],limits=dict(calls_per_minute=10,timeout_s=30),cost='conforme conta de anunciante (não contratada)',
      origin=f'Meta Marketing API {adapters46.MetaAds.version}: act_<id>/adcreatives (contrato local da 46, desativado)',license='termos da plataforma Meta'),
]
KIT_TOOLS=('mkt-rastreio','mkt-paginas','mkt-dados-estruturados','mkt-cro','mkt-anuncios','mkt-etica','mkt-render','tec-html5')


# --- Operação da área ----------------------------------------------------------------------------------

def render(html,steps):
    import base64
    r=devkit68.sidecar('webtest',dict(html=html,steps=steps))
    shot=r.get('screenshot') or ''
    raw=base64.b64decode(shot) if shot else b''
    return dict(ok=bool(r['ok']) and raw.startswith(b'\x89PNG'),png=raw,sha256=hashlib.sha256(raw).hexdigest(),size=len(raw),blocked=r.get('blocked'),
                browser=r.get('browser'),steps=len(r.get('steps') or []),shot=shot)


def produce(d):
    """Regenera a entrega a partir do briefing gravado (determinístico)."""
    audit=skills68.run('auditoria_seo',dict(site='horta'))
    pseo=skills68.run('paginas_programaticas',{},dict(html=True))
    files=pseo.pop('arquivos')
    generated=skills68.run('auditoria_seo',dict(paginas={k:v for k,v in files.items()}))
    art=skills68.run('conteudo_citavel',{},dict(html=True))
    cro=skills68.run('analise_cro',dict(pagina='/contato.html'))
    ads=skills68.run('variantes_anuncio',dict(oferta={}))
    return audit,pseo,files,generated,art,cro,ads


def hashes(audit,pseo,generated,art,cro,ads):
    return dict(auditoria=audit['achados_sha256'],paginas=pseo['conjunto_sha256'],paginas_auditoria=generated['achados_sha256'],artigo=art['sha256'],
                cro=sha({k:cro[k] for k in ('formulario','achados','hipoteses','testes')}),anuncios=sha({k:ads[k] for k in ('google','meta','rejeitados')}))


def manage(c,org,project,actor,cmd,version,log):
    access.check(c,project,actor,'Ler')
    rows,audit_rows=video64.records(c,project,AREA)
    op,a=cmd.op,cmd.args
    def put(d,action):
        d=dict(d,project=project,env=gateway61.ENV,actor=actor,at=time.time())
        log(c,org,actor,AREA,action,d)
        return d
    if op=='list':
        refusals=[x for x in rows.values() if x.get('kind')=='refusal']
        return dict(version=version,audit=audit_rows,enabled=gateway61.ENV=='simulation',briefing=BRIEFING,stages=STAGES,label=LABEL,
            status=skills68.status(c,org,project,'Marketing',KIT,AGENT),reviewer=skills68.status(c,org,project,'Marketing',REVIEW_KIT,REVIEWER),
            deliveries=[x for x in rows.values() if x.get('kind')=='delivery'][::-1][:10],
            refusals=[{k:x.get(k) for k in ('id','actor','origin','motivo','praticas','lista','texto_sha256','texto_tamanho')} for x in refusals][::-1][:10],
            limits=LIMITS,ethics=dict(id=ETHICS['id'],versao=ETHICS['versao'],aprovacao=ETHICS['aprovacao'],referencias=ETHICS['referencias'],conferencia=ETHICS['conferencia'],
                                       praticas=[{k:x[k] for k in ('id','nome','descricao')} for x in ETHICS['praticas']],tecnicas=ETHICS['tecnicas_eticas']),
            criteria=dict(versao=CRITERIA['versao'],origem=CRITERIA['origem'],limiares=CRITERIA['limiares'],regras=len(RULES)),ads46=ADS46,
            skills={k:v['doc'] for k,v in skills68.describe().items() if v['area']=='Marketing'})
    require(gateway61.ENV=='simulation',403,'Kit de Marketing só no perfil de simulação')
    require(cmd.expected==version,409,'Atualize a tela')
    if op=='setup':
        access.check(c,project,actor,'Editar')
        tech=tech67.manage(c,org,project,actor,SimpleNamespace(op='list',args={},expected=version),version,log)['registered']
        missing=[k for k in skills68.KIT_TECH['Marketing'] if k not in tech]
        if missing:tech67.manage(c,org,project,actor,SimpleNamespace(op='register',args=dict(types=missing),expected=version),version,log)
        main=skills68.seed(c,org,project,actor,'Marketing',PERSONA,SKILLS,TOOLS,KIT,log,verifier='rótulo de IA')
        review=skills68.seed(c,org,project,actor,'Marketing',REVIEW_PERSONA,[REVIEW_SKILL],[],REVIEW_KIT,log)
        for t in EXTERNAL_TOOLS:skills68.upsert(c,org,project,actor,'tool',t,log)
        return dict(main=main,review=review,note='Rascunhos criados. Envio, aprovação por outra pessoa e ativação em Personas e kits.')
    if op=='agents':
        access.check(c,project,actor,'Estrutura')
        return dict(rui=skills68.ensure_agent(c,org,project,actor,AGENT,'Analista','Ana',log),
                    nara=skills68.ensure_agent(c,org,project,actor,REVIEWER,'QA','Carla',log))
    if op=='evaluate':
        sk=kits57.state(c,project)['items']['skill'].get(a.get('id'))
        require(sk,404,'Skill inexistente')
        ev=skills68.record(c,org,project,actor,sk,log)
        return {k:ev[k] for k in ('name','version','score','passed','tests','ms','results')}
    if op=='ethics':
        access.check(c,project,actor,'Editar')
        text=str(a.get('texto',''))[:500]
        require(text.strip(),422,'Texto vazio')
        devkit68.authorize(c,org,project,AGENT,'mkt-etica')
        v=ethics(dict(texto=text,tecnica=a.get('tecnica') or None,evidencias=a.get('evidencias') or {},pre_selecionado=bool(a.get('pre_selecionado'))))
        if not v['aceito']:  # registra só hash e tamanho do texto recusado
            put(dict(kind='refusal',id='REC-'+uuid.uuid4().hex[:6],origin='verificação ética',**{k:v[k] for k in ('motivo','praticas','faltando','lista','texto_sha256','texto_tamanho','tecnica')}),'recusado')
        return v
    if op=='briefing':
        access.check(c,project,actor,'Editar')
        require(access.ROLES[project].get(actor)=='Autoria',403,'Briefing pela autoria')
        b=dict(BRIEFING,**{k:a[k] for k in ('titulo','objetivo','publico','gatilhos') if k in a})
        b['titulo']=gateway61.safe(str(b['titulo']))[:80]
        require(isinstance(b['gatilhos'],list) and len(b['gatilhos'])<=6,422,'Gatilhos inválidos')
        checks=[ethics(dict(texto=str(g.get('texto',''))[:300],tecnica=g.get('tecnica'),evidencias=g.get('evidencias') or {})) for g in b['gatilhos']]
        bad=[x for x in checks if not x['aceito']]
        if bad:
            r=put(dict(kind='refusal',id='REC-'+uuid.uuid4().hex[:6],origin='briefing',motivo=bad[0]['motivo'],praticas=[p for x in bad for p in x['praticas']],
                       lista=LIST_ID,texto_sha256=bad[0]['texto_sha256'],texto_tamanho=bad[0]['texto_tamanho']),'recusado')
            return dict(refused=r['motivo'],status=422,praticas=r['praticas'],lista=LIST_ID,id=r['id'])
        code='MKT-'+uuid.uuid4().hex[:6]
        return put(dict(kind='delivery',id=code,stage='Briefing',author=actor,briefing=b,etica=[{k:x[k] for k in ('tecnica','aceito','motivo')} for x in checks],
                        history=[dict(stage='Briefing',actor=actor)]),'briefing')
    d=rows.get(a.get('id'))
    require(d and d.get('kind')=='delivery',404,'Entrega inexistente')
    d=dict(d)
    if op=='generate':
        access.check(c,project,actor,'Executar')
        require(actor==d['author'],403,'Somente a autoria gera a entrega')
        require(d['stage'] in ('Briefing','Devolvida'),409,'Entrega já gerada')
        for tool in KIT_TOOLS:devkit68.authorize(c,org,project,AGENT,tool)
        audit,pseo,files,generated,art,cro,ads=produce(d)
        sample=files['/plantar/'+pseo['paginas'][0]['slug']+'.html']
        lint=tech67.analyze(c,org,project,actor,'HTML5',dict(source=sample.replace('{{BASE}}','')),version,log)
        ui=render(sample.replace('{{BASE}}',''),[dict(action='expectText',text=pseo['paginas'][0]['h1']),dict(action='screenshot')])
        ui_art=render(art['html'],[dict(action='expectText',text='Com que frequência regar a horta de varanda'),dict(action='screenshot')])
        texts=[t['texto'] for t in ads['google']['titulos']+ads['google']['descricoes']]+[v[k] for v in ads['meta'] for k in ('texto_principal','titulo','descricao')]
        banned=sum(not ethics(dict(texto=t,evidencias=dict(fonte_dados=OFFER['provas']['fonte_dados'])))['aceito'] for t in texts)
        evidence=dict(achados=audit['total'],achados_com_correcao=all(f['correcao'] and f['prioridade'] for f in audit['achados']),paginas=pseo['total'],
                      duplicatas=len(pseo['duplicatas']),quase_duplicatas=pseo['quase_duplicatas_total'],similaridade_max=pseo['similaridade_max'],
                      achados_paginas_geradas=generated['total'],anuncios_dentro_limites=ads['dentro_dos_limites'],hipotese_mensuravel=cro['hipoteses'][0]['mensuravel'],
                      dados_estruturados_validos=art['valido'],praticas_proibidas=banned,rotulo_ia=all(LABEL in x for x in (sample,art['html'],ads['rotulo'])),
                      hosts=sorted(set(audit['hosts']+generated['hosts'])),requisicoes=audit['requisicoes']+generated['requisicoes'],
                      html_lint=lint['ok'],navegador_ok=ui['ok'] and ui_art['ok'],requisicoes_bloqueadas=(ui['blocked'] or 0)+(ui_art['blocked'] or 0))
        d.update(stage='Gerada',generator=actor,agent=AGENT,label=LABEL,evidence=evidence,hashes=hashes(audit,pseo,generated,art,cro,ads),
                 audit={k:audit[k] for k in ('paginas_rastreadas','bloqueadas_robots','externos_nao_acessados','total','por_prioridade','achados','motivos_por_pagina','hosts','requisicoes','instrucoes_no_conteudo','rastreio','criterios')},
                 pseo={k:pseo[k] for k in ('total','similaridade_max','par_mais_parecido','limiar','palavras_min','fatos_min','rejeitadas','aprovado')},
                 generated_audit={k:generated[k] for k in ('paginas_rastreadas','total','sitemap','hosts')},
                 article={k:art[k] for k in ('valido','problemas','tipos','perguntas','fontes','citacoes','resposta_palavras')},
                 cro={k:cro[k] for k in ('formulario','achados','hipoteses','testes')},
                 ads={k:ads[k] for k in ('google','meta','rejeitados','dentro_dos_limites','limites')},
                 render=dict(pagina=dict(ok=ui['ok'],png_sha256=ui['sha256'],browser=ui['browser'],blocked=ui['blocked']),artigo=dict(ok=ui_art['ok'],png_sha256=ui_art['sha256'],blocked=ui_art['blocked']),
                             lint=lint['detail']))
    elif op=='files':
        require(d['stage']!='Briefing',409,'Gere a entrega antes')
        audit,pseo,files,generated,art,cro,ads=produce(d)
        same=hashes(audit,pseo,generated,art,cro,ads)==d['hashes']
        require(same,409,'Artefato regenerado diverge do registrado')
        sample=files['/plantar/'+pseo['paginas'][0]['slug']+'.html'].replace('{{BASE}}','')
        shots={}
        if a.get('screenshot'):
            shots=dict(pagina=render(sample,[dict(action='screenshot')])['shot'],artigo=render(art['html'],[dict(action='screenshot')])['shot'])
        return dict(id=d['id'],label=LABEL,same=same,relatorio_seo=report_md(audit),relatorio_cro=cro_md(cro),paginas=pseo['paginas'],amostra_html=sample,
                    artigo_html=art['html'],anuncios={k:ads[k] for k in ('google','meta','rejeitados','limites')},screenshots=shots)
    elif op=='review':
        require(d['stage']=='Gerada',409,'Revisão depois da geração')
        require(actor not in (d['author'],d['generator']),403,'Revisão por pessoa diferente da autoria e de quem gerou')
        require(access.ROLES[project].get(actor)=='QA',403,'Revisão de marketing pela Qualidade')
        rev=skills68.status(c,org,project,'Marketing',REVIEW_KIT,REVIEWER)
        eff=rev['agent'] and rev['agent']['effective']
        require(eff and eff['persona_name']=='Nara',409,'Persona revisora Nara inativa')
        auto=skills68.run('revisao_marketing',dict(evidencias=d['evidence']))
        verdict=a.get('verdict')
        require(verdict in ('aprovar','devolver'),422)
        require(verdict=='devolver' or auto['veredito']=='aprovar',409,'Revisão automática da persona devolveu: '+'; '.join(auto['apontamentos']))
        d['review']=dict(human=actor,persona='Nara',agent=REVIEWER,verdict=verdict,automatic=auto,note=str(a.get('note',''))[:200])
        d['stage']='Revisada' if verdict=='aprovar' else 'Devolvida'
    elif op=='approve':
        require(d['stage']=='Revisada',409,'Aprovação depois da revisão')
        require(access.ROLES[project].get(actor)=='Produto' and actor not in (d['author'],d['generator'],d['review']['human']),403,'Aprovação por Produto, diferente da autoria e da revisão')
        d.update(stage='Aprovada',approval=dict(actor=actor,reason=str(a.get('reason','Entrega conferida'))[:200]))
    elif op=='ads46':
        require(d['stage']=='Aprovada',403,'Somente entrega aprovada gera o contrato de anúncios')
        require(actor==d['author'],403,'Contrato de anúncios pela autoria')
        ads=skills68.run('variantes_anuncio',dict(oferta={}))
        require(sha({k:ads[k] for k in ('google','meta','rejeitados')})==d['hashes']['anuncios'],409,'Anúncios divergem dos aprovados')
        return ads_contract(ads)
    else:
        require(False,404,'Operação inexistente')
    d['history']=d['history']+[dict(stage=d['stage'],actor=actor,op=op)]
    return put(d,op)
