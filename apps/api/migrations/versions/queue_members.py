import os
from alembic import op

revision = "0004"
down_revision = "0003"


def upgrade():
    op.execute("""
    CREATE TABLE queue_members (
      project text REFERENCES projects, person text, responsibility text NOT NULL,
      PRIMARY KEY(project,person));
    """)
    if os.getenv("FORGEIA_ENV") != "production":
        op.execute("""
    INSERT INTO queue_members VALUES
      ('Aurora','Ana','Produto'),('Aurora','Lia','Autoria'),('Aurora','Rui','Engenharia'),
      ('Aurora','Carla','QA'),('Aurora','Davi','Operações'),
      ('Boreal','Eva','Autoria'),('Boreal','Bruno','Engenharia'),('Boreal','Bia','Produto'),
      ('Boreal','Ivo','QA'),('Boreal','Teo','Operações');
        """)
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
