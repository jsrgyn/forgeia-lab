"""Cofre de credenciais: o banco guarda só o valor cifrado e a chave de dados já protegida pela chave mestra, que fica fora dele."""
from alembic import op
revision='0029'
down_revision='0028'


def upgrade():
    op.execute("""
    -- Uma chave de dados por fábrica, cifrada pela mestra do serviço de saída. `master` é a identificação da mestra, não a chave.
    CREATE TABLE vault_keys(org uuid NOT NULL REFERENCES lab_orgs(org_id), id text NOT NULL CHECK(id ~ '^[0-9a-f]{32}$'), wrapped text NOT NULL CHECK(length(wrapped) BETWEEN 40 AND 200),
      master text NOT NULL CHECK(master ~ '^[0-9a-f]{24}$'), created_by text NOT NULL REFERENCES people(person), created timestamptz NOT NULL DEFAULT now(), PRIMARY KEY(org,id));
    -- Credencial por item e versão. Trocada ou revogada, o valor cifrado é apagado e fica só o registro.
    CREATE TABLE vault_secrets(org uuid NOT NULL REFERENCES lab_orgs(org_id), id uuid NOT NULL, scope text NOT NULL CHECK(scope IN ('conexao')), item text NOT NULL CHECK(length(item)<=80),
      version integer NOT NULL CHECK(version>0), key text NOT NULL, cipher text CHECK(length(cipher)<=8000), tail text NOT NULL CHECK(length(tail)<=4), destination jsonb NOT NULL,
      purpose text NOT NULL CHECK(length(purpose)<=80), until date NOT NULL, state text NOT NULL CHECK(state IN ('Ativa','Trocada','Revogada')),
      created_by text NOT NULL REFERENCES people(person), created timestamptz NOT NULL DEFAULT now(), last_used timestamptz, ended_by text REFERENCES people(person), ended timestamptz,
      PRIMARY KEY(org,id), UNIQUE(org,scope,item,version), FOREIGN KEY(org,key) REFERENCES vault_keys(org,id), CHECK((state='Ativa')=(cipher IS NOT NULL)));
    CREATE UNIQUE INDEX vault_secrets_live ON vault_secrets(org,scope,item) WHERE state='Ativa';
    CREATE FUNCTION keep_secret() RETURNS trigger LANGUAGE plpgsql AS $$
    BEGIN
      IF TG_OP='DELETE' THEN RAISE EXCEPTION 'A credencial é revogada, nunca apagada'; END IF;
      IF (NEW.org,NEW.id,NEW.scope,NEW.item,NEW.version,NEW.key,NEW.tail,NEW.destination,NEW.purpose,NEW.until,NEW.created_by,NEW.created) IS DISTINCT FROM (OLD.org,OLD.id,OLD.scope,OLD.item,OLD.version,OLD.key,OLD.tail,OLD.destination,OLD.purpose,OLD.until,OLD.created_by,OLD.created)
        THEN RAISE EXCEPTION 'A credencial registrada não muda: cadastre outra versão'; END IF;
      IF OLD.state<>'Ativa' THEN RAISE EXCEPTION 'Situação final'; END IF;
      IF NEW.state='Ativa' AND NEW.cipher IS DISTINCT FROM OLD.cipher THEN RAISE EXCEPTION 'O valor não é trocado na mesma versão'; END IF;
      RETURN NEW;
    END $$;
    CREATE TRIGGER keep_secret BEFORE UPDATE OR DELETE ON vault_secrets FOR EACH ROW EXECUTE FUNCTION keep_secret();
    CREATE FUNCTION keep_vault_key() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'A chave de dados não muda nem é apagada'; END $$;
    CREATE TRIGGER keep_vault_key BEFORE UPDATE OR DELETE ON vault_keys FOR EACH ROW EXECUTE FUNCTION keep_vault_key();
    """)
    for t in ('vault_keys','vault_secrets'):
        op.execute(f'ALTER TABLE {t} ENABLE ROW LEVEL SECURITY; ALTER TABLE {t} FORCE ROW LEVEL SECURITY; CREATE POLICY current_org ON {t} USING(org IN (SELECT org_id FROM lab_orgs));')
    op.execute("""
    CREATE POLICY reach ON vault_secrets AS RESTRICTIVE FOR SELECT USING((SELECT lab_open()) OR 'IA · Conexões'=ANY((SELECT lab_areas())::text[]));
    CREATE POLICY sector ON vault_secrets AS RESTRICTIVE FOR SELECT USING((SELECT lab_sector_open()) OR lab_seen('conexao',item));
    """)


def downgrade():
    raise RuntimeError('Preserve as credenciais. Volte à imagem anterior com a cópia feita antes da migração.')
