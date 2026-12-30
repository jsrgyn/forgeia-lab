"""Trabalho dos setores: o pedido que chega, cada trecho em um setor e a história. As equipes e os fluxos que fazem o trabalho continuam em `team_runs` e `flow_runs`."""
from alembic import op
revision='0038'
down_revision='0037'


def upgrade():
    op.execute("""
    CREATE TABLE sector_works(id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, project text NOT NULL, code text NOT NULL GENERATED ALWAYS AS ('TR-'||id::text) STORED, titulo text NOT NULL CHECK(length(titulo) BETWEEN 1 AND 200),
      estado text NOT NULL DEFAULT 'Triagem' CHECK(estado IN ('Triagem','Andando','Concluído','Recusado','Cancelado')), demanda text NOT NULL DEFAULT '', origem jsonb NOT NULL DEFAULT '{}', requested_by text NOT NULL, conduz text NOT NULL,
      rota jsonb NOT NULL DEFAULT '[]', setores text[] NOT NULL DEFAULT '{}', info jsonb NOT NULL DEFAULT '{}', chave text, versao int NOT NULL DEFAULT 1,
      created timestamptz NOT NULL DEFAULT clock_timestamp(), changed timestamptz NOT NULL DEFAULT clock_timestamp(), UNIQUE(project,code), UNIQUE(project,chave));
    CREATE INDEX sector_works_vivos ON sector_works(id) WHERE estado IN ('Triagem','Andando');
    CREATE TABLE sector_legs(work bigint NOT NULL REFERENCES sector_works(id), n int NOT NULL CHECK(n BETWEEN 0 AND 6), project text NOT NULL, setor text NOT NULL, requested_by text NOT NULL, conduz text NOT NULL,
      estado text NOT NULL CHECK(estado IN ('Chegada','Espera','Escolha','Fazendo','Revisão','Pessoa','Concluído','Recusado','Cancelado')), entrada jsonb NOT NULL DEFAULT '{}', partida bigint REFERENCES team_runs(id), corrida bigint REFERENCES flow_runs(id),
      auxiliar bigint REFERENCES team_runs(id), entrega jsonb, parecer jsonb, volta int NOT NULL DEFAULT 0 CHECK(volta BETWEEN 0 AND 20), info jsonb NOT NULL DEFAULT '{}', prazo timestamptz, versao int NOT NULL DEFAULT 1,
      changed timestamptz NOT NULL DEFAULT clock_timestamp(), PRIMARY KEY(work,n));
    CREATE TABLE sector_events(work bigint NOT NULL REFERENCES sector_works(id), k int NOT NULL, project text NOT NULL, setor text NOT NULL DEFAULT '', n int NOT NULL DEFAULT 0, tipo text NOT NULL, quem text NOT NULL, info jsonb NOT NULL DEFAULT '{}',
      created timestamptz NOT NULL DEFAULT clock_timestamp(), PRIMARY KEY(work,k));
    CREATE FUNCTION guard_work() RETURNS trigger LANGUAGE plpgsql AS $$
    BEGIN
      IF TG_OP='DELETE' OR (NEW.id,NEW.project,NEW.titulo,NEW.origem,NEW.requested_by,NEW.chave,NEW.created) IS DISTINCT FROM (OLD.id,OLD.project,OLD.titulo,OLD.origem,OLD.requested_by,OLD.chave,OLD.created) THEN RAISE EXCEPTION 'O pedido que chegou é imutável'; END IF;
      IF OLD.estado IN ('Concluído','Recusado','Cancelado') THEN RAISE EXCEPTION 'Trabalho encerrado é imutável'; END IF;
      NEW.versao=OLD.versao+1; NEW.changed=clock_timestamp(); RETURN NEW;
    END $$;
    CREATE FUNCTION guard_leg() RETURNS trigger LANGUAGE plpgsql AS $$
    BEGIN
      IF TG_OP='DELETE' OR (NEW.work,NEW.n,NEW.project,NEW.setor,NEW.requested_by) IS DISTINCT FROM (OLD.work,OLD.n,OLD.project,OLD.setor,OLD.requested_by) OR NEW.volta<OLD.volta THEN RAISE EXCEPTION 'O trecho é imutável'; END IF;
      NEW.versao=OLD.versao+1; NEW.changed=clock_timestamp(); RETURN NEW;
    END $$;
    CREATE TRIGGER fixed BEFORE UPDATE OR DELETE ON sector_works FOR EACH ROW EXECUTE FUNCTION guard_work();
    CREATE TRIGGER fixed BEFORE UPDATE OR DELETE ON sector_legs FOR EACH ROW EXECUTE FUNCTION guard_leg();
    CREATE TRIGGER fixed BEFORE UPDATE OR DELETE ON sector_events FOR EACH ROW EXECUTE FUNCTION immutable_event();
    """)
    for t in ('sector_works','sector_legs','sector_events'):
        op.execute(f"""ALTER TABLE {t} ENABLE ROW LEVEL SECURITY; ALTER TABLE {t} FORCE ROW LEVEL SECURITY;
        CREATE POLICY scope ON {t} FOR ALL USING((project=lab_project() AND EXISTS(SELECT 1 FROM queue_members)) OR (lab_person()='@worker' AND lab_project()='@scheduler'));""")
    # O trecho 0 guarda o pedido original, à vista de quem pediu e do setor sugerido. Quem é de um setor vê o trabalho e o trecho dele. O que o setor anterior escreveu só chega pela passagem.
    op.execute("""
    CREATE POLICY reach ON sector_works AS RESTRICTIVE FOR SELECT USING((SELECT lab_open()) OR requested_by=lab_person() OR setores && (SELECT lab_nodes())::text[]);
    CREATE POLICY reach ON sector_legs AS RESTRICTIVE FOR SELECT USING((SELECT lab_open()) OR requested_by=lab_person() OR setor=ANY((SELECT lab_nodes())::text[]));
    CREATE POLICY reach ON sector_events AS RESTRICTIVE FOR SELECT USING((SELECT lab_open()) OR setor=ANY((SELECT lab_nodes())::text[]) OR EXISTS(SELECT 1 FROM sector_works w WHERE w.id=work AND (setor='' OR w.requested_by=lab_person())));
    """)


def downgrade():
    raise RuntimeError('Preserve os trabalhos. Volte à imagem anterior com a cópia feita antes da migração.')
