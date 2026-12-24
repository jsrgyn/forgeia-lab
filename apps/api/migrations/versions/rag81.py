"""Local retrieval scopes. The journal contains metadata only."""
from alembic import op

revision='0013'
down_revision='0012'


def upgrade():
    op.execute("""
    CREATE TABLE rag81(
      org uuid NOT NULL, project text NOT NULL, env text NOT NULL,
      alias text NOT NULL, state jsonb NOT NULL,
      PRIMARY KEY(org,project,env,alias));
    ALTER TABLE rag81 ENABLE ROW LEVEL SECURITY;
    ALTER TABLE rag81 FORCE ROW LEVEL SECURITY;
    CREATE POLICY current_org ON rag81 USING(
      org IN (SELECT org_id FROM lab_orgs) AND project=current_setting('lab.project',true));
    """)


def downgrade():
    raise RuntimeError('Preserve as bases. Desative o módulo e mantenha a tabela aditiva.')
