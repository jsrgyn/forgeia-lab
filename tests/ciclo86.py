"""Etapa 86 · cenário integrado 81–85: Markdown aprovado → RAG, SQL publicado → agente, especialista, falhas, OCR → RAG, planilha → relatório,
XML/XSD/WSDL e REST, formulário, landing, transferência assinada para Boreal e comparação de recuperação."""
import base64,json,time,uuid
import databases48,editor47,evo,google83,library83,profiles83,rag81,sql85,transfer86
from fastapi import HTTPException
tag=uuid.uuid4().hex[:6];T=transfer86.AREA
def go(area,op='list',who='Ana',p='Aurora',**k):
    r=evo.call(p,who,area,op,k)
    if op!='list' and isinstance(r,dict) and r.get('ticket') and area in (rag81.AREA,editor47.AREA):rag81.schedule(p,r.get('runner',who),r).result(25)
    return r
def denied(code,*a,**k):
    try:go(*a,**k)
    except HTTPException as e:assert e.status_code==code,(e.status_code,e.detail);return str(e.detail)
    raise AssertionError('esperava recusa')
def wait(t,who='Ana'):
    for _ in range(80):
        r=go(sql85.AREA,'result',who,ticket=t)
        if r['state']!='Executando':return r
        time.sleep(.05)
pool=rag81.manage
agents=go(google83.AREA)['agents'];rui=next(k for k,v in agents.items() if v=='Rui agente');joao=next(k for k,v in go(databases48.AREA)['agents'].items() if v=='João')
base='c86-'+tag;alias='db86-'+tag
go(rag81.AREA,'wizard',alias=base,name='Ciclo 86',agent=rui,dimension=256)
go(sql85.AREA,'index',alias=base)
# 1. Markdown escrito, aprovado por outra pessoa e citado.
doc=dict(slug='rotina-'+tag,folder='DBA',title='Rotina '+tag,kind='Procedimento',priority=3,files={},tags=['dba'],rag=dict(base=base),markdown=f'# Rotina {tag}\n\nReindexar a tabela turmalina{tag} no domingo.')
d=go(editor47.AREA,'draft',document=doc,base=0);go(editor47.AREA,'approve','Carla',id=d['id'])
hit=go(rag81.AREA,'search',alias=base,agent=rui,question='quando reindexar turmalina'+tag)['hits'];assert hit[0]['source']=='md:rotina-'+tag
# 2. Consulta documentada, publicada por outra pessoa, liberada e usada com conta restrita.
go(databases48.AREA,'register',**databases48.template('PostgreSQL'),alias=alias,sector='Requisitos',default=False,agents=[joao])
q=dict(name='Devoluções '+tag,slug='devolucoes-'+tag,folder='QA',description='Conta devoluções fictícias por setor.',goal='Acompanhar retrabalho.',category='QA',module='Clientes',alias=alias,dialect='PostgreSQL',
    sql='SELECT sector, sum(returns) AS total FROM work_items WHERE returns IS NOT NULL GROUP BY sector ORDER BY sector',params={},columns=['sector','total'],masked=[],entities=['Cliente'],tags=['qa'],sectors=['Requisitos'])
s=go(sql85.AREA,'save',**q,base=0);go(sql85.AREA,'approve','Rui',id=s['id']);go(sql85.AREA,'grant',id=s['id'],agent=joao)
r=wait(go(sql85.AREA,'agent-run',agent=joao,slug=q['slug'],values={})['ticket']);assert r['rows']==[['QA',1],['Técnico','5']] or [x[0] for x in r['rows']]==['QA','Técnico'],r
for _ in range(40):
    hits=[h['source'] for h in go(rag81.AREA,'search',alias=base,agent=rui,question='consulta devoluções retrabalho setor '+tag)['hits']]
    if 'sql:'+q['slug'] in hits:break
    time.sleep(.1)
assert 'sql:'+q['slug'] in hits,hits
# 3. Especialista escolhido e avaliação medida.
go(profiles83.AREA,'seed') if not any(p['alias']=='dba-multiplataforma' for p in go(profiles83.AREA)['profiles']) else None
exercise=next(k for k,v in go(profiles83.AREA)['exercises'].items() if '5.7' in v['version'])
route=go(profiles83.AREA,'route',exercise=exercise);print('Especialista escolhido:',json.dumps(route,ensure_ascii=False)[:220])
# 4. Falhas: agente sem acesso, fornecedor indisponível, documento revogado, SQL incompatível.
teo=next(k for k,v in agents.items() if v=='Téo agente')
denied(403,rag81.AREA,'search',alias=base,agent=teo,question='x turmalina')
denied(403,sql85.AREA,'agent-run',agent=next(k for k in go(sql85.AREA)['mine'] if k!=joao),slug=q['slug'],values={})
go(rag81.AREA,'provider',alias=base);denied(409,rag81.AREA,'search',alias=base,agent=rui,question='turmalina');go(rag81.AREA,'provider',alias=base)
bad=go(sql85.AREA,'save',**dict(q,slug='ruim-'+tag,dialect='MySQL 5.7',alias='',sql='WITH a AS (SELECT sector, returns AS total FROM work_items) SELECT sector, total FROM a'),base=0)
assert bad['status']=='Rascunho' and 'MySQL 8.0' in bad['report']['problems'][0]
denied(409,sql85.AREA,'approve','Rui',id=bad['id'])
print('Falhas controladas: sem acesso, provedor indisponível e SQL incompatível')
# 5. PDF digitalizado → OCR → aprovação → RAG. CSV → planilha. Contratos, formulário e landing.
L=library83.AREA;D='Documentos locais'
import io
from PIL import Image,ImageDraw,ImageFont
b64=lambda v:base64.b64encode(v).decode()
img=Image.new('RGB',(1240,500),'white');font=ImageFont.truetype(next(__import__('pathlib').Path('/usr/share/fonts/dejavu69').rglob('DejaVuSans.ttf')),44)
ImageDraw.Draw(img).text((60,120),'Poda de abacateiro em agosto\ncom ferramenta limpa',fill='black',font=font)
raw=io.BytesIO();img.save(raw,'PDF',resolution=150)
o=go(L,'ocr',name='poda.pdf',data=b64(raw.getvalue()));assert 'abacateiro' in o['markdown'].lower() and o['pages'][0]['origin'],o
go(L,'approve-ocr','Davi',id=o['id'])
d3=go(editor47.AREA,'draft',document=dict(doc,slug='poda-'+tag,title='Poda '+tag,markdown='# Poda '+tag+'\n\n'+o['markdown']),base=0);go(editor47.AREA,'approve','Carla',id=d3['id'])
assert go(rag81.AREA,'search',alias=base,agent=rui,question='poda de abacateiro em agosto')['hits'][0]['source']=='md:poda-'+tag
csvr=go(L,'inspect',name='colheita.csv',kind='CSV',data=b64('item;kg\n007;12\n008;30\n'.encode()),mapping={});assert '007' in json.dumps(csvr)
values=[12,30];files={}
for fmt in ('XLSX','PDF','PPTX'):
    g=go(D,'generate',format=fmt,values=values,text='Colheita fictícia de '+tag,old='Rascunho');go(D,'approve','Davi',id=g['id']);files[fmt]=base64.b64decode(go(D,'download',id=g['id'])['content'])
assert files['XLSX'][:2]==files['PPTX'][:2]==b'PK' and files['PDF'][:5]==b'%PDF-'
print('PDF digitalizado → OCR → aprovação → citação no RAG; CSV → planilha, relatório e apresentação')
# 6. Transferência assinada para outra organização: sem segredos, tudo volta a revisão e o índice recriado recupera o mesmo conteúdo.
pkg=go(T,'export',documentos=['rotina-'+tag],consultas=[q['slug']],perfis=['dba-multiplataforma'],bases=[base])['content']
inner=json.loads(base64.b64decode(json.loads(base64.b64decode(pkg))['content']));text=json.dumps(inner)
for w in (alias,joao,'"grants"','"secret"','reader'):assert w not in text,w
bad=json.loads(base64.b64decode(pkg));bad['content']=base64.b64encode(base64.b64decode(bad['content']).replace(b'domingo',b'segunda')).decode()
import hashlib
bad['sha256']=hashlib.sha256(base64.b64decode(bad['content'])).hexdigest()
assert 'Assinatura' in denied(403,T,'import','Bia','Boreal',package=json.dumps(bad),kind='perfis')
P=dict(p='Boreal',package=pkg)
print('Prévia no destino:',[(i['tipo'],i['efeito']) for i in go(T,'preview','Bia',**P)['itens']])
go(T,'import','Eva',kind='documentos',**P);go(T,'import','Bia',kind='consultas',**P);
if not go(profiles83.AREA,who='Bia',p='Boreal')['levels']:
    assert 'Nível' in denied(409,T,'import','Bia','Boreal',package=pkg,kind='perfis');go(profiles83.AREA,'seed','Bia','Boreal')
go(T,'import','Bia',kind='perfis',**P)
target=[k for k,r in go(google83.AREA,who='Bia',p='Boreal')['agents'].items()]
from catalog import connect,dict_row
import backlog,roster
with connect() as db:
    c=db.cursor(row_factory=dict_row);backlog.context(c,'Boreal','Bia');org=c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id']
    target=next(k for k,r in rag81.agents(c,org,'Boreal').items() if r['human']=='Bia')
go(T,'import','Bia',kind='bases',agent=target,**P)
for _ in range(60):
    cfg=next(x for x in go(rag81.AREA,who='Bia',p='Boreal')['configs'] if x['alias']==base)
    if cfg['active'] and cfg['job']['status'] not in ('Na fila','Processando'):break
    time.sleep(.1)
other=go(rag81.AREA,'search','Bia','Boreal',alias=base,agent=target,question='quando reindexar turmalina'+tag)['hits']
assert (other[0]['source'],other[0]['text'],other[0]['score'])==(hit[0]['source'],hit[0]['text'],hit[0]['score']),(other[:1],hit[:1])
assert next(x for x in go(sql85.AREA,who='Bia',p='Boreal')['records'] if x['slug']==q['slug'])['status']=='Em revisão'
denied(403,rag81.AREA,'search','Bia','Boreal',alias=base,agent=rui,question='turmalina')
print('Transferência: mesma citação e pontuação no destino, autorização própria, itens em revisão')
# 7. Documento arquivado sai do índice de origem.
go(editor47.AREA,'archive','Carla',id=d['id'])
assert not any(h['source']=='md:rotina-'+tag for h in go(rag81.AREA,'search',alias=base,agent=rui,question='turmalina'+tag)['hits'])
go(sql85.AREA,'index',alias=base,active=False);go(rag81.AREA,'disable',alias=base)
go(databases48.AREA,'revoke',id=next(x['id'] for x in go(databases48.AREA)['records'] if x['alias']==alias))
print('ciclo86 OK',tag)
