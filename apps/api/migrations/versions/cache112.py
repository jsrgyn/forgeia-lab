"""Etapa 112: respostas em cache usam a tabela apagável, com prazo e expurgo."""
from alembic import op
revision='0016'
down_revision='0015'


def upgrade():
    op.execute("""
    ALTER TABLE conteudo107 DROP CONSTRAINT conteudo107_kind_check;
    ALTER TABLE conteudo107 ADD CONSTRAINT conteudo107_kind_check CHECK(kind IN ('memoria','manual','indice','prova','mensagem','anexo','cache'));
    """)


def downgrade():
    raise RuntimeError('Expurgue o cache na tela e mantenha a restrição ampliada.')
