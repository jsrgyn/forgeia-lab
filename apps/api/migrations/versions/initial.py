from alembic import op

revision = "0001"
down_revision = None


def upgrade():
    op.execute("""CREATE TABLE heartbeat (
        singleton boolean PRIMARY KEY DEFAULT true CHECK (singleton),
        id uuid NOT NULL DEFAULT gen_random_uuid(), beat timestamptz)""")
    op.execute("INSERT INTO heartbeat DEFAULT VALUES")
