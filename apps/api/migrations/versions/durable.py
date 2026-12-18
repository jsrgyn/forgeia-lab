from alembic import op
revision='0011'
down_revision='0010'


def upgrade():
    op.execute("""
    ALTER TABLE jobs ADD COLUMN engine text NOT NULL DEFAULT 'fila' CHECK(engine IN ('fila','durável'));
    CREATE TABLE effects(
      job bigint PRIMARY KEY REFERENCES jobs(id), project text NOT NULL,
      result jsonb NOT NULL, created timestamptz NOT NULL DEFAULT clock_timestamp());
    ALTER TABLE effects ENABLE ROW LEVEL SECURITY;
    ALTER TABLE effects FORCE ROW LEVEL SECURITY;
    CREATE POLICY scoped ON effects USING(EXISTS(SELECT 1 FROM jobs WHERE jobs.id=effects.job AND jobs.project=effects.project));
    CREATE TRIGGER immutable BEFORE UPDATE OR DELETE ON effects FOR EACH ROW EXECUTE FUNCTION immutable_event();
    """)
