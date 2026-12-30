"""Corridas de fluxo: o combinado fica fixo, cada nó tem sua situação, e o ponto gravado depois de cada nó não muda. Agentes e equipes continuam em `team_runs`."""
from alembic import op
revision='0034'
down_revision='0033'


def upgrade():
    op.execute("""
    CREATE TABLE flow_runs(id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, project text NOT NULL, code text NOT NULL GENERATED ALWAYS AS ('FL-'||id::text) STORED,
      fluxo text NOT NULL, fixo jsonb NOT NULL, entradas jsonb NOT NULL DEFAULT '{}', requested_by text NOT NULL, setor text NOT NULL DEFAULT '', origem jsonb NOT NULL DEFAULT '{}', chave text, mae bigint REFERENCES flow_runs(id),
      estado text NOT NULL DEFAULT 'Executando' CHECK(estado IN ('Executando','Pausada','Parada','Recusada','Concluída','Cancelada')), dados jsonb NOT NULL DEFAULT '{}', rumo jsonb, motivo text NOT NULL DEFAULT '', versao int NOT NULL DEFAULT 1,
      created timestamptz NOT NULL DEFAULT clock_timestamp(), changed timestamptz NOT NULL DEFAULT clock_timestamp(), UNIQUE(project,code), UNIQUE(project,chave));
    CREATE INDEX flow_runs_vivas ON flow_runs(id) WHERE estado='Executando';
    CREATE TABLE flow_steps(run bigint NOT NULL REFERENCES flow_runs(id), project text NOT NULL, no text NOT NULL CHECK(length(no) BETWEEN 1 AND 40), ordem int NOT NULL,
      estado text NOT NULL DEFAULT 'Espera' CHECK(estado IN ('Espera','Trabalhando','Pessoa','Tempo','Concluída','Pulada','Falhou','Cancelada')), rota text NOT NULL DEFAULT '', volta int NOT NULL DEFAULT 0 CHECK(volta BETWEEN 0 AND 1000),
      partida bigint REFERENCES team_runs(id), sub bigint REFERENCES flow_runs(id), pedido jsonb, info jsonb NOT NULL DEFAULT '{}', versao int NOT NULL DEFAULT 1, changed timestamptz NOT NULL DEFAULT clock_timestamp(),
      PRIMARY KEY(run,no), CHECK((estado='Pessoa')=(pedido IS NOT NULL)));
    CREATE TABLE flow_points(run bigint NOT NULL REFERENCES flow_runs(id), no text NOT NULL, volta int NOT NULL, project text NOT NULL, n int NOT NULL, resultado jsonb NOT NULL,
      created timestamptz NOT NULL DEFAULT clock_timestamp(), PRIMARY KEY(run,no,volta), UNIQUE(run,n));
    CREATE TABLE flow_events(run bigint NOT NULL REFERENCES flow_runs(id), n int NOT NULL, project text NOT NULL, no text NOT NULL DEFAULT '', tipo text NOT NULL, quem text NOT NULL, info jsonb NOT NULL DEFAULT '{}',
      created timestamptz NOT NULL DEFAULT clock_timestamp(), PRIMARY KEY(run,n));
    CREATE FUNCTION guard_flow() RETURNS trigger LANGUAGE plpgsql AS $$
    BEGIN
      IF TG_OP='DELETE' OR to_jsonb(NEW)-'{code,estado,dados,rumo,motivo,versao,changed}'::text[] IS DISTINCT FROM to_jsonb(OLD)-'{code,estado,dados,rumo,motivo,versao,changed}'::text[] THEN RAISE EXCEPTION 'O que foi combinado na corrida é imutável'; END IF;
      IF OLD.estado IN ('Concluída','Recusada','Parada','Cancelada') THEN RAISE EXCEPTION 'Corrida encerrada é imutável'; END IF;
      NEW.versao=OLD.versao+1; NEW.changed=clock_timestamp(); RETURN NEW;
    END $$;
    CREATE FUNCTION guard_step() RETURNS trigger LANGUAGE plpgsql AS $$
    BEGIN
      IF TG_OP='DELETE' OR (NEW.run,NEW.project,NEW.no,NEW.ordem) IS DISTINCT FROM (OLD.run,OLD.project,OLD.no,OLD.ordem) OR NEW.volta<OLD.volta THEN RAISE EXCEPTION 'A etapa da corrida é imutável'; END IF;
      NEW.versao=OLD.versao+1; NEW.changed=clock_timestamp(); RETURN NEW;
    END $$;
    CREATE TRIGGER fixed BEFORE UPDATE OR DELETE ON flow_runs FOR EACH ROW EXECUTE FUNCTION guard_flow();
    CREATE TRIGGER fixed BEFORE UPDATE OR DELETE ON flow_steps FOR EACH ROW EXECUTE FUNCTION guard_step();
    CREATE TRIGGER fixed BEFORE UPDATE OR DELETE ON flow_points FOR EACH ROW EXECUTE FUNCTION immutable_event();
    CREATE TRIGGER fixed BEFORE UPDATE OR DELETE ON flow_events FOR EACH ROW EXECUTE FUNCTION immutable_event();
    """)
    for t in ('flow_runs','flow_steps','flow_points','flow_events'):
        op.execute(f"""ALTER TABLE {t} ENABLE ROW LEVEL SECURITY; ALTER TABLE {t} FORCE ROW LEVEL SECURITY;
        CREATE POLICY scope ON {t} FOR ALL USING((project=lab_project() AND EXISTS(SELECT 1 FROM queue_members)) OR (lab_person()='@worker' AND lab_project()='@scheduler'));""")
    op.execute("""
    CREATE POLICY reach ON flow_runs AS RESTRICTIVE FOR SELECT USING((SELECT lab_open()) OR requested_by=lab_person() OR setor=ANY((SELECT lab_nodes())::text[])
      OR EXISTS(SELECT 1 FROM jsonb_array_elements(fixo->'agentes') a WHERE a->>'id'=ANY((SELECT lab_agents())::text[])));
    """)
    for t in ('flow_steps','flow_points','flow_events'):
        op.execute(f"""CREATE POLICY reach ON {t} AS RESTRICTIVE FOR SELECT USING((SELECT lab_open()) OR EXISTS(SELECT 1 FROM flow_runs r WHERE r.id=run AND (r.requested_by=lab_person() OR r.setor=ANY((SELECT lab_nodes())::text[]))));""")


def downgrade():
    raise RuntimeError('Preserve as corridas. Volte à imagem anterior com a cópia feita antes da migração.')
