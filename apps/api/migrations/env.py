from alembic import context
from sqlalchemy import create_engine
from db import connect

engine = create_engine("postgresql+psycopg://", creator=connect)
with engine.connect() as connection:
    context.configure(connection=connection)
    with context.begin_transaction():
        context.run_migrations()
