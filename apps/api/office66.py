"""Serviço sem rede. Apenas arquivos construídos pelo laboratório entram no LibreOffice."""
import base64,csv,io,json,os,re,socketserver,stat,subprocess,time,uuid,zipfile
from contextlib import contextmanager
from html import escape
from pathlib import Path
from tempfile import TemporaryDirectory
from datetime import datetime,timezone
from hashlib import sha256
import uno
from com.sun.star.beans import PropertyValue
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.part import Part
from docx.opc.packuri import PackURI
from openpyxl import Workbook,load_workbook
from openpyxl.chart import BarChart,Reference
from openpyxl.styles import Font
from openpyxl.worksheet.datavalidation import DataValidation
from reportlab.pdfgen import canvas
from pypdf import PdfReader,PdfWriter

PATH='/office/service.sock'


def prop(name,value):
    p=PropertyValue()
    p.Name=name
    p.Value=value
    return p


@contextmanager
def desktop(folder):
    pipe='pipe,name=lab'+uuid.uuid4().hex
    proc=subprocess.Popen(['soffice','--headless','--norestore','--nodefault','--nofirststartwizard',
        '-env:UserInstallation='+(folder/'profile').as_uri(),'--accept='+pipe+';urp;StarOffice.ComponentContext'],
        stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        ctx=uno.getComponentContext()
        resolver=ctx.ServiceManager.createInstanceWithContext('com.sun.star.bridge.UnoUrlResolver',ctx)
        for _ in range(100):
            try:
                remote=resolver.resolve('uno:'+pipe+';urp;StarOffice.ComponentContext')
                break
            except Exception:
                time.sleep(.08)
        else:raise RuntimeError('LibreOffice indisponível')
        desk=remote.ServiceManager.createInstanceWithContext('com.sun.star.frame.Desktop',remote)
        try:yield desk
        finally:desk.terminate()
    finally:
        try:proc.wait(3)
        except subprocess.TimeoutExpired:proc.terminate()


def opened(desk,url):
    doc=desk.loadComponentFromURL(url,'_blank',0,(prop('Hidden',True),prop('MacroExecutionMode',0),prop('UpdateDocMode',0)))
    if not doc:raise ValueError('Abertura recusada')
    return doc


def docx(folder,a,desk):
    doc=Document()
    doc.core_properties.author=''
    doc.core_properties.last_modified_by=''
    doc.add_heading(a['title'],0)
    doc.add_paragraph('Sumário',style='Heading 2')
    toc=OxmlElement('w:fldSimple')
    toc.set(qn('w:instr'),'TOC '+chr(92)+'o "1-2"')
    doc.add_paragraph()._p.append(toc)
    doc.add_paragraph('1. Resumo')
    doc.add_heading('Resumo',1)
    p=doc.add_paragraph()
    for i,kind in enumerate(('del','ins')):
        change=OxmlElement('w:'+kind)
        for k,v in [('id',str(i+1)),('author',a['author']),('date',datetime.now(timezone.utc).isoformat())]:
            change.set(qn('w:'+k),v)
        run=OxmlElement('w:r')
        text=OxmlElement('w:delText' if kind=='del' else 'w:t')
        text.text=a['old'] if kind=='del' else a['text']
        run.append(text)
        change.append(run)
        p._p.append(change)
    doc.settings.element.append(OxmlElement('w:trackRevisions'))
    ns='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
    xml=f'<w:comments xmlns:w="{ns}"><w:comment w:id="5" w:author="Revisão"><w:p><w:r><w:t>Conferir a redação.</w:t></w:r></w:p></w:comment></w:comments>'
    part=Part(PackURI('/word/comments.xml'),'application/vnd.openxmlformats-officedocument.wordprocessingml.comments+xml',xml.encode(),doc.part.package)
    doc.part.relate_to(part,'http://schemas.openxmlformats.org/officeDocument/2006/relationships/comments')
    ref=OxmlElement('w:commentReference')
    ref.set(qn('w:id'),'5')
    p.add_run()._r.append(ref)
    path=folder/'review.docx'
    doc.save(path)
    original=path.read_bytes()
    writer=opened(desk,path.as_uri())
    count=writer.Redlines.Count
    ctx=writer.CurrentController.Frame
    dispatch=uno.getComponentContext().ServiceManager.createInstanceWithContext('com.sun.star.frame.DispatchHelper',uno.getComponentContext())
    dispatch.executeDispatch(ctx,'.uno:AcceptAllTrackedChanges','',0,())
    if count<2 or writer.Redlines.Count or a['text'] not in writer.Text.String:raise ValueError('Revisão não aplicada')
    writer.storeToURL((folder/'accepted.docx').as_uri(),(prop('FilterName','Office Open XML Text'),))
    writer.close(True)
    return original,dict(redlines=count,accepted=True,original_preserved=path.read_bytes()==original)


def xlsx(folder,a,desk):
    wb=Workbook()
    wb.properties.creator=''
    sheet=wb.active
    sheet.title='Resumo'
    sheet.append(['Item','Quantidade','Preço','Total'])
    for i,n in enumerate(a['values'],2):
        sheet.append(['Item '+str(i-1),n,2,f'=B{i}*C{i}'])
        sheet[f'D{i}'].number_format='#,##0.00'
    last=sheet.max_row
    sheet.append(['Soma',None,None,f'=SUM(D2:D{last})'])
    for cell in sheet[1]:cell.font=Font(bold=True,color='136659')
    val=DataValidation(type='whole',operator='between',formula1='0',formula2='100000')
    sheet.add_data_validation(val)
    val.add('B2:B'+str(last))
    graph=BarChart()
    graph.add_data(Reference(sheet,min_col=4,min_row=1,max_row=last),titles_from_data=True)
    graph.set_categories(Reference(sheet,min_col=1,min_row=2,max_row=last))
    sheet.add_chart(graph,'F2')
    path=folder/'source.xlsx'
    wb.save(path)
    calc=opened(desk,path.as_uri())
    s=calc.Sheets.getByIndex(0)
    total=s.getCellByPosition(3,last)
    calc.calculateAll()
    before=total.Value
    s.getCellByPosition(1,1).Value+=1
    calc.calculateAll()
    after=total.Value
    s.getCellByPosition(1,1).Value-=1
    calc.calculateAll()
    path=folder/'calculated.xlsx'
    calc.storeToURL(path.as_uri(),(prop('FilterName','Calc MS Excel 2007 XML'),))
    calc.close(True)
    cached=load_workbook(path,data_only=True).active[f'D{last+1}'].value
    live=load_workbook(path).active
    if not (before==sum(a['values'])*2==cached and after==before+2 and live[f'D{last+1}'].data_type=='f'
            and live._charts and live.data_validations.count):raise ValueError('Falha de recálculo')
    return path.read_bytes(),dict(total=before,changed=after,cached=cached)


def pptx(folder,a,desk):
    doc=opened(desk,'private:factory/simpress')
    page=doc.DrawPages.getByIndex(0)
    for i,content in enumerate((a['title'],a['text'])):
        shape=doc.createInstance('com.sun.star.drawing.TextShape')
        point=uno.createUnoStruct('com.sun.star.awt.Point')
        point.X,point.Y=1500,1500+i*3300
        size=uno.createUnoStruct('com.sun.star.awt.Size')
        size.Width,size.Height=page.Width-3000,3000
        shape.Position,shape.Size=point,size
        page.add(shape)
        shape.String=content
        shape.CharHeight=32 if i==0 else 18
    path=folder/'summary.pptx'
    doc.storeToURL(path.as_uri(),(prop('FilterName','Impress MS PowerPoint 2007 XML'),))
    doc.close(True)
    return path.read_bytes(),dict(slides=1)


def pdf(a):
    def page(text,field=False):
        b=io.BytesIO()
        cv=canvas.Canvas(b,pagesize=(595,842))
        cv.setAuthor('')
        cv.drawString(48,760,text)
        if field:
            cv.drawString(48,714,a['text'][:80])
            cv.acroForm.textfield(name='projeto',x=48,y=660,width=320,height=30)
        if not field and text.startswith("Item |"):
            for i,n in enumerate(a['values']):
                cv.drawString(48,742-i*13,f'Item {i+1} | {n}')
        cv.showPage()
        cv.save()
        b.seek(0)
        return PdfReader(b)
    first=page(a['title'],True)
    second=page('Item | Quantidade')
    stamp=page('SIMULAÇÃO · sem assinatura válida')
    writer=PdfWriter()
    writer.append(first)
    writer.append(second)
    writer.update_page_form_field_values(writer.pages[0],{'projeto':a['project']},auto_regenerate=False)
    writer.pages[1].rotate(90)
    writer.pages[1].merge_page(stamp.pages[0])
    writer.add_metadata({'/Author':'','/Creator':''})
    buf=io.BytesIO()
    writer.write(buf)
    buf.seek(0)
    finished=PdfReader(buf)
    value=finished.get_fields()['projeto']['/V']
    if value!=a['project'] or len(finished.pages)!=2:raise ValueError('Campo inválido')
    split=PdfWriter()
    split.add_page(finished.pages[1])
    part=io.BytesIO()
    split.write(part)
    lines=[p.extract_text() for p in finished.pages]
    return buf.getvalue(),dict(field=value,text=lines,table=[x.split(' | ') for x in lines[1].splitlines() if ' | ' in x],
        rotation=finished.pages[1].rotation,split=base64.b64encode(part.getvalue()).decode())


def ebook(folder,a,desk):
    """Etapa 71: e-book montado em DOCX (python-docx) e exportado para PDF pelo Writer; texto conferido com pypdf."""
    from docx.shared import Pt,RGBColor
    from docx.enum.text import WD_BREAK
    book=a['ebook']
    color=RGBColor.from_string(str(book.get('cor','0b6b4f')).lstrip('#')[:6])
    doc=Document()
    doc.core_properties.author=''
    doc.core_properties.last_modified_by=''
    doc.core_properties.title=a['title'][:120]
    for name in ('Normal','Title','Heading 1','Heading 2','List Bullet'):
        fonts=doc.styles[name].element.get_or_add_rPr().get_or_add_rFonts()
        for k in ('asciiTheme','hAnsiTheme','eastAsiaTheme','cstheme'):fonts.attrib.pop(qn('w:'+k),None)
        for k in ('ascii','hAnsi','eastAsia','cs'):fonts.set(qn('w:'+k),'Liberation Sans')
    doc.styles['Normal'].font.size=Pt(11)
    for name in ('Title','Heading 1','Heading 2'):doc.styles[name].font.color.rgb=color
    doc.add_heading(a['title'][:120],0)
    for line in [book.get('subtitulo',''),book.get('marca',''),a['label']]:
        if line:doc.add_paragraph(str(line)[:300])
    for ch in book['capitulos'][:12]:
        doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
        doc.add_heading(str(ch['titulo'])[:120],1)
        for p in ch.get('paragrafos',[])[:12]:doc.add_paragraph(str(p)[:1500])
        if ch.get('checklist'):
            doc.add_heading('Checklist',2)
            for item in ch['checklist'][:20]:doc.add_paragraph('[ ] '+str(item)[:200],style='List Bullet')
    foot=doc.sections[0].footer.paragraphs[0]
    foot.text=a['label']
    path=folder/'ebook.docx'
    doc.save(path)
    writer=opened(desk,path.as_uri())
    target=folder/'ebook.pdf'
    writer.storeToURL(target.as_uri(),(prop('FilterName','writer_pdf_Export'),))
    writer.close(True)
    raw=target.read_bytes()
    reader=PdfReader(io.BytesIO(raw))
    text=[p.extract_text() or '' for p in reader.pages]
    fonts=set()
    for p in reader.pages:
        for f in ((p.get('/Resources') or {}).get('/Font') or {}).values():
            fonts.add(str(f.get_object().get('/BaseFont','')).split('+')[-1])
    joined='\n'.join(text)
    missing=[c['titulo'] for c in book['capitulos'] if ' '.join(str(c['titulo']).split()) not in ' '.join(joined.split())]
    if not raw.startswith(b'%PDF-') or len(reader.pages)<len(book['capitulos'])+1 or missing:raise ValueError('E-book incompleto')
    return raw,dict(pages=len(reader.pages),fonts=sorted(fonts),producer=str((reader.metadata or {}).get('/Producer','')),
                    text=[t[:600] for t in text],chars=len(joined),label=a['label'] in ' '.join(joined.split()))


def report(folder,a,desk):
    """Documento com o mesmo corpo nas duas saídas, validado na conversão."""
    lines=a['lines']
    if not isinstance(lines,list) or not 1<=len(lines)<=80 or any(not isinstance(x,str) or len(x)>600 for x in lines):
        raise ValueError('Corpo inválido')
    doc=Document()
    doc.core_properties.author=''
    doc.core_properties.last_modified_by=''
    doc.add_heading(a['title'],0)
    for line in lines:doc.add_paragraph(line)
    path=folder/'report.docx'
    doc.save(path)
    if a['format']=='REPORT_DOCX':
        return path.read_bytes(),dict(paragraphs=len(doc.paragraphs))
    writer=opened(desk,path.as_uri())
    pdf=folder/'report.pdf'
    try:writer.storeToURL(pdf.as_uri(),(prop('FilterName','writer_pdf_Export'),))
    finally:writer.close(True)
    raw=pdf.read_bytes()
    reader=PdfReader(io.BytesIO(raw))
    text=' '.join(' '.join(p.extract_text() for p in reader.pages).split())
    if any(' '.join(x.split()) not in text for x in lines):raise ValueError('Conversão incompleta')
    return raw,dict(pages=len(reader.pages))


def finance(folder,a,desk):
    wb=Workbook()
    ws=wb.active
    ws.title='Finanças'
    ws.column_dimensions['A'].width=62
    ws.column_dimensions['B'].width=22
    ws.append([f'BRL · {str(a.get("zone") or "")[:60]} · Apoio, não substitui contador','Valor'])
    fields=['Capital inicial','Receita','Custos pagos','Despesas pagas','A receber','Orçamento de receita','Entradas mensais','Saídas mensais','Custo unitário']
    if len(a['values'])!=len(fields) or any(type(x)!=int or not 0<=x<=100000000 for x in a['values']):raise ValueError()
    for label,amount in zip(fields,a['values']):ws.append([label,amount/100])
    formulas=[('Resultado','=B3-B4-B5'),('Caixa final','=B2+B3-B6-B4-B5'),('Ativo','=B12+B6'),
              ('Patrimônio líquido','=B2+B11'),('Desvio de receita','=B3-B7'),('Fluxo líquido','=B12-B2'),
              ('Caixa em 30 dias','=B12+B6+B8-B9'),('Caixa em 60 dias','=B17+B8-B9'),('Caixa em 90 dias','=B18+B8-B9')]
    for name,n,margin in [('Essencial',1,20),('Equipe',5,30),('Escala',10,40)]:
        formulas.append((name,f'=ROUND(B10*{n}*100/{100-margin},2)'))
    for row in formulas:ws.append(row)
    for cell in ws['B'][1:]:cell.number_format='#,##0.00'
    for cell in ws[1]:cell.font=Font(bold=True,color='136659')
    ws.freeze_panes='B2'
    path=folder/'financas.xlsx'
    wb.save(path)
    calc=opened(desk,path.as_uri())
    try:
        calc.calculateAll()
        sheet=calc.Sheets.getByIndex(0)
        cells=[sheet.getCellByPosition(1,i) for i in range(10,22)]
        if any(x.Error for x in cells):raise ValueError('Fórmula inválida')
        cents=[round(x.Value*100) for x in cells]
    finally:calc.close(True)
    return path.read_bytes(),dict(cents=cents)


def generate(a):
    fmt=a['format']
    if fmt in LIBRARY:return LIBRARY[fmt](a)
    if fmt=='EXTRACT_PDF':
        data=base64.b64decode(a['data'],validate=True)
        if len(data)>200000 or not data.startswith(b'%PDF-'):raise ValueError()
        reader=PdfReader(io.BytesIO(data),strict=True)
        if reader.is_encrypted or len(reader.pages)>12:raise ValueError()
        text='\n'.join(page.extract_text() or '' for page in reader.pages)
        if len(text)>32000:raise ValueError()
        return dict(text=text)
    checks={}
    if fmt in ('DOCX','XLSX','PPTX','EBOOK','REPORT_DOCX','REPORT_PDF','FINANCE'):
        with TemporaryDirectory() as root, desktop(Path(root)) as desk:
            raw,checks={'DOCX':docx,'XLSX':xlsx,'PPTX':pptx,'EBOOK':ebook,'REPORT_DOCX':report,'REPORT_PDF':report,'FINANCE':finance}[fmt](Path(root),a,desk)
    elif fmt=='PDF':raw,checks=pdf(a)
    elif fmt=='CSV':
        b=io.StringIO()
        csv.writer(b).writerows([['Item','Quantidade']]+[[i,n] for i,n in enumerate(a['values'],1)])
        raw=b.getvalue().encode()
    elif fmt=='HTML':raw=f'<meta charset="utf-8"><h1>{escape(a["title"])}</h1><p>{escape(a["text"])}</p>'.encode()
    elif fmt=='MD':raw=('# '+a['title']+'\n\n'+a['text']).encode()
    else:raise ValueError()
    return dict(content=base64.b64encode(raw).decode(),hash=sha256(raw).hexdigest(),checks=checks)


# --- Etapa 83 · biblioteca de arquivos: inspeção, OCR, XML/XSD/WSDL, OpenAPI e legados -------------------
LIMIT=200000
FORMULA=('=','+','-','@','\t','\r')


def raw_of(a,limit=LIMIT):
    data=base64.b64decode(a['data'],validate=True)
    if not data or len(data)>limit:raise ValueError('tamanho')
    return data


def decode(data):
    for enc in ('utf-8-sig','utf-8','cp1252','latin-1'):
        try:return data.decode(enc),enc.replace('-sig','')
        except UnicodeDecodeError:pass
    raise ValueError('codificação')


def kind_of(value):
    if value=='':return 'vazio'
    if re.fullmatch(r'0\d+',value):return 'texto (zeros à esquerda)'
    if re.fullmatch(r'-?\d+',value):return 'inteiro'
    if re.fullmatch(r'-?\d+[.,]\d+',value):return 'decimal'
    if re.fullmatch(r'\d{4}-\d{2}-\d{2}',value):return 'data'
    return 'texto'


def inspect_text(a):
    import yaml
    data=raw_of(a)
    text,enc=decode(data)
    fmt=a['kind']
    out=dict(encoding=enc,bytes=len(data),lines=text.count('\n')+1,format=fmt,warnings=[])
    if fmt in ('CSV','TSV'):
        sample=text[:5000]
        delimiter='\t' if fmt=='TSV' else csv.Sniffer().sniff(sample,delimiters=',;|').delimiter
        rows=list(csv.reader(io.StringIO(text),delimiter=delimiter))
        if len(rows)>5000:raise ValueError('linhas')
        header=csv.Sniffer().has_header(sample) if len(rows)>1 else False
        cols=rows[0] if header else ['coluna_'+str(i+1) for i in range(len(rows[0]))]
        body=rows[1:] if header else rows
        types={c:sorted({kind_of(r[i]) for r in body if i<len(r)}) for i,c in enumerate(cols)}
        mapping=a.get('mapping') or {}
        cols2=[mapping.get(c,c) for c in cols]
        risky=sum(1 for r in body for v in r if v.startswith(FORMULA))
        safe=io.StringIO()
        w=csv.writer(safe)
        w.writerow(cols2)
        for r in body:w.writerow(["'"+v if v.startswith(FORMULA) else v for v in r])
        out.update(delimiter=delimiter,header=header,columns=cols2,types=types,rows=len(body),
            preview=body[:5],formula_cells=risky,export=base64.b64encode(safe.getvalue().encode()).decode())
        if risky:out['warnings'].append(f'{risky} células iniciadas por = + - @ foram prefixadas na exportação')
        if any('zeros' in x for v in types.values() for x in v):out['warnings'].append('Zeros à esquerda preservados como texto')
    elif fmt=='JSON':
        value=json.loads(text)
        out.update(kind=type(value).__name__,keys=list(value)[:50] if isinstance(value,dict) else None,items=len(value) if isinstance(value,(list,dict)) else None)
    elif fmt=='YAML':
        value=yaml.safe_load(text)  # sem tags de objeto Python
        out.update(kind=type(value).__name__,keys=list(value)[:50] if isinstance(value,dict) else None)
    elif fmt in ('TXT','MD'):
        out.update(headings=[l for l in text.splitlines() if l.startswith('#')][:50])
    else:raise ValueError('formato')
    return out


def skew(img):
    """Inclinação da foto ou digitalização, em graus. Texto reto alterna linhas cheias e vazias: vence o ângulo em que essa alternância é mais forte."""
    from PIL import Image,ImageOps
    small=ImageOps.autocontrast(img.convert('L'));small.thumbnail((700,700));small=small.convert('L')
    def score(angle):
        turned=small.rotate(angle,resample=Image.BILINEAR,expand=True,fillcolor=255);rows=list(turned.resize((1,turned.height),Image.BOX).getdata())
        return sum((x-y)**2 for x,y in zip(rows,rows[1:]))*(turned.width/small.width)**2
    best=max(range(-12,13),key=score);best=max((best+n/5 for n in range(-5,6)),key=score)
    return round(best,1) if abs(best)>=.6 and score(best)>score(0)*1.15 else 0


def tesseract(image,lang,rotate=0,straighten=False,searchable=False):
    """OCR local. Retorna texto, confiança média por palavra (TSV do Tesseract), palavras, inclinação corrigida e, se pedido, a página em PDF com o texto por baixo da imagem."""
    from PIL import Image
    with TemporaryDirectory() as root:
        src=Path(root)/'in.png'
        img=Image.open(image)
        if img.width*img.height>12_000_000:raise ValueError('imagem grande')
        if rotate:img=img.rotate(-rotate,expand=True)
        img=img.convert('L');angle=skew(img) if straighten else 0
        if angle:img=img.rotate(angle,resample=Image.BICUBIC,expand=True,fillcolor=255)
        img.save(src);out=Path(root)/'out'
        r=subprocess.run(['tesseract',str(src),str(out),'-l',lang,'--psm','6','--dpi','200','tsv',*(['pdf'] if searchable else [])],capture_output=True,timeout=40,
            env={'OMP_THREAD_LIMIT':'1','PATH':'/usr/bin:/bin'})
        if r.returncode:raise ValueError('ocr')
        table=(out.with_suffix('.tsv')).read_text();page=out.with_suffix('.pdf').read_bytes() if searchable else None
    words,confs,lines,last=[],[],[],None
    for row in csv.DictReader(io.StringIO(table),delimiter='\t',quoting=csv.QUOTE_NONE):
        if row.get('level')!='5' or not (row.get('text') or '').strip():continue
        key=(row['block_num'],row['par_num'],row['line_num'])
        if key!=last:lines.append([]);last=key
        lines[-1].append(row['text']);confs.append(float(row['conf']))
    text='\n'.join(' '.join(l) for l in lines)
    return text,round(sum(confs)/len(confs),1) if confs else None,len(confs),angle,page


def ocr(a):
    data=raw_of(a,LIMIT)
    lang='+'.join(x for x in a.get('languages',['por','eng']) if x in ('por','eng')) or 'por'
    rotate=int(a.get('rotate',0))
    if rotate not in (0,90,180,270):raise ValueError('rotação')
    pages=[];how=dict(straighten=a.get('straighten') is True,searchable=a.get('searchable') is True);final=PdfWriter() if how['searchable'] else None
    def read(image):
        text,conf,count,angle,page=tesseract(image,lang,rotate,**how)
        if final is not None:final.append(io.BytesIO(page))
        return dict(origin='OCR '+lang,text=text,confidence=conf,words=count,angle=angle,review=conf is None or conf<80)
    if data.startswith(b'%PDF-'):
        reader=PdfReader(io.BytesIO(data),strict=True)
        if reader.is_encrypted or len(reader.pages)>12:raise ValueError('pdf')
        wanted=a.get('pages') or list(range(1,len(reader.pages)+1))
        for n in wanted:
            if not 1<=n<=len(reader.pages):raise ValueError('página')
            native=(reader.pages[n-1].extract_text() or '').strip()
            if native:
                if final is not None:final.add_page(reader.pages[n-1])
                pages.append(dict(page=n,origin='texto nativo',text=native,confidence=None,review=False));continue
            with TemporaryDirectory() as root:
                src=Path(root)/'in.pdf';src.write_bytes(data)
                subprocess.run(['pdftoppm','-r','200','-gray','-png','-f',str(n),'-l',str(n),'-singlefile',str(src),str(Path(root)/'p')],
                    check=True,timeout=40,capture_output=True)
                pages.append(dict(page=n,**read(Path(root)/'p.png')))
    else:
        if not (data[:8]==b'\x89PNG\r\n\x1a\n' or data[:3]==b'\xff\xd8\xff' or data[:4] in (b'II*\x00',b'MM\x00*')):raise ValueError('imagem')
        pages.append(dict(page=1,**read(io.BytesIO(data))))
    md='\n\n'.join(f'## Página {p["page"]} · {p["origin"]}\n\n'+p['text'] for p in pages)
    out=dict(pages=pages,markdown=md,engine='Tesseract 5.5.0',status='Rascunho para revisão humana')
    if final is not None:
        buf=io.BytesIO();final.write(buf);size=buf.tell()
        out['searchable']=base64.b64encode(buf.getvalue()).decode() if size<=2_000_000 else '';out['searchable_size']=size
    return out


def xml_parser(schema=False):
    from lxml import etree
    return etree.XMLParser(resolve_entities=False,no_network=True,load_dtd=False,dtd_validation=False,huge_tree=False,remove_comments=False)


def xml_tool(a):
    from lxml import etree
    data=raw_of(a)
    allowed={k:base64.b64decode(v,validate=True) for k,v in (a.get('catalog') or {}).items()}
    class Catalog(etree.Resolver):
        def resolve(self,url,pubid,context):
            name=url.rsplit('/',1)[-1]
            if name in allowed:return self.resolve_string(allowed[name],context)
            raise ValueError('Importação fora do catálogo permitido: '+name)
    parser=xml_parser()
    parser.resolvers.add(Catalog())
    out=dict(errors=[])
    try:
        doc=etree.fromstring(data,parser)
    except etree.XMLSyntaxError as e:
        return dict(valid=False,errors=[dict(line=e.position[0],column=e.position[1],message=str(e.msg))])
    def tree(node,depth=0):
        if depth>6:return []
        return [dict(tag=etree.QName(c).localname,attributes=dict(c.attrib),children=tree(c,depth+1)) for c in node if isinstance(c.tag,str)][:50]
    out.update(valid=True,root=etree.QName(doc).localname,tree=tree(doc),pretty=etree.tostring(doc,pretty_print=True).decode()[:20000])
    if a.get('xsd'):
        xsd_doc=etree.fromstring(base64.b64decode(a['xsd'],validate=True),parser)
        schema=etree.XMLSchema(xsd_doc)
        ok=schema.validate(doc)
        out.update(valid=ok,errors=[dict(line=e.line,column=e.column,message=e.message) for e in schema.error_log])
    if etree.QName(doc).localname=='definitions':
        ns={'w':'http://schemas.xmlsoap.org/wsdl/','s':'http://schemas.xmlsoap.org/wsdl/soap/','xs':'http://www.w3.org/2001/XMLSchema'}
        out['wsdl']=dict(
            operations=[dict(name=o.get('name'),input=(o.find('w:input',ns).get('message') if o.find('w:input',ns) is not None else None),
                output=(o.find('w:output',ns).get('message') if o.find('w:output',ns) is not None else None)) for o in doc.findall('w:portType/w:operation',ns)],
            messages=[dict(name=m.get('name'),parts=[dict(p.attrib) for p in m.findall('w:part',ns)]) for m in doc.findall('w:message',ns)],
            types=[e.get('name') for e in doc.findall('w:types/xs:schema/xs:element',ns)],
            bindings=[dict(name=b.get('name'),type=b.get('type'),style=(b.find('s:binding',ns).get('style') if b.find('s:binding',ns) is not None else None),
                transport=(b.find('s:binding',ns).get('transport') if b.find('s:binding',ns) is not None else None)) for b in doc.findall('w:binding',ns)],
            services=[dict(name=x.get('name'),address=[ad.get('location') for ad in x.findall('w:port/s:address',ns)]) for x in doc.findall('w:service',ns)],
            calls='nenhuma: a leitura do contrato não chama o serviço')
    return out


def openapi(a):
    import yaml
    text,_=decode(raw_of(a))
    spec=yaml.safe_load(text)
    if not isinstance(spec,dict):raise ValueError('estrutura')
    errors=[]
    version=str(spec.get('openapi',''))
    if not re.fullmatch(r'3\.(0|1)\.\d+',version):errors.append('Campo openapi 3.0.x ou 3.1.x obrigatório')
    if not isinstance(spec.get('info'),dict) or not spec['info'].get('title') or not spec['info'].get('version'):errors.append('info.title e info.version obrigatórios')
    paths=spec.get('paths') if isinstance(spec.get('paths'),dict) else {}
    if not paths:errors.append('paths vazio')
    ops=[]
    for path,item in paths.items():
        for method,op in (item or {}).items():
            if method not in ('get','post','put','patch','delete','head','options'):continue
            params=[dict(name=p.get('name'),location=p.get('in'),required=p.get('required',False),schema=p.get('schema',{}).get('type')) for p in op.get('parameters',[]) if isinstance(p,dict)]
            ops.append(dict(id=op.get('operationId') or f'{method}_{path}',method=method.upper(),path=path,summary=op.get('summary',''),
                parameters=params,body=bool(op.get('requestBody')),responses=sorted(map(str,(op.get('responses') or {}).keys())),
                mutation=method not in ('get','head','options'),
                example=f'curl -X {method.upper()} "$BASE_URL{path}" -H "Authorization: Bearer $REFERENCIA_DO_COFRE"'))
            if not op.get('responses'):errors.append(f'{method.upper()} {path} sem responses')
    schemas=sorted(((spec.get('components') or {}).get('schemas') or {}).keys())
    return dict(valid=not errors,errors=errors,title=(spec.get('info') or {}).get('title'),version=version,
        servers=[x.get('url') for x in spec.get('servers',[]) if isinstance(x,dict)],operations=ops,schemas=schemas,
        calls='nenhuma: importar não executa operações')


def legacy(a):
    data=raw_of(a)
    kind=a['kind']
    filters={'DOC':('docx','MS Word 2007 XML'),'XLS':('xlsx','Calc MS Excel 2007 XML')}
    if kind not in filters:raise ValueError('legado')
    if not data.startswith(b'\xd0\xcf\x11\xe0'):raise ValueError('assinatura OLE')
    ext,flt=filters[kind]
    warnings=[]
    if b'VBA' in data or b'_VBA_PROJECT' in data or b'Macros' in data:warnings.append('Macros detectadas e não executadas; não existem na cópia')
    with TemporaryDirectory() as root, desktop(Path(root)) as desk:
        src=Path(root)/('in.'+kind.lower());src.write_bytes(data)
        doc=opened(desk,src.as_uri())
        try:
            out=Path(root)/('out.'+ext)
            doc.storeToURL(out.as_uri(),(prop('FilterName',flt),))
        finally:doc.close(True)
        raw=out.read_bytes()
    warnings.append('Layout, fórmulas específicas e objetos incorporados podem mudar; confira a prévia')
    return dict(content=base64.b64encode(raw).decode(),hash=sha256(raw).hexdigest(),original=sha256(data).hexdigest(),
        format=ext.upper(),warnings=warnings)


def view(a):
    """Cópia só para ver: DOCX e DOC viram PDF, XLS vira XLSX. O original não muda, macro não roda e endereço de fora não é buscado."""
    data=raw_of(a,2_000_000)
    kind=a['kind']
    ext,flt={'DOCX':('pdf','writer_pdf_Export'),'DOC':('pdf','writer_pdf_Export'),'XLS':('xlsx','Calc MS Excel 2007 XML')}[kind]
    if not data.startswith(b'PK' if kind=='DOCX' else b'\xd0\xcf\x11\xe0'):raise ValueError('assinatura')
    with TemporaryDirectory() as root, desktop(Path(root)) as desk:
        src=Path(root)/('in.'+kind.lower());src.write_bytes(data)
        doc=opened(desk,src.as_uri())
        try:
            out=Path(root)/('out.'+ext)
            doc.storeToURL(out.as_uri(),(prop('FilterName',flt),))
        finally:doc.close(True)
        raw=out.read_bytes()
    pages=len(PdfReader(io.BytesIO(raw)).pages) if ext=='pdf' else 0
    if len(raw)>8_000_000 or pages>300:raise ValueError('tamanho')
    return dict(content=base64.b64encode(raw).decode(),hash=sha256(raw).hexdigest(),format=ext.upper(),pages=pages)


LIBRARY={'VIEW':view,'LIB_INSPECT':inspect_text,'LIB_OCR':ocr,'LIB_XML':xml_tool,'LIB_OPENAPI':openapi,'LIB_LEGACY':legacy}


class Handler(socketserver.StreamRequestHandler):
    def handle(self):
        self.request.settimeout(20)
        try:result=generate(json.loads(self.rfile.readline(3_000_000)))
        except Exception as exc:
            result={'error':type(exc).__name__}
        self.wfile.write(json.dumps(result).encode()+b'\n')


if __name__=='__main__':
    if os.path.exists(PATH) and stat.S_ISSOCK(os.lstat(PATH).st_mode):
        os.replace(PATH,PATH+'.previous')
    os.umask(0o077)
    with socketserver.UnixStreamServer(PATH,Handler) as s:s.serve_forever()
