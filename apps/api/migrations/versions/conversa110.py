"""Etapa 110: mensagens e anexos usam a mesma tabela apagável da 107, com prazo por sala."""
from alembic import op
revision='0015'
down_revision='0014'


def upgrade():
    op.execute("""
    ALTER TABLE conteudo107 DROP CONSTRAINT conteudo107_kind_check;
    ALTER TABLE conteudo107 ADD CONSTRAINT conteudo107_kind_check CHECK(kind IN ('memoria','manual','indice','prova','mensagem','anexo'));
    """)


def downgrade():
    raise RuntimeError('Preserve as mensagens. Desative o módulo e mantenha a restrição ampliada.')
