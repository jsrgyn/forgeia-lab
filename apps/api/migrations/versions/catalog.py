import os
from alembic import op
from sqlalchemy import text
import json
from sementes import base

revision = "0002"
down_revision = "0001"


def upgrade():
    db = op.get_bind()
    op.execute("""
    CREATE TABLE projects(project text PRIMARY KEY);
    CREATE TABLE modules(project text REFERENCES projects, module text, PRIMARY KEY(project,module));
    CREATE TABLE members(project text REFERENCES projects, person text, role text NOT NULL
      CHECK(role IN ('autor','revisor')), PRIMARY KEY(project,person));
    CREATE TABLE ledger(
      id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
      project text NOT NULL, module text NOT NULL, actor text NOT NULL,
      kind text NOT NULL CHECK(kind IN ('document','approval','activity','alert','search','conflict')),
      data jsonb NOT NULL, created timestamptz NOT NULL DEFAULT clock_timestamp(),
      FOREIGN KEY(project,module) REFERENCES modules,
      FOREIGN KEY(project,actor) REFERENCES members);
    CREATE INDEX ledger_scope ON ledger(project,module,kind,id);
    CREATE UNIQUE INDEX one_approval ON ledger(project,(data->>'document')) WHERE kind='approval';
    CREATE UNIQUE INDEX one_version ON ledger(project,module,(data->>'key'),(data->>'version')) WHERE kind='document';
    CREATE FUNCTION immutable_event() RETURNS trigger LANGUAGE plpgsql AS $$
    BEGIN RAISE EXCEPTION 'Evento imutável'; END $$;
    CREATE TRIGGER immutable BEFORE UPDATE OR DELETE ON ledger FOR EACH ROW EXECUTE FUNCTION immutable_event();
    """)
    for project, author, reviewer, name in [] if os.getenv('FORGEIA_ENV')=='production' else base.CATALOG:
        db.execute(text("INSERT INTO projects VALUES (:p)"),dict(p=project))
        db.execute(text("INSERT INTO modules VALUES (:p,:m)"),dict(p=project,m=base.MODULE))
        db.execute(text("INSERT INTO members VALUES (:p,:a,'autor'),(:p,:r,'revisor')"),dict(p=project,a=author,r=reviewer))
        docs = base.documents(project,name)
        def add(actor,kind,data):
            return db.execute(text("""INSERT INTO ledger(project,module,actor,kind,data)
              VALUES(:p,:m,:a,:k,CAST(:d AS jsonb)) RETURNING id"""),
              dict(p=project,m=base.MODULE,a=actor,k=kind,d=json.dumps(data))).scalar()
        for key,body in docs.items():
            doc=add(author,'document',dict(key=key,version=1,body=body,critical=False))
            add(reviewer,'approval',dict(document=doc,reason='Base fictícia revisada'))
    op.execute("""
    CREATE FUNCTION lab_project() RETURNS text LANGUAGE sql STABLE AS $$
      SELECT nullif(current_setting('lab.project',true),'') $$;
    CREATE FUNCTION lab_person() RETURNS text LANGUAGE sql STABLE AS $$
      SELECT nullif(current_setting('lab.person',true),'') $$;
    """)
    for table in ('members','projects','modules','ledger'):
        condition = 'project=lab_project() AND '
        condition += ('person=lab_person()' if table=='members' else 'EXISTS(SELECT 1 FROM members WHERE person=lab_person())')
        op.execute(f'ALTER TABLE {table} ENABLE ROW LEVEL SECURITY')
        op.execute(f'ALTER TABLE {table} FORCE ROW LEVEL SECURITY')
        op.execute(f'CREATE POLICY visible ON {table} FOR SELECT USING ({condition})')
    op.execute("""CREATE POLICY append_event ON ledger FOR INSERT WITH CHECK (
      project=lab_project() AND actor=lab_person() AND EXISTS(
      SELECT 1 FROM members WHERE person=actor AND
      (kind='search' OR (role='revisor' AND kind IN ('approval','alert')) OR
      (role='autor' AND kind IN ('document','activity','conflict')))))""")
