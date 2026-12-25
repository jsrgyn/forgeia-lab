"""Perfis da instância, administrador como marca da pessoa, alcance por vínculo e alcance aplicado nas consultas."""
import json
from alembic import op
revision='0020'
down_revision='0019'

# Papéis antigos e o que cada um herdava. Congelado aqui: a migração não depende do código de hoje.
RESOURCES=('pedidos','demandas','paineis','agentes','conhecimento','atendimento','ferramentas','entrega','estrutura','registros','parametros')
OLD={'Leitor':['Ler'],'Auditor':['Ler','Exportar','Ver custo'],'Operador':['Ler','Editar','Executar','Usar conexão'],
    'Gestor':['Ler','Editar','Executar','Usar conexão','Editar skill','Gerenciar modelo','Autorizar ferramenta'],'Aprovador':['Ler','Aprovar entrega']}
HEIRS={'Leitor':['Leitor','Auditor','Operador','Gestor','Aprovador'],'Operador':['Operador','Gestor'],'Auditor':['Auditor'],'Gestor':['Gestor'],'Aprovador':['Aprovador']}
TOUCHED=('people','principals','grants_lab','lab_orgs','queue_members')


def upgrade():
    for t in TOUCHED:op.execute(f'ALTER TABLE {t} NO FORCE ROW LEVEL SECURITY')
    op.execute("""
    DROP TRIGGER keep_owner ON principals;
    ALTER TABLE people ADD COLUMN admin boolean NOT NULL DEFAULT false;
    ALTER TABLE principals ADD COLUMN scopes jsonb NOT NULL DEFAULT '{}';
    CREATE TABLE profiles(
      id text PRIMARY KEY CHECK(id ~ '^[a-z][a-z0-9-]{2,59}$'), name text NOT NULL CHECK(length(trim(name)) BETWEEN 2 AND 60),
      summary text NOT NULL DEFAULT '' CHECK(length(summary)<=300), scope text NOT NULL CHECK(scope IN ('fabrica','escritorios','setores','agentes')),
      grants jsonb NOT NULL, base text, version int NOT NULL DEFAULT 1, archived boolean NOT NULL DEFAULT false,
      created timestamptz NOT NULL DEFAULT now(), created_by text NOT NULL, changed timestamptz NOT NULL DEFAULT now(), changed_by text NOT NULL);
    CREATE UNIQUE INDEX profile_name ON profiles(lower(name)) WHERE NOT archived;
    -- Onde cada agente trabalha. Sem linha, o agente é da fábrica inteira.
    CREATE TABLE agent_nodes(org uuid, agent text CHECK(length(agent)<=80), node uuid NOT NULL, PRIMARY KEY(org,agent),
      FOREIGN KEY(org,node) REFERENCES nodes(org,id));
    """)
    for role,actions in OLD.items():
        grants=json.dumps({r:actions for r in RESOURCES},ensure_ascii=False).replace(':','\\:')
        op.execute(f"""INSERT INTO profiles(id,name,summary,scope,grants,created_by,changed_by)
          SELECT '{role.lower()}-anterior','Acesso anterior · {role}','Mesmo acesso do papel antigo, em toda a fábrica.','fabrica','{grants}'::jsonb,'@instalação','@instalação'
          WHERE EXISTS(SELECT 1 FROM principals WHERE '{role}'=ANY(roles))""")
    # Regras herdadas pelo papel valem agora em cada perfil que as herdava.
    for role,heirs in HEIRS.items():
        for h in heirs:
            op.execute(f"""INSERT INTO grants_lab(org,subject,action,unit,sector,classification,allowed)
              SELECT org,'{h.lower()}-anterior',action,unit,sector,classification,allowed FROM grants_lab WHERE subject='{role}' ON CONFLICT(org,subject,action,unit,sector,classification)
              DO UPDATE SET allowed=grants_lab.allowed AND excluded.allowed""")
    op.execute("""
    UPDATE people u SET admin=true WHERE EXISTS(SELECT 1 FROM principals a WHERE a.person=u.person AND 'Administrador'=ANY(a.roles) AND NOT a.blocked);
    -- O perfil Administrador já contém tudo o que os outros papéis davam a quem administrava.
    UPDATE principals SET roles=CASE WHEN 'Administrador'=ANY(roles) THEN '{}'::text[]
      ELSE ARRAY(SELECT lower(r)||'-anterior' FROM unnest(roles) r) END;

    -- Administrador da instância: o dono ou quem recebeu a marca.
    CREATE OR REPLACE FUNCTION lab_instance() RETURNS boolean LANGUAGE plpgsql STABLE AS $$
    DECLARE found boolean;
    BEGIN
      IF coalesce(current_setting('lab.anchor',true),'')='1' OR lab_person() IS NULL THEN RETURN false; END IF;
      PERFORM set_config('lab.anchor','1',true);
      SELECT EXISTS(SELECT 1 FROM people WHERE person=lab_person() AND (owner OR admin) AND status='Ativo') INTO found;
      PERFORM set_config('lab.anchor','',true);
      RETURN found;
    END $$;
    CREATE OR REPLACE FUNCTION lab_admin() RETURNS boolean LANGUAGE sql STABLE AS $$ SELECT lab_instance() $$;
    -- Ver todas as fábricas só nas telas da instância, que ligam esta marca. Nas demais, vale o vínculo.
    CREATE FUNCTION lab_everywhere() RETURNS boolean LANGUAGE plpgsql STABLE AS $$
    BEGIN
      IF coalesce(current_setting('lab.all',true),'')<>'1' THEN RETURN false; END IF;
      RETURN lab_instance();
    END $$;

    CREATE OR REPLACE FUNCTION keep_key() RETURNS trigger LANGUAGE plpgsql AS $$
    BEGIN
      IF TG_OP='DELETE' THEN RAISE EXCEPTION 'Cadastro preservado: inative em vez de apagar'; END IF;
      IF TG_TABLE_NAME='people' THEN
        IF NEW.person<>OLD.person THEN RAISE EXCEPTION 'Chave imutável'; END IF;
        IF NEW.owner IS DISTINCT FROM OLD.owner AND NOT lab_owner() THEN RAISE EXCEPTION 'Só o dono passa a propriedade'; END IF;
        IF (NEW.admin,NEW.status) IS DISTINCT FROM (OLD.admin,OLD.status) THEN
          IF NOT lab_instance() THEN RAISE EXCEPTION 'Só o administrador muda perfil ou situação'; END IF;
          IF NEW.person=lab_person() THEN RAISE EXCEPTION 'Ninguém muda o próprio perfil ou situação'; END IF;
        END IF;
        NEW.updated=now();
      ELSIF TG_TABLE_NAME='factories' THEN
        IF (NEW.project,NEW.vault,NEW.creator) IS DISTINCT FROM (OLD.project,OLD.vault,OLD.creator) THEN RAISE EXCEPTION 'Chave imutável'; END IF;
      ELSIF (NEW.project,NEW.person) IS DISTINCT FROM (OLD.project,OLD.person) THEN RAISE EXCEPTION 'Chave imutável';
      END IF;
      RETURN NEW;
    END $$;
    CREATE OR REPLACE FUNCTION keep_owner() RETURNS trigger LANGUAGE plpgsql AS $$
    BEGIN
      IF TG_TABLE_NAME='people' THEN
        IF OLD.owner AND NEW.owner AND NEW.status<>'Ativo' THEN RAISE EXCEPTION 'O dono da instância não pode ser suspenso'; END IF;
        IF OLD.owner AND NOT NEW.owner AND NOT EXISTS(SELECT 1 FROM people WHERE owner AND status='Ativo' AND person<>OLD.person)
          THEN RAISE EXCEPTION 'A instância precisa de um dono ativo'; END IF;
        IF ((OLD.owner OR OLD.admin) AND OLD.status='Ativo') AND NOT ((NEW.owner OR NEW.admin) AND NEW.status='Ativo')
          AND NOT EXISTS(SELECT 1 FROM people WHERE (owner OR admin) AND status='Ativo' AND person<>OLD.person)
          THEN RAISE EXCEPTION 'A instância precisa de um administrador ativo'; END IF;
      ELSE
        IF NEW.person=lab_person() AND (NEW.roles,NEW.scopes,NEW.blocked) IS DISTINCT FROM (OLD.roles,OLD.scopes,OLD.blocked)
          THEN RAISE EXCEPTION 'Ninguém muda o próprio perfil'; END IF;
        IF NEW.blocked AND EXISTS(SELECT 1 FROM people WHERE person=NEW.person AND owner)
          THEN RAISE EXCEPTION 'O dono da instância não pode ser bloqueado nem rebaixado'; END IF;
      END IF;
      RETURN NEW;
    END $$;
    CREATE TRIGGER keep_owner BEFORE UPDATE ON principals FOR EACH ROW EXECUTE FUNCTION keep_owner();
    """)
    # Fábrica, vínculo e pessoa passam a ser atos do administrador, e não só do dono.
    op.execute("""
    ALTER POLICY factory_add ON factories WITH CHECK(project=lab_project() AND (SELECT lab_instance()));
    ALTER POLICY project_add ON projects WITH CHECK(project=lab_project() AND (SELECT lab_instance()));
    ALTER POLICY module_add ON modules WITH CHECK(project=lab_project() AND (SELECT lab_instance()));
    ALTER POLICY org_add ON lab_orgs WITH CHECK(project=lab_project() AND (SELECT lab_instance()));
    ALTER POLICY member_add ON queue_members WITH CHECK(project=lab_project() AND lab_instance());
    ALTER POLICY member_role ON members WITH CHECK(project=lab_project() AND (SELECT lab_instance()));
    ALTER POLICY people_add ON people WITH CHECK(((SELECT lab_instance()) AND NOT owner) OR (SELECT lab_owner()));
    ALTER POLICY people_change ON people USING((SELECT lab_instance()));
    CREATE POLICY everywhere ON queue_members FOR SELECT USING((SELECT lab_everywhere()));
    CREATE POLICY everywhere ON lab_orgs FOR SELECT USING((SELECT lab_everywhere()));

    ALTER TABLE profiles ENABLE ROW LEVEL SECURITY; ALTER TABLE profiles FORCE ROW LEVEL SECURITY;
    CREATE POLICY profile_read ON profiles FOR SELECT USING(lab_person() IS NOT NULL);
    CREATE POLICY profile_add ON profiles FOR INSERT WITH CHECK((SELECT lab_instance()) OR (SELECT lab_system()));
    CREATE POLICY profile_change ON profiles FOR UPDATE USING((SELECT lab_instance()));
    ALTER TABLE agent_nodes ENABLE ROW LEVEL SECURITY; ALTER TABLE agent_nodes FORCE ROW LEVEL SECURITY;
    CREATE POLICY current_org ON agent_nodes USING(org IN (SELECT org_id FROM lab_orgs));

    CREATE FUNCTION lab_open() RETURNS boolean LANGUAGE sql STABLE AS $$ SELECT coalesce(current_setting('lab.reach',true),'')<>'1' $$;
    CREATE FUNCTION lab_nodes() RETURNS text[] LANGUAGE sql STABLE AS $$ SELECT string_to_array(coalesce(current_setting('lab.reach_nodes',true),''),',') $$;
    CREATE FUNCTION lab_agents() RETURNS text[] LANGUAGE sql STABLE AS $$ SELECT string_to_array(coalesce(current_setting('lab.reach_agents',true),''),',') $$;
    CREATE FUNCTION lab_areas() RETURNS text[] LANGUAGE sql STABLE AS $$ SELECT string_to_array(coalesce(current_setting('lab.reach_areas',true),''),'|') $$;
    -- Restritivas: estreitam o que a política da fábrica já permite, em lista, contagem, busca, exportação e evento.
    CREATE POLICY reach ON nodes AS RESTRICTIVE FOR SELECT USING((SELECT lab_open()) OR id::text=ANY((SELECT lab_nodes())::text[]) OR parent::text=ANY((SELECT lab_nodes())::text[]));
    CREATE POLICY reach ON affiliations AS RESTRICTIVE FOR SELECT USING((SELECT lab_open()) OR node::text=ANY((SELECT lab_nodes())::text[]));
    CREATE POLICY reach ON assignments AS RESTRICTIVE FOR SELECT USING((SELECT lab_open()) OR node::text=ANY((SELECT lab_nodes())::text[]));
    CREATE POLICY reach ON agent_nodes AS RESTRICTIVE FOR SELECT USING((SELECT lab_open()) OR node::text=ANY((SELECT lab_nodes())::text[]));
    CREATE POLICY reach ON demand_events AS RESTRICTIVE FOR SELECT USING((SELECT lab_open()) OR code IN (SELECT code FROM assignments));
    CREATE POLICY reach ON defects AS RESTRICTIVE FOR SELECT USING((SELECT lab_open()) OR code IN (SELECT code FROM assignments));
    CREATE POLICY reach ON jobs AS RESTRICTIVE FOR SELECT USING((SELECT lab_open()) OR code IN (SELECT code FROM assignments)
      OR EXISTS(SELECT 1 FROM jsonb_array_elements(audit) a WHERE a->>'agent'=ANY((SELECT lab_agents())::text[])));
    CREATE POLICY reach ON event_outbox AS RESTRICTIVE FOR SELECT USING((SELECT lab_open()) OR code IN (SELECT code FROM assignments));
    CREATE POLICY reach ON live_events AS RESTRICTIVE FOR SELECT USING((SELECT lab_open()) OR code IN (SELECT code FROM assignments));
    CREATE POLICY reach ON admin_log AS RESTRICTIVE FOR SELECT USING((SELECT lab_open()) OR actor=lab_person() OR area=ANY((SELECT lab_areas())::text[])
      OR (area='Pessoas e agentes' AND info->'item'->>'id'=ANY((SELECT lab_agents())::text[]))
      OR (area='Estrutura' AND (info->'result'->>'id'=ANY((SELECT lab_nodes())::text[]) OR info->'values'->>'id'=ANY((SELECT lab_nodes())::text[])))
      OR (area='Coordenação' AND info->'item'->>'code' IN (SELECT code FROM assignments)));

    -- A demanda nova entra no lugar de quem a criou; sem alcance limitado, no projeto padrão.
    CREATE OR REPLACE FUNCTION assign_initial() RETURNS trigger LANGUAGE plpgsql AS $$
    BEGIN
        IF NEW.version=1 THEN
          IF NOT lab_open() THEN
            INSERT INTO assignments(org,code,node) SELECT org,NEW.code,id FROM nodes WHERE id::text=(lab_nodes())[1] ON CONFLICT DO NOTHING;
          ELSE
            INSERT INTO assignments(org,code,node)
            SELECT org,NEW.code,id FROM nodes WHERE seed='legacy' AND NOT archived ON CONFLICT DO NOTHING;
          END IF;
        END IF;
        RETURN NEW;
    END $$;
    """)
    for t in TOUCHED:op.execute(f'ALTER TABLE {t} FORCE ROW LEVEL SECURITY')


def downgrade():
    raise RuntimeError('Preserve perfis e alcances. Volte à imagem anterior com a cópia feita antes da migração.')
