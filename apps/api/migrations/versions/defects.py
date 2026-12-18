from alembic import op

revision = '0006'
down_revision = '0005'


def upgrade():
    op.execute("""
    CREATE TABLE defects(
      project text NOT NULL, code text NOT NULL, version int NOT NULL,
      actor text NOT NULL, request_id text NOT NULL, symptom text NOT NULL,
      utc timestamptz NOT NULL DEFAULT clock_timestamp(),
      PRIMARY KEY(project,actor,request_id),
      FOREIGN KEY(project,code,version) REFERENCES demand_events);
    ALTER TABLE defects ENABLE ROW LEVEL SECURITY;
    ALTER TABLE defects FORCE ROW LEVEL SECURITY;
    CREATE POLICY defect_read ON defects FOR SELECT USING
      (project=lab_project() AND EXISTS(SELECT 1 FROM queue_members));
    CREATE POLICY defect_add ON defects FOR INSERT WITH CHECK
      (project=lab_project() AND actor=lab_person() AND EXISTS(SELECT 1 FROM queue_members));
    CREATE TRIGGER frozen_defect BEFORE UPDATE OR DELETE ON defects
      FOR EACH ROW EXECUTE FUNCTION immutable_event();
    CREATE TRIGGER frozen_defects BEFORE TRUNCATE ON defects
      FOR EACH STATEMENT EXECUTE FUNCTION immutable_event();
    """)
