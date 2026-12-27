"""O identificador de cada registro do diário vira coluna calculada pelo banco. Com a regra de alcance ligada, só a comparação com coluna usa índice."""
from alembic import op
revision='0026'
down_revision='0025'


def upgrade():
    # Reescreve o diário: em base grande passa do prazo normal das consultas. A folga vale só para esta migração.
    op.execute("SET LOCAL statement_timeout='10min'")
    op.execute("""ALTER TABLE admin_log ADD COLUMN registro text GENERATED ALWAYS AS (CASE WHEN info ? 'evo' THEN info->>'id' END) STORED""")
    op.execute('CREATE INDEX admin_log_registro ON admin_log(area,registro) WHERE registro IS NOT NULL')


def downgrade():
    raise RuntimeError('Preserve o diário. Volte à imagem anterior com a cópia feita antes da migração.')
