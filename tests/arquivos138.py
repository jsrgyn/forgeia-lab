"""Etapa 138 · arquivos produzidos. Em instância descartável de homologação, sem dado de verdade.
Cada tipo enviado, visto, baixado com a mesma impressão e decidido; recusas; captação dos módulos; ajuste pelo agente com dúvida e nova versão; alcance por endereço copiado; trechos de vídeo; limite; trilha; corrida; medidas.
Uso: . ./engine.sh; python3 -B tests/arquivos138.py <instância>"""
import json,sys
from pathlib import Path
from apoio123 import *
EXEMPLOS=r'''
import importlib.util,base64,json
s=importlib.util.spec_from_file_location('o','/srv/office66.py');o=importlib.util.module_from_spec(s);s.loader.exec_module(o)
from pathlib import Path
from tempfile import TemporaryDirectory
from docx import Document
from openpyxl import Workbook
from datetime import date
out={}
with TemporaryDirectory() as r,o.desktop(Path(r)) as desk:
    r=Path(r);d=Document();d.add_heading('Plano da horta',0);d.add_paragraph('Regar as mudas às sete.');d.save(r/'a.docx')
    w=Workbook();s=w.active;s.title='Mudas';s.append(['Muda','Quantidade','Preço','Total','Plantio'])
    for i in range(2,252):s.append([f'Muda {i-1}',i,2,f'=B{i}*C{i}',date(2026,3,1)])
    t=w.create_sheet('Compras');t.append(['Item','Valor']);t.append(['Adubo',35.5]);w.save(r/'a.xlsx')
    for a,b,f in (('a.docx','a.doc','MS Word 97'),('a.xlsx','a.xls','MS Excel 97'),('a.xlsx','b.xlsx','Calc MS Excel 2007 XML')):
        x=o.opened(desk,(r/a).as_uri())
        if a=='a.xlsx':x.calculateAll()
        x.storeToURL((r/b).as_uri(),(o.prop('FilterName',f),));x.close(True)
    for k,n in (('a.docx','plano.docx'),('a.doc','plano.doc'),('a.xls','mudas.xls'),('b.xlsx','mudas.xlsx')):out[n]=base64.b64encode((r/k).read_bytes()).decode()
out['relatorio.pdf']=o.generate(dict(format='PDF',title='Relatório da horta',text='Colheita',project='Horta',values=[1,2]))['content']
print(json.dumps(out))
'''
PREPARO=(Path(__file__).parent/'atividades137.py').read_text().split("INSIDE=r'''")[1].split('# 1 ·')[0]
MIDIA=r'''
import base64,hashlib,io,subprocess,zipfile,urllib.parse,threading
import arquivos as F,formatos,ambiente,imageio_ffmpeg
def grava(ext,*a):
    p='/tmp/a138.'+ext;subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y',*a,p],check=True,timeout=100);return open(p,'rb').read()
X={k:base64.b64decode(v) for k,v in json.loads(os.environ.get('X') or EX).items()}
X['foto.png']=grava('png','-f','lavfi','-i','testsrc=s=320x200','-frames:v','1');X['foto.jpg']=grava('jpg','-f','lavfi','-i','testsrc=s=320x200','-frames:v','1');X['voz.wav']=grava('wav','-f','lavfi','-i','sine=440:d=2')
X['foto.webp']=grava('webp','-f','lavfi','-i','testsrc=s=320x200','-frames:v','1')
X['passeio.mp4']=grava('mp4','-f','lavfi','-i','testsrc2=s=640x360:r=12:d=20,noise=alls=30:allf=t','-f','lavfi','-i','sine=330:d=20','-c:v','libx264','-preset','ultrafast','-pix_fmt','yuv420p','-b:v','1500k','-c:a','aac','-movflags','+faststart','-shortest')
X['desenho.svg']='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 80 40"><rect width="80" height="40" fill="#0b6b4f"/><text x="8" y="24" fill="#ffffff">Horta</text></svg>'.encode()
X['mudas.csv']='Muda;Quantidade\r\nAlface;12\r\nCouve;=2+3\r\n'.encode();X['proposta.md']='# Proposta\n\nEntrega em **30 dias**.\n\n<script>alert(1)</script>\n'.encode();X['nota.txt']='Regar às sete.\n'.encode();X['dados.json']=b'{"muda":"alface","quantidade":12}';X['pedido.xml']=b'<?xml version="1.0"?><pedido><muda>Alface</muda></pedido>';X['regar.py']=b'def regar(horas):\n    return horas*2\n'
b=io.BytesIO();z=zipfile.ZipFile(b,'w');z.writestr('leia.txt','ok');z.close();X['pacote.zip']=b.getvalue()
sha=lambda b:hashlib.sha256(b).hexdigest();b64=lambda b:base64.b64encode(b).decode()
def arq(who,o='lista',F_=None,**k):return http(who,dict(op=o,**k),F_,'arquivos')
def quer(who,o='lista',**k):
    s,b=arq(who,o,**k);assert s==200,(who,o,s,b);return b
def pega(who,id,como='baixar',F_=None,**head):
    sid=J.get(who,('x','x'))[0];q=urllib.request.Request(f'http://127.0.0.1:8000/api/arquivo/{F_ or A}/{id}/{como}',headers={'Cookie':f'{catalog.cookie_name}={sid}',**head})
    try:
        with urllib.request.urlopen(q,timeout=60) as r:return r.status,r.read(),r.headers
    except urllib.error.HTTPError as e:return e.code,e.read(),e.headers
def envia(who,nome,raw,**k):return arq(who,'enviar',nome=nome,conteudo=b64(raw),chave=uuid.uuid4().hex,**k)
def dec(who,id,k,texto='Conferido',key=None,**m):return arq(who,'decidir',id=id,decisao=k,hash=m.pop('hash',None) or quer(who,'ver',id=id)['hash'],texto=texto,chave=key or uuid.uuid4().hex,**m)
'''
INSIDE=r'''
demand('D01')
VTT='WEBVTT\n\n00:00.000 --> 00:02.000\nBoas-vindas à horta\n'
# 1 · Um exemplo de cada tipo: enviado, visto, baixado igual e decidido por outra pessoa.
MODO={'pdf':'pdf','docx':'convertido','doc':'convertido','xlsx':'planilha','xls':'convertido','csv':'planilha','txt':'texto','md':'texto','json':'texto','xml':'texto','py':'texto','png':'imagem','jpg':'imagem','webp':'imagem','svg':'imagem','wav':'audio','mp4':'video','zip':'nenhum'};ID={}
for n,raw in X.items():
    s,r=envia('Íris',n,raw,demanda='D01',legenda=VTT if n[-3:] in ('wav','mp4') else '');assert s==200,(n,s,r);i=ID[n]=r['id'];v=quer('Noé','ver',id=i);ext=n.rsplit('.')[-1];assert (v['modo'],v['hash'],v['tamanho'],v['versao'],v['situacao'],v['setor_nome'])==(MODO[ext],sha(raw),len(raw),1,'Aguardando decisão','Mudas'),(n,v)
    s,body,h=pega('Noé',i);assert s==200 and sha(body)==sha(raw) and h['content-type']=='application/octet-stream' and h['content-disposition'].startswith('attachment') and h['x-content-type-options']=='nosniff',(n,s,h)
    if MODO[ext]=='texto':assert quer('Noé','texto',id=i)['texto'].strip()
    elif v['tipo']=='Planilha':assert quer('Noé','planilha',id=i)['linhas']
    elif MODO[ext]!='nenhum':
        s,body,h=pega('Noé',i,'ver');assert s==200 and body,(n,s,body[:200]);want={'docx':'application/pdf','doc':'application/pdf'}.get(ext,formatos.mime(ext.upper()));assert h['content-type']==want and h['content-disposition'].startswith('inline'),(n,h['content-type'])
        if want=='application/pdf':assert body[:5]==b'%PDF-'
    s,r=dec('Gil',i,'aprovar','Conferido na tela');assert s==200 and r['situacao']=='Aprovado',(n,s,r);d=quer('Noé','ver',id=i)['feitas'][0];assert d['ato']=='Aprovado' and d['versao']==1 and d['quem'].startswith('Gil') and d['quando'],d
assert 'Regar' in quer('Noé','texto',id=ID['nota.txt'])['texto'] and quer('Noé','ver',id=ID['plano.docx'])['convertido']
p=quer('Noé','planilha',id=ID['mudas.xlsx'],pagina=3);assert p['abas']==['Mudas','Compras'] and p['paginas']==3 and p['total']==251 and p['linhas'][0][0]['v']=='Muda 200' and p['linhas'][0][3]=={'v':'402','f':'=B201*C201'} and p['linhas'][0][4]['v']=='01/03/2026',p['linhas'][0]
assert quer('Noé','planilha',id=ID['mudas.xls'],aba=1)['linhas'][1][0]['v']=='Adubo' and quer('Noé','planilha',id=ID['mudas.csv'])['linhas'][2][1]['v']=='=2+3'
ok(f'{len(X)} exemplos: vistos, baixados com a mesma impressão e aprovados por outra pessoa')

# 2 · Recusas e conteúdo ativo.
def recusa(nome,raw,parte,code=422):no(code,parte,envia('Íris',nome,raw))
recusa('foto.png',X['relatorio.pdf'],'o conteúdo é PDF');recusa('nota.txt',X['foto.png'],'o conteúdo é PNG');recusa('plano.pdf',X['plano.docx'],'DOCX');recusa('foto.jpg',b'texto simples','não combina');recusa('sem',b'texto simples','extensão');recusa('virus.exe',b'MZ'+b'\0'*50,'executável');recusa('relatorio.pdf',b'MZ'+b'\0'*50,'executável');recusa('vazio.txt',b'','vazio')
def refaz(src,troca={},novo={}):
    b=io.BytesIO();a=zipfile.ZipFile(io.BytesIO(src));z=zipfile.ZipFile(b,'w',zipfile.ZIP_DEFLATED)
    for n in a.namelist():z.writestr(n,troca.get(n) or a.read(n))
    for n,v in novo.items():z.writestr(n,v)
    z.close();return b.getvalue()
recusa('plano.docx',refaz(X['plano.docx'],novo={'word/vbaProject.bin':b'x'}),'macro');recusa('mudas.xlsm',refaz(X['mudas.xlsx'],novo={'xl/vbaProject.bin':b'x'}),'macro');recusa('mudas.xls',X['mudas.xls']+'_VBA_PROJECT'.encode('utf-16le'),'macro')
b=io.BytesIO();z=zipfile.ZipFile(b,'w',zipfile.ZIP_DEFLATED);z.writestr('a',b'\0'*70_000_000);z.close();recusa('bomba.zip',b.getvalue(),'exagerado');b=io.BytesIO();z=zipfile.ZipFile(b,'w');[z.writestr(str(i),'') for i in range(2001)];z.close();recusa('muitos.zip',b.getvalue(),'exagerado');recusa('fora.zip',refaz(X['pacote.zip'],novo={'../../etc/x':'x'}),'inseguros');recusa('quebrado.zip',X['pacote.zip'][:40],'quebrado')
import struct;recusa('gigante.png',X['foto.png'][:16]+struct.pack('>II',50000,50000)+X['foto.png'][24:],'grande demais');no(413,'10 MB',envia('Íris','grande.txt',b'a'*10_000_001))
mau='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 9 9" onload="alert(1)"><script>alert(2)</script><foreignObject/><a href="javascript:alert(3)"/><image href="https://example.invalid/x.png"/><rect width="9" height="9" style="background:url(https://example.invalid)"/></svg>'.encode()
s,r=envia('Íris','mau.svg',mau);assert s==200;s,body,h=pega('Noé',r['id'],'ver');t=body.decode();assert s==200 and '<rect' in t.replace('ns0:','') and not re_find(r'script|onload|javascript|example|foreignObject|style',t),t;assert pega('Noé',r['id'])[1]==mau
recusa('entidade.svg',b'<!DOCTYPE svg [<!ENTITY a "x">]><svg xmlns="http://www.w3.org/2000/svg">&a;</svg>','recusada')
s,r=envia('Íris','ativo.pdf',X['relatorio.pdf']+b'\n/OpenAction /JavaScript (x)');v=quer('Noé','ver',id=r['id']);assert v['modo']=='nenhum' and 'segurança' in v['aviso'];assert pega('Noé',r['id'],'ver')[0]==422
s,r=envia('Íris','ativo2.pdf',X['relatorio.pdf']+b'\n/OpenAction /J#61vaScript (x)');assert quer('Noé','ver',id=r['id'])['modo']=='nenhum'
# Planilha pequena que abre enorme e definição escondida depois do começo: recusadas sem gastar memória.
import random,tracemalloc
from fastapi import HTTPException
AB='<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">';PECA='xl/sharedStrings.xml'
def abre_mal(texto,parte):
    raw=refaz(X['mudas.xlsx'],{PECA:texto.encode()},{'xl/media/enche.bin':random.Random(1).randbytes(150_000)});tracemalloc.start()
    try:formatos.planilha(raw,'XLSX')
    except HTTPException as e:assert e.status_code==422 and parte in e.detail,e.detail
    else:raise AssertionError('planilha aceita: '+parte)
    top=tracemalloc.get_traced_memory()[1];tracemalloc.stop();assert top<90_000_000,(parte,top)
assert PECA in zipfile.ZipFile(io.BytesIO(X['mudas.xlsx'])).namelist()
abre_mal(AB+'<si>'+'<t/>'*3_000_000+'</si></sst>','grande demais');abre_mal('<!--'+' '*4100+'--><!DOCTYPE sst [<!ENTITY a "x">]>'+AB+'</sst>','ativo recusado')
s,r=envia('Íris','../../etc/pass\u202ewd nota.txt',b'oi');assert s==200 and quer('Íris','ver',id=r['id'])['nome']=='passwd nota.txt';s,r=envia('Íris','pagina.html',b'<h1>Oi</h1><script>1</script>');assert quer('Noé','ver',id=r['id'])['modo']=='texto' and pega('Noé',r['id'],'ver')[0]==422
ok('Extensão trocada, macro, executável, compactado exagerado, imagem gigante e PDF ativo recusados ou sem exibição; SVG exibido sem script')

# 3 · O que os módulos geram entra sozinho, sem copiar, e a aprovação de origem vale para o mesmo conteúdo.
def modulo(area,action,**i):tx(lambda c:admin.log(c,D.org_of(c),P['Íris'],area,action,dict(project=A,env='staging',**i)),A,P['Íris'])
antes=tx(lambda c:F.ocupado(c),A,OWNER);doc=dict(id='doc138'+S,kind='document',format='DOCX',content=b64(X['plano.docx']),author=P['Íris'],approved=False,checks={});modulo('Documentos locais','generate',**doc);achou=quer('Noé',busca='documento-doc138')['itens'];assert len(achou)==1 and achou[0]['situacao']=='Aguardando decisão' and achou[0]['tipo']=='Documento',achou
assert tx(lambda c:F.ocupado(c),A,OWNER)==antes;i=achou[0]['id'];assert sha(pega('Noé',i)[1])==sha(X['plano.docx']);modulo('Documentos locais','approve',**{**doc,'approved':True});assert quer('Noé','ver',id=i)['situacao']=='Aprovado' and quer('Noé',busca='documento-doc138')['total']==1
modulo('Documentos locais','generate',**{**doc,'content':b64(refaz(X['plano.docx'],novo={'word/nota.xml':'<a/>'}))});v=quer('Noé','ver',id=quer('Noé',busca='documento-doc138')['itens'][0]['id']);assert v['versao']==2 and v['situacao']=='Aguardando decisão' and [x['situacao'] for x in v['versoes']]==['Aguardando decisão','Substituído'],v['versoes']
modulo('Vídeo local','asset',id='file-v138'+S,kind='file',content=b64(X['passeio.mp4']),vtt=VTT);v=quer('Noé',busca='video-v138')['itens'][0];assert v['tipo']=='Vídeo' and quer('Noé','ver',id=v['id'])['legenda'] and pega('Noé',v['id'],'legenda')[1].decode()==VTT
modulo('Kit de Vendas','proposal',id='venda'+S,files={'PDF':dict(content=b64(X['relatorio.pdf']))});assert quer('Noé',busca='proposta-venda')['itens'][0]['sensibilidade']=='Restrita';modulo('Documentos locais','generate',**{**doc,'id':'ruim','content':'%%%'});ok('Módulo que gera arquivo registra sozinho; o conteúdo do diário é apontado e não ocupa espaço; módulo não para por causa do registro')

# 4 · Vídeo em trechos.
raw=X['passeio.mp4'];i=ID['passeio.mp4'];assert len(raw)>1_500_000,len(raw);s,b1,h=pega('Noé',i,'ver',Range='bytes=0-');assert s==206 and len(b1)==F.PARTE and h['content-range']==f'bytes 0-{F.PARTE-1}/{len(raw)}' and h['accept-ranges']=='bytes';a=len(raw)-5000
for faixa,want in ((f'bytes={a}-',raw[a:]),('bytes=100-199',raw[100:200]),('bytes=-300',raw[-300:]),(f'bytes={a}-99999999',raw[a:])):s,body,h=pega('Noé',i,'ver',Range=faixa);assert s==206 and body==want,(faixa,s,len(body))
s,_,h=pega('Noé',i,'ver',Range=f'bytes={len(raw)}-');assert s==416 and h['content-range']==f'bytes */{len(raw)}';s,body,_=pega('Noé',quer('Noé',busca='video-v138')['itens'][0]['id'],'ver',Range='bytes=1000-1999');assert s==206 and body==raw[1000:2000];ok('Vídeo avança por trechos de até 1 MB, do depósito e do diário')

# 5 · Ajuste feito pelo agente: atividade, dúvida, resposta, versão ligada ao pedido e nova decisão.
# O arquivo é do setor Mudas. Só o agente de lá pode ajustar, então o de Compras fica parado neste trecho.
op('pause',AG,id=G['Compras'],reason='Ensaio do ajuste')
demand('D02');run('D02','Analista',1);j=until('D02','concluído');s,r=arq('Íris','guardar',execucao=str(j['id']));assert s==200,r;f=quer('Noé','ver',id=r['id']);assert f['agente_nome'].startswith('Analista') and f['demanda']=='D02' and f['setor_nome']=='Mudas' and arq('Íris','guardar',execucao=str(j['id']))[1]['repetida'];first=f['id'];text=quer('Noé','texto',id=first)['texto'];word=next(w for w in text.split() if len(w)>6 and w.isalpha())
s,r=dec('Gil',first,'ajustes','Deixe mais claro',ponto='primeiro parágrafo');assert s==200 and 'recebeu' in r['frase'],r
def espera_(fn,t=40):
    for _ in range(t*2):
        if x:=fn():return x
        time.sleep(.5)
    raise AssertionError('não aconteceu')
q=espera_(lambda:next((p for p in quer('Noé','ver',id=first)['pedidos'] if p['situacao']=='Com dúvida'),None));assert 'formato' in q['pergunta'] and q['ponto']=='primeiro parágrafo'
act=next(x for x in get('Gil',visao='decidir')['itens'] if x['id']=='arquivo-'+q['id']);assert act['tipo']=='Ajuste de arquivo' and act['situacao']=='Com dúvida' and see('Gil',act['id'])['pergunta'];assert 'arquivo-'+q['id'] not in [x['id'] for x in get('Íris',visao='decidir')['itens']]
op('activate',AG,id=G['Compras'])
do('Gil',act['id'],'responder',f'Troque "{word}" por "Trocado138"');new=espera_(lambda:next((p['entrega'] for p in quer('Noé','ver',id=first)['pedidos'] if p['entrega']),None));n2=quer('Noé','ver',id=new);assert n2['versao']==2 and n2['situacao']=='Aguardando decisão' and n2['nasceu']['id']==q['id'] and not n2['feitas'] and n2['agente_nome']==f['agente_nome'];t2=quer('Noé','texto',id=new)['texto'];assert 'Trocado138' in t2 and word not in t2
assert quer('Noé','ver',id=first)['situacao']=='Substituído' and see('Gil',act['id'])['situacao']=='Finalizada';no(409,'mais nova',dec('Gil',first,'aprovar'));s,r=dec('Gil',new,'aprovar');assert s==200 and [x['situacao'] for x in quer('Noé','ver',id=new)['versoes']]==['Aprovado','Substituído'];assert new in [x['id'] for x in see('Íris','demanda-D02')['arquivos']];ok('Pedido de ajuste vira atividade do agente; a dúvida volta a quem pediu; a versão nova nasce ligada ao pedido e sem aprovação')

# 6 · Revisão por outra pessoa, ajuste por pessoa, regras de quem decide e repetição.
i=envia('Íris','revisar.txt',b'um',demanda='D01')[1]['id'];no(403,'Outra pessoa',dec('Íris',i,'aprovar'));no(422,'Escolha quem',dec('Gil',i,'revisao','Confira o número'));v=quer('Gil','ver',id=i);assert P['Caio'] in [p['id'] for p in v['revisores']] and P['Íris'] not in [p['id'] for p in v['revisores']] and P['Mila'] not in [p['id'] for p in v['revisores']]
s,r=dec('Gil',i,'revisao','Confira o número',pessoa=P['Caio'],ponto='linha 1');assert s==200,r;act=next(x for x in get('Caio',visao='decidir')['itens'] if x['tipo']=='Revisão de arquivo');assert act['situacao']=='Aguardando aprovação' and see('Caio',act['id'])['origem']['registro']==i
s,r=dec('Caio',i,'ajustes','Escreva dois');assert s==200 and r['frase'].startswith('Íris'),r;assert get('Íris',visao='decidir')['itens'][0]['situacao']=='Devolvida';k=quer('Íris','ver',id=i);assert k['envia'];s,r=arq('Íris','enviar',nome='revisar.txt',conteudo=b64(b'dois'),de=i,chave=uuid.uuid4().hex);assert s==200;m=quer('Caio','ver',id=r['id']);assert m['versao']==2 and m['nasceu']['texto']=='Escreva dois' and m['situacao']=='Aguardando decisão'
h=m['hash'];out=[];ts=[threading.Thread(target=lambda w=w,k=k:out.append(dec(w,m['id'],k,'Ao mesmo tempo',hash=h))) for w,k in (('Gil','aprovar'),('Ada','reprovar'))];[t.start() for t in ts];[t.join() for t in ts];assert sorted(x[0] for x in out)==[200,409] and 'já decidiu' in json.dumps(out,ensure_ascii=False),out
i=envia('Íris','repete.txt',b'xis')[1]['id'];key=uuid.uuid4().hex;one=dec('Gil',i,'reprovar','Não serve',key);two=dec('Gil',i,'reprovar','Não serve',key);assert one[1]['frase']==two[1]['frase'] and two[1]['repetida'] and len(quer('Gil','ver',id=i)['feitas'])==1;no(409,'outro conteúdo',dec('Gil',envia('Íris','imp.txt',b'z')[1]['id'],'aprovar',hash='0'*64));no(422,'motivo',dec('Gil',envia('Íris','mot.txt',b'zz')[1]['id'],'reprovar',''))
i=envia('Íris','volta.txt',b'volta')[1]['id'];dec('Gil',i,'ajustes','Mude algo');p=quer('Gil','ver',id=i)['pedidos'][0];no(403,'quem pediu',arq('Caio','cancelar',pedido=p['id']));assert arq('Gil','cancelar',pedido=p['id'])[0]==200 and quer('Gil','ver',id=i)['situacao']=='Aguardando decisão';ok('Quem envia não decide; revisão e ajuste chegam à pessoa certa; duas decisões juntas gravam uma; repetir não duplica')

# 7 · Alcance: endereço copiado, outra fábrica, sem sessão, perda na hora e conteúdo restrito.
i=ID['nota.txt'];assert pega('Ada',i)[0]==200;demand('D03','Compras');fora=envia('Íris','compras.txt',b'compras',demanda='D03')[1]['id']
assert pega('Beto',i)[0]==404 and pega('Ada',fora)[0]==404 and pega('Beto',fora)[0]==200 and arq('Beto','ver',id=i)[0]==404 and arq('Beto','decidir',id=i,decisao='aprovar',hash='0'*64,chave='chave-qualquer')[0]==404;nomes_=lambda w:{x['id'] for x in quer(w,tamanho=100)['itens']};assert fora not in nomes_('Ada') and fora in nomes_('Beto') and i not in nomes_('Beto')
assert pega('ninguém',i)[0]==401 and pega('Noé',i,F_=B)[0]==404 and pega('Noé',i,**{'Sec-Fetch-Site':'cross-site'})[0]==403 and pega('Noé',uuid.uuid4())[0]==404 and pega('Noé','abc')[0]==404;no(403,'só consulta',envia('Mila','x.txt',b'x'));assert pega('Mila',i)[0]==200 and quer('Mila','ver',id=i)['decisoes']==[]
tx(lambda c:perfis.assign(c,D.org_of(c),A,P['Ada'],['resp-setor'],{'resp-setor':[N['Compras']]}),A,OWNER);assert pega('Ada',i)[0]==404 and pega('Ada',fora)[0]==200;tx(lambda c:perfis.assign(c,D.org_of(c),A,P['Ada'],['resp-setor'],{'resp-setor':[N['Mudas']]}),A,OWNER);assert pega('Ada',i)[0]==200
i=envia('Íris','sigilo.txt',b'sigilo',sensibilidade='Restrita',demanda='D01')[1]['id'];assert pega('Noé',i)[0]==(200 if 'Exportar' in tx(lambda c:access.effective(c,access.row(c,A,P['Noé']),'Restrita','demandas'),A,P['Noé']) else 403) and pega('Mila',i)[0]==403;tx(lambda c:c.execute("INSERT INTO grants_lab VALUES(%s,%s,'Ler','*','*','Restrita',false)",(D.org_of(c),P['Mila'])),A,OWNER);assert pega('Mila',i)[0]==404 and i not in nomes_('Mila') and arq('Mila','ver',id=i)[0]==404
tx(lambda c:c.execute('UPDATE principals SET blocked=true WHERE person=%s',(P['Mila'],)),A,OWNER);assert pega('Mila',ID['nota.txt'])[0] in (401,403,404);ok('Endereço copiado não abre fora do alcance; trocar o alcance, bloquear e restringir valem no pedido seguinte')

# 8 · Trilha, limite, conversão fora do ar e conteúdo alterado.
t=quer('dono','trilha',id=ID['nota.txt'])['itens'];acts=[x['action'].split(' ·')[0] for x in t];assert {'Registrado','Visualizado','Baixado','Aprovado'}<=set(acts) and any(x['quem'].startswith('Mila') for x in t),acts;assert quer('Ada','trilha',id=ID['nota.txt'])['itens'];no(403,'administra o setor',arq('Caio','trilha',id=ID['nota.txt']))
def curto(c):F.FABRICA=F.ocupado(c)+10;o=F.olhar(c,A,P['Íris']);return F.enviar(o,dict(nome='cheio.txt',conteudo=b64(b'conteudo novo de verdade'),chave='x'*9))
try:tx(curto,A,P['Íris']);raise SystemExit('passou do limite')
except F.HTTPException as e:assert e.status_code==413 and 'A fábrica usa' in e.detail,e.detail
def igual(c):o=F.olhar(c,A,P['Íris']);return F.enviar(o,dict(nome='repetido.txt',conteudo=b64(X['nota.txt']),chave='y'*9))
tx(igual,A,P['Íris']);F.FABRICA=300_000_000;up=ambiente.up;ambiente.up=lambda s:False
try:F.converte(X['plano.docx'],'DOCX');raise SystemExit('converteu')
except F.HTTPException as e:assert e.status_code==503 and 'Baixe' in e.detail
finally:ambiente.up=up
def mexe(sql):
    try:tx(lambda c:c.execute(sql),A,OWNER);raise SystemExit('mudou: '+sql)
    except Exception as e:assert 'psycopg' in type(e).__module__,e
for q in ("UPDATE files SET hash=repeat('0',64)","DELETE FROM files","UPDATE file_events SET ato='x'","DELETE FROM file_events","UPDATE file_blobs SET size=size","DELETE FROM file_blobs","DELETE FROM file_requests"):mexe(q)
ok('Trilha só para quem administra o setor; limite da fábrica com mensagem; sem conversão, a tela oferece o download; versão, trilha e conteúdo não mudam')

# 9 · Medidas.
big=os.urandom(9_900_000)
def poe(c):s=time.time();h=F.guarda(c,D.org_of(c),big);return h,time.time()-s
h,t1=tx(poe,A,OWNER);s=time.time();assert sha(bytes(tx(lambda c:c.execute('SELECT body FROM file_blobs WHERE hash=%s',(h,)).fetchone()['body'],A,OWNER)))==h;t2=time.time()-s;s=time.time();tx(lambda c:c.execute('SELECT substring(body from 9000000 for 1000) FROM file_blobs WHERE hash=%s',(h,)).fetchone(),A,OWNER);t3=time.time()-s
tx(lambda c:c.execute("INSERT INTO files(org,id,grupo,versao,nome,tipo,formato,tamanho,hash,autor,origem,chave,situacao,criado) SELECT %s,gen_random_uuid(),gen_random_uuid(),1,'carga-'||n||'.txt','Texto','TXT',5,%s,%s,'{\"de\":\"envio\"}','carga|'||n,'Aguardando decisão',now()-make_interval(mins=>n) FROM generate_series(1,5000) n",(D.org_of(c),h,P['Íris'])),A,OWNER)
s=time.time();l=quer('Noé',busca='carga',ordem='nome',tamanho=50);t4=time.time()-s;assert l['total']==5000 and len(l['itens'])==50 and l['espaco']['limite']==300_000_000;s=time.time();quer('Noé');t5=time.time()-s;print('medidas',json.dumps(dict(grava_10mb=round(t1,3),le_10mb=round(t2,3),trecho=round(t3,3),lista_5000=round(t4,3),lista=round(t5,3))));assert t4<1 and t5<1
print('arquivos138 OK')
'''
if __name__=='__main__':
    i=Instance(sys.argv[1])
    if i.sql('select count(*) from people where owner')=='0':i.sql("insert into people(person,name,login,owner) values('Pdonoinstancia','Marta Reis','marta',true)")
    EX=i.docker('exec','-i',i.project+'-office66-1','/usr/bin/python3','-B','-',data=EXEMPLOS)
    code=PREPARO+'\nEX='+repr(EX)+'\nimport re\nre_find=re.search\n'+MIDIA+INSIDE
    r=i.python(code,O=i.sql('select person from people where owner'));print(r);assert 'arquivos138 OK' in r
