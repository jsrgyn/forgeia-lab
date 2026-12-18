from alembic import op

revision="0009"
down_revision="0008"


def upgrade():
    op.execute("""
    CREATE TABLE principals(
      org uuid REFERENCES lab_orgs(org_id), person text, roles text[] NOT NULL,
      blocked boolean NOT NULL DEFAULT false, generation bigint NOT NULL DEFAULT 0,
      ticket text UNIQUE, deadline timestamptz, PRIMARY KEY(org,person));
    CREATE TABLE grants_lab(
      org uuid REFERENCES lab_orgs(org_id), subject text, action text, unit text,
      sector text, classification text, allowed boolean NOT NULL,
      PRIMARY KEY(org,subject,action,unit,sector,classification));
    """)
    for table in ('principals','grants_lab'):
        op.execute(f"""ALTER TABLE {table} ENABLE ROW LEVEL SECURITY;
            ALTER TABLE {table} FORCE ROW LEVEL SECURITY;
            CREATE POLICY current_org ON {table} USING(org IN (SELECT org_id FROM lab_orgs));""")
