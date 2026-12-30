"""Uma versão de regra pode ser recusada, com motivo, por quem poderia aprovar. Cada versão recebe uma resposta só."""
from alembic import op
revision='0039'
down_revision='0038'


def upgrade():
    op.execute("""
    ALTER TABLE ledger DROP CONSTRAINT ledger_kind_check;
    ALTER TABLE ledger ADD CONSTRAINT ledger_kind_check CHECK(kind IN ('document','approval','refusal','activity','alert','search','conflict'));
    CREATE UNIQUE INDEX one_answer ON ledger(project,(data->>'document')) WHERE kind IN ('approval','refusal');
    DROP INDEX one_approval;
    DROP POLICY append_event ON ledger;
    CREATE POLICY append_event ON ledger FOR INSERT WITH CHECK (
      project=lab_project() AND actor=lab_person() AND EXISTS(
      SELECT 1 FROM members WHERE person=actor AND
      (kind='search' OR (role='revisor' AND kind IN ('approval','refusal','alert')) OR
      (role='autor' AND kind IN ('document','activity','conflict')))));
    """)


def downgrade():
    raise RuntimeError('Preserve as decisões sobre as regras. Volte à imagem anterior com a cópia feita antes da migração.')
