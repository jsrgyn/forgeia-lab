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
    ws.append(['BRL · America/Sao_Paulo · Apoio, não substitui contador','Valor'])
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


class Handler(socketserver.StreamRequestHandler):
    def handle(self):
        self.request.settimeout(20)
        try:result=generate(json.loads(self.rfile.readline(300000)))
        except Exception as exc:
            result={'error':type(exc).__name__}
        self.wfile.write(json.dumps(result).encode()+b'\n')


if __name__=='__main__':
    if os.path.exists(PATH) and stat.S_ISSOCK(os.lstat(PATH).st_mode):
        os.replace(PATH,PATH+'.previous')
    os.umask(0o077)
    with socketserver.UnixStreamServer(PATH,Handler) as s:s.serve_forever()
