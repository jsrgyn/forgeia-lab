from backlog import connect,dict_row,context,Command,execute
from fastapi import HTTPException
from admin import manage,Operation
import access
with connect() as db,db.transaction(force_rollback=True):
    c=db.cursor(row_factory=dict_row)
    assert access.ACTIVE and not access.extras('Boreal') and access.extras('Aurora')
    access.check(c,'Boreal','Bia','Ler')
    assert execute(c,'Boreal','Bia',Command(action='Consultar'))['role']=='Produto'
    try:
        manage(c,'Boreal','Bia',Operation(area='Nova unidade'))
    except HTTPException as e:
        assert e.status_code==404
    else:
        raise AssertionError('Módulo ainda acessível')
    assert manage(c,'Aurora','Ana',Operation(area='Nova unidade'))['templates']
    print('Extras desativados em Boreal, fluxo antigo disponível, Aurora preservada')
