"""Pessoas da instância, vínculo com fábricas e nome de exibição da fábrica.
A aplicação é dona das tabelas e continua sob RLS forçada: nenhuma função aqui contorna política."""
from alembic import op
revision='0017'
down_revision='0016'

OLD=('queue_members','members','principals','lab_orgs','modules','projects')


def upgrade():
    # O preenchimento lê todas as fábricas. A dispensa vale só nesta transação de migração.
    for t in OLD:op.execute(f'ALTER TABLE {t} NO FORCE ROW LEVEL SECURITY')
    op.execute("""
    CREATE TABLE people(
      person text PRIMARY KEY CHECK(person ~ '^[[:alpha:]]{1,40}$'),
      name text NOT NULL CHECK(length(trim(name)) BETWEEN 2 AND 120),
      email text CHECK(length(email)<=254), login text CHECK(length(login) BETWEEN 2 AND 80),
      status text NOT NULL DEFAULT 'Ativo' CHECK(status IN ('Pendente','Ativo','Bloqueado')),
      owner boolean NOT NULL DEFAULT false,
      created timestamptz NOT NULL DEFAULT now(), updated timestamptz NOT NULL DEFAULT now());
    CREATE UNIQUE INDEX people_login ON people(lower(login));
    CREATE UNIQUE INDEX people_email ON people(lower(email));
    CREATE TABLE factories(
      project text PRIMARY KEY REFERENCES projects,
      name text NOT NULL CHECK(length(trim(name)) BETWEEN 2 AND 80),
      module text NOT NULL, vault text NOT NULL DEFAULT 'derivada' CHECK(vault IN ('arquivo','derivada')),
      creator text REFERENCES people(person), created timestamptz NOT NULL DEFAULT now(),
      FOREIGN KEY(project,module) REFERENCES modules);
    CREATE UNIQUE INDEX factories_name ON factories(lower(name));

    ALTER TABLE queue_members ALTER COLUMN responsibility DROP NOT NULL;
    ALTER TABLE queue_members
      ADD COLUMN seq bigint GENERATED ALWAYS AS IDENTITY,
      ADD COLUMN active boolean NOT NULL DEFAULT true,
      ADD COLUMN lead boolean NOT NULL DEFAULT false,
      ADD COLUMN since timestamptz NOT NULL DEFAULT now(),
      ADD COLUMN ended timestamptz,
      ADD CONSTRAINT known_function CHECK(responsibility IN ('Produto','Autoria','Engenharia','QA','Operações')),
      ADD CONSTRAINT lead_function CHECK(NOT lead OR (active AND responsibility IS NOT NULL));

    INSERT INTO people(person,name,login)
      SELECT p,CASE WHEN length(p)<2 THEN p||p ELSE p END,lower(p) FROM
      (SELECT person p FROM queue_members UNION SELECT person FROM members UNION SELECT person FROM principals) x;
    -- Dono inicial: quem já administra; sem conta criada ainda, quem responde por Produto.
    UPDATE people u SET owner=true WHERE EXISTS(SELECT 1 FROM principals a WHERE a.person=u.person AND 'Administrador'=ANY(a.roles) AND NOT a.blocked)
      OR (NOT EXISTS(SELECT 1 FROM principals) AND EXISTS(SELECT 1 FROM queue_members q WHERE q.person=u.person AND q.responsibility='Produto'));
    INSERT INTO factories(project,name,module,vault)
      SELECT p.project,p.project,(SELECT min(module) FROM modules m WHERE m.project=p.project),'arquivo' FROM projects p;
    UPDATE queue_members SET lead=true;
    ALTER TABLE queue_members ADD CONSTRAINT person_known FOREIGN KEY(person) REFERENCES people;
    CREATE UNIQUE INDEX one_lead ON queue_members(project,responsibility) WHERE lead;
    """)
    op.execute("""
    -- Vínculo ativo de quem está no contexto. A consulta interna só enxerga a própria linha, o que encerra a recursão.
    CREATE FUNCTION lab_member() RETURNS boolean LANGUAGE plpgsql STABLE AS $$
    DECLARE found boolean;
    BEGIN
      IF coalesce(current_setting('lab.anchor',true),'')='1' OR lab_project() IS NULL OR lab_person() IS NULL THEN RETURN false; END IF;
      PERFORM set_config('lab.anchor','1',true);
      SELECT EXISTS(SELECT 1 FROM queue_members q JOIN people u ON u.person=q.person
        WHERE q.project=lab_project() AND q.person=lab_person() AND q.active AND u.status='Ativo') INTO found;
      PERFORM set_config('lab.anchor','',true);
      RETURN found;
    END $$;
    CREATE FUNCTION lab_owner() RETURNS boolean LANGUAGE sql STABLE AS $$
      SELECT EXISTS(SELECT 1 FROM people WHERE person=lab_person() AND owner AND status='Ativo') $$;
    CREATE FUNCTION lab_admin() RETURNS boolean LANGUAGE sql STABLE AS $$
      SELECT EXISTS(SELECT 1 FROM principals a JOIN lab_orgs o ON o.org_id=a.org
        WHERE o.project=lab_project() AND a.person=lab_person() AND 'Administrador'=ANY(a.roles) AND NOT a.blocked) $$;
    CREATE FUNCTION lab_system() RETURNS boolean LANGUAGE sql STABLE AS $$
      SELECT coalesce(lab_person()='@worker' AND lab_project()='@scheduler',false) $$;

    -- Única leitura sem fábrica: identifica quem entra e as fábricas ativas dessa pessoa.
    CREATE FUNCTION lab_login(wanted text) RETURNS TABLE(person text,status text,project text,name text) LANGUAGE plpgsql AS $$
    DECLARE k text; s text;
    BEGIN
      PERFORM set_config('lab.login',lower(wanted),true);
      SELECT u.person,u.status INTO k,s FROM people u
        WHERE lower(u.person)=lower(wanted) OR lower(u.login)=lower(wanted) OR lower(u.email)=lower(wanted)
        ORDER BY (u.person=wanted) DESC LIMIT 1;
      PERFORM set_config('lab.login','',true);
      IF k IS NULL THEN RETURN; END IF;
      PERFORM set_config('lab.known',k,true);
      RETURN QUERY SELECT k,s,q.project,f.name FROM queue_members q JOIN factories f ON f.project=q.project
        WHERE q.person=k AND q.active ORDER BY q.seq;
      IF NOT FOUND THEN RETURN QUERY SELECT k,s,NULL::text,NULL::text; END IF;
      PERFORM set_config('lab.known','',true);
    END $$;

    CREATE FUNCTION keep_key() RETURNS trigger LANGUAGE plpgsql AS $$
    BEGIN
      IF TG_OP='DELETE' THEN RAISE EXCEPTION 'Cadastro preservado: inative em vez de apagar'; END IF;
      IF TG_TABLE_NAME='people' THEN
        IF NEW.person<>OLD.person THEN RAISE EXCEPTION 'Chave imutável'; END IF;
        IF (NEW.owner,NEW.status) IS DISTINCT FROM (OLD.owner,OLD.status) AND NOT lab_owner() THEN RAISE EXCEPTION 'Só o dono altera dono ou situação'; END IF;
        NEW.updated=now();
      ELSIF TG_TABLE_NAME='factories' THEN
        IF (NEW.project,NEW.vault,NEW.creator) IS DISTINCT FROM (OLD.project,OLD.vault,OLD.creator) THEN RAISE EXCEPTION 'Chave imutável'; END IF;
      ELSIF (NEW.project,NEW.person) IS DISTINCT FROM (OLD.project,OLD.person) THEN RAISE EXCEPTION 'Chave imutável';
      END IF;
      RETURN NEW;
    END $$;
    CREATE TRIGGER keep_key BEFORE UPDATE OR DELETE ON people FOR EACH ROW EXECUTE FUNCTION keep_key();
    CREATE TRIGGER keep_key BEFORE UPDATE OR DELETE ON factories FOR EACH ROW EXECUTE FUNCTION keep_key();
    CREATE TRIGGER keep_key BEFORE UPDATE OR DELETE ON queue_members FOR EACH ROW EXECUTE FUNCTION keep_key();

    DROP POLICY own_membership ON queue_members;
    CREATE POLICY member_read ON queue_members FOR SELECT USING(
      (project=lab_project() AND ((active AND person=lab_person() AND current_setting('lab.anchor',true)='1') OR (SELECT lab_member())))
      OR (active AND person=nullif(current_setting('lab.known',true),'')) OR (SELECT lab_system()));
    CREATE POLICY member_add ON queue_members FOR INSERT WITH CHECK(
      project=lab_project() AND (lab_admin() OR (person=lab_person() AND lab_owner())));
    CREATE POLICY member_change ON queue_members FOR UPDATE USING(project=lab_project() AND (SELECT lab_admin()))
      WITH CHECK(project=lab_project());

    ALTER TABLE people ENABLE ROW LEVEL SECURITY;
    ALTER TABLE people FORCE ROW LEVEL SECURITY;
    -- Escrita plana: um IN de expressões volta da cópia com outros parênteses e a restauração acusaria diferença.
    CREATE POLICY people_read ON people FOR SELECT USING(person=lab_person() OR person IN (SELECT q.person FROM queue_members q)
      OR nullif(current_setting('lab.login',true),'')=lower(person) OR nullif(current_setting('lab.login',true),'')=lower(login)
      OR nullif(current_setting('lab.login',true),'')=lower(email));
    CREATE POLICY people_add ON people FOR INSERT WITH CHECK(((SELECT lab_admin()) AND NOT owner) OR (SELECT lab_owner()));
    CREATE POLICY people_change ON people FOR UPDATE USING((SELECT lab_admin()) OR (SELECT lab_owner()));

    ALTER TABLE factories ENABLE ROW LEVEL SECURITY;
    ALTER TABLE factories FORCE ROW LEVEL SECURITY;
    CREATE POLICY factory_read ON factories FOR SELECT USING(project IN (SELECT q.project FROM queue_members q));
    CREATE POLICY factory_add ON factories FOR INSERT WITH CHECK(project=lab_project() AND (SELECT lab_owner()));
    CREATE POLICY factory_change ON factories FOR UPDATE USING(project=lab_project() AND (SELECT lab_admin()));

    CREATE POLICY project_add ON projects FOR INSERT WITH CHECK(project=lab_project() AND (SELECT lab_owner()));
    CREATE POLICY module_add ON modules FOR INSERT WITH CHECK(project=lab_project() AND ((SELECT lab_owner()) OR (SELECT lab_admin())));
    CREATE POLICY org_add ON lab_orgs FOR INSERT WITH CHECK(project=lab_project() AND (SELECT lab_owner()));

    -- Uma função deixa de ser inferida da única linha visível: agora vale a linha de quem está no contexto.
    ALTER POLICY demand_add ON demand_events WITH CHECK(project=lab_project() AND actor=lab_person() AND EXISTS
      (SELECT 1 FROM queue_members WHERE person=lab_person() AND responsibility=event->>'role')
      AND event->>'actor'=actor AND event->>'project'=project);
    ALTER POLICY ops_only ON selection_flags WITH CHECK(project=lab_project() AND actor=lab_person() AND EXISTS
      (SELECT 1 FROM queue_members WHERE person=lab_person() AND responsibility='Operações'));
    -- Quem perde o vínculo perde também a leitura do catálogo.
    ALTER POLICY visible ON members USING(project=lab_project() AND (SELECT lab_member()) AND (person=lab_person() OR (SELECT lab_admin())));
    ALTER POLICY visible ON projects USING(project=lab_project() AND (SELECT lab_member()));
    ALTER POLICY visible ON modules USING(project=lab_project() AND (SELECT lab_member()));
    CREATE POLICY member_role ON members FOR INSERT WITH CHECK(project=lab_project() AND ((SELECT lab_admin()) OR (person=lab_person() AND (SELECT lab_owner()))));
    CREATE POLICY member_role_change ON members FOR UPDATE USING(project=lab_project() AND (SELECT lab_admin()));
    """)
    for t in OLD:op.execute(f'ALTER TABLE {t} FORCE ROW LEVEL SECURITY')


def downgrade():
    raise RuntimeError('Preserve pessoas e vínculos. Volte à imagem anterior com a cópia feita antes da migração.')
