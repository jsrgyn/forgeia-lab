import json, urllib.request, uuid
from http.client import HTTPConnection
from fastapi import HTTPException
from admin import manage, Operation
from catalog import connect, dict_row
import api59, kits57, text62

tag = uuid.uuid4().hex[:6]
A, K = text62.AREA, kits57.AREA


def call(area, actor, op='list', project='Aurora', **args):
    with connect() as db:
        c = db.cursor(row_factory=dict_row)
        view = manage(c, project, actor, Operation(area=area))
        if op == 'list':
            return view
        return manage(c, project, actor, Operation(area=area, op=op, args=args, expected=view['version']))


api = lambda actor, op='list', **a: call(A, actor, op, **a)
kit = lambda actor, op='list', **a: call(K, actor, op, **a)


def refused(fn, status, text=''):
    try:
        fn()
    except HTTPException as e:
        assert e.status_code == status and text in str(e.detail), (e.status_code, e.detail)
        return e.detail
    raise AssertionError('esperava recusa ' + text)

samples=[
 ('A excessão existe.','Ortografia','exceção'),
 ('Aviso para voce.','Acentuação','você'),
 ('Enviei a equipe o resumo.','Crase','à '),
 ('Olá,Ana.','Pontuação',', '),
 ('Vi as proposta.','Concordância nominal','as propostas'),
 ('Hoje os clientes precisa de ajuda.','Concordância verbal','os clientes precisam'),
 ('Eu assisti o filme.','Regência','assisti ao filme'),
 ('Sim, mas mas faltou o anexo.','Coesão','mas'),
 ('Falo no que diz respeito a dados.','Clareza','sobre'),
 ('Agi com a finalidade de ajudar.','Legibilidade','para'),
 ('Oferta imperdível.','Termos proibidos','[revisar]'),
 ('Abra um ticket.','Glossário','chamado')]
clean=['A equipe chegou.','João pagou 20 reais.','A exceção existe.','Olá, Ana.','Enviei à equipe o resumo.']
tp=fp=miss=0
for text,category,repl in samples:
    found=text62.review(text,text62.GUIDE)
    hit=any(x['category']==category and x['after']==repl for x in found)
    tp+=hit
    fp+=len(found)-hit
    miss+=not hit
for text in clean:
    fp+=len(text62.review(text,text62.GUIDE))
print('Acertos',tp,'falsos positivos',fp,'não detectados',miss)
assert (tp,fp,miss)==(12,0,0)
g=api('Ana')['guide']
refused(lambda:api('Lia','guide',language='pt-BR',glossary={},forbidden=[]),403)
assert api('Ana','guide',**{k:g[k] for k in ('language','glossary','forbidden')})['version']==g['version']+1
doc=api('Lia','review',text='Ana entregou 25 itens em 02/12/2026 para voce tambem.')
ident=doc['id']
for i,d in enumerate(['aceitar','rejeitar']):
    doc=api('Lia','decide',id=ident,index=i,decision=d,reason='Teste parcial')
assert 'você tambem' in doc['current'] and len(doc['history'])==2
refused(lambda:api('Lia','decide',id=ident,index=0,decision='aceitar',reason='Duplicada'),409)
for tone in ['cordial','formal','simples']:
    doc=api('Lia','rewrite',id=ident,tone=tone,channel='e-mail')
    assert doc['variants'][-1]['text'].endswith(doc['current'])
assert len(set(x['text'] for x in doc['variants']))==3
for old,new in [('Ana','Bia'),('25','26'),('02/12','05/12')]:
    bad=doc['variants'][-1]['text'].replace(old,new)
    refused(lambda:api('Lia','rewrite',id=ident,tone='simples',channel='e-mail',candidate=bad),409)
refused(lambda:text62.rewrite('Última chance!','persuasivo ético','e-mail'),403)
assert all(x['id']!=ident for x in call(A,'Bia',project='Boreal')['documents'])
source=next(iter(api('Lia')['sources']))
assert api('Lia','review',source=source)['original'].startswith('Rascunho de IA')
print('Guia, revisão parcial, três tons, preservação, isolamento e gateway OK',tag)
