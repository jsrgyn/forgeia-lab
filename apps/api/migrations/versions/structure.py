from alembic import op

revision="0008"
down_revision="0007"


def upgrade():
    op.execute("""
    CREATE TABLE nodes(
      org uuid REFERENCES lab_orgs(org_id), id uuid DEFAULT gen_random_uuid(),
      kind text NOT NULL, name text NOT NULL, parent uuid, owner_name text NOT NULL,
      seed text, archived boolean NOT NULL DEFAULT false,
      PRIMARY KEY(org,id), UNIQUE(org,seed),
      FOREIGN KEY(org,parent) REFERENCES nodes(org,id), CHECK(id<>parent));
    CREATE TABLE affiliations(
      org uuid, id uuid DEFAULT gen_random_uuid(), node uuid NOT NULL, person text,
      target uuid, duty text NOT NULL, scope text NOT NULL CHECK(trim(scope)<>''),
      since date NOT NULL, until_day date, PRIMARY KEY(org,id),
      CHECK(until_day IS NULL OR until_day>=since), CHECK(num_nonnulls(person,target)=1),
      FOREIGN KEY(org,node) REFERENCES nodes(org,id), FOREIGN KEY(org,target) REFERENCES nodes(org,id));
    CREATE TABLE assignments(
      org uuid, code text, node uuid NOT NULL, PRIMARY KEY(org,code),
      FOREIGN KEY(org,node) REFERENCES nodes(org,id));
    CREATE TABLE admin_log(
      org uuid REFERENCES lab_orgs(org_id), seq bigint GENERATED ALWAYS AS IDENTITY,
      actor text NOT NULL, area text NOT NULL, action text NOT NULL,
      info jsonb NOT NULL, created timestamptz NOT NULL DEFAULT now(), PRIMARY KEY(org,seq));
    CREATE TRIGGER fixed BEFORE DELETE OR UPDATE ON admin_log FOR EACH ROW EXECUTE FUNCTION immutable_event();
    CREATE TRIGGER fixed_all BEFORE TRUNCATE ON admin_log FOR EACH STATEMENT EXECUTE FUNCTION immutable_event();
    CREATE FUNCTION check_parent() RETURNS trigger LANGUAGE plpgsql AS $$
    BEGIN
      PERFORM pg_advisory_xact_lock(hashtext(NEW.org::text));
      IF EXISTS(WITH RECURSIVE lineage AS (
        SELECT id,parent FROM nodes WHERE org=NEW.org AND id=NEW.parent
        UNION SELECT n.id,n.parent FROM nodes n JOIN lineage l ON n.id=l.parent WHERE n.org=NEW.org)
        SELECT FROM lineage WHERE id=NEW.id)
      THEN RAISE EXCEPTION 'Ciclo de chefia'; END IF;
      RETURN NEW;
    END $$;
    CREATE TRIGGER lineage BEFORE INSERT OR UPDATE OF parent ON nodes
      FOR EACH ROW EXECUTE FUNCTION check_parent();
    """)
    for table in ('nodes','affiliations','assignments','admin_log'):
        op.execute(f"""ALTER TABLE {table} ENABLE ROW LEVEL SECURITY;
            ALTER TABLE {table} FORCE ROW LEVEL SECURITY;
            CREATE POLICY current_org ON {table} USING(org IN (SELECT org_id FROM lab_orgs));""")
    op.execute("""
    CREATE FUNCTION assign_initial() RETURNS trigger LANGUAGE plpgsql AS $$
    BEGIN
        IF NEW.version=1 THEN
          INSERT INTO assignments(org,code,node)
          SELECT org,NEW.code,id FROM nodes WHERE seed='legacy' AND NOT archived ON CONFLICT DO NOTHING;
        END IF;
        RETURN NEW;
    END $$;
    CREATE TRIGGER assign_initial AFTER INSERT ON demand_events FOR EACH ROW EXECUTE FUNCTION assign_initial();
    """)
