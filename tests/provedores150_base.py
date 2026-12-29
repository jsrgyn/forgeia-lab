# Base das provas da fase 3 dentro da API da instância descartável: pessoas, transação e recusas.
import hashlib,json,os,threading,time,uuid
from fastapi import HTTPException
import access,admin,chamada,cofre,connections,conversa,destinos,evo,fichas,fin112,model_profiles,people,sec97
from catalog import connect,dict_row
S=uuid.uuid4().hex[:5];ok=lambda t:print('·',t,flush=True);OWNER=os.environ['O'];K=json.loads(os.environ['K']);CON,SEC=connections.AREA,sec97.AREA
def tx(fn,p=None,w=None):
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        if p:people.enter(c,p,w)
        return fn(c)
def no(code,part,fn):
    try:r=fn()
    except HTTPException as e:
        text=json.dumps(e.detail,ensure_ascii=False);assert e.status_code==code and part in text and not any(k in text for k in K.values()),(e.status_code,text);return
    raise AssertionError('não recusou: '+part+' '+str(r)[:300])
def crew(name):
    def go(c):
        F=people.create_factory(c,OWNER,name+' '+S,'Geral','Engenharia');P=people.add_person(c,F,f'Rui Sá {name[-3:]} {S}');people.link(c,F,P,'Produto',lead=False);c.execute('UPDATE people SET admin=true WHERE person=%s',(P,));return F,P
    return tx(go)
def op(o,area=CON,F=None,who=OWNER,**a):
    F=F or A;return evo.finish(tx(lambda c:admin.manage(c,F,who,admin.Operation(area=area,op=o,args=a,expected=access.version(c))),F,who))
item=lambda i,F=None:next(r for r in op('list',F=F)['records'] if r['id']==i)
def nova(prov,caso='ok',F=None,**k):
    """Conexão pelo mesmo cadastro da tela, com a chave junto."""
    extra=dict(onde='internet',nome='bom.contrato.test',porta='443') if prov=='Compatível' else {}
    return op('create',F=F,**{**dict(provider=prov,account=f'{caso} {uuid.uuid4().hex[:4]}',expires='2030-01-01',teto=50,moeda='USD',valor=K[caso]),**extra,**k})['id']
def aprova(i,F=None,who=None,**k):
    v=item(i,F)['fornecedor']
    if v['estado']!='Aprovado':op('termos',F=F,who=who or RUI,id=i,result='aprovar',note='Lido no ensaio')
def pronta(prov,caso='ok',modelo=None,F=None,trabalhos=('Análise',),**k):
    """Conexão com termos, chave conferida e modelo com tarifa."""
    i=nova(prov,'ok' if caso not in K else caso,F,**k);aprova(i,F)
    m=modelo or ('casa/contrato-1' if prov=='OpenRouter' else 'contrato-1');op('liberar',F=F,id=i,modelo=m,trabalhos=list(trabalhos),contexto=32000,saida=2000,preco_entrada=1,preco_saida=2,preco_cache=.1,fonte='Tarifa de ensaio');return i
A,RUI=crew('Fábrica Farol')
