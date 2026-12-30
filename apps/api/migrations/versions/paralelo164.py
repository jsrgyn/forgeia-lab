"""Fila para muitos pedidos: prazo do trabalho, hora em que foi pedido e, enquanto ele corre, a conexão, a ferramenta e o pedido igual que ele ocupa."""
from alembic import op
revision='0035'
down_revision='0034'


def upgrade():
    op.execute("""
    ALTER TABLE jobs ADD COLUMN prazo timestamptz, ADD COLUMN pediu timestamptz NOT NULL DEFAULT clock_timestamp(),
      ADD COLUMN provedor text NOT NULL DEFAULT '', ADD COLUMN ferramenta text NOT NULL DEFAULT '', ADD COLUMN igual text NOT NULL DEFAULT '';
    """)


def downgrade():
    raise RuntimeError('Preserve os trabalhos. Volte à imagem anterior com a cópia feita antes da migração.')
