"""Etapa 107: texto de memórias, revisões de manual e provas fora do diário imutável, para que esquecer apague de fato.
O diário (admin_log) guarda só metadados e hash. `ref` liga índice e prova à origem: apagar a origem apaga os derivados."""
from alembic import op
revision='0014'
down_revision='0013'


def upgrade():
    op.execute("""
    CREATE TABLE conteudo107(
      id text PRIMARY KEY, org uuid NOT NULL, project text NOT NULL, env text NOT NULL,
      kind text NOT NULL CHECK(kind IN ('memoria','manual','indice','prova')), ref text NOT NULL DEFAULT '',
      body jsonb NOT NULL, expires timestamptz, created timestamptz NOT NULL DEFAULT clock_timestamp());
    ALTER TABLE conteudo107 ENABLE ROW LEVEL SECURITY;
    ALTER TABLE conteudo107 FORCE ROW LEVEL SECURITY;
    CREATE POLICY current_org ON conteudo107 USING(
      org IN (SELECT org_id FROM lab_orgs) AND project=current_setting('lab.project',true));
    CREATE INDEX conteudo107_scope ON conteudo107(org,project,env,kind,ref);
    """)


def downgrade():
    raise RuntimeError('Preserve as memórias. Desative o módulo e mantenha a tabela aditiva.')
