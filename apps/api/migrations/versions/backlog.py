from alembic import op

revision = "0003"
down_revision = "0002"


def upgrade():
    op.execute("""
    CREATE TABLE demand_events(
      project text NOT NULL REFERENCES projects, code text NOT NULL, version integer NOT NULL CHECK(version>0),
      actor text NOT NULL, request_id text NOT NULL, fingerprint text NOT NULL,
      event jsonb NOT NULL, PRIMARY KEY(project,code,version), UNIQUE(project,actor,request_id));
    CREATE TRIGGER frozen_event BEFORE UPDATE OR DELETE ON demand_events
      FOR EACH ROW EXECUTE FUNCTION immutable_event();
    CREATE TRIGGER frozen_history BEFORE TRUNCATE ON demand_events
      FOR EACH STATEMENT EXECUTE FUNCTION immutable_event();
    ALTER TABLE demand_events ENABLE ROW LEVEL SECURITY;
    ALTER TABLE demand_events FORCE ROW LEVEL SECURITY;
    CREATE POLICY demand_read ON demand_events FOR SELECT USING
      (project=lab_project() AND lab_person() IS NOT NULL);
    CREATE POLICY demand_add ON demand_events FOR INSERT WITH CHECK
      (project=lab_project() AND actor=lab_person());
    """)
