"""Mensagens dos canais: o que chegou, o que foi escrito e o que o navegador trouxe. O conteúdo tem prazo; a linha, com quem, para quem e a situação, fica."""
from alembic import op
revision='0037'
down_revision='0036'


def upgrade():
    op.execute("""
    CREATE TABLE channel_msgs(id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, project text NOT NULL, sistema text NOT NULL CHECK(length(sistema) BETWEEN 1 AND 40),
      sentido text NOT NULL CHECK(sentido IN ('Recebida','Enviada','Página','Captura','Arquivo','Formulário','Ponto')), externo text NOT NULL CHECK(length(externo) BETWEEN 1 AND 200),
      de text NOT NULL DEFAULT '', para jsonb NOT NULL DEFAULT '[]', assunto text, texto text, anexos jsonb, corpo bytea, estado text NOT NULL DEFAULT '', info jsonb NOT NULL DEFAULT '{}',
      quem text NOT NULL DEFAULT '', agente text NOT NULL DEFAULT '', trabalho bigint, demanda text NOT NULL DEFAULT '', aprovou text NOT NULL DEFAULT '',
      ate timestamptz NOT NULL, limpo boolean NOT NULL DEFAULT false, created timestamptz NOT NULL DEFAULT clock_timestamp(), changed timestamptz NOT NULL DEFAULT clock_timestamp(),
      UNIQUE(project,sistema,sentido,externo), CHECK(NOT limpo OR (assunto IS NULL AND texto IS NULL AND anexos IS NULL AND corpo IS NULL)));
    CREATE INDEX channel_msgs_lista ON channel_msgs(project,sistema,id DESC);
    CREATE INDEX channel_msgs_prazo ON channel_msgs(ate) WHERE NOT limpo;
    CREATE INDEX channel_msgs_curso ON channel_msgs(changed) WHERE estado='Enviando';
    CREATE FUNCTION guard_channel() RETURNS trigger LANGUAGE plpgsql AS $$
    DECLARE livres text[]='{estado,info,aprovou,limpo,changed,assunto,texto,anexos,corpo}';
    BEGIN
      IF TG_OP='DELETE' OR to_jsonb(NEW)-livres IS DISTINCT FROM to_jsonb(OLD)-livres OR OLD.limpo AND NOT NEW.limpo THEN RAISE EXCEPTION 'O registro do canal é imutável'; END IF;
      IF NOT NEW.limpo AND (NEW.assunto,NEW.texto,NEW.anexos,NEW.corpo) IS DISTINCT FROM (OLD.assunto,OLD.texto,OLD.anexos,OLD.corpo) THEN RAISE EXCEPTION 'O conteúdo do canal só pode ser apagado pelo prazo'; END IF;
      NEW.changed=clock_timestamp(); RETURN NEW;
    END $$;
    CREATE TRIGGER fixed BEFORE UPDATE OR DELETE ON channel_msgs FOR EACH ROW EXECUTE FUNCTION guard_channel();
    ALTER TABLE channel_msgs ENABLE ROW LEVEL SECURITY; ALTER TABLE channel_msgs FORCE ROW LEVEL SECURITY;
    CREATE POLICY scope ON channel_msgs FOR ALL USING((project=lab_project() AND EXISTS(SELECT 1 FROM queue_members)) OR (lab_person()='@worker' AND lab_project()='@scheduler'));
    CREATE POLICY reach ON channel_msgs AS RESTRICTIVE FOR SELECT USING((SELECT lab_open()) OR agente='' OR quem=lab_person() OR agente=ANY((SELECT lab_agents())::text[]));
    """)


def downgrade():
    raise RuntimeError('Preserve o registro dos canais. Volte à imagem anterior com a cópia feita antes da migração.')
