"""Local feature hashing and section-aware retrieval. Never execute source text."""
import base64, csv, io, json, math, re, socket, unicodedata, zipfile
from collections import Counter
from hashlib import sha256
from html.parser import HTMLParser
from xml.etree import ElementTree as ET
from catalog import require
import documents66, gateway61, portable

FORMATS=('md','txt','pdf','docx','xlsx','json','xml','yaml','csv','sql','html','openapi','git','wiki','glpi','metadados')
CATEGORIES=('DNA','Regras','Arquitetura','Dicionário','Manuais','SQL','QA','Suporte')


def clean(text):
    require(isinstance(text,str) and 0<len(text.strip())<=32000,422,'Texto vazio ou extenso')
    text=unicodedata.normalize('NFKC',text)
    require(not gateway61.PERSONAL.search(text) and not re.search(
        r'(?i)secret|api[_ -]?key|bearer|password|authorization|private key|[\x00-\x08]',text),403,'Conteúdo sensível')
    return text.strip()


class Plain(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts=[]
        self.hidden=0

    def handle_starttag(self,tag,attrs):
        if tag in ('script','style','iframe','object','template'):self.hidden+=1

    def handle_endtag(self,tag):
        if tag in ('script','style','iframe','object','template'):self.hidden=max(0,self.hidden-1)

    def handle_data(self,data):
        if not self.hidden:self.parts.append(data)


def planilha(raw):
    """Cada aba vira uma seção. As linhas vão em blocos com o cabeçalho repetido, para o trecho achado dizer de que coluna é o valor."""
    from io import BytesIO
    with zipfile.ZipFile(BytesIO(raw)) as z:
        N={i.filename:i for i in z.infolist()};require('xl/workbook.xml' in N and len(N)<=400 and sum(i.file_size for i in N.values())<=20*2**20 and all(i.file_size<=200*max(1,i.compress_size) for i in N.values()),422,'Planilha recusada')
        def abre(n):
            b=z.read(n);require(b'<!DOCTYPE' not in b and b'<!ENTITY' not in b,422,'Planilha recusada');return ET.fromstring(b)
        comum=[''.join(t.text or '' for t in s.iterfind('.//{*}t')) for s in abre('xl/sharedStrings.xml').iterfind('{*}si')] if 'xl/sharedStrings.xml' in N else []
        liga={r.get('Id'):r.get('Target').lstrip('/').removeprefix('xl/') for r in abre('xl/_rels/workbook.xml.rels')};out=[]
        for s in abre('xl/workbook.xml').iterfind('.//{*}sheet'):
            alvo='xl/'+liga.get(next((v for k,v in s.attrib.items() if k.endswith('}id')),''),'');L=[]
            if s.get('state','visible')!='visible' or alvo not in N:continue
            for r in abre(alvo).iterfind('.//{*}row'):
                C={}
                for c in r.iterfind('{*}c'):
                    v=c.find('{*}v');t=c.get('t');letra=re.match('[A-Z]+',c.get('r') or 'A')[0];col=0
                    for q in letra:col=col*26+ord(q)-64
                    C[col]=comum[int(v.text)] if t=='s' and v is not None else ''.join(i.text or '' for i in c.iterfind('.//{*}t')) if t=='inlineStr' else (v.text or '') if v is not None else ''
                if any(x.strip() for x in C.values()) and max(C)<=60:L.append(' | '.join(' '.join(C.get(i,'').split()) for i in range(1,max(C)+1)))
            if L:out.append('# '+s.get('name','Aba')+'\n'+'\n\n'.join('\n'.join([L[0],*L[i:i+8]]) for i in range(1,max(2,len(L)),8)))
    require(out,422,'Planilha sem conteúdo');return '\n\n'.join(out)
def extract(fmt,body):
    require(fmt in FORMATS and isinstance(body,str),422)
    if fmt=='pdf':
        require(len(body)<=270000,413)
        with socket.socket(socket.AF_UNIX) as s:
            s.settimeout(10)
            s.connect('/office/service.sock')
            s.sendall(json.dumps(dict(format='EXTRACT_PDF',data=body)).encode()+b'\n')
            return clean(json.loads(s.makefile('rb').readline(220000)).get('text',''))
    if fmt=='docx':
        raw=base64.b64decode(body,validate=True)
        require(documents66.inspect(raw)['format']=='DOCX',422)
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            tree=ET.fromstring(z.read('word/document.xml'))
            return clean('\n'.join(''.join(p.itertext()) for p in tree.iterfind('.//{*}p')))
    if fmt=='xlsx':return clean(planilha(base64.b64decode(body,validate=True)))
    text=clean(body)
    if fmt=='html':
        parser=Plain()
        parser.feed(text)
        text='\n'.join(parser.parts)
    elif fmt=='xml':
        require('<!' not in text,422)
        text='\n'.join(ET.fromstring(text).itertext())
    elif fmt in ('json','openapi','metadados'):
        obj=json.loads(text)
        require(isinstance(obj,(list,dict)),422)
        if fmt=='openapi':require(isinstance(obj,dict) and 'openapi' in obj and 'paths' in obj,422)
        text=json.dumps(obj,ensure_ascii=False,indent=2)
    elif fmt=='csv':
        text='\n'.join(' | '.join(row) for row in csv.reader(io.StringIO(text),strict=True))
    elif fmt=='yaml':
        require(not re.search(r'!!|!<|^\s*[&*]',text,re.M),422)
    return clean(text)


def terms(text):
    simple=unicodedata.normalize('NFKD',text.casefold()).encode('ascii','ignore').decode()
    return [x for x in re.findall(r'[a-z0-9_]{3,}',simple) if x not in ('qual','como','para','dos','das','que','uma')]


class LocalTerms:
    """Sparse normalized term-frequency vectors. Dimension is part of the index."""
    def __init__(self,dimension):
        require(dimension in (128,256,512),409,'Dimensão incompatível')
        self.dimension=dimension

    def encode(self,text):
        counts=Counter(str(int.from_bytes(sha256(t.encode()).digest()[:4],'big')%self.dimension) for t in terms(text))
        norm=math.sqrt(sum(n*n for n in counts.values()))
        return {k:n/norm for k,n in counts.items()}

    def score(self,left,right):
        return sum(n*right.get(k,0) for k,n in left.items())


def chunks(text,size,overlap):
    title='Início'
    buf=[]
    fenced=False
    for line in text.splitlines():
        if not fenced and line.startswith('#'):
            if buf:yield title,'\n'.join(buf)
            title=line.strip('# ')[:120] or 'Seção'
            buf=[]
        if line.strip().startswith('```'):fenced=not fenced
        if not fenced and not line.strip() and buf:
            yield title,'\n'.join(buf)
            buf=[]
        elif line.strip() or fenced:buf.append(line)
    if buf:yield title,'\n'.join(buf)


def index(doc,cfg,model):
    parts=[]
    for title,para in chunks(doc['text'],cfg['size'],cfg['overlap']):
        atomic='```' in para or '|' in para or doc['format'] in ('sql','csv')
        if atomic:require(len(para)<=cfg['context'],422,'Tabela ou código excede o contexto')
        start=0
        while start<len(para):
            end=len(para) if atomic else min(start+cfg['size'],len(para))
            if end<len(para):
                boundary=para.rfind(' ',start+cfg['overlap']+1,end)
                if boundary>0:end=boundary
            text=para[start:end]
            parts.append(dict(section=title,text=text,vector=model.encode(title+' '+text)))
            if end==len(para):break
            start=end-cfg['overlap']
    require(parts and len(parts)<=128,422,'Fragmentação inválida')
    return parts
