"""Etapa 167 · recusar uma regra proposta e as três fábricas de exemplo em andamento."""
import uuid
import catalog,percurso,people
S=uuid.uuid4().hex[:5];ok=lambda t:print("·",t,flush=True)
from catalog import connect,dict_row
from fastapi import HTTPException
def cat(F,who,keep=True,**a):
    with connect() as db:
        c=db.cursor(row_factory=dict_row);people.enter(c,F,who);catalog.scope(c,F,who);r=catalog.run(c,F,who,catalog.Action(**a))
        if not keep:db.rollback()
        return r
def nao(code,parte,fn):
    try:fn()
    except HTTPException as e:assert e.status_code==code and parte in str(e.detail),(e.status_code,e.detail);return
    raise AssertionError('não recusou: '+parte)
# 1 · Primeiro documento recusado: some da conta de regras, a pessoa escreve outro e o número segue adiante.
with connect() as db:
    c=db.cursor(row_factory=dict_row);F=people.create_factory(c,'Ana','Fábrica da recusa '+S,'Pedidos',None);P={}
    for f,n in (('Produto','Íris'),('QA','Nair')):P[f]=people.add_person(c,F,n+' '+S);people.link(c,F,P[f],f,lead=True)
d=cat(F,P['Produto'],op='start',first='global',lines='Primeira tentativa '+S)['id']
nao(403,'',lambda:cat(F,P['Produto'],op='refuse',id=d,text='eu mesmo'));nao(409,'motivo ausente',lambda:cat(F,P['QA'],op='refuse',id=d,text=' '))
nao(409,'já foi cadastrado',lambda:cat(F,P['Produto'],op='start',first='global',lines='outra'))
cat(F,P['QA'],op='refuse',id=d,text='Falta dizer o que é simples');nao(409,'já decidida',lambda:cat(F,P['QA'],op='approve',id=d,text='voltei atrás'));nao(409,'já decidida',lambda:cat(F,P['QA'],op='refuse',id=d,text='de novo'))
e=cat(F,P['Produto'],op='start',first='global',lines='Segunda tentativa '+S)['id'];cat(F,P['QA'],op='approve',id=e,text='Agora sim')
# 2 · Com uma regra em vigor, a versão recusada não muda o que vale e não prende a próxima.
g=cat(F,P['Produto'],op='draft',key='global',text='13')['id'];cat(F,P['QA'],op='refuse',id=g,text='Repete a anterior')
v=cat(F,P['Produto'],op='ver',id=g);assert v['aprovacao']['motivo']=='Repete a anterior' and not v['pode_aprovar'],v
L=cat(F,P['Produto'],op='lista',parte='regras');print('  ',[(x.get('nome'),x.get('versao'),x.get('situacao')) for x in L['itens']][:4])
h=cat(F,P['Produto'],op='draft',key='global',text='14')['id'];cat(F,P['QA'],op='approve',id=h,text='Certo');assert len({d,e,g,h})==4
with connect() as db:
    c=db.cursor(row_factory=dict_row);people.enter(c,F,P['QA'])
    assert [r['v'] for r in c.execute("SELECT data->>'version' v FROM ledger WHERE kind='document' ORDER BY id")]==['1','2','3','4']
    try:c.execute("INSERT INTO ledger(project,module,actor,kind,data) SELECT project,module,actor,'approval',data FROM ledger WHERE kind='refusal' LIMIT 1");raise SystemExit('duas respostas para a mesma versão')
    except Exception as x:assert 'one_answer' in str(x) or 'policy' in str(x),x
ok('regra recusada: motivo guardado, histórico intacto e nova proposta aceita')
# 3 · As três fábricas de exemplo.
from sementes import fabricas
N={f.name:(p,f) for p,f in people.everywhere().items()};ramos=set()
for k in fabricas.CASAS:
    p,f=N[k['nome']]
    def ve(x):
        s={r['name'] for r in x.c.execute("SELECT name FROM nodes WHERE kind='Setor' AND NOT archived")};w=[r['estado'] for r in x.c.execute('SELECT estado FROM sector_works')];a=x.items('padrao');return s,w,a
    s,w,a=evo.within(p,people.pick(f,'Produto'),percurso.AREA,ve);assert s=={q['nome'] for q in k['setores']} and len(w)>=3 and len(a)==2,(s,w);ramos.add(k['ramo'])
assert len(ramos)==3 and fabricas.seed()==[];ok('três ramos, dois setores com chefe e padrão em cada, trabalhos em andamento; repetir não cria nada')
print('regras167 OK')
