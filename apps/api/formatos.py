"""O que um arquivo é, pelo conteúdo, e a leitura segura dele: texto, planilha e SVG. Nada do arquivo é executado aqui."""
import csv,io,json,posixpath,re,struct,zipfile
from datetime import datetime,timedelta
from xml.etree import ElementTree as ET
from catalog import require

ARQUIVO=10_000_000
ENTRADAS,ABERTO,RAZAO=2000,60_000_000,200
LADO,PONTOS=20_000,60_000_000
LINHAS,COLUNAS,ABAS=100,60,60
MIME={'PDF':'application/pdf','DOCX':'application/vnd.openxmlformats-officedocument.wordprocessingml.document','DOC':'application/msword','XLSX':'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet','XLS':'application/vnd.ms-excel',
    'PPTX':'application/vnd.openxmlformats-officedocument.presentationml.presentation','PNG':'image/png','JPG':'image/jpeg','WEBP':'image/webp','SVG':'image/svg+xml','WAV':'audio/wav','MP3':'audio/mpeg','OGG':'audio/ogg','MP4':'video/mp4','WEBM':'video/webm','ZIP':'application/zip'}
TIPO={'PDF':'PDF','DOCX':'Documento','DOC':'Documento','XLSX':'Planilha','XLS':'Planilha','CSV':'Planilha','TSV':'Planilha','PNG':'Imagem','JPG':'Imagem','WEBP':'Imagem','SVG':'Imagem','WAV':'Áudio','MP3':'Áudio','OGG':'Áudio','MP4':'Vídeo','WEBM':'Vídeo','ZIP':'Outro','PPTX':'Outro'}
TEXTOS={'TXT':'','MD':'markdown','JSON':'json','XML':'xml','HTML':'html','CSS':'css','JS':'javascript','JSX':'jsx','TS':'typescript','TSX':'tsx','PY':'python','SQL':'sql','SH':'shell','YAML':'yaml','YML':'yaml','JAVA':'java','PHP':'php','GO':'go','RS':'rust','C':'c','CPP':'cpp','CS':'csharp','RB':'ruby','KT':'kotlin','SWIFT':'swift','LOG':'','INI':'','TOML':'','VTT':'','SRT':'','DIFF':''}
IGUAIS={'JPEG':'JPG','HTM':'HTML','TEXT':'TXT','OGA':'OGG','M4V':'MP4','MARKDOWN':'MD'}
# Extensão que o sistema da pessoa executaria ao abrir.
EXECUTA={'EXE','DLL','COM','BAT','CMD','MSI','SCR','PS1','VBS','JAR','APP','DMG','PKG','HTA','LNK','DOCM','XLSM','PPTM','DOTM','XLTM','XLAM','XLSB'}
mime=lambda formato:MIME.get(formato,'text/plain; charset=utf-8' if TIPO.get(formato,'Texto') in ('Texto','Planilha') else 'application/octet-stream')
tipo=lambda formato:TIPO.get(formato,'Texto')


def nome_seguro(nome):
    """Só o nome, sem pasta, sem controle e sem caractere que troca a ordem da leitura."""
    require(isinstance(nome,str),422,'Informe o nome do arquivo');nome=posixpath.basename(nome.replace('\\','/'));nome=re.sub(r'[\x00-\x1f\x7f\u200b-\u200f\u202a-\u202e\u2066-\u2069<>:"|?*]','',nome).strip(' .')
    nome=' '.join(nome.split());require(nome,422,'Informe o nome do arquivo');base,dot,ext=nome.rpartition('.')
    return nome if len(nome)<=120 else base[:119-len(ext)]+dot+ext if dot else nome[:120]
def extensao(nome):e=nome.rpartition('.')[2].upper() if '.' in nome else '';return IGUAIS.get(e,e)


def pacote(raw):
    """Compactado conferido antes de abrir: entradas, tamanho aberto e razão."""
    try:
        z=zipfile.ZipFile(io.BytesIO(raw));infos=z.infolist()
    except (zipfile.BadZipFile,ValueError,RuntimeError,struct.error):require(False,422,'O compactado está quebrado e não foi guardado')
    total=sum(i.file_size for i in infos);require(len(infos)<=ENTRADAS and total<=ABERTO and total<=RAZAO*max(len(raw),1),422,'Compactado exagerado: aberto, ele passa do limite de segurança')
    names=[i.filename for i in infos];require(len(set(names))==len(names) and not any(n.startswith(('/','\\')) or '..' in n.replace('\\','/').split('/') for n in names),422,'O compactado tem nomes inseguros');return z,names
def macro(z,names):
    if any(re.search(r'vbaproject|/activex/|macrosheets',n,re.I) for n in names):return True
    kinds=z.read('[Content_Types].xml')[:400000] if '[Content_Types].xml' in names else b'';return b'macroEnabled' in kinds or b'vbaProject' in kinds


def confere(nome,raw,estrito=True):
    """Formato pelo conteúdo. `estrito` recusa o que não combina com a extensão; o que a própria plataforma gerou só é reconhecido."""
    require(raw,422,'O arquivo está vazio');require(len(raw)<=ARQUIVO,413,f'Cada arquivo pode ter até {ARQUIVO//1_000_000} MB');ext=extensao(nome);h=raw[:16];found=None
    if estrito:require(ext not in EXECUTA,422,'Arquivo com macro não é aceito. Salve uma cópia sem macro' if ext[-1:]=='M' and ext!='COM' or ext=='XLSB' else 'Programa executável não é aceito')
    require(not (raw[:2]==b'MZ' or h[:4] in (b'\x7fELF',b'\xcf\xfa\xed\xfe',b'\xce\xfa\xed\xfe',b'\xca\xfe\xba\xbe',b'\xfe\xed\xfa\xcf')),422,'Programa executável não é aceito')
    if h[:5]==b'%PDF-':found='PDF'
    elif h[:8]==b'\x89PNG\r\n\x1a\n':found='PNG'
    elif h[:3]==b'\xff\xd8\xff':found='JPG'
    elif h[:4]==b'RIFF':found={b'WEBP':'WEBP',b'WAVE':'WAV'}.get(raw[8:12])
    elif h[4:8]==b'ftyp':found='MP4'
    elif h[:4]==b'\x1a\x45\xdf\xa3':found='WEBM'
    elif h[:4]==b'OggS':found='OGG'
    elif h[:3]==b'ID3' or h[0]==0xff and len(raw)>1 and raw[1]&0xe6==0xe2:found='MP3'
    elif h[:8]==b'\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1':
        w=lambda s:s.encode('utf-16le') in raw
        require(not (w('_VBA_PROJECT') or w('Macros') or b'_VBA_PROJECT' in raw),422,'Arquivo com macro não é aceito. Salve uma cópia sem macro');found='DOC' if w('WordDocument') else 'XLS' if w('Workbook') or w('Book') else None
        require(found,422,'Formato não reconhecido')
    elif h[:4] in (b'PK\x03\x04',b'PK\x05\x06'):
        z,names=pacote(raw)
        found='DOCX' if 'word/document.xml' in names else 'XLSX' if 'xl/workbook.xml' in names else 'PPTX' if 'ppt/presentation.xml' in names else 'ZIP'
        if found!='ZIP' or '[Content_Types].xml' in names:require(not macro(z,names),422,'Arquivo com macro não é aceito. Salve uma cópia sem macro')
    if not found:
        text=decodifica(raw);require(text is not None,422,'O conteúdo não é de um formato aceito');start=text.lstrip('\ufeff \r\n\t')[:2000]
        if start[:1]=='<' and re.search(r'<svg[\s>]',start,re.I) and (ext=='SVG' or re.match(r'(<\?xml[^>]*>\s*)?<svg[\s>]',start,re.I) and ext not in ('HTML','JSX','TSX')):found='SVG'
        elif ext in ('CSV','TSV') or ext in TEXTOS:found=ext
        elif estrito:require(False,422,f'O conteúdo é texto e não combina com a extensão .{ext.lower()}' if ext else 'Dê ao arquivo um nome com extensão, como .txt')
        else:found='TXT'
        if found=='SVG' and ext=='XML':found='XML'
    if found in ('PNG','JPG'):medida(raw,found)
    if estrito:require(ext==found,422,f'O nome diz .{ext.lower()} e o conteúdo é {found}. Corrija o nome ou escolha outro arquivo' if ext else 'Dê ao arquivo um nome com extensão, como .txt')
    if found=='SVG':svg(raw)
    return found


def medida(raw,formato):
    w=h=0
    if formato=='PNG' and len(raw)>24:w,h=struct.unpack('>II',raw[16:24])
    if formato=='JPG':
        i=2
        while i+9<len(raw) and raw[i]==0xff:
            m,size=raw[i+1],struct.unpack('>H',raw[i+2:i+4])[0]
            if 0xc0<=m<=0xcf and m not in (0xc4,0xc8,0xcc):h,w=struct.unpack('>HH',raw[i+5:i+9]);break
            i+=2+size
    require(w<=LADO and h<=LADO and w*h<=PONTOS,422,'A imagem é grande demais para abrir com segurança')


def decodifica(raw):
    if b'\x00' in raw[:200000] and raw[:2] not in (b'\xff\xfe',b'\xfe\xff'):return None
    for enc in ('utf-16',) if raw[:2] in (b'\xff\xfe',b'\xfe\xff') else ('utf-8-sig','cp1252'):
        try:t=raw.decode(enc)
        except UnicodeDecodeError:continue
        # Controle fora de texto comum indica binário lido como letra.
        if len(re.findall(r'[\x00-\x08\x0e-\x1a\x1c-\x1f]',t[:200000]))>len(t[:200000])/100:return None
        return t
    return None


def svg(raw):
    """Cópia só com desenho: sem script, evento, estilo externo nem endereço de fora."""
    import design49
    try:return design49.svg(raw,ARQUIVO)[0].encode()
    except (ET.ParseError,UnicodeDecodeError,RecursionError):require(False,422,'O SVG está malformado')
def pdf_ativo(raw):
    """PDF que pede para executar algo ao abrir não é mostrado: só baixa. O que está dentro de objeto comprimido não é visto aqui; o navegador abre o PDF isolado."""
    return bool(re.search(rb'/(JavaScript|JS|Launch|EmbeddedFile|RichMedia|XFA)\b',re.sub(rb'#([0-9A-Fa-f]{2})',lambda m:bytes([int(m[1],16)]),raw)))


# ---------- Planilha ----------
M='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}';Q='{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
def arvore(z,name):
    require(z.getinfo(name).file_size<=PARTE,422,GRANDE);return ET.fromstring(limpo(z.read(name)))
PARTE,FOLHA,VIVOS=2_000_000,20_000_000,100_000
GRANDE='A planilha é grande demais para mostrar aqui. Baixe o arquivo para abrir'
def limpo(data):
    """XML sem definição própria, em codificação que a procura abaixo consegue ler."""
    code=re.match(rb'(?:\xef\xbb\xbf)?\s*<\?xml[^>]*?encoding\s*=\s*["\']([\w.-]+)',data[:400])
    require(b'\0' not in data[:400] and data[:2] not in (b'\xff\xfe',b'\xfe\xff') and (not code or code[1].lower() in (b'utf-8',b'us-ascii',b'iso-8859-1',b'windows-1252')) and not re.search(rb'<!(DOCTYPE|ENTITY)',data,re.I),422,'Conteúdo ativo recusado');return data
def pedacos(z,name,tag):
    """Um elemento por vez, solto da memória em seguida. O arquivo aberto pode ser centenas de vezes maior que o enviado."""
    require(z.getinfo(name).file_size<=FOLHA,422,GRANDE);up=[];live=0
    for step,e in ET.iterparse(io.BytesIO(limpo(z.read(name))),events=('start','end')):
        if step=='start':
            up.append(e);live+=1;require(live<=VIVOS,422,GRANDE);continue
        up.pop()
        if e.tag==tag:
            yield e
            if up:up[-1].clear()
            live=len(up)
def coluna(ref):
    n=0
    for ch in re.match('[A-Z]+',ref)[0]:n=n*26+ord(ch)-64
    return n-1
def letras(n):
    s=''
    while n>=0:s=chr(65+n%26)+s;n=n//26-1
    return s


def planilha(raw,formato,aba=0,pagina=1):
    """Uma página de linhas. Fórmula aparece pelo valor guardado ou como texto: nada é calculado."""
    first=(pagina-1)*LINHAS
    if formato in ('CSV','TSV'):
        t=decodifica(raw) or '';sample=t[:8000];d='\t' if formato=='TSV' else max(';,\t|',key=lambda k:sample.split('\n')[0].count(k));rows=[];n=0
        csv.field_size_limit(ARQUIVO)
        for r in csv.reader(io.StringIO(t,newline=''),delimiter=d):
            if first<=n<first+LINHAS:rows.append([dict(v=x[:500]) for x in r[:COLUNAS]])
            n+=1
        return dict(abas=['Dados'],aba=0,pagina=pagina,linhas=rows,inicio=first+1,total=n,paginas=max(1,-(-n//LINHAS)),cortada=any(len(r)>=COLUNAS for r in rows),formulas=False)
    try:
        z,names=pacote(raw);book=arvore(z,'xl/workbook.xml');rels={r.get('Id'):r.get('Target') for r in arvore(z,'xl/_rels/workbook.xml.rels')};sheets=[(s.get('name') or '',rels.get(s.get(Q+'id'),'')) for s in book.iter(M+'sheet')][:ABAS]
        require(0<=aba<len(sheets),404,'Planilha não encontrada');strings=[]
        if 'xl/sharedStrings.xml' in names:strings=[''.join(t.text or '' for t in i.iter(M+'t')) for i in pedacos(z,'xl/sharedStrings.xml',M+'si')]
        dates=datas(z,names);old=(book.find(M+'workbookPr') is not None and book.find(M+'workbookPr').get('date1904') in ('1','true'));path=sheets[aba][1].lstrip('/');path=path if path.startswith('xl/') else 'xl/'+path
        rows={};n=0;formulas=cut=False
        for e in pedacos(z,path,M+'row'):
            n=int(e.get('r') or n+1)
            if first<n<=first+LINHAS:
                cells=[]
                for c in e.iter(M+'c'):
                    k=coluna(c.get('r') or letras(len(cells)))
                    if k>=COLUNAS:cut=True;break
                    v,f,kind=c.find(M+'v'),c.find(M+'f'),c.get('t');x=v.text if v is not None and v.text is not None else ''
                    if kind=='s' and x.isdigit():x=strings[int(x)] if int(x)<len(strings) else ''
                    elif kind=='inlineStr':x=''.join(t.text or '' for t in c.iter(M+'t'))
                    elif kind=='b':x={'1':'Verdadeiro','0':'Falso'}.get(x,x)
                    elif x and kind in (None,'n') and int(c.get('s') or 0) in dates:x=data(x,old)
                    cell=dict(v=x[:500])
                    if f is not None:formulas=True;cell['f']='='+(f.text or '')[:200] if f.text else '=…'
                    while len(cells)<k:cells.append(dict(v=''))
                    cells.append(cell)
                rows[n]=cells
    except (ET.ParseError,KeyError,ValueError,TypeError,RuntimeError,zipfile.BadZipFile):require(False,422,'A planilha está malformada. Baixe o arquivo para conferir')
    last=min(n,first+LINHAS);return dict(abas=[s[0] for s in sheets],aba=aba,pagina=pagina,linhas=[rows.get(i,[]) for i in range(first+1,last+1)],inicio=first+1,total=n,paginas=max(1,-(-n//LINHAS)),cortada=cut,formulas=formulas)
def datas(z,names):
    if 'xl/styles.xml' not in names:return set()
    s=arvore(z,'xl/styles.xml');own={f.get('numFmtId') for f in s.iter(M+'numFmt') if re.search('[dyh]',re.sub(r'"[^"]*"|\[[^\]]*\]','',f.get('formatCode') or ''),re.I)}|{str(i) for i in (*range(14,23),45,46,47)};x=s.find(M+'cellXfs')
    return {i for i,f in enumerate(x) if f.get('numFmtId') in own} if x is not None else set()
def data(x,old):
    try:n=float(x);d=datetime(1904,1,1) if old else datetime(1899,12,30);d+=timedelta(days=n);return d.strftime('%d/%m/%Y') if n==int(n) else d.strftime('%d/%m/%Y %H:%M' if n>=1 else '%H:%M')
    except (ValueError,OverflowError):return x


def texto(raw,formato,pagina=1,por=60_000):
    """Texto em partes, sempre em fim de linha quando possível."""
    t=decodifica(raw) or ''
    if formato=='JSON' and len(raw)<=300_000:
        try:t=json.dumps(json.loads(t),ensure_ascii=False,indent=2)
        except (ValueError,RecursionError):pass
    cuts=[0]
    while cuts[-1]<len(t):
        end=cuts[-1]+por
        if end<len(t):end=(t.rfind('\n',cuts[-1]+1,end)+1) or end
        cuts.append(min(end,len(t)))
    n=max(1,len(cuts)-1);pagina=min(pagina,n);return dict(texto=t[cuts[pagina-1]:cuts[pagina]] if t else '',pagina=pagina,paginas=n,linguagem=TEXTOS.get(formato,''))
