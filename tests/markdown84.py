"""Etapa 84 · biblioteca editorial Markdown: concorrência, publicação, índice RAG oficial com citação real,
exportações higienizadas (HTML/PDF/ZIP), comentários, arquivamento e recuperação por nova versão. Roda no contêiner da API."""
import base64,uuid
import admin,rag81,google83
from catalog import connect,dict_row
from fastapi import HTTPException
tag=uuid.uuid4().hex[:6]
AREA='Biblioteca editorial'


def call(op='list',actor='Ana',area=AREA,**k):
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        v=admin.manage(c,'Aurora',actor,admin.Operation(area=area))
        if op=='list':return v
        r=admin.manage(c,'Aurora',actor,admin.Operation(area=area,op=op,args=k,expected=v['version']))
    if isinstance(r,dict) and r.get('ticket'):rag81.schedule('Aurora',r.get('runner',actor),r).result(25)
    return r


def refused(code,fn,*a,**k):
    try:fn(*a,**k)
    except HTTPException as e:
        assert e.status_code==code,(e.status_code,e.detail);return str(e.detail)
    raise AssertionError('esperava recusa '+str(code))


PNG='iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=='
slug='md84-'+tag
alias='md84-'+tag
pool=call('list',area=google83.AREA)['agents']
rui=next(k for k,v in pool.items() if v=='Rui agente')
call('wizard',area=rag81.AREA,alias=alias,name='Markdown 84',agent=rui,dimension=256)
data=call()
assert 'Personalidade' in data['kinds'] and data['templates']['SQL'].startswith('---\ntipo: SQL') and '## Dialeto' in data['templates']['SQL']
assert any(b['alias']==alias for b in data['bases'])
MD=f"""---
tipo: Manual
responsavel: Ana
---
# Guia de índices {tag}

O **plano de manutenção** usa *estatísticas* e `VACUUM` semanal. Palavra única: zirconita{tag}.

| Banco | Janela |
|---|---|
| PostgreSQL | domingo |

- [x] revisar índices inchados
- [ ] agendar reindexação

![diagrama](anexos/p.png) [referência](https://exemplo.invalid/doc)

<script>alert(1)</script> <img src=x onerror=alert(2)>

```sql
SELECT relname FROM pg_stat_user_tables;
```

```mermaid
graph TD
A[Detectar] --> B[Reindexar]
```
"""
doc=lambda md=MD,**k:dict(slug=slug,folder='DBA '+tag,title='Guia de índices',kind='Manual',priority=4,markdown=md,files={'p.png':PNG},
                          tags=['dba','postgres'],rag=dict(base=alias,agents=[rui],sectors=['Engenharia'],mandatory=True,classification='Interno'),**k)
v1=call('draft',document=doc(),base=0)
assert v1['revision']==1
# Edição concorrente: duas pessoas abriram a v1; a segunda gravação baseada em v1 é recusada.
call('draft',document=doc(MD+'\nAjuste A.'),base=1)
msg=refused(409,call,'draft',document=doc(MD+'\nAjuste B.'),base=1)
assert 'Edição concorrente' in msg and 'v2' in msg,msg
print('Concorrência por versão-base:',msg)
assert 'externo' in refused(422,call,'draft',document=doc(MD+'\n![remota](https://exemplo.invalid/x.png)'),base=2)
# Base RAG que a autora não gerencia é recusada.
refused(403,call,'draft',document=dict(doc(),rag=dict(base='inexistente')),base=2)
refused(422,call,'draft',document=dict(doc(),rag=dict(base=alias,classification='Ultra')),base=2)
recs=[x for x in call()['records'] if x['slug']==slug]
v2=max(recs,key=lambda x:x['revision'])
assert v2['status']=='Revisão'
v2_texto=call('open',id=v2['id'])['markdown']
# Rascunho em revisão não entra no índice.
assert call('fragments',id=v2['id'])['indexed'] is False
# Autora não aprova; revisora (Carla) aprova e o job de indexação roda em nome da dona da base.
refused(403,call,'approve',id=v2['id'])
r=call('approve',actor='Carla',id=v2['id'])
assert r['alias']==alias and r['runner']=='Ana',r
fr=call('fragments',id=v2['id'])
assert fr['indexed'] and fr['version']==2 and fr['parts'],fr
hits=call('rag-test',id=v2['id'],question=f'plano de manutenção zirconita{tag}')
assert hits['cited'] and hits['cited'][0]['source']==f'md:{slug}' and hits['cited'][0]['version']==2,hits
print('Citação real no RAG:',hits['cited'][0]['source'],'v',hits['cited'][0]['version'],hits['cited'][0]['section'],hits['cited'][0]['score'])
# Exportações higienizadas.
# A página é montada na tela pelo mesmo motor da leitura (tests/tela135.mjs confere o arquivo). Aqui sai só o conteúdo publicado.
h=call('export-html',id=v2['id'])
assert h['name']==slug+'.html' and h['title'] and h['markdown']==v2_texto and list(h['files'])==['p.png'] and 'html' not in h,h.keys()
pdf=base64.b64decode(call('export-pdf',id=v2['id'])['pdf'])
assert pdf.startswith(b'%PDF-') and len(pdf)>1000
# Documento com mais parágrafos do que cabem no PDF: o próprio arquivo avisa o corte.
import library83
longo=call('draft',document=dict(slug=slug+'-longo',folder='DBA '+tag,title='Guia longo',kind='Manual',priority=4,markdown='\n\n'.join(f'Parágrafo {i}' for i in range(100)),files={},tags=[]),base=0)
call('approve',actor='Carla',id=longo['id']);real=library83.call;visto=[]
library83.call=lambda b:visto.append(b) or real(b)
try:assert base64.b64decode(call('export-pdf',id=longo['id'])['pdf']).startswith(b'%PDF-')
finally:library83.call=real
assert len(visto[0]['lines'])==80 and 'primeiros 79 de 100' in visto[0]['lines'][-1],visto[0]['lines'][-1]
z=call('export',id=v2['id'])['zip']
assert base64.b64decode(z)[:2]==b'PK'
fz=call('export-folder',id=v2['id'])
assert fz['folder']=='DBA '+tag and base64.b64decode(fz['zip'])[:2]==b'PK'
print('Conteúdo para a página HTML, PDF',len(pdf),'bytes e ZIP de documento e pasta OK')
# Comentários e busca global no conteúdo.
call('comment',actor='Carla',id=v2['id'],text='Incluir janela do MySQL também.')
assert call('comments',id=v2['id'])['comments'][-1]['author']=='Carla'
assert any(x['slug']==slug for x in call('find',q='zirconita'+tag)['found'])
# Nova versão em revisão não altera o índice oficial (continua v2).
v3=call('draft',document=doc(MD+'\nAjuste C.'),base=2)
assert call('fragments',id=v2['id'])['version']==2
# Recuperação por nova versão: conteúdo da v1 vira v4 (histórico preservado).
v4=call('draft',document=doc(MD),base=3,restored=1)
assert v4['revision']==4
r4=next(x for x in call()['records'] if x['id']==v4['id'])
assert r4['restored']==1 and r4['status']=='Revisão'
# Arquivamento retira do índice oficial.
call('archive',actor='Carla',id=v2['id'])
assert call('fragments',id=v2['id'])['indexed'] is False
hits=call('search',area=rag81.AREA,alias=alias,agent=rui,question=f'zirconita{tag}')['hits']
assert not any(x['source']==f'md:{slug}' for x in hits)
refused(409,call,'export-html',id=v2['id'])
print('Arquivamento remove do índice; exportação só de versão publicada; recuperação v1→v4 OK')
# Publicar v4 reindexa com a nova versão.
call('approve',actor='Carla',id=v4['id'])
assert call('fragments',id=v4['id'])['version']==4
print('markdown84 OK',slug)
