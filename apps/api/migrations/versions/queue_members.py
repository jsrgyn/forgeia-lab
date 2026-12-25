import os
from alembic import op
from sqlalchemy import text
from sementes import base

revision = "0004"
down_revision = "0003"


def upgrade():
    op.execute("""
    CREATE TABLE queue_members (
      project text REFERENCES projects, person text, responsibility text NOT NULL,
      PRIMARY KEY(project,person));
    """)
    if os.getenv("FORGEIA_ENV") != "production":
        for project,person,job in base.MEMBERS:
            op.get_bind().execute(text('INSERT INTO queue_members VALUES(:p,:n,:j)'),dict(p=project,n=person,j=job))
    op.execute("""
    ALTER TABLE queue_members ENABLE ROW LEVEL SECURITY;
    ALTER TABLE queue_members FORCE ROW LEVEL SECURITY;
    CREATE POLICY own_membership ON queue_members FOR SELECT USING
      (project=lab_project() AND person=lab_person());
    ALTER POLICY demand_read ON demand_events USING
      (project=lab_project() AND EXISTS (SELECT 1 FROM queue_members));
    ALTER POLICY demand_add ON demand_events WITH CHECK
      (project=lab_project() AND actor=lab_person() AND EXISTS
      (SELECT 1 FROM queue_members WHERE responsibility=event->>'role')
      AND event->>'actor'=actor AND event->>'project'=project);
    """)
