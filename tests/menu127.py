"""O menu só oferece módulo que o servidor abre. Instância descartável com pelo menos uma fábrica; nada é gravado.
Para cada perfil pronto e cada função no processo, pede a lista de todo módulo que o menu mostra.
Uso: . ./engine.sh; python3 -B tests/menu127.py <instância>"""
import json,sys
from apoio123 import *
t=Instance(sys.argv[1])
out=t.python('''
import json,admin,matriz,perfis,people
from catalog import connect,dict_row
from fastapi import HTTPException
bad=set();n=0
with connect() as db:
    c=db.cursor(row_factory=dict_row);people.system(c)
    F=c.execute("SELECT project,creator FROM factories ORDER BY created LIMIT 1").fetchone()
    for i,p in enumerate(p for p in matriz.READY.values() if p.id!=matriz.ADMIN and p.scope not in matriz.LIMITED):
        for job in (None,*people.FUNCTIONS):
            people.enter(c,F['project'],F['creator'])
            who=people.add_person(c,F['project'],f'Pessoa Teste {i}',f'menu{i}{(job or "nada").lower()[:4].encode("ascii","ignore").decode()}');people.link(c,F['project'],who,job,[p.id])
            people.enter(c,F['project'],who);seen=perfis.mine(c,F['project'],who)['modulos'];assert p.id=='usuario' or seen,p.id
            for area in seen:
                n+=1;c.execute('SAVEPOINT um')
                try:people.enter(c,F['project'],who);admin.manage(c,F['project'],who,admin.Operation(area=area,op='list',args={},expected=0))
                except HTTPException as e:
                    if e.status_code==403:bad.add((area,str(e.detail).split(' em ')[0],p.id if 'inclui' in str(e.detail) else job or 'sem função'))
                c.execute('ROLLBACK TO SAVEPOINT um')
    db.rollback()
print(json.dumps([n,sorted(bad)]))
''')
n,bad=json.loads(out.splitlines()[-1])
for x in bad:print(*x,sep=' | ')
assert not bad,f'{len(bad)} telas no menu que o servidor recusa'
print('menu127 OK ·',n,'aberturas conferidas')
