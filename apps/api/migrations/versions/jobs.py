from alembic import op

revision = '0005'
down_revision = '0004'


def upgrade():
    op.execute("""
    CREATE POLICY approved_sources ON ledger FOR SELECT USING (
      project=lab_project() AND EXISTS (SELECT 1 FROM queue_members)
      AND kind IN ('approval','document'));
    CREATE TABLE jobs(
      id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
      project text NOT NULL, code text NOT NULL, version int NOT NULL,
      specialty text NOT NULL, emergency boolean NOT NULL, priority int NOT NULL,
      requested_by text NOT NULL, payload jsonb NOT NULL,
      state text DEFAULT 'fila' NOT NULL CHECK(state IN
        ('fila','executando','pausado','cancelado','falhas','aguardando','concluído','respondido')),
      attempts int NOT NULL DEFAULT 0 CHECK(attempts BETWEEN 0 AND 3),
      available timestamptz NOT NULL DEFAULT clock_timestamp(),
      slot int, token uuid, lease timestamptz, beat timestamptz,
      result jsonb, audit jsonb NOT NULL DEFAULT '[]',
      UNIQUE(project,code,version,specialty),
      FOREIGN KEY(project,code,version) REFERENCES demand_events,
      CHECK((state='executando')=(slot IS NOT NULL)),
      CHECK((state='executando')=(token IS NOT NULL)),
      CHECK((state='executando')=(lease IS NOT NULL)),
      CHECK(slot IS NULL OR (emergency AND slot=3) OR (NOT emergency AND slot IN (1,2))),
      CHECK((state='concluído')=(result IS NOT NULL)));
    CREATE UNIQUE INDEX job_capacity ON jobs(slot) WHERE slot IS NOT NULL;
    CREATE INDEX ready_jobs ON jobs(state,available);
    ALTER TABLE jobs ENABLE ROW LEVEL SECURITY;
    ALTER TABLE jobs FORCE ROW LEVEL SECURITY;
    CREATE POLICY job_scope ON jobs FOR ALL USING (
      (project=lab_project() AND EXISTS(SELECT 1 FROM queue_members)) OR
      (lab_person()='@worker' AND lab_project()='@scheduler'));
    CREATE FUNCTION guard_job() RETURNS trigger LANGUAGE plpgsql AS $$
    BEGIN
      IF OLD.result IS NOT NULL OR OLD.payload IS DISTINCT FROM NEW.payload THEN
        RAISE EXCEPTION 'Entrega ou contexto imutável';
      END IF;
      RETURN NEW;
    END $$;
    CREATE TRIGGER protect_job BEFORE UPDATE ON jobs FOR EACH ROW EXECUTE FUNCTION guard_job();
    CREATE TRIGGER protect_history BEFORE DELETE ON jobs FOR EACH ROW EXECUTE FUNCTION immutable_event();
    CREATE FUNCTION supersede_jobs() RETURNS trigger LANGUAGE plpgsql AS $$
    BEGIN
      UPDATE jobs SET state=CASE WHEN state='aguardando' AND NEW.event->>'action'='Editar'
        AND NEW.event->'content'->>'regras'<>'' THEN 'respondido' ELSE 'cancelado' END,
        token=NULL,lease=NULL,slot=NULL,
        audit=audit || jsonb_build_array(jsonb_build_object('novaVersao',NEW.version,'ator',NEW.actor))
      WHERE project=NEW.project AND code=NEW.code AND version<NEW.version
        AND state NOT IN ('concluído','respondido','cancelado');
      RETURN NEW;
    END $$;
    CREATE TRIGGER stale_jobs AFTER INSERT ON demand_events FOR EACH ROW EXECUTE FUNCTION supersede_jobs();
    """)
