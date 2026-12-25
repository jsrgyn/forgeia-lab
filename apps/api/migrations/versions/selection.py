import os
"""Separate organization projection. Existing events and keys remain unchanged."""
from alembic import op
from sqlalchemy import text
from sementes import base

revision = "0007"
down_revision = "0006"


def upgrade():
    op.execute("""
    CREATE TABLE lab_orgs(
      project text PRIMARY KEY REFERENCES projects,
      org_id uuid NOT NULL UNIQUE DEFAULT gen_random_uuid(),
      UNIQUE(project,org_id));
    """)
    if os.getenv("FORGEIA_ENV") != "production":
        for project in base.FACTORIES:
            op.get_bind().execute(text('INSERT INTO lab_orgs(project) VALUES(:p)'),dict(p=project))
    op.execute("""

    CREATE TABLE org_events(
      project text NOT NULL, org_id uuid NOT NULL, code text NOT NULL,
      version integer NOT NULL, event_hash text NOT NULL,
      PRIMARY KEY(project,code,version),
      FOREIGN KEY(project,org_id) REFERENCES lab_orgs(project,org_id),
      FOREIGN KEY(project,code,version) REFERENCES demand_events);
    CREATE TABLE selection_flags(
      project text NOT NULL, org_id uuid NOT NULL, revision integer NOT NULL CHECK(revision>0),
      enabled boolean NOT NULL, actor text NOT NULL, reason text NOT NULL CHECK(length(trim(reason))>0),
      request_id text NOT NULL, created timestamptz NOT NULL DEFAULT clock_timestamp(),
      PRIMARY KEY(org_id,revision), UNIQUE(org_id,request_id),
      FOREIGN KEY(project,org_id) REFERENCES lab_orgs(project,org_id));
    """)
    for table in ("lab_orgs","org_events","selection_flags"):
        op.execute(f"""
        ALTER TABLE {table} ENABLE ROW LEVEL SECURITY;
        ALTER TABLE {table} FORCE ROW LEVEL SECURITY;
        CREATE POLICY scoped ON {table} FOR SELECT USING
          (project=lab_project() AND EXISTS(SELECT 1 FROM queue_members));
        CREATE TRIGGER immutable BEFORE UPDATE OR DELETE ON {table}
          FOR EACH ROW EXECUTE FUNCTION immutable_event();
        CREATE TRIGGER no_truncate BEFORE TRUNCATE ON {table}
          FOR EACH STATEMENT EXECUTE FUNCTION immutable_event();
        """)
    op.execute("""
    CREATE POLICY project_events ON org_events FOR INSERT WITH CHECK (
      project=lab_project() AND EXISTS(
        SELECT 1 FROM demand_events d WHERE d.project=org_events.project
        AND d.code=org_events.code AND d.version=org_events.version
        AND d.event->>'hash'=org_events.event_hash));
    CREATE POLICY ops_only ON selection_flags FOR INSERT WITH CHECK (
      project=lab_project() AND actor=lab_person() AND EXISTS(
        SELECT 1 FROM queue_members WHERE responsibility='Operações'));
    CREATE FUNCTION project_demand() RETURNS trigger LANGUAGE plpgsql AS $$
    BEGIN
      INSERT INTO org_events(project,org_id,code,version,event_hash)
      SELECT NEW.project,org_id,NEW.code,NEW.version,NEW.event->>'hash'
      FROM lab_orgs WHERE project=NEW.project;
      RETURN NEW;
    END $$;
    CREATE TRIGGER project_event AFTER INSERT ON demand_events
      FOR EACH ROW EXECUTE FUNCTION project_demand();
    """)
