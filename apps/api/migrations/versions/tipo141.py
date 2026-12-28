"""O tipo de cada registro do diário também vira coluna calculada: achar a última versão deixa de abrir o conteúdo de todas as antigas."""
from alembic import op
revision='0027'
down_revision='0026'


def upgrade():
    # Reescreve o diário, como a anterior. A folga vale só para esta migração.
    op.execute("SET LOCAL statement_timeout='10min'")
    op.execute("""ALTER TABLE admin_log ADD COLUMN tipo text GENERATED ALWAYS AS (CASE WHEN info ? 'evo' THEN info->>'kind' END) STORED""")
    op.execute('CREATE INDEX admin_log_tipo ON admin_log(area,tipo,seq) WHERE registro IS NOT NULL')


def downgrade():
    raise RuntimeError('Preserve o diário. Volte à imagem anterior com a cópia feita antes da migração.')
