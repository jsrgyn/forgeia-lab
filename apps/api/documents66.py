"""Validação passiva de originais e geração de arquivos novos isolados."""
import base64,hashlib,io,json,re,socket,uuid,zipfile
from xml.etree import ElementTree
from catalog import require
import access,gateway61,video64

AREA='Documentos locais'
FORMATS=['DOCX','XLSX','PPTX','PDF','HTML','MD','CSV']


def inspect(raw):
    require(len(raw)<=300000,413)
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            names=z.namelist()
            require(len(names)<=150 and len(set(names))==len(names) and sum(x.file_size for x in z.infolist())<4000000,422,'Pacote excessivo')
            for n in names:
                require(not re.search(r'vba|macro|activex|embeddings|externalLinks|\.bin$',n,re.I),422,'Macro ou conteúdo ativo recusado')
                require(not n.startswith('/') and '..' not in n and '\\' not in n,422)
                if n.endswith(('.xml','.rels')):
                    data=z.read(n)
                    require(not re.search(rb'<!DOCTYPE|<!ENTITY|macroEnabled|vbaProject|TargetMode\s*=\s*["\x27]External|DDEAUTO',data,re.I),
                            422,'Macro ou link externo recusado')
                    ElementTree.fromstring(data)
            roots={'word/document.xml':'DOCX','xl/workbook.xml':'XLSX','ppt/presentation.xml':'PPTX'}
            found=[v for k,v in roots.items() if k in names]
            require(len(found)==1 and '[Content_Types].xml' in names and '_rels/.rels' in names and z.testzip() is None,422,'Pacote malformado')
    except (zipfile.BadZipFile,RuntimeError,ElementTree.ParseError,ValueError):
        require(False,422,'Arquivo malformado')
    return dict(format=found[0],hash=hashlib.sha256(raw).hexdigest(),preserved=True)


def generate(params):
    with socket.socket(socket.AF_UNIX) as sock:
        sock.settimeout(25)
        sock.connect('/office/service.sock')
        sock.sendall(json.dumps(params).encode()+b'\n')
        result=json.loads(sock.makefile('rb').readline(1500000))
    require('content' in result,422,'Documento não gerado')
    raw=base64.b64decode(result['content'],validate=True)
    require(hashlib.sha256(raw).hexdigest()==result['hash'],409)
    if params['format'] in FORMATS[:3]:inspect(raw)
    return result


def clean(s):
    s=gateway61.safe(s)
    require(not re.search(r'https?://|www\.|mailto:|file:|[<>]|\]\(',s,re.I),422,'Link externo recusado')
    return s


def manage(c,org,project,actor,cmd,version,log):
    access.check(c,project,actor,'Ler')
    items,audit=video64.records(c,project,AREA)
    template=items.get('template',dict(version=1,title='Resumo da organização'))
    op,a=cmd.op,cmd.args
    if op=='list':
        for x in items.values():
            if "checks" in x:x["checks"].pop("split",None)
        return dict(version=version,audit=audit,formats=FORMATS,template=template,enabled=gateway61.ENV=='simulation',
            documents=[{k:v for k,v in x.items() if k!='content'} for x in items.values() if x.get('kind')=='document'][::-1])
    require(cmd.expected==version,409,'Atualize a tela')
    require(gateway61.ENV=='simulation',403)
    access.check(c,project,actor,'Editar')
    def save(d):
        d.update(project=project,env=gateway61.ENV)
        log(c,org,actor,AREA,op,d)
        return {k:v for k,v in d.items() if k!='content'}
    if op=='inspect':
        result=inspect(base64.b64decode(a['content'],validate=True))
        return save(dict(result,id=uuid.uuid4().hex,kind='inspection'))
    if op=='template':
        access.check(c,project,actor,'Editar skill')
        return save(dict(kind='template',id='template',title=clean(a['title'])[:70],version=template['version']+1,author=actor))
    if op=='generate':
        fmt=a['format']
        require(fmt in FORMATS,422)
        values=a.get('values')
        require(isinstance(values,list) and 1<=len(values)<=50 and all(type(n)==int and 0<=n<100000 for n in values),422,'Valores de 0 a 99999')
        params=dict(format=fmt,title=template['title'],text=clean(a['text']),old=clean(a['old']),author=actor,project=project,values=values)
        result=generate(params)
        return save(dict(result,kind='document',id=uuid.uuid4().hex,format=fmt,template=template['version'],author=actor,approved=False))
    item=items.get(a.get('id'))
    require(item and item['kind']=='document',404)
    if op=='approve':
        access.check(c,project,actor,'Aprovar entrega')
        require(actor!=item['author'] and not item['approved'],403)
        return save(dict(item,approved=True,reviewer=actor))
    require(op=='download' and item['approved'],403,'Aprovação pendente')
    access.check(c,project,actor,'Exportar')
    return item
