"""Etapa 83 · biblioteca de arquivos. Rodar com o DOC legado injetado:
(echo "DOC='$(base64 < fixtures/library83/legado.doc | tr -d '\\n')'"; cat tests/library83.py) | docker exec -i forgeia33-simulation-api-1 python -Bu -"""
import base64,io,uuid,zipfile,re
import admin,library83 as L
from catalog import connect,dict_row
from fastapi import HTTPException
from PIL import Image,ImageDraw,ImageFont
tag=uuid.uuid4().hex[:6]
b64=lambda b:base64.b64encode(b if isinstance(b,bytes) else b.encode()).decode()


def call(op='list',actor='Ana',project='Aurora',**args):
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        v=admin.manage(c,project,actor,admin.Operation(area=L.AREA))
        if op=='list':return v
        return admin.manage(c,project,actor,admin.Operation(area=L.AREA,op=op,args=args,expected=v['version']))


def refused(status,fn,text=''):
    try:fn()
    except HTTPException as e:
        assert e.status_code==status and text in str(e.detail),(e.status_code,e.detail)
        return e.detail
    raise AssertionError('esperava recusa '+text)


# Matriz de capacidades real, com indisponíveis justificados.
cap=call()['capabilities']
assert cap['PPT']['ler'].startswith('indisponível') and 'OCR' in cap['PDF']['ler']
# CSV: codificação, delimitador, cabeçalho, zeros à esquerda e proteção contra fórmulas.
csv_text='codigo;cliente;valor\n00123;Lua Azul;10\n00456;=HYPERLINK("x");20\n'.encode('cp1252')
r=call('inspect',name='clientes.csv',kind='CSV',data=b64(csv_text),mapping={'cliente':'nome'})
assert r['delimiter']==';' and r['header'] and r['columns']==['codigo','nome','valor'] and r['formula_cells']==1
assert 'texto (zeros à esquerda)' in r['types']['codigo'] and r['encoding'] in ('cp1252','utf-8')
exported=base64.b64decode(r['export']).decode()
assert "'=HYPERLINK" in exported and '00123' in exported
y=call('inspect',name='cfg.yaml',kind='YAML',data=b64('a: 1\nlista: [1, 2]\n'))
assert y['keys']==['a','lista']
refused(422,lambda:call('inspect',name='mal.yaml',kind='YAML',data=b64('!!python/object/apply:os.system ["id"]')))
refused(413,lambda:call('inspect',name='grande.txt',kind='TXT',data=b64(b'x'*200001)))
print('CSV com zeros e fórmula protegida, YAML seguro, limite de tamanho OK')

# PDF misto: página 1 com texto nativo, página 2 digitalizada (imagem).
font=ImageFont.truetype('/usr/share/fonts/dejavu69/DejaVuSans.ttf',44)
img=Image.new('L',(1300,500),255)
d=ImageDraw.Draw(img)
d.text((60,80),'PRAZO DE REVISAO: 40 DIAS',fill=0,font=font)
d.text((60,200),'Regar as mudas pela manha.',fill=0,font=font)
jpg=io.BytesIO();img.save(jpg,'JPEG',quality=92);jpg=jpg.getvalue()
def pdf(objs):
    out=b'%PDF-1.4\n';offs=[]
    for i,o in enumerate(objs,1):
        offs.append(len(out));out+=f'{i} 0 obj\n'.encode()+o+b'\nendobj\n'
    x=len(out)
    out+=f'xref\n0 {len(objs)+1}\n0000000000 65535 f \n'.encode()+b''.join(f'{o:010d} 00000 n \n'.encode() for o in offs)
    return out+f'trailer\n<< /Size {len(objs)+1} /Root 1 0 R >>\nstartxref\n{x}\n%%EOF\n'.encode()
text=b'BT /F1 18 Tf 72 720 Td (Manual nativo: adubar a cada quinze dias.) Tj ET'
draw=b'q 520 0 0 200 46 500 cm /Im1 Do Q'
mixed=pdf([b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Kids [3 0 R 6 0 R] /Count 2 >>',
    b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>',
    b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>',b'<< /Length %d >>\nstream\n'%len(text)+text+b'\nendstream',
    b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /XObject << /Im1 7 0 R >> >> /Contents 8 0 R >>',
    b'<< /Type /XObject /Subtype /Image /Width 1300 /Height 500 /ColorSpace /DeviceGray /BitsPerComponent 8 /Filter /DCTDecode /Length %d >>\nstream\n'%len(jpg)+jpg+b'\nendstream',
    b'<< /Length %d >>\nstream\n'%len(draw)+draw+b'\nendstream'])
o=call('ocr',name='misto.pdf',data=b64(mixed))
p1,p2=o['pages']
assert p1['origin']=='texto nativo' and 'quinze dias' in p1['text'] and p1['confidence'] is None
assert p2['origin'].startswith('OCR') and '40 DIAS' in p2['text'].upper() and p2['confidence'] is not None,p2
assert o['status']=='Rascunho para revisão humana'
refused(403,lambda:call('approve-ocr',id=o['id']))  # Ana não aprova entrega
own=call('ocr',actor='Davi',name='proprio.png',data=b64(rot.getvalue()) if False else b64(jpg))
refused(403,lambda:call('approve-ocr',actor='Davi',id=own['id']),'outra pessoa')
assert call('approve-ocr',actor='Davi',id=o['id'])['state']=='Aprovado'
rot=io.BytesIO();img.rotate(90,expand=True).save(rot,'PNG')
o2=call('ocr',name='girada.png',data=b64(rot.getvalue()),rotate=90)
assert '40' in o2['pages'][0]['text'],o2['pages'][0]
# Inclinação corrigida e PDF pesquisável: a página nativa segue intacta e a digitalizada ganha texto por baixo da imagem.
for turn in (6,-3.4):
    slant=io.BytesIO();img.rotate(turn,expand=True,fillcolor=255).save(slant,'PNG');o3=call('ocr',name='torta.png',data=b64(slant.getvalue()),straighten=True,searchable=True)
    assert abs(o3['pages'][0]['angle']+turn)<=.6 and '40 DIAS' in o3['pages'][0]['text'].upper(),(turn,o3['pages'][0])
assert call('ocr',name='reta.png',data=b64(jpg),straighten=True)['pages'][0]['angle']==0 and 'searchable' not in o2
o4=call('ocr',name='misto.pdf',data=b64(mixed),searchable=True);again=call('ocr',name='pesquisavel.pdf',data=o4['searchable'])['pages']
assert [p['origin'] for p in again]==['texto nativo']*2 and '40 DIAS' in again[1]['text'].upper() and 'quinze' in again[0]['text'],again
print('Inclinação corrigida e PDF pesquisável OK')
print('OCR: página nativa sem OCR, página digitalizada com confiança',p2['confidence'],', rotação corrigida, aprovação por outra pessoa')

# XML: erro com posição, XSD, entidades externas e importações fora do catálogo.
bad=call('xml',name='ruim.xml',data=b64('<pedido><item>1</pedido>'))
assert not bad['valid'] and bad['errors'][0]['line']==1
xxe='<?xml version="1.0"?><!DOCTYPE p [<!ENTITY x SYSTEM "file:///etc/passwd">]><p>&x;</p>'
e=call('xml',name='xxe.xml',data=b64(xxe))
assert 'root:' not in str(e)
xsd='''<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema"><xs:element name="pedido"><xs:complexType><xs:sequence>
<xs:element name="quantidade" type="xs:positiveInteger"/></xs:sequence></xs:complexType></xs:element></xs:schema>'''
v=call('xml',name='pedido.xml',data=b64('<pedido><quantidade>0</quantidade></pedido>'),xsd=b64(xsd))
assert not v['valid'] and v['errors'] and v['errors'][0]['line']==1
assert call('xml',name='pedido.xml',data=b64('<pedido><quantidade>3</quantidade></pedido>'),xsd=b64(xsd))['valid']
imp='<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema"><xs:include schemaLocation="http://exemplo.invalid/fora.xsd"/></xs:schema>'
refused(422,lambda:call('xml',name='p.xml',data=b64('<pedido/>'),xsd=b64(imp)))
wsdl='''<definitions xmlns="http://schemas.xmlsoap.org/wsdl/" xmlns:soap="http://schemas.xmlsoap.org/wsdl/soap/" xmlns:tns="urn:horta" name="Horta" targetNamespace="urn:horta">
<message name="ConsultaIn"><part name="codigo" type="xsd:string"/></message><message name="ConsultaOut"><part name="prazo" type="xsd:int"/></message>
<portType name="HortaPort"><operation name="ConsultarPrazo"><input message="tns:ConsultaIn"/><output message="tns:ConsultaOut"/></operation></portType>
<binding name="HortaBinding" type="tns:HortaPort"><soap:binding style="rpc" transport="http://schemas.xmlsoap.org/soap/http"/></binding>
<service name="HortaService"><port name="P" binding="tns:HortaBinding"><soap:address location="http://horta.invalid/soap"/></port></service></definitions>'''
w=call('xml',name='horta.wsdl',data=b64(wsdl))
assert w['wsdl']['operations'][0]['name']=='ConsultarPrazo' and w['wsdl']['bindings'][0]['style']=='rpc'
assert 'nenhuma' in w['wsdl']['calls'] and 'ConsultarPrazo' in w['documentation']
print('XML inválido com posição, XXE neutralizado, XSD, include externo recusado e WSDL inspecionado sem chamada')

# OpenAPI: importação, validação, ferramentas só das operações escolhidas, mutação como efeito externo.
spec=f'''openapi: 3.0.3
info: {{title: Horta {tag}, version: "1"}}
servers: [{{url: "https://horta.invalid"}}]
paths:
  /mudas:
    get: {{operationId: listarMudas, summary: Lista mudas, parameters: [{{name: limite, in: query, schema: {{type: integer}}}}], responses: {{"200": {{description: ok}}}}}}
    post: {{operationId: criarMuda, requestBody: {{content: {{}}}}, responses: {{"201": {{description: criada}}}}}}
'''
oa=call('openapi',name='horta.yaml',data=b64(spec))
assert oa['valid'] and {x['id'] for x in oa['operations']}=={'listarMudas','criarMuda'} and 'nenhuma' in oa['calls']
assert not call('openapi',name='ruim.yaml',data=b64('openapi: 2.0\npaths: {}\n'))['valid']
refused(422,lambda:call('tools',id=oa['id'],operations=['listarMudas'],hosts=['horta.com.br'],credential='cofre/horta'))
refused(422,lambda:call('tools',id=oa['id'],operations=['listarMudas'],hosts=['horta.invalid'],credential='Bearer abc.def'))
t=call('tools',actor='Lia',id=oa['id'],operations=['listarMudas','criarMuda'],hosts=['horta.invalid'],credential='cofre/horta')
risks={x['operation']:x['risk'] for x in t['created']}
assert risks=={'listarMudas':'leitura','criarMuda':'efeito externo'} and all(x['state']=='Rascunho' for x in t['created'])
print('OpenAPI importada sem chamadas; ferramentas criadas em rascunho, consulta separada de mutação')

# Legado DOC → DOCX sem alterar o original.
doc=base64.b64decode(DOC)
lg=call('legacy',name='legado.doc',kind='DOC',data=DOC)
assert lg['format']=='DOCX' and lg['original']==__import__('hashlib').sha256(doc).hexdigest()
z=zipfile.ZipFile(io.BytesIO(base64.b64decode(lg['content'])))
assert 'quarenta dias' in z.read('word/document.xml').decode()
refused(422,lambda:call('legacy',name='falso.doc',kind='DOC',data=b64(b'texto simples')))
print('DOC convertido para DOCX isolado, original preservado',lg['original'][:12])

# Landing page: sem script, sem recurso externo, contraste, versão e ZIP.
logo=io.BytesIO();Image.new('RGB',(60,60),(11,92,173)).save(logo,'PNG')
args=dict(name='horta-'+tag,title='Horta Fictícia',subtitle='Mudas revisadas a cada quarenta dias',description='Página de teste',
    cta='Fale conosco',contact='Atendimento fictício',sections=[dict(title='Como funciona',text='Plantio <b>seguro</b>.')],
    assets={'logo':dict(data=b64(logo.getvalue()))},asset='logo',alt='Logotipo fictício')
lp=call('landing',**args)
h=lp['html']
assert lp['checks']['scripts']==0 and '<script' not in h and 'http' not in h.replace('http-equiv','') and '&lt;b&gt;' in h
assert "default-src 'none'" in h and 'lang="pt-BR"' in h and lp['checks']['contrast_text']>=4.5
refused(422,lambda:call('landing',**dict(args,fg='#cccccc',bg='#ffffff')),'Contraste')
refused(422,lambda:call('landing',**dict(args,subtitle='veja https://site.com')))
assert call('landing',**args)['version']==2
zp=call('export-landing',id=lp['id'])
names=zipfile.ZipFile(io.BytesIO(base64.b64decode(zp['content']))).namelist()
assert names==['index.html','LEIA-ME.txt']
# Isolamento e permissão.
assert not [x for x in call(actor='Bia',project='Boreal')['items'] if x.get('name')=='horta-'+tag]
refused(403,lambda:call('approve-ocr',actor='Teo',project='Boreal',id=own['id']))
print(tag,'landing sem script nem tráfego externo, versão 2, ZIP, isolamento e permissão OK')
