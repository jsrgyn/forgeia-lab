"""Sessão persistente, contenção de tentativas, recuperação do dono e regras de entrada da instância."""
from alembic import op
revision='0019'
down_revision='0018'


def upgrade():
    op.execute("""
    -- Só o resumo do identificador. Quem lê a tabela não consegue montar o cookie.
    CREATE TABLE sessions(
      id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
      digest text NOT NULL UNIQUE CHECK(digest ~ '^[0-9a-f]{64}$'),
      person text NOT NULL REFERENCES people(person), project text REFERENCES projects,
      kind text NOT NULL DEFAULT 'portal' CHECK(kind IN ('portal','tv','tv-demo')),
      generation int NOT NULL DEFAULT 0, must_change boolean NOT NULL DEFAULT false,
      place text NOT NULL DEFAULT '' CHECK(length(place)<=80),
      opened timestamptz NOT NULL DEFAULT now(), seen timestamptz NOT NULL DEFAULT now(), until timestamptz NOT NULL,
      ended timestamptz, reason text);
    CREATE INDEX sessions_open ON sessions(person) WHERE ended IS NULL;

    -- Contagem por conta informada ou por navegador conhecido. A chave é um resumo: a tabela não lista logins.
    CREATE TABLE login_tries(
      key text PRIMARY KEY, fails int NOT NULL DEFAULT 0,
      last timestamptz NOT NULL DEFAULT now(), wait timestamptz NOT NULL DEFAULT now());

    CREATE TABLE recovery_codes(
      id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
      person text NOT NULL REFERENCES people(person), digest text NOT NULL CHECK(digest ~ '^[0-9a-f]{64}$'),
      state text NOT NULL DEFAULT 'vigente' CHECK(state IN ('vigente','trocado','esgotado','usado')),
      created timestamptz NOT NULL DEFAULT now(), expires timestamptz NOT NULL, tries int NOT NULL DEFAULT 0, used timestamptz);
    CREATE UNIQUE INDEX one_live_code ON recovery_codes((true)) WHERE state='vigente';

    CREATE TABLE instance_settings(key text PRIMARY KEY, value jsonb NOT NULL,
      changed timestamptz NOT NULL DEFAULT now(), changed_by text NOT NULL);

    -- Navegadores em que a pessoa já entrou: têm contagem própria, para que errar de fora não trave quem usa.
    ALTER TABLE credentials ADD COLUMN known text[] NOT NULL DEFAULT '{}';

    ALTER TABLE sessions ENABLE ROW LEVEL SECURITY; ALTER TABLE sessions FORCE ROW LEVEL SECURITY;
    CREATE POLICY session_own ON sessions USING(digest=nullif(current_setting('lab.sid',true),'')
      OR person=nullif(current_setting('lab.auth',true),'') OR (SELECT lab_system()) OR (SELECT lab_instance()));
    ALTER TABLE login_tries ENABLE ROW LEVEL SECURITY; ALTER TABLE login_tries FORCE ROW LEVEL SECURITY;
    CREATE POLICY tries_system ON login_tries USING((SELECT lab_system()));
    ALTER TABLE recovery_codes ENABLE ROW LEVEL SECURITY; ALTER TABLE recovery_codes FORCE ROW LEVEL SECURITY;
    CREATE POLICY codes_system ON recovery_codes USING((SELECT lab_system()));
    ALTER TABLE instance_settings ENABLE ROW LEVEL SECURITY; ALTER TABLE instance_settings FORCE ROW LEVEL SECURITY;
    CREATE POLICY settings_read ON instance_settings FOR SELECT USING(true);
    CREATE POLICY settings_add ON instance_settings FOR INSERT WITH CHECK(changed_by=lab_person() AND (SELECT lab_instance()));
    CREATE POLICY settings_change ON instance_settings FOR UPDATE USING((SELECT lab_instance())) WITH CHECK(changed_by=lab_person());
    """)


def downgrade():
    raise RuntimeError('Preserve sessões e registro. Volte à imagem anterior com a cópia feita antes da migração.')
