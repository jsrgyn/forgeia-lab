"""Etapa 83 (complemento) · Biblioteca de arquivos local: inspeção, OCR, XML/XSD/WSDL, OpenAPI, legados e landing pages.
Parsers e conversores rodam no office66 (sem rede, somente leitura, limites de memória e processos).
Originais nunca são alterados; cada resultado é uma cópia com relatório de conversão."""
import base64,hashlib,html,io,json,re,time,uuid,zipfile
import access,documents66,gateway61,kits57
from catalog import require,digest

AREA='Biblioteca de arquivos'
ENV=gateway61.ENV
# Matriz real: o que este laboratório faz por formato. "indisponível" sempre com motivo.
CAPABILITIES={
 'TXT':dict(ler='sim',editar='cópia',criar='sim',converter='Markdown',exportar='TXT'),
 'MD':dict(ler='sim',editar='cópia',criar='sim',converter='—',exportar='MD'),
 'CSV':dict(ler='codificação, delimitador, cabeçalho e tipos',editar='mapeamento de colunas',criar='sim',converter='CSV protegido',exportar='CSV sem fórmulas ativas'),
 'TSV':dict(ler='codificação, cabeçalho e tipos',editar='mapeamento de colunas',criar='sim',converter='CSV protegido',exportar='CSV sem fórmulas ativas'),
 'JSON':dict(ler='estrutura',editar='—',criar='—',converter='—',exportar='—'),
 'YAML':dict(ler='safe_load, sem objetos',editar='—',criar='—',converter='—',exportar='—'),
 'DOCX':dict(ler='inspeção da 66',editar='revisão da 66',criar='geração da 66',converter='PDF',exportar='DOCX, PDF'),
 'XLSX':dict(ler='inspeção da 66',editar='fórmulas preservadas',criar='geração da 66',converter='CSV',exportar='XLSX, CSV'),
 'PPTX':dict(ler='inspeção da 66',editar='—',criar='geração da 66',converter='—',exportar='PPTX'),
 'DOC':dict(ler='conversão isolada para DOCX',editar='na cópia DOCX',criar='indisponível: formato legado',converter='DOCX',exportar='DOCX'),
 'XLS':dict(ler='conversão isolada para XLSX',editar='na cópia XLSX',criar='indisponível: formato legado',converter='XLSX',exportar='XLSX'),
 'PPT':dict(ler='indisponível: LibreOffice Impress não instalado (exigiria atualizar o LibreOffice validado)',editar='indisponível',criar='indisponível',converter='indisponível',exportar='indisponível'),
 'PDF':dict(ler='texto nativo e OCR por página',editar='—',criar='geração da 66',converter='TXT, Markdown, JSON',exportar='PDF pesquisável indisponível nesta etapa'),
 'PNG':dict(ler='OCR',editar='—',criar='—',converter='TXT, Markdown, JSON',exportar='—'),
 'JPEG':dict(ler='OCR',editar='—',criar='—',converter='TXT, Markdown, JSON',exportar='—'),
 'TIFF':dict(ler='OCR',editar='—',criar='—',converter='TXT, Markdown, JSON',exportar='—'),
 'XML':dict(ler='árvore e validação XSD',editar='—',criar='—',converter='formatado',exportar='XML formatado'),
 'XSD':dict(ler='esquema para validação',editar='—',criar='—',converter='—',exportar='—'),
 'WSDL':dict(ler='operações, mensagens, tipos e bindings',editar='—',criar='—',converter='documentação Markdown',exportar='MD'),
 'OpenAPI':dict(ler='endpoints, parâmetros e esquemas',editar='—',criar='ferramentas por operação selecionada',converter='documentação Markdown',exportar='MD'),
 'Landing page':dict(ler='—',editar='nova versão',criar='HTML/CSS acessível sem script',converter='—',exportar='ZIP'),
}
MAX=200000


def txt(v):
    v=str(v or '')
    return gateway61.safe(v) if v.strip() else ''


def call(params,limit=MAX):
    raw=base64.b64decode(params.get('data',''),validate=True) if params.get('data') else b''
    require(len(raw)<=limit,413,'Arquivo acima do limite de 200 KB')
    import socket
    with socket.socket(socket.AF_UNIX) as sock:
        sock.settimeout(60)
        sock.connect('/office/service.sock')
        sock.sendall(json.dumps(params).encode()+b'\n')
        result=json.loads(sock.makefile('rb').readline(3000000))
    require('error' not in result,422,'Arquivo recusado pelo serviço isolado: '+str(result.get('error')))
    return result


def records(c,project):
    out={}
    for x in c.execute('SELECT info FROM admin_log WHERE area=%s ORDER BY seq',(AREA,)):
        d=x['info']
        if d.get('env')==ENV and d.get('project')==project:out[d['id']]=d
    return out


def markdown_wsdl(name,w):
    lines=[f'# Contrato SOAP {name}','','Documentação gerada da leitura do WSDL. Nenhuma chamada foi feita.','','## Operações']
    lines+=[f'- `{o["name"]}`: entrada `{o["input"]}`, saída `{o["output"]}`' for o in w['operations']]
    lines+=['','## Bindings']+[f'- `{b["name"]}` estilo {b["style"]}, transporte {b["transport"]}' for b in w['bindings']]
    lines+=['','## Exemplo fictício','','```xml','<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/"><soap:Body><!-- valores fictícios --></soap:Body></soap:Envelope>','```']
    return '\n'.join(lines)


def markdown_openapi(r):
    lines=[f'# {r["title"]} (OpenAPI {r["version"]})','','Gerada da importação. Importar não executa operações.','']
    for o in r['operations']:
        lines+=[f'## {o["method"]} {o["path"]}',o['summary'] or '',f'Tipo: {"mutação, exige aprovação" if o["mutation"] else "consulta"}',
                'Parâmetros: '+(', '.join(f'{p["name"]} ({p["location"]}{", obrigatório" if p["required"] else ""})' for p in o['parameters']) or 'nenhum'),
                '','```sh',o['example'],'```','']
    return '\n'.join(lines)


SAFE_HEX=re.compile(r'^#[0-9a-fA-F]{6}$')


def contrast(a,b):
    def lum(h):
        rgb=[int(h[i:i+2],16)/255 for i in (1,3,5)]
        rgb=[x/12.92 if x<=.03928 else ((x+.055)/1.055)**2.4 for x in rgb]
        return .2126*rgb[0]+.7152*rgb[1]+.0722*rgb[2]
    hi,lo=sorted((lum(a),lum(b)),reverse=True)
    return round((hi+.05)/(lo+.05),2)


def landing(a,assets):
    """Gera HTML/CSS autocontido, sem script, sem recurso externo. Formulário e rastreamento desligados."""
    def t(k,n=300):
        v=txt(a.get(k,''))
        require(len(v)<=n and not re.search(r'https?://|www\.|javascript:|data:text',v,re.I),422,'Campo com link ou tamanho inválido: '+k)
        return html.escape(v)
    fg,bg,accent=a.get('fg','#1b1f24'),a.get('bg','#ffffff'),a.get('accent','#0b5cad')
    require(all(SAFE_HEX.match(x) for x in (fg,bg,accent)),422,'Cor inválida')
    ratio=contrast(fg,bg);ratio_btn=contrast('#ffffff',accent)
    require(ratio>=4.5 and ratio_btn>=4.5,422,f'Contraste insuficiente (texto {ratio}, botão {ratio_btn}; mínimo 4,5)')
    sections=[x for x in a.get('sections',[]) if isinstance(x,dict)][:6]
    img=''
    if a.get('asset'):
        asset=assets.get(a['asset'])
        require(asset and asset['mime'] in ('image/png','image/jpeg'),422,'Ativo não autorizado')
        img=f'<img src="data:{asset["mime"]};base64,{asset["data"]}" alt="{t("alt",120)}" width="480">'
    body=''.join(f'<section><h2>{html.escape(txt(s.get("title"))[:80])}</h2><p>{html.escape(txt(s.get("text"))[:600])}</p></section>' for s in sections)
    page=f'''<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; img-src data:">
<title>{t("title",70)}</title><meta name="description" content="{t("description",160)}">
<style>
*{{box-sizing:border-box}}body{{margin:0;font:1rem/1.5 system-ui,sans-serif;color:{fg};background:{bg}}}
header,main,footer{{max-width:60rem;margin:auto;padding:1.5rem}}h1{{font-size:clamp(1.6rem,5vw,2.6rem)}}
img{{max-width:100%;height:auto}}.cta{{display:inline-block;padding:.8rem 1.2rem;background:{accent};color:#fff;border-radius:.4rem;text-decoration:none}}
.cta:focus{{outline:3px solid {fg};outline-offset:3px}}section{{margin:1.5rem 0}}@media (min-width:48rem){{main{{display:grid;grid-template-columns:1fr 1fr;gap:2rem}}}}
</style></head>
<body><header><h1>{t("title",70)}</h1><p>{t("subtitle",200)}</p><a class="cta" href="#contato">{t("cta",40)}</a></header>
<main>{body}{img}</main>
<footer id="contato"><p>{t("contact",200)}</p><p>Formulário e rastreamento desativados nesta versão.</p></footer></body></html>'''
    return page,dict(contrast_text=ratio,contrast_button=ratio_btn,scripts=0,external=0,form=False,tracking=False,
                     bytes=len(page.encode()),lang='pt-BR')


def manage(c,org,project,actor,cmd,version,log):
    require(ENV in ('simulation','staging'),403,'Disponível em simulação e homologação')
    access.check(c,project,actor,'Ler')
    items=records(c,project)
    op,a=cmd.op,cmd.args
    def save(kind,data):
        d=dict(data,id=data.get('id') or str(uuid.uuid4()),kind=kind,env=ENV,project=project,actor=actor,at=time.time())
        log(c,org,actor,AREA,kind,d)
        return d
    if op=='list':
        visible=[{k:v for k,v in x.items() if k not in ('content','data','html')} for x in items.values()]
        return dict(version=version,capabilities=CAPABILITIES,items=visible[-60:],
            audit=c.execute('SELECT seq,actor,action,created FROM admin_log WHERE area=%s ORDER BY seq DESC LIMIT 30',(AREA,)).fetchall())
    require(cmd.expected==version,409,'Atualize a biblioteca')
    access.check(c,project,actor,'Usar conexão')
    name=txt(a.get('name')) [:80] or 'arquivo'
    data=a.get('data','')
    original=hashlib.sha256(base64.b64decode(data,validate=True)).hexdigest() if data else None
    if op=='inspect':
        r=call(dict(format='LIB_INSPECT',kind=a['kind'],data=data,mapping=a.get('mapping') or {}))
        save('copy',dict(name=name,source=a['kind'],original=original,report=dict(encoding=r['encoding'],warnings=r['warnings'],
            columns=r.get('columns'),formula_cells=r.get('formula_cells')),content=r.get('export')))
        return r
    if op=='ocr':
        r=call(dict(format='LIB_OCR',data=data,languages=a.get('languages',['por','eng']),rotate=int(a.get('rotate',0)),pages=a.get('pages')))
        doc=save('ocr',dict(name=name,original=original,pages=[{k:p[k] for k in ('page','origin','confidence','review')} for p in r['pages']],
            markdown=r['markdown'],state='Rascunho para revisão humana'))
        return dict(r,id=doc['id'])
    if op=='approve-ocr':
        access.check(c,project,actor,'Aprovar entrega')
        d=items.get(a['id'])
        require(d and d['kind']=='ocr' and d['actor']!=actor,403,'Revisão por outra pessoa')
        text=gateway61.safe(a.get('markdown') or d['markdown'])
        save('ocr',dict(d,markdown=text,state='Aprovado',reviewer=actor,id=d['id']))
        return dict(id=d['id'],state='Aprovado')
    if op=='xml':
        catalog={k:v for k,v in (a.get('catalog') or {}).items() if re.fullmatch(r'[\w.-]{1,60}\.(xsd|xml|wsdl)',k)}
        r=call(dict(format='LIB_XML',data=data,xsd=a.get('xsd'),catalog=catalog))
        report=dict(valid=r['valid'],errors=r['errors'][:20])
        if r.get('wsdl'):report['documentation']=markdown_wsdl(name,r['wsdl'])
        save('copy',dict(name=name,source='XML',original=original,report=report))
        return dict(r,documentation=report.get('documentation'))
    if op=='openapi':
        r=call(dict(format='LIB_OPENAPI',data=data))
        doc=save('openapi',dict(name=name,original=original,valid=r['valid'],errors=r['errors'],title=r['title'],
            operations=r['operations'],documentation=markdown_openapi(r) if r['valid'] else ''))
        return dict(r,id=doc['id'],documentation=doc['documentation'])
    if op=='tools':
        d=items.get(a['id'])
        require(d and d['kind']=='openapi' and d['valid'],404)
        chosen=[o for o in d['operations'] if o['id'] in set(a.get('operations') or [])]
        require(chosen and len(chosen)==len(set(a['operations'])),422,'Selecione operações existentes')
        hosts=[h for h in a.get('hosts',[]) if re.fullmatch(r'[a-z0-9.-]+\.(invalid|test|local)',h)]
        require(hosts and len(hosts)==len(a.get('hosts',[])),422,'Destinos permitidos só em domínios de teste')
        require(re.fullmatch(r'[a-z0-9/_-]{3,60}',a.get('credential','')),422,'Credencial só por referência do cofre')
        import admin
        made=[]
        for o in chosen:
            n=c.execute('SELECT coalesce(max(seq),0) n FROM admin_log').fetchone()['n']
            props={p['name']:{'type':p['schema'] or 'string'} for p in o['parameters'] if p['name']}
            r=kits57.manage(c,org,project,actor,admin.Operation(area=kits57.AREA,op='create',expected=n,args=dict(type='tool',data=dict(
                name=(d['title'][:24]+' '+o['method']+' '+o['path'])[:60],risk='efeito externo' if o['mutation'] else 'leitura',executor='API (59)',
                input={'type':'object','properties':props,'required':[p['name'] for p in o['parameters'] if p['required']]},
                output={'type':'object'},scopes=['write' if o['mutation'] else 'read'],limits=dict(calls_per_minute=10,timeout_s=10),
                cost='sem custo no laboratório',origin=f'OpenAPI {d["title"]} · {",".join(hosts)} · credencial {a["credential"]}',license='contrato importado'))),n,log)
            made.append(dict(operation=o['id'],tool=r.get('id'),risk='efeito externo' if o['mutation'] else 'leitura',state='Rascunho'))
        save('tools',dict(source=d['id'],created=made))
        return dict(created=made,note='Ferramentas entram como rascunho em Personas e kits e seguem revisão e ativação. Mutação exige confirmação.')
    if op=='legacy':
        r=call(dict(format='LIB_LEGACY',kind=a['kind'],data=data))
        documents66.inspect(base64.b64decode(r['content']))
        require(r['original']==original,409,'Original alterado')
        doc=save('copy',dict(name=name,source=a['kind'],target=r['format'],original=original,hash=r['hash'],report=dict(warnings=r['warnings'])))
        return dict(id=doc['id'],format=r['format'],hash=r['hash'],original=original,warnings=r['warnings'],content=r['content'])
    if op=='landing':
        assets={k:v for k,v in (a.get('assets') or {}).items()}
        for v in assets.values():
            raw=base64.b64decode(v['data'],validate=True)
            require(len(raw)<=150000 and (raw[:8]==b'\x89PNG\r\n\x1a\n' or raw[:3]==b'\xff\xd8\xff'),422,'Ativo inválido')
            v['mime']='image/png' if raw[:4]==b'\x89PNG' else 'image/jpeg'
        page,checks=landing(a,assets)
        prev=[x for x in items.values() if x['kind']=='landing' and x['name']==name]
        doc=save('landing',dict(name=name,version=len(prev)+1,html=page,checks=checks,briefing=txt(a.get('briefing'))[:600],
            published=False))
        return dict(id=doc['id'],version=doc['version'],html=page,checks=checks)
    if op=='export-landing':
        d=items.get(a['id'])
        require(d and d['kind']=='landing',404)
        buf=io.BytesIO()
        with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED) as z:
            z.writestr('index.html',d['html'])
            z.writestr('LEIA-ME.txt',f'{d["name"]} v{d["version"]}. Sem scripts, formulário ou rastreamento. Publicação pública exige autorização própria.\n')
        raw=buf.getvalue()
        log(c,org,actor,AREA,'export',dict(id=d['id'],bytes=len(raw)))
        return dict(name=re.sub(r'[^a-z0-9-]','-',d['name'].lower())+'.zip',content=base64.b64encode(raw).decode(),hash=hashlib.sha256(raw).hexdigest())
    require(False,422,'Operação desconhecida')
