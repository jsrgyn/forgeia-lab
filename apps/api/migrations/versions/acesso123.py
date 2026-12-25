"""Convite único, senha local e registro da instância. Tudo aditivo; RLS forçada nas tabelas novas."""
from alembic import op
revision='0018'
down_revision='0017'


def upgrade():
    op.execute("""
    -- Um convite vigente por vez e um único usado em toda a vida da base: os dois limites são do banco.
    CREATE TABLE invites(
      id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
      digest text NOT NULL CHECK(digest ~ '^[0-9a-f]{64}$'),
      state text NOT NULL DEFAULT 'vigente' CHECK(state IN ('vigente','trocado','esgotado','usado')),
      created timestamptz NOT NULL DEFAULT now(), expires timestamptz NOT NULL,
      tries int NOT NULL DEFAULT 0, used timestamptz,
      used_by text REFERENCES people(person) DEFERRABLE INITIALLY DEFERRED,
      CHECK((state='usado')=(used_by IS NOT NULL)));
    CREATE UNIQUE INDEX one_live_invite ON invites((true)) WHERE state='vigente';
    CREATE UNIQUE INDEX one_used_invite ON invites((true)) WHERE state='usado';

    -- Só o resumo da senha, com sal e parâmetros. A linha só abre para a rotina que confere aquela pessoa.
    CREATE TABLE credentials(
      person text PRIMARY KEY REFERENCES people(person),
      secret text NOT NULL CHECK(secret LIKE 'scrypt$%'),
      changed timestamptz NOT NULL DEFAULT now(),
      provisional boolean NOT NULL DEFAULT false, expires timestamptz);

    -- O que acontece com a instância, fora de qualquer fábrica. Só recebe linhas.
    CREATE TABLE instance_log(
      seq bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
      created timestamptz NOT NULL DEFAULT now(),
      actor text NOT NULL, subject text, action text NOT NULL, info jsonb NOT NULL DEFAULT '{}');

    -- Dono da instância no contexto, com a mesma âncora que encerra a recursão das políticas.
    CREATE FUNCTION lab_instance() RETURNS boolean LANGUAGE plpgsql STABLE AS $$
    DECLARE found boolean;
    BEGIN
      IF coalesce(current_setting('lab.anchor',true),'')='1' OR lab_person() IS NULL THEN RETURN false; END IF;
      PERFORM set_config('lab.anchor','1',true);
      SELECT EXISTS(SELECT 1 FROM people WHERE person=lab_person() AND owner AND status='Ativo') INTO found;
      PERFORM set_config('lab.anchor','',true);
      RETURN found;
    END $$;

    ALTER TABLE invites ENABLE ROW LEVEL SECURITY; ALTER TABLE invites FORCE ROW LEVEL SECURITY;
    CREATE POLICY invite_read ON invites FOR SELECT USING((SELECT lab_system()));
    CREATE POLICY invite_add ON invites FOR INSERT WITH CHECK((SELECT lab_system()));
    CREATE POLICY invite_change ON invites FOR UPDATE USING((SELECT lab_system()));
    ALTER TABLE credentials ENABLE ROW LEVEL SECURITY; ALTER TABLE credentials FORCE ROW LEVEL SECURITY;
    CREATE POLICY own_secret ON credentials USING(person=nullif(current_setting('lab.auth',true),''));
    ALTER TABLE instance_log ENABLE ROW LEVEL SECURITY; ALTER TABLE instance_log FORCE ROW LEVEL SECURITY;
    CREATE POLICY instance_read ON instance_log FOR SELECT USING((SELECT lab_instance()) OR (SELECT lab_system()) OR subject=lab_person());
    CREATE POLICY instance_add ON instance_log FOR INSERT WITH CHECK(actor=lab_person() OR (SELECT lab_system()));

    ALTER POLICY people_read ON people USING(person=lab_person() OR person IN (SELECT q.person FROM queue_members q)
      OR nullif(current_setting('lab.login',true),'')=lower(person) OR nullif(current_setting('lab.login',true),'')=lower(login)
      OR nullif(current_setting('lab.login',true),'')=lower(email) OR (SELECT lab_system()) OR (SELECT lab_instance()));
    -- O primeiro dono só entra com o convite já consumido por ele na mesma transação.
    CREATE POLICY people_first ON people FOR INSERT WITH CHECK(owner AND (SELECT lab_system())
      AND EXISTS(SELECT 1 FROM invites i WHERE i.used_by=person AND i.state='usado'));

    CREATE FUNCTION keep_owner() RETURNS trigger LANGUAGE plpgsql AS $$
    BEGIN
      IF TG_TABLE_NAME='people' THEN
        IF OLD.owner AND NEW.owner AND NEW.status<>'Ativo' THEN RAISE EXCEPTION 'O dono da instância não pode ser suspenso'; END IF;
        IF OLD.owner AND NOT NEW.owner AND NOT EXISTS(SELECT 1 FROM people WHERE owner AND status='Ativo' AND person<>OLD.person)
          THEN RAISE EXCEPTION 'A instância precisa de um dono ativo'; END IF;
      ELSIF (NEW.blocked OR ('Administrador'=ANY(OLD.roles) AND NOT 'Administrador'=ANY(NEW.roles)))
          AND EXISTS(SELECT 1 FROM people WHERE person=NEW.person AND owner) THEN
        RAISE EXCEPTION 'O dono da instância não pode ser bloqueado nem rebaixado';
      END IF;
      RETURN NEW;
    END $$;
    CREATE TRIGGER keep_owner BEFORE UPDATE ON people FOR EACH ROW EXECUTE FUNCTION keep_owner();
    CREATE TRIGGER keep_owner BEFORE UPDATE ON principals FOR EACH ROW EXECUTE FUNCTION keep_owner();
    """)


def downgrade():
    raise RuntimeError('Preserve contas e registro. Volte à imagem anterior com a cópia feita antes da migração.')
