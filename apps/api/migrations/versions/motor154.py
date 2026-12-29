"""Voltas do agente gravadas uma a uma, para retomar sem repetir, e vagas do executor em número configurável."""
from alembic import op
revision='0031'
down_revision='0030'


def upgrade():
    op.execute("""
    CREATE TABLE agent_turns(project text NOT NULL, job bigint NOT NULL REFERENCES jobs(id), corrida int NOT NULL CHECK(corrida>=0), n int NOT NULL CHECK(n>=0),
      tipo text NOT NULL CHECK(tipo IN ('contexto','modelo','ferramenta','entrega')), chave text NOT NULL DEFAULT '' CHECK(length(chave)<=64),
      info jsonb NOT NULL DEFAULT '{}', guarda jsonb, ate timestamptz NOT NULL DEFAULT clock_timestamp(), created timestamptz NOT NULL DEFAULT clock_timestamp(), PRIMARY KEY(job,corrida,n));
    CREATE INDEX agent_turns_cache ON agent_turns(project,chave) WHERE tipo='entrega' AND guarda IS NOT NULL;
    CREATE INDEX agent_turns_expire ON agent_turns(ate) WHERE guarda IS NOT NULL;
    CREATE FUNCTION guard_turn() RETURNS trigger LANGUAGE plpgsql AS $$
    BEGIN
      -- O passo não muda. Só o conteúdo guardado sai, quando vence o prazo.
      IF TG_OP='DELETE' OR NEW.guarda IS NOT NULL OR to_jsonb(NEW)-'guarda' IS DISTINCT FROM to_jsonb(OLD)-'guarda' THEN RAISE EXCEPTION 'Passo do agente é imutável'; END IF;
      RETURN NEW;
    END $$;
    CREATE TRIGGER fixed BEFORE UPDATE OR DELETE ON agent_turns FOR EACH ROW EXECUTE FUNCTION guard_turn();
    ALTER TABLE agent_turns ENABLE ROW LEVEL SECURITY; ALTER TABLE agent_turns FORCE ROW LEVEL SECURITY;
    -- Quem vê o trabalho vê os passos dele. Gravar é só do executor.
    CREATE POLICY le ON agent_turns FOR SELECT USING(EXISTS(SELECT 1 FROM jobs WHERE jobs.id=agent_turns.job AND jobs.project=agent_turns.project));
    CREATE POLICY grava ON agent_turns FOR INSERT WITH CHECK(lab_person()='@worker' AND lab_project()='@scheduler' AND EXISTS(SELECT 1 FROM jobs WHERE jobs.id=agent_turns.job AND jobs.project=agent_turns.project));
    CREATE POLICY expira ON agent_turns FOR UPDATE USING(lab_person()='@worker' AND lab_project()='@scheduler');
    -- A vaga 3 continua só da emergência. As comuns passam a ser quantas a instalação definir.
    ALTER TABLE jobs DROP CONSTRAINT jobs_check3;
    ALTER TABLE jobs ADD CONSTRAINT jobs_vaga CHECK(slot IS NULL OR (slot BETWEEN 1 AND 33 AND emergency=(slot=3)));
    ALTER TABLE jobs ADD COLUMN claimed timestamptz;
    CREATE INDEX jobs_vez ON jobs(project,claimed);
    """)


def downgrade():
    raise RuntimeError('Preserve os passos. Volte à imagem anterior com a cópia feita antes da migração.')
