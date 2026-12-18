from backlog import connect,context,dict_row
from structure import seed,change
from psycopg.errors import ForeignKeyViolation
with connect() as db, db.transaction(force_rollback=True):
    c=db.cursor(row_factory=dict_row)
    context(c,'Boreal','Bia')
    foreign=c.execute("SELECT id FROM nodes WHERE seed='default'").fetchone()['id']
    context(c,'Aurora','Ana')
    org=c.execute("SELECT org_id FROM lab_orgs").fetchone()['org_id']
    before=c.execute("SELECT count(*) n FROM nodes").fetchone()
    for _ in range(2):
        seed(c,org,'Aurora','Ana')
    assert before==c.execute("SELECT count(*) n FROM nodes").fetchone()
    assert not c.execute("SELECT id FROM nodes WHERE id=%s",(foreign,)).fetchone()
    try:
        with db.transaction():
            c.execute("INSERT INTO nodes(org,kind,name,parent,owner_name) VALUES(%s,'Setor','Teste',%s,'Ana')",(org,foreign))
    except ForeignKeyViolation:
        pass
    else:
        raise AssertionError('FK cruzada')
    parent=c.execute("SELECT id FROM nodes WHERE seed='default'").fetchone()['id']
    old=c.execute("SELECT id FROM nodes WHERE seed='legacy'").fetchone()['id']
    dest=change(c,org,'Ana',dict(op='create',parent=str(parent),kind='Projeto',owner='Ana',name='Transferência'),['Ana'])
    change(c,org,'Ana',dict(op='archive',target=dest['id'],id=str(old)),['Ana'])
    assert c.execute("SELECT count(*) n FROM assignments WHERE node=%s",(dest['id'],)).fetchone()['n']>=4
    print('FK composta, RLS, carga dupla e transferência em transação OK')
