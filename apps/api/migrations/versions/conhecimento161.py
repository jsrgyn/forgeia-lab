"""Busca por significado no próprio banco e memória com alcance de agente, orquestrador e equipe. A regra de quem lê é a mesma da base e da memória de onde o vetor ou o texto vieram."""
from alembic import op
revision='0033'
down_revision='0032'


def upgrade():
    op.execute("""
    CREATE EXTENSION IF NOT EXISTS vector;
    -- Um vetor por trecho. `indice` é o modelo que o gerou: trocar de modelo monta outro ao lado, sem tocar no que está em uso.
    CREATE TABLE knowledge_vectors(org uuid NOT NULL REFERENCES lab_orgs(org_id), project text NOT NULL, env text NOT NULL, base text NOT NULL, indice text NOT NULL CHECK(length(indice)<=80),
      titulo text NOT NULL, parte int NOT NULL CHECK(parte BETWEEN 0 AND 127), hash text NOT NULL, vetor vector NOT NULL CHECK(vector_dims(vetor) BETWEEN 1 AND 8192), created timestamptz NOT NULL DEFAULT clock_timestamp(),
      PRIMARY KEY(org,project,env,base,indice,titulo,parte), FOREIGN KEY(org,project,env,base) REFERENCES rag81(org,project,env,alias) ON DELETE CASCADE);
    -- Memória mais estreita que o setor. Sem linha, vale o setor de origem ou a fábrica inteira.
    CREATE TABLE memory_reach(org uuid NOT NULL REFERENCES lab_orgs(org_id), item text NOT NULL CHECK(length(item)<=80), nivel text NOT NULL CHECK(nivel IN ('Equipe','Orquestrador','Agente')),
      alvo text NOT NULL CHECK(length(alvo) BETWEEN 1 AND 80), changed_by text NOT NULL REFERENCES people(person), changed timestamptz NOT NULL DEFAULT now(), PRIMARY KEY(org,item));
    CREATE FUNCTION keep_reach() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'O alcance da memória não muda. Proponha outra'; END $$;
    CREATE TRIGGER keep_reach BEFORE UPDATE OR DELETE ON memory_reach FOR EACH ROW EXECUTE FUNCTION keep_reach();
    ALTER TABLE knowledge_vectors ENABLE ROW LEVEL SECURITY; ALTER TABLE knowledge_vectors FORCE ROW LEVEL SECURITY;
    ALTER TABLE memory_reach ENABLE ROW LEVEL SECURITY; ALTER TABLE memory_reach FORCE ROW LEVEL SECURITY;
    CREATE POLICY current_org ON knowledge_vectors USING(org IN (SELECT org_id FROM lab_orgs) AND project=current_setting('lab.project',true));
    CREATE POLICY sector ON knowledge_vectors AS RESTRICTIVE FOR SELECT USING((SELECT lab_sector_open()) OR lab_seen('base',base));
    CREATE POLICY current_org ON memory_reach USING(org IN (SELECT org_id FROM lab_orgs)) WITH CHECK(org IN (SELECT org_id FROM lab_orgs) AND changed_by=lab_person());

    -- Quem o agente é na cadeia: ele mesmo, quem o orquestra e os lugares dele.
    CREATE FUNCTION lab_reader() RETURNS text[] LANGUAGE sql STABLE AS $$ SELECT string_to_array(coalesce(current_setting('lab.sector_reader',true),''),',') $$;
    -- O compartilhamento abre o setor. Não abre a memória que é só de um agente, de um orquestrador ou de uma equipe.
    CREATE OR REPLACE FUNCTION lab_seen(k text,i text) RETURNS boolean LANGUAGE sql STABLE AS $$
      SELECT (NOT EXISTS(SELECT 1 FROM item_homes h WHERE h.kind=k AND h.item=i AND h.node::text=ANY(lab_sector_hidden())) OR lab_shared(k,i))
        AND (k<>'memoria' OR NOT EXISTS(SELECT 1 FROM memory_reach r WHERE r.item=i AND r.nivel||':'||r.alvo<>ALL(lab_reader()))) $$;
    -- Pessoa com alcance limitado vê a memória da fábrica, a do setor dela e a que propôs ou confere.
    CREATE FUNCTION lab_memory(i text,gente jsonb) RETURNS boolean LANGUAGE sql STABLE AS $$
      SELECT coalesce(gente ? lab_person(),false) OR NOT EXISTS(SELECT 1 FROM item_homes h WHERE h.kind='memoria' AND h.item=i AND h.node::text<>ALL(lab_nodes()))
        OR EXISTS(SELECT 1 FROM sector_shares s WHERE s.kind='memoria' AND s.item=i AND s.state='Ativo' AND s.until>now() AND s.to_node::text=ANY(lab_nodes())) $$;
    CREATE POLICY person ON conteudo107 AS RESTRICTIVE FOR SELECT USING((SELECT lab_open()) OR CASE kind WHEN 'memoria' THEN lab_memory(id,body->'gente') WHEN 'indice' THEN lab_memory(ref,body->'gente') ELSE true END);
    CREATE POLICY person ON admin_log AS RESTRICTIVE FOR SELECT USING((SELECT lab_open()) OR CASE WHEN area='Memória e provas' AND tipo='memoria' THEN lab_memory(registro,jsonb_build_array(info->>'holder',info->>'reviewer',info->>'author')) ELSE true END);
    """)


def downgrade():
    raise RuntimeError('Preserve os vetores e o alcance das memórias. Volte à imagem anterior com a cópia feita antes da migração.')
