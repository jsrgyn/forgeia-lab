from alembic import op
revision='0010'
down_revision='0009'


def upgrade():
    op.execute("""
    CREATE POLICY worker_org ON lab_orgs FOR SELECT USING(lab_person()='@worker' AND lab_project()='@scheduler');
    CREATE TABLE live_clock(project text PRIMARY KEY REFERENCES projects,n bigint NOT NULL);
    CREATE TABLE event_outbox(
        project text,org uuid,seq bigint,sector text,code text,execution bigint,activity text,
        attempt integer,agent text,version bigint,correlation text,utc timestamptz DEFAULT clock_timestamp(),
        kind text,summary text,PRIMARY KEY(project,seq),FOREIGN KEY(project,org) REFERENCES lab_orgs(project,org_id));
    CREATE TABLE live_events(LIKE event_outbox INCLUDING ALL);
    """)
    for table in ['live_clock','event_outbox','live_events']:
        op.execute(f"""ALTER TABLE {table} ENABLE ROW LEVEL SECURITY;
            ALTER TABLE {table} FORCE ROW LEVEL SECURITY;
            CREATE POLICY live_scope ON {table} USING(
                (project=lab_project() AND EXISTS(SELECT 1 FROM queue_members))
                OR (lab_person()='@worker' AND lab_project()='@scheduler'));""")
    op.execute("""
    CREATE FUNCTION live_capture() RETURNS trigger LANGUAGE plpgsql AS $$
    DECLARE p text; s text; k text; d text; v bigint; a text; j bigint; t int; nseq bigint; oid_lab uuid;
    BEGIN
      IF TG_TABLE_NAME='admin_log' THEN
        SELECT project INTO p FROM lab_orgs WHERE org_id=NEW.org;
        s='Administração'; k=NEW.area; v=NEW.seq;
      ELSIF TG_TABLE_NAME='jobs' THEN
        p=NEW.project; d=NEW.code; v=NEW.version; s=NEW.payload->>'setor'; k=NEW.state;
        j=NEW.id; t=NEW.attempts; a=NEW.specialty;
      ELSE
        p=NEW.project; d=NEW.code; v=NEW.version; s=NEW.event->>'role'; k=NEW.event->>'action';
      END IF;
      SELECT org_id INTO oid_lab FROM lab_orgs WHERE project=p;
      INSERT INTO live_clock VALUES(p,1) ON CONFLICT(project) DO UPDATE SET n=live_clock.n+1 RETURNING n INTO nseq;
      INSERT INTO event_outbox(project,org,seq,sector,code,execution,activity,attempt,agent,version,correlation,kind,summary)
        VALUES(p,oid_lab,nseq,s,d,j,coalesce(d,k)||'-'||v,t,a,v,md5(oid_lab::text||coalesce(d,k)),k,TG_TABLE_NAME||' · '||k);
      RETURN NEW;
    END $$;
    CREATE TRIGGER live_admin AFTER INSERT ON admin_log FOR EACH ROW EXECUTE FUNCTION live_capture();
    CREATE TRIGGER live_demand AFTER INSERT ON demand_events FOR EACH ROW EXECUTE FUNCTION live_capture();
    CREATE TRIGGER live_job AFTER INSERT OR UPDATE OF state ON jobs FOR EACH ROW EXECUTE FUNCTION live_capture();
    """)
