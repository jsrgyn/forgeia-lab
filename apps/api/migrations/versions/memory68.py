"""Etapa 68: conteúdo de memória entre conversas em tabela própria, a única que permite esquecer de fato.
O diário imutável (admin_log) guarda apenas metadados e hash; o texto aprovado fica aqui até expirar ou ser esquecido."""
from alembic import op
revision='0012'
down_revision='0011'


def upgrade():
    op.execute("""
    CREATE TABLE memory68(
      id uuid PRIMARY KEY, org uuid NOT NULL, project text NOT NULL, env text NOT NULL,
      summary text NOT NULL CHECK(length(summary) BETWEEN 10 AND 2000),
      expires timestamptz NOT NULL, created timestamptz NOT NULL DEFAULT clock_timestamp());
    ALTER TABLE memory68 ENABLE ROW LEVEL SECURITY;
    ALTER TABLE memory68 FORCE ROW LEVEL SECURITY;
    CREATE POLICY current_org ON memory68 USING(org IN (SELECT org_id FROM lab_orgs));
    CREATE INDEX memory68_scope ON memory68(org,project,env,expires);
    """)


def downgrade():
    op.execute('DROP TABLE memory68')
