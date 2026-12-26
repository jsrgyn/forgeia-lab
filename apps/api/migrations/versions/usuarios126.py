"""Situação do cadastro, último uso, falhas de entrada e responsável atual de itens com autoria preservada."""
from alembic import op
revision='0021'
down_revision='0020'


def upgrade():
    op.execute("""
    ALTER TABLE people NO FORCE ROW LEVEL SECURITY; ALTER TABLE sessions NO FORCE ROW LEVEL SECURITY;
    ALTER TABLE people DROP CONSTRAINT people_status_check;
    ALTER TABLE people ADD CONSTRAINT people_status_check CHECK(status IN ('Pendente','Ativo','Bloqueado','Inativo'));
    -- Volta prevista é só lembrete: reativar é sempre decisão de um administrador.
    ALTER TABLE people ADD COLUMN back date;
    ALTER TABLE people ADD COLUMN unattended int NOT NULL DEFAULT 0;

    -- Sessão aberta por senha conta como acesso; a renovação depois de trocar a senha, não.
    ALTER TABLE sessions ADD COLUMN entry boolean NOT NULL DEFAULT true;
    CREATE INDEX sessions_time ON sessions(person,opened);
    CREATE INDEX sessions_old ON sessions(opened);

    -- O diário cresce sem limite e toda tela lê uma área dele. Sem índice, cada leitura percorria a tabela inteira.
    CREATE INDEX admin_log_area ON admin_log(area,seq);
    CREATE INDEX admin_log_seq ON admin_log(seq);
    CREATE INDEX admin_log_actor ON admin_log(actor,created);

    CREATE TABLE last_use(person text PRIMARY KEY REFERENCES people(person), entered timestamptz, seen timestamptz);
    INSERT INTO last_use SELECT person,max(opened),max(seen) FROM sessions WHERE kind='portal' GROUP BY person;
    CREATE TABLE login_failures(id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, person text NOT NULL REFERENCES people(person), at timestamptz NOT NULL DEFAULT now());
    CREATE INDEX login_failures_time ON login_failures(person,at);

    -- Quem responde agora por um item cujo registro guarda a autoria e não pode mudar.
    CREATE TABLE stewards(org uuid NOT NULL, kind text NOT NULL CHECK(length(kind)<=40), ref text NOT NULL CHECK(length(ref)<=200),
      person text NOT NULL REFERENCES people(person), since timestamptz NOT NULL DEFAULT now(), changed_by text NOT NULL, PRIMARY KEY(org,kind,ref));

    -- Uma fábrica por vez nas telas da instância: sem isso, uma lista misturaria fábricas.
    CREATE FUNCTION lab_only(wanted text) RETURNS boolean LANGUAGE sql STABLE AS $$
      SELECT coalesce(current_setting('lab.only',true),'') IN ('',wanted) $$;
    DROP POLICY everywhere ON queue_members; DROP POLICY everywhere ON lab_orgs;
    CREATE POLICY everywhere ON queue_members FOR SELECT USING((SELECT lab_everywhere()) AND lab_only(project));
    CREATE POLICY everywhere ON lab_orgs FOR SELECT USING((SELECT lab_everywhere()) AND lab_only(project));
    CREATE POLICY everywhere ON members FOR SELECT USING((SELECT lab_everywhere()) AND lab_only(project));
    CREATE POLICY everywhere ON people FOR SELECT USING((SELECT lab_everywhere()));

    ALTER TABLE last_use ENABLE ROW LEVEL SECURITY; ALTER TABLE last_use FORCE ROW LEVEL SECURITY;
    CREATE POLICY use_own ON last_use USING(person=nullif(current_setting('lab.auth',true),'') OR (SELECT lab_system()) OR (SELECT lab_instance()));
    ALTER TABLE login_failures ENABLE ROW LEVEL SECURITY; ALTER TABLE login_failures FORCE ROW LEVEL SECURITY;
    CREATE POLICY failure_own ON login_failures USING(person=nullif(current_setting('lab.auth',true),'') OR (SELECT lab_system()) OR (SELECT lab_instance()));
    ALTER TABLE stewards ENABLE ROW LEVEL SECURITY; ALTER TABLE stewards FORCE ROW LEVEL SECURITY;
    CREATE POLICY current_org ON stewards USING(org IN (SELECT org_id FROM lab_orgs));
    ALTER TABLE people FORCE ROW LEVEL SECURITY; ALTER TABLE sessions FORCE ROW LEVEL SECURITY;
    """)


def downgrade():
    raise RuntimeError('Preserve cadastro e registro de uso. Volte à imagem anterior com a cópia feita antes da migração.')
