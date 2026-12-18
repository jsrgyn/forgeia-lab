from catalog import connect,scope,run,Action,dict_row
from fastapi import HTTPException
from psycopg.errors import InsufficientPrivilege

with connect() as db:
    c=db.cursor(row_factory=dict_row)
    with db.transaction():
        assert not c.execute("SELECT rolsuper OR rolbypassrls AS bypass FROM pg_roles WHERE rolname=current_user").fetchone()['bypass']
        assert c.execute("SELECT count(*) AS n FROM pg_class WHERE relname IN ('projects','modules','members','ledger') AND relrowsecurity AND relforcerowsecurity").fetchone()['n']==4
    for project,user in [('Aurora','Ana'),('Boreal','Eva'),('Aurora','Ana')]:
        with db.transaction():
            for table in ('ledger','members','modules','projects'):
                assert not c.execute(f'SELECT * FROM {table}').fetchall()
            scope(c,project,user)
            assert c.execute('SELECT DISTINCT project FROM ledger').fetchall()==[dict(project=project)]
        try:
            with db.transaction():
                scope(c,project,user)
                c.execute("""INSERT INTO ledger(project,module,kind,actor,data)
                  VALUES(%s,'Clientes','activity',%s,'{}')""",('Boreal' if project=='Aurora' else 'Aurora',user))
        except InsufficientPrivilege:
            pass
        else:
            raise AssertionError('RLS permitiu escrita cruzada')
    with db.transaction():
        try:
            scope(c,'Boreal','Ana')
        except HTTPException as error:
            assert error.status_code==403
        else:
            raise AssertionError()
        assert not c.execute('SELECT * FROM ledger').fetchall()
    print('RLS forçada, sem bypass, conexão reutilizada após commit e rollback OK')
    with db.transaction(force_rollback=True):
        def call(person,op,**kw):
            return run(c,'Boreal',person,Action(op=op,**kw))
        draft=call('Eva','draft',text='CSV',key='sistema',rule='formato')
        call('Bruno','approve',id=draft['id'],text='Simulação de conflito')
        assert 'Decisão' in call('Eva','open',text='Conflito')['blocked']
        print('Conflito obrigatório bloqueado OK')
