"""Partidas de equipe: o que foi combinado fica fixo, cada tarefa tem sua situação e a trilha não muda. O trabalho de cada tarefa continua na fila de sempre."""
from alembic import op
revision='0032'
down_revision='0031'


def upgrade():
    op.execute("""
    CREATE TABLE team_runs(id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, project text NOT NULL, code text NOT NULL GENERATED ALWAYS AS ('EQ-'||id::text) STORED,
      equipe text NOT NULL, fixo jsonb NOT NULL, entradas jsonb NOT NULL DEFAULT '{}', requested_by text NOT NULL, setor text NOT NULL DEFAULT '', origem jsonb NOT NULL DEFAULT '{}', chave text,
      estado text NOT NULL DEFAULT 'Executando' CHECK(estado IN ('Executando','Pausada','Parada','Concluída','Cancelada')), motivo text NOT NULL DEFAULT '', versao int NOT NULL DEFAULT 1,
      created timestamptz NOT NULL DEFAULT clock_timestamp(), changed timestamptz NOT NULL DEFAULT clock_timestamp(), UNIQUE(project,code), UNIQUE(project,chave));
    CREATE INDEX team_runs_vivas ON team_runs(id) WHERE estado='Executando';
    CREATE TABLE team_tasks(run bigint NOT NULL REFERENCES team_runs(id), project text NOT NULL, tarefa text NOT NULL CHECK(length(tarefa) BETWEEN 1 AND 80), mae text NOT NULL DEFAULT '', ordem int NOT NULL,
      spec jsonb NOT NULL, estado text NOT NULL DEFAULT 'Espera' CHECK(estado IN ('Espera','Trabalhando','Pessoa','Concluída','Falhou','Dispensada','Cancelada')),
      agente text NOT NULL DEFAULT '', job bigint REFERENCES jobs(id), volta int NOT NULL DEFAULT 0 CHECK(volta BETWEEN 0 AND 60), pedido jsonb, entrega jsonb, info jsonb NOT NULL DEFAULT '{}',
      versao int NOT NULL DEFAULT 1, changed timestamptz NOT NULL DEFAULT clock_timestamp(), PRIMARY KEY(run,tarefa), CHECK((estado='Pessoa')=(pedido IS NOT NULL)));
    CREATE INDEX team_tasks_job ON team_tasks(job) WHERE job IS NOT NULL;
    CREATE TABLE team_events(run bigint NOT NULL REFERENCES team_runs(id), n int NOT NULL, project text NOT NULL, tarefa text NOT NULL DEFAULT '', tipo text NOT NULL, quem text NOT NULL, info jsonb NOT NULL DEFAULT '{}',
      created timestamptz NOT NULL DEFAULT clock_timestamp(), PRIMARY KEY(run,n));
    CREATE FUNCTION guard_run() RETURNS trigger LANGUAGE plpgsql AS $$
    BEGIN
      IF TG_OP='DELETE' OR to_jsonb(NEW)-'{code,estado,motivo,versao,changed}'::text[] IS DISTINCT FROM to_jsonb(OLD)-'{code,estado,motivo,versao,changed}'::text[] THEN RAISE EXCEPTION 'O que foi combinado na partida é imutável'; END IF;
      IF OLD.estado IN ('Concluída','Cancelada') THEN RAISE EXCEPTION 'Partida encerrada é imutável'; END IF;
      NEW.versao=OLD.versao+1; NEW.changed=clock_timestamp(); RETURN NEW;
    END $$;
    CREATE FUNCTION guard_task() RETURNS trigger LANGUAGE plpgsql AS $$
    BEGIN
      IF TG_OP='DELETE' OR (NEW.run,NEW.project,NEW.tarefa,NEW.mae,NEW.ordem,NEW.spec) IS DISTINCT FROM (OLD.run,OLD.project,OLD.tarefa,OLD.mae,OLD.ordem,OLD.spec) OR NEW.volta<OLD.volta THEN RAISE EXCEPTION 'O que foi combinado na tarefa é imutável'; END IF;
      NEW.versao=OLD.versao+1; NEW.changed=clock_timestamp(); RETURN NEW;
    END $$;
    CREATE TRIGGER fixed BEFORE UPDATE OR DELETE ON team_runs FOR EACH ROW EXECUTE FUNCTION guard_run();
    CREATE TRIGGER fixed BEFORE UPDATE OR DELETE ON team_tasks FOR EACH ROW EXECUTE FUNCTION guard_task();
    CREATE TRIGGER fixed BEFORE UPDATE OR DELETE ON team_events FOR EACH ROW EXECUTE FUNCTION immutable_event();
    """)
    for t in ('team_runs','team_tasks','team_events'):
        op.execute(f"""ALTER TABLE {t} ENABLE ROW LEVEL SECURITY; ALTER TABLE {t} FORCE ROW LEVEL SECURITY;
        CREATE POLICY scope ON {t} FOR ALL USING((project=lab_project() AND EXISTS(SELECT 1 FROM queue_members)) OR (lab_person()='@worker' AND lab_project()='@scheduler'));""")
    op.execute("""
    -- Quem tem alcance limitado vê a partida do seu setor, a que pediu e a que tem um agente seu.
    CREATE POLICY reach ON team_runs AS RESTRICTIVE FOR SELECT USING((SELECT lab_open()) OR requested_by=lab_person() OR setor=ANY((SELECT lab_nodes())::text[])
      OR EXISTS(SELECT 1 FROM jsonb_array_elements(fixo->'agentes') a WHERE a->>'id'=ANY((SELECT lab_agents())::text[])));
    CREATE POLICY reach ON team_tasks AS RESTRICTIVE FOR SELECT USING((SELECT lab_open()) OR agente=ANY((SELECT lab_agents())::text[]) OR EXISTS(SELECT 1 FROM team_runs r WHERE r.id=run AND (r.requested_by=lab_person() OR r.setor=ANY((SELECT lab_nodes())::text[]))));
    CREATE POLICY reach ON team_events AS RESTRICTIVE FOR SELECT USING((SELECT lab_open()) OR EXISTS(SELECT 1 FROM team_runs r WHERE r.id=run AND (r.requested_by=lab_person() OR r.setor=ANY((SELECT lab_nodes())::text[]))));
    -- Trabalho de tarefa não nasce de demanda: responde à partida. O de demanda continua preso à demanda.
    ALTER TABLE jobs ADD COLUMN tarefa text NOT NULL DEFAULT '', ADD COLUMN demanda text GENERATED ALWAYS AS (CASE WHEN tarefa='' THEN code END) STORED, ADD COLUMN partida text GENERATED ALWAYS AS (CASE WHEN tarefa<>'' THEN code END) STORED;
    ALTER TABLE jobs DROP CONSTRAINT jobs_project_code_version_specialty_key, DROP CONSTRAINT jobs_project_code_version_fkey;
    ALTER TABLE jobs ADD CONSTRAINT jobs_uma_vez UNIQUE(project,code,version,specialty,tarefa), ADD CONSTRAINT jobs_demanda FOREIGN KEY(project,demanda,version) REFERENCES demand_events(project,code,version), ADD CONSTRAINT jobs_partida FOREIGN KEY(project,partida) REFERENCES team_runs(project,code);
    ALTER TABLE agent_turns DROP CONSTRAINT agent_turns_tipo_check;
    ALTER TABLE agent_turns ADD CONSTRAINT agent_turns_tipo_check CHECK(tipo IN ('contexto','modelo','ferramenta','entrega','pessoa'));
    """)


def downgrade():
    raise RuntimeError('Preserve as partidas. Volte à imagem anterior com a cópia feita antes da migração.')
