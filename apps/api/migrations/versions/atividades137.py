"""Avisos internos de atividade: um por pessoa, atividade e momento. Só a própria pessoa lê e marca."""
from alembic import op
revision='0023'
down_revision='0022'


def upgrade():
    op.execute("""
    CREATE TABLE activity_notices(org uuid NOT NULL REFERENCES lab_orgs(org_id), id text NOT NULL CHECK(id ~ '^[0-9a-f]{64}$'), person text NOT NULL REFERENCES people(person),
      kind text NOT NULL CHECK(kind IN ('Decisão','Prazo','Resposta de agente')), ref text NOT NULL CHECK(length(ref)<=160), note text NOT NULL CHECK(length(note) BETWEEN 1 AND 200),
      created timestamptz NOT NULL DEFAULT now(), seen timestamptz, PRIMARY KEY(org,id));
    CREATE INDEX activity_notices_open ON activity_notices(org,person,created) WHERE seen IS NULL;
    ALTER TABLE activity_notices ENABLE ROW LEVEL SECURITY; ALTER TABLE activity_notices FORCE ROW LEVEL SECURITY;
    CREATE POLICY current_org ON activity_notices USING(org IN (SELECT org_id FROM lab_orgs));
    CREATE TRIGGER keep_notice BEFORE DELETE ON activity_notices FOR EACH ROW EXECUTE FUNCTION immutable_event();
    """)


def downgrade():
    raise RuntimeError('Preserve os avisos. Volte à imagem anterior com a cópia feita antes da migração.')
