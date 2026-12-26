from jobs import *
from scheduler import claim,finish
from fixtures import ticket
from agents import simulate
import access
with connect() as db, db.transaction(force_rollback=True):
    c=db.cursor(row_factory=dict_row)
    c.execute('SELECT pg_advisory_xact_lock(51005)')
    b.context(c,'Aurora','Lia')
    code=next(f'D{i}' for i in range(900000,999999) if f'D{i}' not in b.history(c))
    b.execute(c,'Aurora','Lia',b.Command(action='Cadastrar',code=code,key=code,
        reason='Teste',evidence='Exemplo',content=ticket('Help','Clientes','Filtrar ativos',None)))
    manage(c,'Aurora','Lia',Order(code=code,version=1,action='solicitar',specialty='Analista'))
    j=claim(c)
    assert j['code']==code
    r=access.row(c,'Aurora','Lia')
    assert 'Executar' in access.effective(c,r)
    c.execute("""INSERT INTO grants_lab SELECT org_id,'operador-anterior','Executar','*','Técnico','Interna',false FROM lab_orgs""")
    assert 'Executar' not in access.effective(c,r)
    assert finish(c,j,simulate(j['payload']).model_dump())
    row=c.execute("SELECT * FROM jobs WHERE id=%s",(j['id'],)).fetchone()
    assert row['state']=='cancelado' and not row['result'] and row['audit'][-1]['erro']=='Permissão retirada'
    print('Negação do perfil após reserva descartou resultado')
# 'Acesso' vale para o administrador dentro de qualquer módulo que o exija, e só para ele.
import matriz
from fastapi import HTTPException
with connect() as db, db.transaction(force_rollback=True):
    c=db.cursor(row_factory=dict_row)
    for module in ('Personas e kits','Central de APIs','Orquestração','E-mail','Integrações · Google Workspace'):
        for person,allowed in (('Ana',True),('Lia',False)):
            b.context(c,'Aurora',person)
            assert matriz.resource(module),module
            try:
                with matriz.using(matriz.resource(module)):access.check(c,'Aurora',person,'Acesso')
                got=True
            except HTTPException as e:assert e.status_code==403;got=False
            assert got==allowed,(module,person)
    print('Ligar e desligar módulo continua só com o administrador')
