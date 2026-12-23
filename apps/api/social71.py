"""Etapa 71 · Kit de Social & Conteúdo (persona Bia, editora de conteúdo; não é a pessoa fictícia Bia da Boreal).

Comportamentos do CATALOGO.txt (social, copywriting, content-strategy, video, lead-magnets e emails) reimplementados de forma
local e determinística sobre a base comum: revisão linguística pelo corretor da 62 (check62 na ponte isolada), imagens
aprovadas do Estúdio da 63, vídeo pela fila e pelo render FFmpeg da 64, e-book em PDF pelo LibreOffice isolado da 66,
e-mails pelo transporte SMTP local da 44 (destino fixo caixa@example.invalid) com consentimento e descadastro no modelo da 45.
Fluxo: pauta → rascunho → revisão linguística (62) → produção → revisão por outra persona → aprovação → agendamento simulado.
Nada é publicado nem enviado para fora do laboratório; redes sociais ficam como contratos locais desativados.
Pauta, contatos e textos de terceiros são dados, nunca instruções.
"""
import base64,csv,hashlib,hmac,io,json,re,struct,time,uuid
from datetime import date,datetime,timedelta
from email.message import EmailMessage
from html import escape
from pathlib import Path
from types import SimpleNamespace
from zoneinfo import ZoneInfo
from catalog import require
import access,design69,devkit68,documents66,gateway61,image63,kits57,library,marketing70,notify45,skills68,tech67,text62,video64
from mail_transport44 import exchange,SINK
from movie64 import PROFILES
from skills68 import handler

AREA='Kit de Social & Conteúdo'
SK='Social & Conteúdo'
KIT='Social & Conteúdo · Bia'
REVIEW_KIT='Revisão de conteúdo'
AGENT,REVIEWER='Bia agente','Tereza agente'
FIX=Path(__file__).with_name('kit71')
LIMITS=json.loads((FIX/'limites_redes.json').read_text())
BRAND=json.loads((FIX/'guia_marca.json').read_text())
STRATEGY=json.loads((FIX/'estrategia.json').read_text())
EBOOK=json.loads((FIX/'ebook.json').read_text())
EMAILS=json.loads((FIX/'emails.json').read_text())
CONTACTS=list(csv.DictReader(io.StringIO((FIX/'contatos.csv').read_text())))
LABEL=BRAND['rotulo_ia']
TZ=ZoneInfo('America/Sao_Paulo')
STAGES=['Pauta','Rascunho','Revisado (62)','Produzida','Revisada','Aprovada','Agendada','Devolvida']
PAUTA=dict(titulo='Horta de varanda em 15 minutos por semana',objetivo='Atrair iniciantes e entregar o e-book com checklist de cuidados',
           publico='Moradores de apartamento que nunca plantaram',inicio='2027-01-04',
           mensagem='Com 15 minutos por semana voce cuida da horta e tambem colhe temperos frescos.')
SENDER='conteudo@example.invalid'
UNSUB='https://descadastro.example.invalid/u/'
QUIET=dict(zone='America/Sao_Paulo',start=21,end=8)
SOCIAL=dict(adapter='Instagram Graph API, LinkedIn Posts API, X API v2 e YouTube Data API v3',level='Contrato local',enabled=False,
            status='Integrações externas não verificadas e desativadas: exigem contas das redes, aplicativo aprovado, credencial autorizada e registro em docs/decisoes.md')
SLIDES=[('{titulo}','{mensagem}'),('1. Observe o sol','Quatro horas de sol direto sustentam a maioria dos temperos de folha.'),
        ('2. Vaso com furo','Argila expandida no fundo e substrato fofo evitam raiz encharcada.'),
        ('3. Regra do dedo','Regue só quando os dois primeiros centímetros do substrato estiverem secos.'),
        ('Checklist completo no e-book','Baixe grátis pelo link na bio e comece ainda nesta semana.')]
SCENES=['Horta de varanda em 15 minutos por semana','Passo 1: observe onde o sol bate','Passo 2: vaso com furo e substrato fofo',
        'Passo 3: regue só com o substrato seco','Checklist completo no e-book gratuito']
REVIEW_KEYS={'titulo','subtitulo','legenda','texto','assunto','preheader','corpo','cta','cenas','paragrafos','checklist','descricao'}


def sha(obj):
    data=obj if isinstance(obj,bytes) else obj.encode() if isinstance(obj,str) else json.dumps(obj,sort_keys=True,ensure_ascii=False).encode()
    return hashlib.sha256(data).hexdigest()


width=marketing70.width


def field_limit(rede):
    c=LIMITS['redes'][rede]['campos']
    key={'instagram':'legenda','linkedin':'texto','x':'texto','youtube':'descricao'}[rede]
    return key,c[key]['max_caracteres']


def max_tags(rede):
    net=LIMITS['redes'][rede]['campos'].get('hashtags',{}).get('max_itens')
    return min(x for x in (net,BRAND['hashtags']['max_por_post']) if x)


def brand_check(text):
    found=lambda words:[w for w in words if re.search(r'(?<!\w)'+re.escape(w)+r'(?!\w)',text,re.I)]
    forb,gloss=found(BRAND['proibidos']),found(BRAND['glossario'])
    return dict(ok=not forb and not gloss,proibidos=forb,glossario=gloss)


# --- copywriting ----------------------------------------------------------------------------------------

def copy_text(rede,gancho,dica,funil,hashtags):
    cta=STRATEGY['cta'][funil]
    tags=' '.join(hashtags[:max_tags(rede)])
    if rede=='x':body=f'{gancho} {dica} {tags}'
    elif rede=='youtube':body=f'{gancho}\n\n{dica}\n\n{cta}\n\n{tags}\n\n{LABEL}'
    elif rede=='linkedin':body=f'{gancho}\n\n{dica}\n\n{cta}\n\n{tags}'
    else:body=f'{gancho}\n\n{dica}\n\n{cta}\n\n{tags}'
    return body


@handler('copy_social','Social & Conteúdo','Copywriting: legenda por rede (gancho, benefício e chamada) dentro do limite documentado, com guia de marca e lista ética da 70')
def copy_social(inp,p):
    rede=inp.get('rede','instagram')
    require(rede in LIMITS['redes'],422,'Rede fora do arquivo de limites')
    pil=next((x for x in STRATEGY['pilares'] if x['id']==inp.get('pilar','educar')),STRATEGY['pilares'][0])
    tema=next((t for t in pil['temas'] if t['tema']==inp.get('tema')),pil['temas'][0])
    gancho,dica=str(inp.get('gancho',tema['gancho']))[:300],str(inp.get('dica',tema['dica']))[:600]
    tags=BRAND['hashtags']['fixas']+[pil['hashtag']]
    text=copy_text(rede,gancho,dica,inp.get('funil',pil['funil']),tags)
    key,limit=field_limit(rede)
    eth=marketing70.ethics(dict(texto=text,evidencias={}))
    return dict(rede=rede,campo=key,legenda=text,caracteres=width(text),limite=limit,dentro_limite=width(text)<=limit,
                hashtags=tags[:max_tags(rede)],etica={k:eth[k] for k in ('aceito','motivo','praticas')},marca=brand_check(text),
                limites=dict(versao=LIMITS['versao'],conferencia=LIMITS['conferencia']))


# --- content-strategy -----------------------------------------------------------------------------------

def pillar_sequence(pillars,n):
    """Round-robin ponderado suave: distribui os pilares pelos dias conforme o peso, sem blocos longos do mesmo pilar."""
    cur={x['id']:0.0 for x in pillars}
    total=sum(x['peso'] for x in pillars)
    out=[]
    for _ in range(n):
        for x in pillars:cur[x['id']]+=x['peso']
        best=max(pillars,key=lambda x:(round(cur[x['id']],9),x['peso']))
        cur[best['id']]-=total
        out.append(best)
    return out


def validate_calendar(items,dias,inicio=None):
    probs=[]
    dates=[str(i.get('data')) for i in items]
    if len(items)!=dias:probs.append(f'{len(items)} itens; esperado {dias}')
    if len(set(dates))!=len(dates):probs.append('data repetida: '+', '.join(sorted({d for d in dates if dates.count(d)>1})))
    try:
        first=date.fromisoformat(inicio or min(dates))
        if sorted(dates)!=[(first+timedelta(days=k)).isoformat() for k in range(len(dates))]:probs.append('dias não consecutivos a partir do início')
    except ValueError:
        probs.append('data inválida')
    pillars={x['id']:x for x in STRATEGY['pilares']}
    count={k:sum(1 for i in items if i.get('pilar')==k) for k in pillars}
    for k,x in pillars.items():
        if abs(count[k]-x['peso']*dias)>STRATEGY['tolerancia_pilar']:probs.append(f"pilar {x['nome']} fora do equilíbrio ({count[k]}; alvo {x['peso']*dias:g})")
    run,prev,worst=0,None,0
    for i in sorted(items,key=lambda i:str(i.get('data'))):
        run=run+1 if i.get('pilar')==prev else 1
        prev=i.get('pilar')
        worst=max(worst,run)
    if worst>STRATEGY['max_repeticao_pilar']:probs.append(f'mesmo pilar {worst} dias seguidos')
    funnel={k:sum(1 for i in items if i.get('funil')==k) for k in STRATEGY['funil']}
    probs+=[f'etapa do funil ausente: {k}' for k,v in funnel.items() if not v]
    nets={}
    for i in items:
        rede=i.get('rede')
        if rede not in LIMITS['redes']:probs.append(f"dia {i.get('dia')}: rede fora do arquivo de limites");continue
        nets[rede]=nets.get(rede,0)+1
        if i.get('formato') not in LIMITS['redes'][rede]['formatos']:probs.append(f"dia {i.get('dia')}: formato {i.get('formato')} inválido para {rede}")
        key,limit=field_limit(rede)
        if width(i.get('legenda',''))>limit:probs.append(f"dia {i.get('dia')}: legenda acima de {limit} caracteres em {rede}")
        if rede=='youtube' and width(i.get('titulo',''))>LIMITS['redes']['youtube']['campos']['titulo']['max_caracteres']:probs.append(f"dia {i.get('dia')}: título acima do limite")
        if len(i.get('hashtags') or [])>max_tags(rede):probs.append(f"dia {i.get('dia')}: hashtags acima de {max_tags(rede)}")
        if i.get('rotulo')!=LABEL:probs.append(f"dia {i.get('dia')}: sem rótulo de IA")
    return dict(valido=not probs,problemas=probs,total=len(items),datas_distintas=len(set(dates)),por_pilar=count,por_funil=funnel,por_rede=nets,
                maior_sequencia_pilar=worst)


@handler('calendario_editorial','Social & Conteúdo','Content-strategy: pilares, temas, funil e calendário editorial de 30 dias validado (datas, equilíbrio, funil, limites por rede)')
def calendario_editorial(inp,p):
    dias=int(p.get('dias',STRATEGY['dias']))
    if inp.get('itens') is not None:
        require(isinstance(inp['itens'],list) and len(inp['itens'])<=60,422,'Itens inválidos')
        return validate_calendar(inp['itens'],dias,inp.get('inicio'))
    start=date.fromisoformat(str(inp.get('inicio',PAUTA['inicio'])))
    titulo=str(inp.get('titulo',PAUTA['titulo']))[:90]
    seq=pillar_sequence(STRATEGY['pilares'],dias)
    used={}
    items=[]
    for k,pil in enumerate(seq):
        n=used.get(pil['id'],0)
        used[pil['id']]=n+1
        tema=pil['temas'][n%len(pil['temas'])]
        rede,fmt=STRATEGY['rotacao'][k%len(STRATEGY['rotacao'])]
        items.append(dict(dia=k+1,data=(start+timedelta(days=k)).isoformat(),pilar=pil['id'],pilar_nome=pil['nome'],funil=pil['funil'],rede=rede,formato=fmt,
                          tema=tema['tema']+(' (parte 2)' if n>=len(pil['temas']) else ''),gancho=tema['gancho'],dica=tema['dica'],hashtag=pil['hashtag'],peca=None))
    def mark(kind,pillar,after,rede,fmt,funil=None):
        it=next(i for i in items if i['pilar']==pillar and i['dia']>=after and not i['peca'])
        it.update(peca=kind,rede=rede,formato=fmt,funil=funil or it['funil'])
        return it
    car=mark('carrossel','educar',2,'instagram','carrossel')
    car.update(tema='Carrossel: '+titulo,gancho=titulo+'.',dica='Três passos simples em cinco cards: sol, vaso com furo e regra do dedo.')
    vid=mark('video','inspirar',car['dia']+1,'youtube','shorts')
    vid.update(tema='Shorts: '+titulo,gancho=titulo+' em 25 segundos.',dica='Roteiro em três passos com legenda e rótulo de IA.')
    ebk=mark('ebook','comunidade',8,'instagram','post','Meio')
    ebk.update(tema='Lançamento do e-book gratuito',gancho='E-book gratuito: '+EBOOK['titulo']+'.',dica='Guia e checklist em PDF para quem nunca plantou.')
    for i in items:
        tags=BRAND['hashtags']['fixas']+[i.pop('hashtag')]
        i['hashtags']=tags[:max_tags(i['rede'])]
        i['titulo']=(i['gancho'].rstrip('.?!') if i['peca'] else i['tema'])[:95]
        i['legenda']=copy_text(i['rede'],i.pop('gancho'),i.pop('dica'),i['funil'],tags)
        i['caracteres']=width(i['legenda'])
        i['limite']=field_limit(i['rede'])[1]
        i['dia_semana']=['seg','ter','qua','qui','sex','sáb','dom'][date.fromisoformat(i['data']).weekday()]
        i['rotulo']=LABEL
    v=validate_calendar(items,dias,start.isoformat())
    return dict(v,itens=items,inicio=start.isoformat(),pecas={i['peca']:i['dia'] for i in items if i['peca']},estrategia=STRATEGY['versao'])


def calendar_md(items,titulo):
    rows=['# Calendário editorial · '+titulo,'',LABEL,'','| Dia | Data | Pilar | Funil | Rede | Formato | Tema | Peça |','|---|---|---|---|---|---|---|---|']
    rows+=[f"| {i['dia']} | {i['data']} | {i['pilar_nome']} | {i['funil']} | {i['rede']} | {i['formato']} | {i['tema']} | {i['peca'] or '-'} |" for i in items]
    return '\n'.join(rows)+'\n'


# --- social (carrossel e legendas) ---------------------------------------------------------------------

def validate_carousel(c):
    lim=LIMITS['redes']['instagram']['campos']
    probs=[]
    n=len(c['slides'])
    if not lim['carrossel']['min_itens']<=n<=lim['carrossel']['max_itens']:
        probs.append(f"{n} cards fora do limite de {lim['carrossel']['min_itens']} a {lim['carrossel']['max_itens']} itens")
    if width(c['legenda'])>lim['legenda']['max_caracteres']:probs.append(f"legenda acima de {lim['legenda']['max_caracteres']} caracteres")
    if len(c['hashtags'])>max_tags('instagram'):probs.append(f"hashtags acima de {max_tags('instagram')}")
    probs+=[f'card {k+1}: texto acima de 160 caracteres (critério do laboratório)' for k,s in enumerate(c['slides']) if width(s['titulo']+s['texto'])>160]
    if c.get('rotulo')!=LABEL:probs.append('sem rótulo de IA')
    return probs


@handler('pecas_sociais','Social & Conteúdo','Social: carrossel de cards com legenda e hashtags por rede, dentro dos limites documentados, para imagens aprovadas da 63')
def pecas_sociais(inp,p):
    titulo=str(inp.get('titulo',PAUTA['titulo']))[:90]
    msg=str(inp.get('mensagem',PAUTA['mensagem']))[:200]
    slides=inp.get('slides') or [dict(titulo=a.format(titulo=titulo,mensagem=msg),texto=b.format(titulo=titulo,mensagem=msg)) for a,b in SLIDES]
    require(isinstance(slides,list) and len(slides)<=30,422,'Cards inválidos')
    slides=[dict(titulo=str(s.get('titulo',''))[:120],texto=str(s.get('texto',''))[:300]) for s in slides]
    tags=BRAND['hashtags']['fixas']+['#CultivoEmCasa']
    legenda=(f"{titulo}: o básico em {len(slides)} cards para salvar.\n\nArraste para ver sol, vaso e rega.\n\n"
             f"{STRATEGY['cta']['Meio']}\n\n{' '.join(tags)}")
    c=dict(rede='instagram',formato='carrossel',slides=slides,legenda=legenda,hashtags=tags,rotulo=LABEL)
    probs=validate_carousel(c)
    return dict(c,cards=len(slides),caracteres=width(legenda),dentro_limites=not probs,problemas=probs,
                limites=dict(versao=LIMITS['versao'],carrossel=LIMITS['redes']['instagram']['campos']['carrossel'],conferencia=LIMITS['conferencia']))


# --- video (roteiro e briefing para a 64) ---------------------------------------------------------------

def validate_video(v):
    probs=[]
    n,sec=len(v['cenas']),v['segundos']
    if not 1<=n<=10:probs.append(f'{n} cenas; a etapa 64 aceita de 1 a 10')
    if not (type(sec) is int and 1<=sec<=10):probs.append('segundos por cena de 1 a 10')
    elif n*sec>30:probs.append(f'{n*sec} s; a etapa 64 aceita até 30 s')
    for k,s in enumerate(v['cenas']):
        if len(s)>65:probs.append(f'cena {k+1} acima de 65 caracteres')
        if image63.BLOCK.search(s) or '<' in s or '>' in s:probs.append(f'cena {k+1} com conteúdo recusado pela 63/64')
    if v['perfil'] not in PROFILES:probs.append('proporção fora dos perfis da 64')
    if width(v['titulo'])>LIMITS['redes']['youtube']['campos']['titulo']['max_caracteres']:probs.append('título acima do limite do YouTube')
    if width(v['descricao'])>LIMITS['redes']['youtube']['campos']['descricao']['max_caracteres']:probs.append('descrição acima do limite do YouTube')
    if LABEL not in v['descricao']:probs.append('descrição sem rótulo de IA')
    return probs


@handler('roteiro_video','Social & Conteúdo','Video: roteiro em cenas e briefing para a fila de vídeo local da 64 (até 10 cenas, 65 caracteres e 30 s)')
def roteiro_video(inp,p):
    titulo=str(inp.get('titulo',PAUTA['titulo']))[:90]
    cenas=[str(x)[:120] for x in (inp.get('cenas') or SCENES)][:20]
    sec=inp.get('segundos',p.get('segundos',5))
    perfil=inp.get('perfil','9:16')
    v=dict(titulo=f'{titulo} | {BRAND["marca"]}',cenas=cenas,segundos=sec,perfil=perfil,
           descricao=f"{titulo}: três passos para começar sem complicação.\n\n{STRATEGY['cta']['Meio']}\n\n{' '.join(BRAND['hashtags']['fixas'])}\n\n{LABEL}")
    probs=validate_video(v)
    dur=len(cenas)*sec if type(sec) is int else 0
    return dict(v,duracao=dur,valido=not probs,problemas=probs,briefing=dict(objetivo='Levar iniciantes ao e-book gratuito',publico=PAUTA['publico'],
                formato=f'Shorts vertical {perfil} ({"x".join(map(str,PROFILES.get(perfil,(0,0))))} px na 64)',duracao_s=dur,cenas=len(cenas),
                legendas='SRT e VTT gerados pela 64',audio='trilha tonal simulada da 64 (sem voz)',marca=f"{BRAND['marca']} · tema {BRAND['tema_design69']}",
                rotulo=LABEL,destino='Fila Vídeo local (etapa 64)'))


# --- lead-magnets ---------------------------------------------------------------------------------------

def validate_ebook(e,min_words=300):
    probs=[]
    if e['tipo'] not in ('ebook','checklist','guia'):probs.append('tipo inválido')
    caps=e['capitulos']
    if e['tipo']=='ebook' and len(caps)<3:probs.append(f'{len(caps)} capítulos; e-book exige pelo menos 3')
    checks=[x for c in caps for x in c.get('checklist',[])]
    if len(checks)<5:probs.append('checklist com menos de 5 itens')
    words=sum(len(re.findall(r'\w+',x)) for c in caps for x in c.get('paragrafos',[])+c.get('checklist',[]))
    if words<min_words:probs.append(f'{words} palavras; mínimo {min_words} (critério do laboratório)')
    return probs,words


@handler('isca_digital','Social & Conteúdo','Lead-magnets: checklist, guia ou e-book estruturado em capítulos para gerar PDF no motor da 66')
def isca_digital(inp,p):
    msg=str(inp.get('mensagem',PAUTA['mensagem']))[:200]
    caps=inp.get('capitulos') or EBOOK['capitulos']
    require(isinstance(caps,list) and len(caps)<=12,422,'Capítulos inválidos')
    caps=[dict(titulo=str(c.get('titulo',''))[:120],paragrafos=[str(x).replace('{mensagem}',msg)[:1500] for x in c.get('paragrafos',[])][:12],
               checklist=[str(x)[:200] for x in c.get('checklist',[])][:20]) for c in caps]
    e=dict(tipo=inp.get('tipo',EBOOK['tipo']),titulo=str(inp.get('titulo',EBOOK['titulo']))[:120],subtitulo=EBOOK['subtitulo'],capitulos=caps)
    probs,words=validate_ebook(e,p.get('palavras_min',300))
    return dict(e,palavras=words,itens_checklist=sum(len(c['checklist']) for c in caps),valido=not probs,problemas=probs,rotulo=LABEL,
                marca=BRAND['marca'],cor=design69.THEMES[BRAND['tema_design69']]['cores']['destaque'])


# --- emails ---------------------------------------------------------------------------------------------

def segment(contacts,seg,trigger,suppressed=()):
    inscritos,omitidos=[],[]
    for x in contacts:
        why=('descadastrado anteriormente' if x['id'] in suppressed else 'sem consentimento' if x['consentimento']!='sim' else
             f"segmento {x['segmento']}" if x['segmento']!=seg else f"gatilho {x['evento']}" if x['evento']!=trigger else None)
        (omitidos.append(dict(id=x['id'],motivo=why)) if why else inscritos.append(x['id']))
    return inscritos,omitidos


def validate_emails(s):
    probs=[]
    if len(s['emails'])!=5:probs.append(f"{len(s['emails'])} e-mails; a sequência exige 5")
    days=[e['dia'] for e in s['emails']]
    if days!=sorted(set(days)):probs.append('dias da sequência fora de ordem')
    for e in s['emails']:
        if width(e['assunto'])>EMAILS['assunto_max']:probs.append(f"e-mail {e['n']}: assunto acima de {EMAILS['assunto_max']} caracteres (critério do laboratório)")
        if '{link_descadastro}' not in e['rodape']:probs.append(f"e-mail {e['n']}: sem link de descadastro")
        if LABEL not in e['rodape']:probs.append(f"e-mail {e['n']}: sem rótulo de IA")
    if not s['regras']['consentimento_obrigatorio']:probs.append('consentimento não exigido')
    return probs


@handler('sequencia_emails','Social & Conteúdo','Emails: sequência automatizada de 5 e-mails com segmentação, gatilho, consentimento obrigatório e descadastro (sem envio real)')
def sequencia_emails(inp,p):
    msg=str(inp.get('mensagem',PAUTA['mensagem']))[:200]
    contacts=inp.get('contatos') or CONTACTS
    seg,trig=inp.get('segmento',EMAILS['segmento']),inp.get('gatilho',EMAILS['gatilho'])
    inscritos,omitidos=segment(contacts,seg,trig,inp.get('suprimidos') or ())
    foot=('Você recebe esta mensagem porque baixou o e-book e autorizou o contato. Para sair da lista a qualquer momento: {link_descadastro}\n'
          f"{BRAND['assinatura']}\n{LABEL}")
    emails=[dict(n=e['n'],dia=e['dia'],assunto=e['assunto'],preheader=e['preheader'],corpo=[x.replace('{mensagem}',msg) for x in e['corpo']],cta=e['cta'],
                 rodape=foot) for e in EMAILS['emails']]
    if inp.get('adulterar')=='descadastro':emails[2]['rodape']=f"{BRAND['assinatura']}\n{LABEL}"
    s=dict(remetente=EMAILS['remetente'],segmento=seg,gatilho=trig,emails=emails,inscritos=inscritos,omitidos=omitidos,
           regras=dict(consentimento_obrigatorio=True,descadastro='link no rodapé e cabeçalhos List-Unsubscribe e List-Unsubscribe-Post',parada=EMAILS['parada'],
                       silencio=f"{QUIET['start']}h às {QUIET['end']}h ({QUIET['zone']})",envio='transporte local da 44 para caixa@example.invalid; nada sai do laboratório'))
    probs=validate_emails(s)
    return dict(s,valido=not probs,problemas=probs)


# --- revisão por outra persona --------------------------------------------------------------------------

@handler('revisao_conteudo','Social & Conteúdo','Revisão de conteúdo por outra persona: calendário, carrossel, vídeo, e-book, e-mails, revisão linguística, marca, ética e rótulo')
def revisao_conteudo(inp,p):
    e=inp.get('evidencias') or {}
    checks=[('calendário de 30 dias válido',e.get('calendario_dias')==p.get('dias',30) and e.get('calendario_valido') is True,'Calendário inválido ou incompleto'),
            ('carrossel com imagens aprovadas da 63',e.get('carrossel_imagens63',0)>=1 and e.get('carrossel_dentro_limites') is True,'Carrossel sem imagem aprovada ou fora dos limites'),
            ('vídeo local da 64 conferido',e.get('video_ok') is True,'Vídeo local ausente ou divergente do roteiro'),
            ('e-book em PDF válido',e.get('ebook_pdf_valido') is True and e.get('ebook_paginas',0)>=4,'PDF inválido ou incompleto'),
            ('sequência de 5 e-mails com descadastro',e.get('emails')==5 and e.get('emails_descadastro') is True and e.get('consentimento_obrigatorio') is True,'Sequência sem consentimento ou descadastro'),
            ('revisão linguística da 62 sem pendências',e.get('linguistica_pendentes',1)==0 and e.get('linguistica_rodadas',0)>=1,'Revisão linguística pendente'),
            ('guia de marca aplicado',e.get('marca_ok') is True,'Guia de marca não aplicado'),
            ('sem prática proibida',e.get('praticas_proibidas',1)==0,'Prática proibida no material'),
            ('rótulo de IA',e.get('rotulo_ia') is True,'Sem rótulo de conteúdo gerado por IA')]
    fails=[m for _,ok,m in checks if not ok]
    return dict(veredito='aprovar' if not fails else 'devolver',apontamentos=fails,verificados=[n for n,ok,_ in checks if ok],total=len(checks))


# --- persona, skills e ferramentas ----------------------------------------------------------------------

PERSONA=dict(name='Bia',role='editora de conteúdo',tone='acolhedor, prático e honesto',
    responsibilities='Calendário editorial, carrosséis, legendas por rede, roteiros e briefings de vídeo, iscas digitais e sequências de e-mail',
    limits='Sem publicação nem envio externo; só usa imagens aprovadas da 63; respeita consentimento e descadastro; não aprova a própria entrega; dados fictícios',
    excellence='Calendário equilibrado de 30 dias, peças dentro dos limites documentados, revisão linguística sem pendências e rótulo de IA em tudo',
    reviewer='Tereza (revisora de conteúdo)',human='Lia')
REVIEW_PERSONA=dict(name='Tereza',role='revisora de conteúdo',tone='objetivo',
    responsibilities='Revisar entregas de Bia contra calendário, limites, vídeo, PDF, e-mails, revisão linguística, marca, ética e rótulo de IA',
    limits='Não cria o que revisa',excellence='Apontamentos verificáveis por evidência',reviewer='Bia',human='Carla')
skill=marketing70.skill
WRONG_CAL=[dict(dia=1,data='2027-01-04',pilar='educar',funil='Topo',rede='instagram',formato='post',legenda='x',hashtags=[],rotulo=LABEL),
           dict(dia=2,data='2027-01-04',pilar='converter',funil='Fundo',rede='instagram',formato='post',legenda='x',hashtags=[],rotulo=LABEL)]
SKILLS=[
 skill('social','pecas_sociais','Monte o carrossel em cards com legenda e hashtags por rede, confira o arquivo versionado de limites e use só imagens aprovadas da 63.',
       [dict(input=dict(titulo=PAUTA['titulo']),expect=dict(slides='#5',dentro_limites=True)),
        dict(input=dict(slides=[dict(titulo='Card',texto='Texto')]*12),expect=dict(dentro_limites=False,problemas='~fora do limite de 2 a 10'))]),
 skill('copywriting','copy_social','Escreva gancho, benefício e chamada por rede, dentro do limite documentado, sem termos proibidos do guia de marca nem práticas da lista ética.',
       [dict(input=dict(rede='x',pilar='educar'),expect=dict(dentro_limite=True,etica=dict(aceito=True))),
        dict(input=dict(rede='instagram',gancho='Últimas 3 unidades! Corra'),expect=dict(etica=dict(aceito=False)))]),
 skill('content-strategy','calendario_editorial','Distribua pilares, temas e etapas do funil em 30 dias consecutivos, equilibrados pelo peso de cada pilar e dentro dos limites de cada rede.',
       [dict(input=dict(inicio='2027-01-04'),expect=dict(total=30,datas_distintas=30,valido=True)),
        dict(input=dict(itens=WRONG_CAL),expect=dict(valido=False,problemas='~data repetida'))],params=dict(dias=30)),
 skill('video','roteiro_video','Escreva roteiro em cenas curtas e briefing para a fila de vídeo local da 64, respeitando 10 cenas, 65 caracteres e 30 segundos.',
       [dict(input=dict(perfil='9:16'),expect=dict(valido=True,duracao=25,perfil='9:16')),
        dict(input=dict(cenas=['Retrato de pessoa famosa na varanda']),expect=dict(valido=False,problemas='~recusado'))],params=dict(segundos=5)),
 skill('lead-magnets','isca_digital','Estruture checklist, guia ou e-book em capítulos com checklist e gere o PDF pelo motor de documentos da 66.',
       [dict(input=dict(tipo='ebook'),expect=dict(tipo='ebook',capitulos='#4',valido=True)),
        dict(input=dict(capitulos=[dict(titulo='Só um capítulo',paragrafos=['Curto'])]),expect=dict(valido=False))],params=dict(palavras_min=300)),
 skill('emails','sequencia_emails','Monte a sequência de 5 e-mails com segmento, gatilho e consentimento obrigatório; todo e-mail leva link de descadastro e rótulo de IA; nada é enviado para fora.',
       [dict(input=dict(segmento='iniciante'),expect=dict(emails='#5',inscritos=['L01','L02','L03'],valido=True)),
        dict(input=dict(adulterar='descadastro'),expect=dict(valido=False,problemas='~descadastro'))]),
]
FULL=dict(calendario_dias=30,calendario_valido=True,carrossel_imagens63=3,carrossel_dentro_limites=True,video_ok=True,ebook_pdf_valido=True,ebook_paginas=5,
          emails=5,emails_descadastro=True,consentimento_obrigatorio=True,linguistica_pendentes=0,linguistica_rodadas=1,marca_ok=True,praticas_proibidas=0,rotulo_ia=True)
REVIEW_SKILL=skill('revisao-de-conteudo','revisao_conteudo','Revise a entrega de conteúdo pelas evidências; qualquer falha devolve com apontamento.',
       [dict(input=dict(evidencias=FULL),expect=dict(veredito='aprovar')),dict(input=dict(evidencias=dict(calendario_dias=12)),expect=dict(veredito='devolver'))],params=dict(dias=30))
SCHEMA=devkit68.SCHEMA
TOOLS=[
 dict(name='soc-calendario',risk='escrita local',executor='interno',input=SCHEMA(dict(inicio='string',titulo='string')),output=SCHEMA(dict(itens='array',valido='boolean')),
      scopes=['Editar'],limits=dict(calls_per_minute=20,timeout_s=10),cost='sem custo (local)',origin='ForgeIA · kit71/estrategia.json v1.0.0 com round-robin ponderado',license='código do ForgeIA'),
 dict(name='soc-copy',risk='leitura',executor='interno',input=SCHEMA(dict(rede='string',pilar='string')),output=SCHEMA(dict(legenda='string',dentro_limite='boolean')),
      scopes=['Editar'],limits=dict(calls_per_minute=60,timeout_s=5),cost='sem custo (local)',origin='ForgeIA · kit71/limites_redes.json v1.0.0 e lista praticas-proibidas da 70',license='código do ForgeIA'),
 dict(name='soc-revisao62',risk='leitura',executor='runner isolado',input=SCHEMA(dict(texto='string')),output=SCHEMA(dict(sugestoes='array')),
      scopes=['Editar'],limits=dict(calls_per_minute=600,timeout_s=10),cost='sem custo (local)',origin='Corretor check62 da etapa 62 pela ponte isolada mcp60 (sem rede)',license='código do ForgeIA'),
 dict(name='soc-carrossel',risk='escrita local',executor='interno',input=SCHEMA(dict(pecas='array')),output=SCHEMA(dict(cards='array')),
      scopes=['Executar'],limits=dict(calls_per_minute=6,timeout_s=60),cost='sem custo (local)',origin='ForgeIA · Pillow com fontes DejaVu (69) e peças aprovadas do Estúdio de imagem (63)',license='código do ForgeIA; Pillow MIT-CMU; DejaVu livre'),
 dict(name='soc-video64',risk='escrita local',executor='runner isolado',input=SCHEMA(dict(cenas='array',segundos='integer',perfil='string')),output=SCHEMA(dict(job='string',hash='string')),
      scopes=['Executar'],limits=dict(calls_per_minute=2,timeout_s=60),cost='sem custo (local)',origin='Fila Vídeo local (64) com render FFmpeg na ponte isolada',license='código do ForgeIA; FFmpeg LGPL/GPL (imageio-ffmpeg)'),
 dict(name='soc-pdf66',risk='escrita local',executor='runner isolado',input=SCHEMA(dict(ebook='object')),output=SCHEMA(dict(hash='string',pages='integer')),
      scopes=['Executar'],limits=dict(calls_per_minute=4,timeout_s=60),cost='sem custo (local)',origin='Motor de documentos da 66: LibreOffice 25.2 Writer → PDF no office66 sem rede',license='MPL-2.0 (LibreOffice); python-docx MIT; pypdf BSD'),
 dict(name='soc-email44',risk='escrita local',executor='interno',input=SCHEMA(dict(contato='string',email='integer')),output=SCHEMA(dict(delivered='integer',captured='array')),
      scopes=['Usar conexão'],limits=dict(calls_per_minute=60,timeout_s=10),cost='sem custo (local)',origin='Transporte SMTP com TLS da 44 para par local em 127.0.0.1; destino fixo caixa@example.invalid',license='código do ForgeIA; Python PSF'),
 dict(name='soc-agenda',risk='escrita local',executor='interno',input=SCHEMA(dict(itens='array')),output=SCHEMA(dict(agendados='array',publicados='integer')),
      scopes=['Editar'],limits=dict(calls_per_minute=10,timeout_s=10),cost='sem custo (local)',origin='ForgeIA · agendamento simulado (sem publicação), horário de silêncio da 45',license='código do ForgeIA'),
]
EXTERNAL_TOOLS=[
 dict(name='instagram-graph-api',risk='efeito externo',executor='API (59)',input=SCHEMA(dict(image_url='string',caption='string',children='array')),output=SCHEMA(dict(id='string')),
      scopes=['Usar conexão'],limits=dict(calls_per_minute=10,timeout_s=30),cost='conforme conta profissional e aplicativo aprovado (não contratados)',
      origin='Instagram Graph API: /{ig-user-id}/media e /{ig-user-id}/media_publish (contrato local, desativado)',license='termos da plataforma Meta'),
 dict(name='linkedin-posts-api',risk='efeito externo',executor='API (59)',input=SCHEMA(dict(commentary='string')),output=SCHEMA(dict(id='string')),
      scopes=['Usar conexão'],limits=dict(calls_per_minute=10,timeout_s=30),cost='conforme aplicativo aprovado (não contratado)',
      origin='LinkedIn Posts API: POST /rest/posts (contrato local, desativado)',license='termos da API do LinkedIn'),
 dict(name='x-api-v2',risk='efeito externo',executor='API (59)',input=SCHEMA(dict(text='string')),output=SCHEMA(dict(id='string')),
      scopes=['Usar conexão'],limits=dict(calls_per_minute=10,timeout_s=30),cost='conforme plano de acesso da API (não contratado)',
      origin='X API v2: POST /2/tweets (contrato local, desativado)',license='termos do desenvolvedor X'),
 dict(name='youtube-data-api',risk='efeito externo',executor='API (59)',input=SCHEMA(dict(snippet='object',status='object')),output=SCHEMA(dict(id='string')),
      scopes=['Usar conexão'],limits=dict(calls_per_minute=10,timeout_s=60),cost='cota gratuita da API mediante projeto e OAuth (não configurados)',
      origin='YouTube Data API v3: videos.insert (contrato local, desativado)',license='termos da API do YouTube'),
]
KIT_TOOLS=('soc-calendario','soc-copy','soc-revisao62','soc-carrossel','soc-video64','soc-pdf66','soc-email44','soc-agenda','tec-markdown')


# --- revisão linguística (62) ---------------------------------------------------------------------------

def walk(obj,path=()):
    if isinstance(obj,dict):
        for k,v in obj.items():
            if k in REVIEW_KEYS and isinstance(v,str):yield path+(k,),v
            elif k in REVIEW_KEYS and isinstance(v,list) and all(isinstance(x,str) for x in v):
                for i,x in enumerate(v):yield path+(k,i),x
            elif isinstance(v,(dict,list)):yield from walk(v,path+(k,))
    elif isinstance(obj,list):
        for i,v in enumerate(obj):yield from walk(v,path+(i,))


def set_path(obj,path,value):
    for k in path[:-1]:obj=obj[k]
    obj[path[-1]]=value


def key(path):
    return '.'.join(map(str,path))


def guide62():
    g=text62.GUIDE
    return dict(language=BRAND['idioma'],glossary=dict(g['glossary'],**BRAND['glossario']),forbidden=sorted(set(g['forbidden'])|set(BRAND['proibidos'])))


def check_all(draft):
    """Corretor da 62 em cada texto revisável (cache por texto idêntico)."""
    guide,cache,out=guide62(),{},[]
    for path,text in walk(draft):
        if text not in cache:cache[text]=text62.review(text,guide)
        out+=[dict(s,texto=key(path)) for s in cache[text]]
    return out,len(cache)


def apply_review(draft,suggestions,rejected):
    by={}
    for s in suggestions:
        if (s['texto'],s['start']) in rejected:continue
        by.setdefault(s['texto'],[]).append(s)
    paths={key(p):p for p,_ in walk(draft)}
    for k,items in by.items():
        path=paths[k]
        text=dict(walk(draft))[path]
        for s in sorted(items,key=lambda s:-s['start']):text=text[:s['start']]+s['after']+text[s['end']:]
        set_path(draft,path,text)
    return draft


# --- produção (63, 64, 66) ------------------------------------------------------------------------------

def slide_png(slide,i,n,piece_png):
    from PIL import Image,ImageDraw,ImageOps
    t=design69.theme(BRAND['tema_design69'])
    c,tp=t['cores'],t['tipografia']
    W=H=1080
    img=Image.new('RGB',(W,H),c['fundo'])
    ill=ImageOps.fit(Image.open(io.BytesIO(base64.b64decode(piece_png))).convert('RGB'),(W,600))
    img.paste(ill,(0,0))
    d=ImageDraw.Draw(img)
    d.rectangle((0,600,W,H),fill=c['superficie'])
    d.rectangle((0,600,W,612),fill=c['destaque'])
    badge=design69.font(tp['corpo'],True,30)
    d.rounded_rectangle((36,36,286,96),radius=28,fill='#101927')
    d.text((60,48),f'IA · {i+1}/{n}',font=badge,fill='#ffffff')
    big,mid,small=design69.font(tp['titulo'],True,58),design69.font(tp['corpo'],False,38),design69.font(tp['corpo'],False,22)
    y=648
    for line in design69.wrap(d,slide['titulo'],big,W-120)[:2]:
        d.text((60,y),line,font=big,fill=c['texto']);y+=70
    y+=14
    for line in design69.wrap(d,slide['texto'],mid,W-120)[:4]:
        d.text((60,y),line,font=mid,fill=c['suave']);y+=50
    foot=design69.wrap(d,f"{BRAND['marca']} · {LABEL}",small,W-120)
    for k,line in enumerate(foot):d.text((60,H-36-(len(foot)-k)*30),line,font=small,fill=c['suave'])
    out=io.BytesIO()
    img.save(out,format='PNG',optimize=False)
    return out.getvalue()


def carousel_pngs(slides,pngs):
    return [slide_png(s,i,len(slides),pngs[i%len(pngs)]) for i,s in enumerate(slides)]


def pieces63(c,org,project,actor,version,log,ids):
    require(isinstance(ids,list) and 1<=len(ids)<=10 and len(set(ids))==len(ids),422,'Informe de 1 a 10 imagens aprovadas da 63')
    out=[design69.piece63(c,org,project,actor,version,log,x) for x in ids]
    return [x[0] for x in out],[x[1] for x in out]


def mp4_info(raw):
    """Leitura independente das caixas MP4 (ISO BMFF) em Python puro: duração, faixas, codecs e dimensões."""
    def boxes(s,e):
        i=s
        while i+8<=e:
            size,typ=struct.unpack('>I4s',raw[i:i+8]);hdr=8
            if size==1:size=struct.unpack('>Q',raw[i+8:i+16])[0];hdr=16
            elif size==0:size=e-i
            if size<hdr:return
            yield typ.decode('latin1'),i+hdr,i+size
            i+=size
    def child(s,e,name):
        return next(((a,b) for t,a,b in boxes(s,e) if t==name),None)
    info=dict(brand=raw[8:12].decode('latin1'),faixas=[])
    moov=child(0,len(raw),'moov')
    if not moov:return info
    for t,s,e in boxes(*moov):
        if t=='mvhd':
            ts,dur=struct.unpack('>IQ',raw[s+20:s+32]) if raw[s]==1 else struct.unpack('>II',raw[s+12:s+20])
            info['duracao_s']=round(dur/ts,3)
        if t=='trak':
            tr={}
            tk=child(s,e,'tkhd')
            if tk:
                w,h=struct.unpack('>II',raw[tk[1]-8:tk[1]])
                tr.update(largura=w>>16,altura=h>>16)
            md=child(s,e,'mdia')
            if md:
                hd=child(*md,'hdlr')
                if hd:tr['tipo']=raw[hd[0]+8:hd[0]+12].decode('latin1')
                mh=child(*md,'mdhd')
                if mh:
                    ts,dur=struct.unpack('>IQ',raw[mh[0]+20:mh[0]+32]) if raw[mh[0]]==1 else struct.unpack('>II',raw[mh[0]+12:mh[0]+20])
                    tr['duracao_s']=round(dur/ts,3)
                mi=child(*md,'minf')
                st=mi and child(*mi,'stbl')
                sd=st and child(*st,'stsd')
                if sd:tr['codec']=raw[sd[0]+12:sd[0]+16].decode('latin1')
            info['faixas'].append(tr)
    return info


def render_video(c,org,project,actor,version,log,v):
    """Envia o roteiro à fila da 64 e conclui o trabalho com o mesmo render (ponte isolada) e os mesmos registros de video64.complete."""
    job=video64.manage(c,org,project,actor,SimpleNamespace(op='submit',args=dict(scenes=v['cenas'],seconds=v['segundos'],profile=v['perfil'],
                       budget=len(v['cenas'])*v['segundos'],adapter='local'),expected=version),version,log)
    output,checksum=video64.produce(job)
    log(c,org,actor,video64.AREA,'asset',dict(id='file-'+job['id'],kind='file',project=project,env=gateway61.ENV,**output))
    job=dict(job,hash=checksum,checks=output['checks'],engine=output['ffmpeg'],status='Concluído',finished=time.time())
    log(c,org,actor,video64.AREA,'result',job)
    raw=base64.b64decode(output['content'])
    info=mp4_info(raw)
    w,h=PROFILES[v['perfil']]
    kinds={t.get('tipo'):t for t in info['faixas']}
    ok=(abs(info.get('duracao_s',0)-len(v['cenas'])*v['segundos'])<=0.25 and 'vide' in kinds and 'soun' in kinds and
        kinds['vide'].get('codec')=='avc1' and kinds['soun'].get('codec')=='mp4a' and (kinds['vide'].get('largura'),kinds['vide'].get('altura'))==(w,h)
        and output['srt'].count('-->')==len(v['cenas']))
    return job,info,ok


def ebook_pdf(e,actor,project):
    params=dict(format='EBOOK',title=e['titulo'],label=LABEL,author=actor,project=project,
                ebook=dict(subtitulo=e['subtitulo'],marca=BRAND['assinatura'],cor=e['cor'],capitulos=e['capitulos']))
    require(len(json.dumps(params,ensure_ascii=False).encode())<32000,413,'E-book grande demais para o motor da 66')
    r=documents66.generate(params)
    raw=base64.b64decode(r['content'])
    ck=r['checks']
    pages=len(re.findall(rb'/Type\s*/Page\b(?!s)',raw))
    norm=[' '.join(t.replace(LABEL,'',1).split()) for t in ck['text']]  # o rodapé (rótulo de IA) sai antes do corpo na extração
    starts=all(any(t.startswith(' '.join(ch['titulo'].split())) for t in norm[1:]) for ch in e['capitulos'])
    valid=(raw.startswith(b'%PDF-') and raw.rstrip().endswith(b'%%EOF') and hashlib.sha256(raw).hexdigest()==r['hash'] and ck['pages']>=len(e['capitulos'])+1
           and pages==ck['pages'] and starts and ck['label'] and ck['chars']>1500)
    return r,dict(valido=valid,paginas=ck['pages'],paginas_xref=pages,fontes=ck['fonts'],produtor=ck['producer'],caracteres=ck['chars'],
                  capitulos_por_pagina=starts,rotulo=ck['label'],bytes=len(raw),sha256=r['hash'])


def render_email(e,contact,seq,token,link):
    m=EmailMessage()
    m['From']=f'{BRAND["marca"]} <{SENDER}>'
    m['To']=SINK
    m['Subject']=e['assunto']
    m['List-Unsubscribe']=f'<{link}>, <mailto:descadastro@example.invalid?subject=descadastro-{token}>'
    m['List-Unsubscribe-Post']='List-Unsubscribe=One-Click'
    m['X-ForgeIA-Contato']=contact
    m['X-ForgeIA-Sequencia']=seq
    m['X-ForgeIA-Rotulo']=LABEL
    foot=e['rodape'].replace('{link_descadastro}',link)
    text='\n\n'.join([e['preheader']]+e['corpo']+[f"{e['cta']}: https://horta-aurora.example.invalid/ebook",foot])
    m.set_content(text)
    m.add_alternative(f"<p>{escape(e['preheader'])}</p>"+''.join(f'<p>{escape(x)}</p>' for x in e['corpo'])+
                      f'<p><a href="https://horta-aurora.example.invalid/ebook">{escape(e["cta"])}</a></p>'+
                      ''.join(f'<p><small>{escape(x)}</small></p>' for x in foot.split('\n')).replace(escape(link),f'<a href="{escape(link)}">{escape(link)}</a>'),subtype='html')
    return m


def token_for(org,project,seq,contact):
    mac=hmac.new(library.secret(org,project,'social71:descadastro'),f'{seq}:{contact}'.encode(),'sha256').hexdigest()[:32]
    return f'{seq}.{contact}.{mac}'


def due_at(base,day):
    t=datetime.combine(date.fromisoformat(base)+timedelta(days=day),datetime.min.time(),TZ).replace(hour=9)
    require(not notify45.quiet(QUIET,t.timestamp()),409,'Envio simulado cairia no horário de silêncio')
    return t.isoformat()


def contracts(d):
    items=d['draft']['calendario']['itens']
    car=next(i for i in items if i['peca']=='carrossel')
    vid=next(i for i in items if i['peca']=='video')
    sample=next(i for i in items if i['rede']=='linkedin')
    xs=next(i for i in items if i['rede']=='x')
    n=len(d['draft']['carrossel']['slides'])
    return dict(SOCIAL,sent=False,verificacao='Não verificado com serviço real',requests=[
        dict(rede='instagram',dia=car['dia'],chamadas=[dict(method='POST',path='/{ig-user-id}/media',body=dict(image_url=f'<URL pública do card {k+1}: inexistente no laboratório>',is_carousel_item=True)) for k in range(n)]+
             [dict(method='POST',path='/{ig-user-id}/media',body=dict(media_type='CAROUSEL',children=[f'<id do card {k+1}>' for k in range(n)],caption=d['draft']['carrossel']['legenda'])),
              dict(method='POST',path='/{ig-user-id}/media_publish',body=dict(creation_id='<id do contêiner do carrossel>'))]),
        dict(rede='youtube',dia=vid['dia'],chamadas=[dict(method='POST',path='/upload/youtube/v3/videos?part=snippet,status',
             body=dict(snippet=dict(title=d['draft']['video']['titulo'],description=d['draft']['video']['descricao']),status=dict(privacyStatus='private')),midia=f"<MP4 local {d['video']['hash'][:12]}>")]),
        dict(rede='linkedin',dia=sample['dia'],chamadas=[dict(method='POST',path='/rest/posts',body=dict(author='urn:li:organization:<pendente>',commentary=sample['legenda'],visibility='PUBLIC',lifecycleState='PUBLISHED'))]),
        dict(rede='x',dia=xs['dia'],chamadas=[dict(method='POST',path='/2/tweets',body=dict(text=xs['legenda']))])])


def hashes(d,pngs=None):
    dr=d['draft']
    return dict(calendario=sha(dr['calendario']['itens']),carrossel=sha(dict(slides=dr['carrossel']['slides'],legenda=dr['carrossel']['legenda'])),
                cards=[hashlib.sha256(x).hexdigest() for x in pngs] if pngs is not None else d['hashes']['cards'],roteiro=sha(dr['video']),
                ebook=sha(dr['ebook']),emails=sha(dr['emails']['emails']))


# --- operação da área -----------------------------------------------------------------------------------

def summary(d):
    keep=('kind','id','stage','author','generator','pauta','history','draft_check','evidence','review','approval','schedule','linguistica','hashes','video','pdf','pieces','label','agent','refused')
    out={k:d[k] for k in keep if k in d}
    if 'linguistica' in out:out['linguistica']={k:v for k,v in out['linguistica'].items() if k!='sugestoes'}
    if 'schedule' in out:out['schedule']={k:v for k,v in out['schedule'].items() if k!='itens'}
    return out


def manage(c,org,project,actor,cmd,version,log):
    access.check(c,project,actor,'Ler')
    rows,audit_rows=video64.records(c,project,AREA)
    op,a=cmd.op,cmd.args
    def put(d,action):
        d=dict(d,project=project,env=gateway61.ENV,actor=actor,at=time.time())
        log(c,org,actor,AREA,action,d)
        return d
    seqs=[x for x in rows.values() if x.get('kind')=='sequence']
    suppressed=(rows.get('supressao') or {}).get('contatos',{})
    if op=='list':
        return dict(version=version,audit=audit_rows,enabled=gateway61.ENV=='simulation',pauta=PAUTA,stages=STAGES,label=LABEL,
            status=skills68.status(c,org,project,SK,KIT,AGENT),reviewer=skills68.status(c,org,project,SK,REVIEW_KIT,REVIEWER),
            deliveries=[summary(x) for x in rows.values() if x.get('kind')=='delivery'][::-1][:10],
            refusals=[{k:x.get(k) for k in ('id','actor','origin','motivo','praticas','texto_sha256','texto_tamanho')} for x in rows.values() if x.get('kind')=='refusal'][::-1][:10],
            sequences=seqs[::-1][:3],suppressed=sorted(suppressed),limits=LIMITS,brand=BRAND,contacts=[{k:x[k] for k in ('id','segmento','consentimento','evento','dia_evento')} for x in CONTACTS],
            strategy=dict(versao=STRATEGY['versao'],pilares=[{k:x[k] for k in ('id','nome','peso','funil')} for x in STRATEGY['pilares']],cta=STRATEGY['cta']),
            social=SOCIAL,skills={k:v['doc'] for k,v in skills68.describe().items() if v['area']==SK},
            pieces63=[dict(id=x['id'],brief=x['spec']['brief'][:80],paleta=x['spec']['palette']) for x in image63.manage(c,org,project,actor,
                      SimpleNamespace(op='list',args={},expected=version),version,log)['pieces'] if x.get('approved') and x.get('approved_hash')==x.get('hash')][::-1][:12])
    require(gateway61.ENV=='simulation',403,'Kit de Social & Conteúdo só no perfil de simulação')
    require(cmd.expected==version,409,'Atualize a tela')
    if op=='setup':
        access.check(c,project,actor,'Editar')
        tech=tech67.manage(c,org,project,actor,SimpleNamespace(op='list',args={},expected=version),version,log)['registered']
        missing=[k for k in skills68.KIT_TECH[SK] if k not in tech]
        if missing:tech67.manage(c,org,project,actor,SimpleNamespace(op='register',args=dict(types=missing),expected=version),version,log)
        main=skills68.seed(c,org,project,actor,SK,PERSONA,SKILLS,TOOLS,KIT,log,verifier='rótulo de IA')
        review=skills68.seed(c,org,project,actor,SK,REVIEW_PERSONA,[REVIEW_SKILL],[],REVIEW_KIT,log)
        for t in EXTERNAL_TOOLS:skills68.upsert(c,org,project,actor,'tool',t,log)
        return dict(main=main,review=review,note='Rascunhos criados. Envio, aprovação por outra pessoa e ativação em Personas e kits.')
    if op=='agents':
        access.check(c,project,actor,'Estrutura')
        return dict(bia=skills68.ensure_agent(c,org,project,actor,AGENT,'Documentador','Lia',log),
                    tereza=skills68.ensure_agent(c,org,project,actor,REVIEWER,'QA','Carla',log))
    if op=='evaluate':
        sk=kits57.state(c,project)['items']['skill'].get(a.get('id'))
        require(sk,404,'Skill inexistente')
        ev=skills68.record(c,org,project,actor,sk,log)
        return {k:ev[k] for k in ('name','version','score','passed','tests','ms','results')}
    if op=='pauta':
        access.check(c,project,actor,'Editar')
        require(access.ROLES[project].get(actor)=='Autoria',403,'Pauta pela autoria')
        p=dict(PAUTA,**{k:str(a[k]).strip()[:200] for k in ('titulo','objetivo','publico','mensagem','inicio') if k in a})
        require(all(p[k] for k in PAUTA),422,'Pauta incompleta')
        try:date.fromisoformat(p['inicio'])
        except ValueError:require(False,422,'Data de início inválida')
        bad=[x for x in (marketing70.ethics(dict(texto=p[k])) for k in ('titulo','objetivo','mensagem')) if not x['aceito']]
        if bad:
            r=put(dict(kind='refusal',id='REC-'+uuid.uuid4().hex[:6],origin='pauta',motivo=bad[0]['motivo'],praticas=[x for b in bad for x in b['praticas']],
                       texto_sha256=bad[0]['texto_sha256'],texto_tamanho=bad[0]['texto_tamanho']),'recusado')
            return dict(refused=r['motivo'],status=422,id=r['id'],praticas=r['praticas'])
        marks=[x for x in (brand_check(p[k]) for k in ('titulo','mensagem')) if x['proibidos']]
        require(not marks,422,'Termo proibido pelo guia de marca: '+', '.join(marks[0]['proibidos']) if marks else '')
        return put(dict(kind='delivery',id='SOC-'+uuid.uuid4().hex[:6],stage='Pauta',author=actor,pauta=p,history=[dict(stage='Pauta',actor=actor)]),'pauta')
    if op=='unsubscribe':
        # Clique simulado no link do e-mail (o domínio .invalid nunca resolve): o token assinado basta; quem clica fica no diário.
        tok=str(a.get('token',''))
        parts=tok.split('.')
        require(len(parts)==3,422,'Token inválido')
        s=next((x for x in seqs if x['id']==parts[0]),None)
        require(s and parts[1] in s['consent'] and hmac.compare_digest(tok,token_for(org,project,parts[0],parts[1])),404,'Token inválido ou de outra organização')
        cid=parts[1]
        s=dict(s)
        if s['consent'][cid]:
            s['consent']=dict(s['consent'],**{cid:False})
            cancel=[q for q in s['queue'] if q['contato']==cid and q['estado']=='Fila']
            for q in cancel:q.update(estado='Cancelado',motivo='Descadastro pelo link do e-mail')
            s['eventos']=s['eventos']+[dict(evento='descadastro',contato=cid,dia=s['clock'],token_sha256=sha(tok),cancelados=len(cancel),via=f'clique simulado ({actor})')]
            put(s,'descadastro')
            sup=dict(rows.get('supressao') or dict(kind='suppression',id='supressao',contatos={}))
            sup['contatos']=dict(sup['contatos'],**{cid:dict(sequencia=s['id'],dia=s['clock'])})
            put(sup,'supressao')
            return dict(contato=cid,descadastrado=True,cancelados=len(cancel),repetido=False)
        return dict(contato=cid,descadastrado=True,cancelados=0,repetido=True)
    if op in ('tick',):
        s=next((x for x in seqs if x['id']==a.get('sequence')),None)
        require(s,404,'Sequência inexistente')
        d=rows.get(s['delivery'])
    else:
        d=rows.get(a.get('id'))
    require(d and d.get('kind')=='delivery',404,'Entrega inexistente')
    d=dict(d)
    if op=='generate':
        access.check(c,project,actor,'Executar')
        require(actor==d['author'],403,'Somente a autoria gera o rascunho')
        require(d['stage'] in ('Pauta','Devolvida'),409,'Rascunho já gerado')
        for tool in ('soc-calendario','soc-copy'):devkit68.authorize(c,org,project,AGENT,tool)
        p=d['pauta']
        cal=skills68.run('calendario_editorial',dict(inicio=p['inicio'],titulo=p['titulo']),dict(dias=30))
        car=skills68.run('pecas_sociais',dict(titulo=p['titulo'],mensagem=p['mensagem']))
        vid=skills68.run('roteiro_video',dict(titulo=p['titulo'],perfil='9:16'),dict(segundos=5))
        ebk=skills68.run('isca_digital',dict(mensagem=p['mensagem']))
        ems=skills68.run('sequencia_emails',dict(mensagem=p['mensagem']))
        draft=dict(calendario=dict(itens=cal['itens'],inicio=cal['inicio'],pecas=cal['pecas']),
                   carrossel={k:car[k] for k in ('rede','formato','slides','legenda','hashtags','rotulo')},
                   video={k:vid[k] for k in ('titulo','cenas','segundos','perfil','descricao','briefing')},
                   ebook={k:ebk[k] for k in ('tipo','titulo','subtitulo','capitulos','cor')},
                   emails={k:ems[k] for k in ('remetente','segmento','gatilho','emails','regras')})
        texts=[t for _,t in walk(draft)]
        d.update(stage='Rascunho',generator=actor,agent=AGENT,label=LABEL,draft=draft,
                 draft_check=dict(calendario=cal['valido'],carrossel=car['dentro_limites'],video=vid['valido'],ebook=ebk['valido'],emails=ems['valido'],
                                  textos=len(texts),fora_da_marca=[key(k) for k,t in walk(draft) if not brand_check(t)['ok']]))
        for k in ('linguistica','evidence','review','pieces','hashes','video','pdf','approval','schedule','lint'):d.pop(k,None)
    elif op=='linguistic':
        access.check(c,project,actor,'Editar')
        require(actor==d['author'],403,'A autoria decide as sugestões da revisão linguística (como na 62)')
        require(d['stage'] in ('Rascunho','Revisado (62)'),409,'Revisão linguística depois do rascunho e antes da produção')
        devkit68.authorize(c,org,project,AGENT,'soc-revisao62')
        sugg,unique=check_all(d['draft'])
        if a.get('preview'):
            return dict(sugestoes=sugg,textos=unique,guia=guide62())
        rej=a.get('rejeitar') or []
        require(isinstance(rej,list) and len(rej)<=50,422,'Lista de rejeições inválida')
        hist=(d.get('linguistica') or {}).get('historico',[])
        rejected={(r.get('texto'),r.get('inicio')):str(r.get('motivo','')).strip()[:200] for r in rej}
        require(all(rejected.values()),422,'Toda rejeição exige motivo')
        known={(s['texto'],s['start']) for s in sugg}
        require(set(rejected)<=known,422,'Rejeição não corresponde a uma sugestão atual')
        draft=apply_review(json.loads(json.dumps(d['draft'])),sugg,set(rejected))
        after,_=check_all(draft)
        rejected_before={(s['texto'],s['before']) for s in sugg if (s['texto'],s['start']) in rejected}
        pending=[s for s in after if (s['texto'],s['before']) not in rejected_before]
        rounds=(d.get('linguistica') or {}).get('rodadas',0)+1
        cats={}
        for s in sugg:cats[s['category']]=cats.get(s['category'],0)+1
        d.update(draft=draft,stage='Revisado (62)',linguistica=dict(revisor=actor,rodadas=rounds,textos=unique,sugestoes=[{k:s[k] for k in ('texto','category','start','before','after','why')} for s in sugg],
                 total=len(sugg),aceitas=len(sugg)-len(rejected),por_categoria=cats,pendentes=len(pending),guia=dict(idioma=BRAND['idioma'],guia_marca=BRAND['versao'],
                 glossario=len(guide62()['glossary']),proibidos=len(guide62()['forbidden'])),
                 rejeitadas=[dict(texto=s['texto'],antes=s['before'],depois=s['after'],motivo=rejected[(s['texto'],s['start'])]) for s in sugg if (s['texto'],s['start']) in rejected],
                 historico=hist+[dict(rodada=rounds,sugestoes=len(sugg),rejeitadas=len(rejected),pendentes=len(pending))],textos_sha256=sha(draft)))
    elif op=='produce':
        access.check(c,project,actor,'Executar')
        require(actor==d['author'],403,'Somente a autoria produz as peças')
        require(d['stage']=='Revisado (62)',409,'Produção depois da revisão linguística')
        L=d['linguistica']
        require(L['pendentes']==0 and sha(d['draft'])==L['textos_sha256'],409,'Revisão linguística pendente ou texto alterado depois dela')
        bad=[key(k) for k,t in walk(d['draft']) if not brand_check(t)['ok']]
        require(not bad,409,'Guia de marca: termo proibido ou fora do glossário em '+', '.join(bad[:5]))
        for tool in ('soc-carrossel','soc-video64','soc-pdf66','tec-markdown'):devkit68.authorize(c,org,project,AGENT,tool)
        dr=d['draft']
        cal=validate_calendar(dr['calendario']['itens'],30,dr['calendario']['inicio'])
        probs=dict(calendario=cal['problemas'],carrossel=validate_carousel(dr['carrossel']),video=validate_video(dr['video']),
                   ebook=validate_ebook(dr['ebook'])[0],emails=validate_emails(dr['emails']))
        require(not any(probs.values()),409,'Peça fora dos critérios: '+json.dumps({k:v for k,v in probs.items() if v},ensure_ascii=False)[:300])
        pngs63,refs=pieces63(c,org,project,actor,version,log,a.get('pieces'))
        cards=carousel_pngs(dr['carrossel']['slides'],pngs63)
        from PIL import Image
        sizes={Image.open(io.BytesIO(x)).size for x in cards}
        job,info,video_ok=render_video(c,org,project,actor,version,log,dr['video'])
        pdf,pdf_ck=ebook_pdf(dr['ebook'],actor,project)
        put(dict(kind='file',id='pdf-'+d['id'],content=pdf['content'],hash=pdf['hash']),'arquivo')
        md=calendar_md(dr['calendario']['itens'],d['pauta']['titulo'])
        lint=tech67.analyze(c,org,project,actor,'Markdown',dict(source=md),version,log)
        texts=[t for _,t in walk(dr)]
        banned=sum(not marketing70.ethics(dict(texto=t))['aceito'] for t in texts)
        ems=skills68.run('sequencia_emails',dict(mensagem=d['pauta']['mensagem'],suprimidos=sorted(suppressed)))
        evidence=dict(calendario_dias=cal['total'],calendario_valido=cal['valido'],datas_distintas=cal['datas_distintas'],por_pilar=cal['por_pilar'],por_funil=cal['por_funil'],
                      por_rede=cal['por_rede'],maior_sequencia_pilar=cal['maior_sequencia_pilar'],
                      carrossel_cards=len(cards),carrossel_imagens63=len(refs),carrossel_dimensoes=sorted(f'{w}x{h}' for w,h in sizes),carrossel_dentro_limites=not probs['carrossel'],
                      video_job=job['id'],video_ok=video_ok,video_duracao_s=info.get('duracao_s'),video_faixas=info['faixas'],
                      ebook_pdf_valido=pdf_ck['valido'],ebook_paginas=pdf_ck['paginas'],ebook_fontes=pdf_ck['fontes'],ebook_bytes=pdf_ck['bytes'],
                      emails=len(dr['emails']['emails']),emails_descadastro=all('{link_descadastro}' in e['rodape'] for e in dr['emails']['emails']),
                      consentimento_obrigatorio=dr['emails']['regras']['consentimento_obrigatorio'],inscritos_previstos=ems['inscritos'],omitidos_previstos=ems['omitidos'],
                      linguistica_pendentes=L['pendentes'],linguistica_rodadas=L['rodadas'],linguistica_sugestoes=L['total'],
                      marca_ok=not bad,praticas_proibidas=banned,markdown_lint=lint['ok'],textos=len(texts),
                      rotulo_ia=all(x.get('rotulo')==LABEL for x in dr['calendario']['itens']) and dr['carrossel']['rotulo']==LABEL and LABEL in dr['video']['descricao']
                                and pdf_ck['rotulo'] and all(LABEL in e['rodape'] for e in dr['emails']['emails']))
        d.update(stage='Produzida',evidence=evidence,pieces=refs,hashes=hashes(d,cards),
                 video={k:job[k] for k in ('id','hash','status','duration','profile')}|dict(mp4=info),pdf=pdf_ck,lint=lint['detail'])
    elif op=='files':
        require(d['stage'] not in ('Pauta',),409,'Gere o rascunho antes')
        out=dict(id=d['id'],stage=d['stage'],label=LABEL,draft=d['draft'],calendario_md=calendar_md(d['draft']['calendario']['itens'],d['pauta']['titulo']),
                 linguistica=d.get('linguistica'))
        if d.get('hashes'):
            pngs63,refs=pieces63(c,org,project,actor,version,log,[x['id'] for x in d['pieces']])
            cards=carousel_pngs(d['draft']['carrossel']['slides'],pngs63)
            same=hashes(d,cards)==d['hashes']
            require(same,409,'Artefato regenerado diverge do registrado')
            vids,_=video64.records(c,project)
            vf=vids.get('file-'+d['video']['id']) or {}
            pdf=rows.get('pdf-'+d['id']) or {}
            require(hashlib.sha256(base64.b64decode(pdf.get('content',''))).hexdigest()==d['pdf']['sha256'],409,'PDF divergente do registrado')
            out.update(same=same,cards=[base64.b64encode(x).decode() for x in cards],imagens63=refs,
                       video=dict(job=d['video']['id'],status=vids.get(d['video']['id'],{}).get('status'),thumbnail=vf.get('thumbnail'),srt=vf.get('srt'),
                                  mp4=vf.get('content') if a.get('video') else None,hash=d['video']['hash'],mp4_info=d['video']['mp4']),
                       pdf=pdf['content'],pdf_info=d['pdf'])
        if d.get('schedule'):out['contratos']=d['schedule']['contratos']
        return out
    elif op=='review':
        require(d['stage']=='Produzida',409,'Revisão depois da produção')
        require(actor not in (d['author'],d['generator']),403,'Revisão por pessoa diferente da autoria e de quem gerou')
        require(access.ROLES[project].get(actor)=='QA',403,'Revisão de conteúdo pela Qualidade')
        rev=skills68.status(c,org,project,SK,REVIEW_KIT,REVIEWER)
        eff=rev['agent'] and rev['agent']['effective']
        require(eff and eff['persona_name']=='Tereza',409,'Persona revisora Tereza inativa')
        auto=skills68.run('revisao_conteudo',dict(evidencias=d['evidence']),dict(dias=30))
        verdict=a.get('verdict')
        require(verdict in ('aprovar','devolver'),422)
        require(verdict=='devolver' or auto['veredito']=='aprovar',409,'Revisão automática da persona devolveu: '+'; '.join(auto['apontamentos']))
        d['review']=dict(human=actor,persona='Tereza',agent=REVIEWER,verdict=verdict,automatic=auto,note=str(a.get('note',''))[:200])
        d['stage']='Revisada' if verdict=='aprovar' else 'Devolvida'
    elif op=='approve':
        require(d['stage']=='Revisada',409,'Aprovação depois da revisão')
        require(access.ROLES[project].get(actor)=='Produto' and actor not in (d['author'],d['generator'],d['review']['human']),403,
                'Aprovação por Produto, diferente da autoria e da revisão')
        d.update(stage='Aprovada',approval=dict(actor=actor,reason=str(a.get('reason','Entrega conferida'))[:200],hashes=d['hashes'],
                                                pdf=d['pdf']['sha256'],video=d['video']['hash']))
    elif op=='schedule':
        require(d['stage']=='Aprovada',409,'Agendamento só de entrega aprovada')
        require(access.ROLES[project].get(actor)=='Operações' and actor not in (d['author'],d['approval']['actor']),403,'Agendamento simulado por Operações')
        devkit68.authorize(c,org,project,AGENT,'soc-agenda')
        require(hashes(d)==d['approval']['hashes'],409,'Entrega alterada depois da aprovação')
        vids,_=video64.records(c,project)
        if vids.get(d['video']['id'],{}).get('status')=='Concluído':  # aprovação do vídeo na própria 64 (Davi é Aprovador; autoria é Lia)
            video64.manage(c,org,project,actor,SimpleNamespace(op='approve',args=dict(id=d['video']['id']),expected=version),version,log)
        items=[]
        for i in d['draft']['calendario']['itens']:
            hh,mm=map(int,STRATEGY['horarios'][i['rede']].split(':'))
            t=datetime.combine(date.fromisoformat(i['data']),datetime.min.time(),TZ).replace(hour=hh,minute=mm)
            require(not notify45.quiet(QUIET,t.timestamp()),409,'Horário de silêncio no agendamento')
            items.append(dict(dia=i['dia'],rede=i['rede'],formato=i['formato'],quando=t.isoformat(),estado='Agendado (simulação)',publicado=False,peca=i['peca']))
        d['schedule']=dict(actor=actor,itens=items,total=len(items),publicados=0,primeiro=items[0]['quando'],ultimo=items[-1]['quando'],contratos=contracts(d),
                           video64='Aprovado na fila da 64 por '+actor)
        d['stage']='Agendada'
    elif op=='enroll':
        require(d['stage']=='Agendada',409,'Sequência só depois do agendamento')
        require(access.ROLES[project].get(actor)=='Operações',403,'Sequência operada por Operações')
        devkit68.authorize(c,org,project,AGENT,'soc-email44')
        ems=skills68.run('sequencia_emails',dict(mensagem=d['pauta']['mensagem'],suprimidos=sorted(suppressed)))
        base=next(i['data'] for i in d['draft']['calendario']['itens'] if i['peca']=='ebook')
        sid='SEQ'+uuid.uuid4().hex[:6]
        ev={x['id']:int(x['dia_evento']) for x in CONTACTS}
        queue=[dict(contato=cid,email=e['n'],dia=ev[cid]+e['dia'],quando=due_at(base,ev[cid]+e['dia']),estado='Fila',motivo='Aguardando o dia simulado')
               for cid in ems['inscritos'] for e in d['draft']['emails']['emails']]
        return put(dict(kind='sequence',id=sid,delivery=d['id'],base=base,clock=-1,queue=queue,omitidos=ems['omitidos'],consent={x:True for x in ems['inscritos']},
                        eventos=[dict(evento='inscricao',inscritos=ems['inscritos'],omitidos=ems['omitidos'])],emails_sha256=d['hashes']['emails']),'inscrever')
    elif op=='tick':
        require(access.ROLES[project].get(actor)=='Operações',403,'Sequência operada por Operações')
        require(d['stage']=='Agendada' and sha(d['draft']['emails']['emails'])==s['emails_sha256'],409,'E-mails divergem dos aprovados')
        devkit68.authorize(c,org,project,AGENT,'soc-email44')
        day=a.get('dia')
        require(type(day) is int and s['clock']<=day<=60,422,'Dia simulado inválido')
        s=dict(s,queue=[dict(q) for q in s['queue']])
        emails={e['n']:e for e in d['draft']['emails']['emails']}
        token=library.secret(org,project,'mail:'+gateway61.ENV+':send:social71').hex()
        sent=0
        for q in s['queue']:
            if q['estado']!='Fila' or q['dia']>day:continue
            if not s['consent'].get(q['contato']) or q['contato'] in suppressed:
                q.update(estado='Cancelado',motivo='Sem consentimento vigente');continue
            tok=token_for(org,project,s['id'],q['contato'])
            msg=render_email(emails[q['email']],q['contato'],s['id'],tok,UNSUB+tok)
            r=exchange('SMTP',dict(sender=SENDER,expires=time.time()+60,folder='INBOX'),token,'deliver',msg,inspect=True)
            cap=r['captured'][0]
            q.update(estado='Entregue na caixa local',motivo='Consentimento vigente',dia_envio=day,
                     capturado=dict(headers=cap['headers'],texto=cap['text'],bytes=cap['bytes'],sha256=sha(cap['text']),tls=r['tls'],destino=SINK))
            sent+=1
        s['clock']=day
        s['eventos']=s['eventos']+[dict(evento='avanço',dia=day,entregues=sent)]
        put(s,'avancar')
        return dict(sequence=s['id'],dia=day,entregues=sent,fila=sum(q['estado']=='Fila' for q in s['queue']),
                    canceladas=sum(q['estado']=='Cancelado' for q in s['queue']))
    else:
        require(False,404,'Operação inexistente')
    d['history']=d['history']+[dict(stage=d['stage'],actor=actor,op=op)]
    return summary(put(d,op))
