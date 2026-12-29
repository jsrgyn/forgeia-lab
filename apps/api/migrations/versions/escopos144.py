"""Configuração por escopo, setor de origem de cada item e compartilhamento entre setores, aplicados pelo banco quando quem lê é um agente."""
from alembic import op
revision='0028'
down_revision='0027'


def upgrade():
    op.execute("""
    -- Valor de um parâmetro em um nível. O que vale na instância usa a organização zero e só o administrador grava.
    CREATE TABLE scope_settings(org uuid NOT NULL, level text NOT NULL CHECK(level IN ('Instância','Fábrica','Lugar','Orquestrador','Agente','Tarefa')),
      target text NOT NULL CHECK(length(target)<=80), param text NOT NULL CHECK(param ~ '^[a-z_]{2,40}$'), value jsonb NOT NULL, fixed boolean NOT NULL DEFAULT false,
      changed_by text NOT NULL REFERENCES people(person), changed timestamptz NOT NULL DEFAULT now(), PRIMARY KEY(org,level,target,param),
      CHECK((level='Instância')=(org='00000000-0000-0000-0000-000000000000')), CHECK((level IN ('Instância','Fábrica'))=(target='')));
    -- Setor de onde o item vem. Sem linha, ele é da fábrica inteira.
    CREATE TABLE item_homes(org uuid NOT NULL REFERENCES lab_orgs(org_id), kind text NOT NULL CHECK(kind IN ('memoria','base','conexao')), item text NOT NULL CHECK(length(item)<=80),
      node uuid NOT NULL, changed_by text NOT NULL REFERENCES people(person), changed timestamptz NOT NULL DEFAULT now(), PRIMARY KEY(org,kind,item), FOREIGN KEY(org,node) REFERENCES nodes(org,id));
    CREATE TABLE sector_shares(org uuid NOT NULL REFERENCES lab_orgs(org_id), id uuid NOT NULL, kind text NOT NULL CHECK(kind IN ('memoria','base','conexao','entrega')),
      item text NOT NULL CHECK(length(item)<=80), from_node uuid NOT NULL, to_node uuid NOT NULL, reason text NOT NULL CHECK(length(trim(reason)) BETWEEN 5 AND 300), until timestamptz NOT NULL,
      state text NOT NULL CHECK(state IN ('Aguardando','Ativo','Recusado','Encerrado')), asked_by text NOT NULL REFERENCES people(person), asked timestamptz NOT NULL DEFAULT now(),
      decided_by text REFERENCES people(person), decided timestamptz, note text NOT NULL DEFAULT '' CHECK(length(note)<=300), ended_by text REFERENCES people(person), ended timestamptz,
      PRIMARY KEY(org,id), FOREIGN KEY(org,from_node) REFERENCES nodes(org,id), FOREIGN KEY(org,to_node) REFERENCES nodes(org,id),
      CHECK(from_node<>to_node), CHECK(decided_by IS NULL OR decided_by<>asked_by), CHECK(state<>'Ativo' OR decided_by IS NOT NULL));
    CREATE INDEX sector_shares_item ON sector_shares(org,kind,item) WHERE state='Ativo';
    CREATE UNIQUE INDEX sector_shares_open ON sector_shares(org,kind,item,to_node) WHERE state IN ('Aguardando','Ativo');
    CREATE FUNCTION keep_share() RETURNS trigger LANGUAGE plpgsql AS $$
    BEGIN
      IF TG_OP='DELETE' THEN RAISE EXCEPTION 'O compartilhamento é encerrado, nunca apagado'; END IF;
      IF (NEW.org,NEW.id,NEW.kind,NEW.item,NEW.from_node,NEW.to_node,NEW.reason,NEW.until,NEW.asked_by,NEW.asked) IS DISTINCT FROM (OLD.org,OLD.id,OLD.kind,OLD.item,OLD.from_node,OLD.to_node,OLD.reason,OLD.until,OLD.asked_by,OLD.asked)
        THEN RAISE EXCEPTION 'O pedido registrado não muda'; END IF;
      IF OLD.state IN ('Recusado','Encerrado') OR (OLD.state='Ativo' AND NEW.state<>'Encerrado') THEN RAISE EXCEPTION 'Situação final'; END IF;
      RETURN NEW;
    END $$;
    CREATE TRIGGER keep_share BEFORE UPDATE OR DELETE ON sector_shares FOR EACH ROW EXECUTE FUNCTION keep_share();

    -- Quem lê é um agente: a transação leva os lugares dele e os lugares de outros setores.
    CREATE FUNCTION lab_sector_open() RETURNS boolean LANGUAGE sql STABLE AS $$ SELECT coalesce(current_setting('lab.sector',true),'')<>'1' $$;
    CREATE FUNCTION lab_sector_nodes() RETURNS text[] LANGUAGE sql STABLE AS $$ SELECT string_to_array(coalesce(current_setting('lab.sector_nodes',true),''),',') $$;
    CREATE FUNCTION lab_sector_hidden() RETURNS text[] LANGUAGE sql STABLE AS $$ SELECT string_to_array(coalesce(current_setting('lab.sector_hidden',true),''),',') $$;
    CREATE FUNCTION lab_shared(k text,i text) RETURNS boolean LANGUAGE sql STABLE AS $$
      SELECT EXISTS(SELECT 1 FROM sector_shares s WHERE s.kind=k AND s.item=i AND s.state='Ativo' AND s.until>now() AND s.to_node::text=ANY(lab_sector_nodes())) $$;
    CREATE FUNCTION lab_seen(k text,i text) RETURNS boolean LANGUAGE sql STABLE AS $$
      SELECT NOT EXISTS(SELECT 1 FROM item_homes h WHERE h.kind=k AND h.item=i AND h.node::text=ANY(lab_sector_hidden())) OR lab_shared(k,i) $$;
    """)
    for t in ('scope_settings','item_homes','sector_shares'):op.execute(f'ALTER TABLE {t} ENABLE ROW LEVEL SECURITY; ALTER TABLE {t} FORCE ROW LEVEL SECURITY;')
    op.execute("""
    CREATE POLICY setting_read ON scope_settings FOR SELECT USING(org IN (SELECT org_id FROM lab_orgs) OR (level='Instância' AND lab_person() IS NOT NULL));
    CREATE POLICY setting_add ON scope_settings FOR INSERT WITH CHECK(changed_by=lab_person() AND (org IN (SELECT org_id FROM lab_orgs) OR (level='Instância' AND (SELECT lab_instance()))));
    CREATE POLICY setting_change ON scope_settings FOR UPDATE USING(org IN (SELECT org_id FROM lab_orgs) OR (level='Instância' AND (SELECT lab_instance()))) WITH CHECK(changed_by=lab_person() AND (org IN (SELECT org_id FROM lab_orgs) OR (level='Instância' AND (SELECT lab_instance()))));
    CREATE POLICY setting_clear ON scope_settings FOR DELETE USING(org IN (SELECT org_id FROM lab_orgs) OR (level='Instância' AND (SELECT lab_instance())));
    -- Quem cuida de um pedaço lê e grava só nele. O valor herdado de cima chega pela conta do serviço, com a origem.
    CREATE POLICY reach ON scope_settings AS RESTRICTIVE USING((SELECT lab_open()) OR (level='Lugar' AND target=ANY((SELECT lab_nodes())::text[]))
      OR (level IN ('Agente','Orquestrador') AND target=ANY((SELECT lab_agents())::text[])) OR (level='Tarefa' AND target IN (SELECT code FROM assignments)));
    CREATE POLICY current_org ON item_homes USING(org IN (SELECT org_id FROM lab_orgs));
    CREATE POLICY current_org ON sector_shares USING(org IN (SELECT org_id FROM lab_orgs));
    -- Ninguém pede, decide nem encerra em nome de outra pessoa, e todo pedido nasce à espera.
    CREATE POLICY asking ON sector_shares AS RESTRICTIVE FOR INSERT WITH CHECK(asked_by=lab_person() AND state='Aguardando' AND decided_by IS NULL AND ended_by IS NULL);
    CREATE POLICY deciding ON sector_shares AS RESTRICTIVE FOR UPDATE USING(true) WITH CHECK((state NOT IN ('Ativo','Recusado') OR decided_by=lab_person()) AND (state<>'Encerrado' OR ended_by=lab_person()));
    CREATE POLICY reach ON sector_shares AS RESTRICTIVE FOR SELECT USING((SELECT lab_open()) OR NOT (SELECT lab_sector_open()) OR from_node::text=ANY((SELECT lab_nodes())::text[]) OR to_node::text=ANY((SELECT lab_nodes())::text[]) OR lab_person() IN (asked_by,decided_by));

    -- Setor de origem: estreita o que o agente lê em memória, base, conexão e entrega. Pessoas continuam com o alcance do perfil.
    CREATE POLICY sector ON rag81 AS RESTRICTIVE FOR SELECT USING((SELECT lab_sector_open()) OR lab_seen('base',alias));
    CREATE POLICY sector ON conteudo107 AS RESTRICTIVE FOR SELECT USING((SELECT lab_sector_open()) OR CASE kind WHEN 'memoria' THEN lab_seen('memoria',id) WHEN 'indice' THEN lab_seen('memoria',ref) ELSE true END);
    CREATE POLICY sector ON admin_log AS RESTRICTIVE FOR SELECT USING((SELECT lab_sector_open()) OR CASE WHEN area='Memória e provas' AND tipo='memoria' THEN lab_seen('memoria',registro)
      WHEN area='IA · Conexões' THEN lab_seen('conexao',info->'item'->>'id') ELSE true END);
    CREATE POLICY sector ON files AS RESTRICTIVE FOR SELECT USING((SELECT lab_sector_open()) OR node IS NULL OR node::text<>ALL((SELECT lab_sector_hidden())::text[]) OR lab_shared('entrega',grupo::text));
    -- O pedido tem lugar próprio. Procurar o do arquivo aqui daria volta: a política de `files` já lê os pedidos.
    CREATE POLICY sector ON file_requests AS RESTRICTIVE FOR SELECT USING((SELECT lab_sector_open()) OR node IS NULL OR node::text<>ALL((SELECT lab_sector_hidden())::text[]));
    CREATE POLICY sector ON file_events AS RESTRICTIVE FOR SELECT USING((SELECT lab_sector_open()) OR arquivo IN (SELECT id FROM files));
    CREATE POLICY sector ON file_blobs AS RESTRICTIVE FOR SELECT USING((SELECT lab_sector_open()) OR hash IN (SELECT hash FROM files));

    -- Quem cuida de um setor passa a ver o consumo dos agentes dele e os preços que o explicam.
    DROP POLICY reach ON admin_log;
    CREATE POLICY reach ON admin_log AS RESTRICTIVE FOR SELECT USING((SELECT lab_open()) OR actor=lab_person() OR area=ANY((SELECT lab_areas())::text[])
      OR (area='Pessoas e agentes' AND info->'item'->>'id'=ANY((SELECT lab_agents())::text[]))
      OR (area='Estrutura' AND (info->'result'->>'id'=ANY((SELECT lab_nodes())::text[]) OR info->'values'->>'id'=ANY((SELECT lab_nodes())::text[])))
      OR (area='Coordenação' AND info->'item'->>'code' IN (SELECT code FROM assignments))
      OR (area='Observabilidade de IA' AND info->'refs'->>'agente'=ANY((SELECT lab_agents())::text[]))
      OR (area='Custos e orçamento' AND (tipo='preco' OR info->'scope'->>'Agente'=ANY((SELECT lab_agents())::text[]))));
    """)


def downgrade():
    raise RuntimeError('Preserve a configuração e os compartilhamentos. Volte à imagem anterior com a cópia feita antes da migração.')
