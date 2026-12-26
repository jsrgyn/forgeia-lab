"""Ficha da fábrica, dos lugares e afastamentos com substituto. O responsável passa a ser sempre a chave do usuário."""
from alembic import op
revision='0022'
down_revision='0021'


def upgrade():
    op.execute("""
    ALTER TABLE factories NO FORCE ROW LEVEL SECURITY; ALTER TABLE nodes NO FORCE ROW LEVEL SECURITY; ALTER TABLE people NO FORCE ROW LEVEL SECURITY;
    ALTER TABLE queue_members NO FORCE ROW LEVEL SECURITY; ALTER TABLE lab_orgs NO FORCE ROW LEVEL SECURITY;
    ALTER TABLE factories ADD COLUMN about text NOT NULL DEFAULT '' CHECK(length(about)<=500), ADD COLUMN line text NOT NULL DEFAULT '' CHECK(length(line)<=80),
      ADD COLUMN zone text NOT NULL DEFAULT 'America/Sao_Paulo' CHECK(length(zone) BETWEEN 3 AND 60), ADD COLUMN manager text REFERENCES people(person), ADD COLUMN active boolean NOT NULL DEFAULT true;
    UPDATE factories f SET manager=coalesce(f.creator,(SELECT q.person FROM queue_members q WHERE q.project=f.project AND q.active ORDER BY q.seq LIMIT 1));

    ALTER TABLE nodes ADD COLUMN about text NOT NULL DEFAULT '' CHECK(length(about)<=500), ADD COLUMN place text NOT NULL DEFAULT '' CHECK(length(place)<=150),
      ADD COLUMN substitute text REFERENCES people(person), ADD COLUMN hours jsonb, ADD COLUMN orchestrator text;
    -- Nome gravado antes do cadastro de usuários vira a chave da pessoa. Só quando há uma única pessoa da fábrica com aquele nome.
    UPDATE nodes n SET owner_name=x.person FROM (SELECT o.org_id,lower(u.name) nome,min(u.person) person FROM lab_orgs o JOIN queue_members q ON q.project=o.project JOIN people u ON u.person=q.person
        GROUP BY o.org_id,lower(u.name) HAVING count(*)=1) x
      WHERE x.org_id=n.org AND x.nome=lower(n.owner_name) AND NOT EXISTS(SELECT 1 FROM people p WHERE p.person=n.owner_name);

    -- Férias ou afastamento: o que passou ao substituto fica anotado para voltar no fim.
    CREATE TABLE absences(org uuid NOT NULL REFERENCES lab_orgs(org_id), id uuid NOT NULL DEFAULT gen_random_uuid(), person text NOT NULL REFERENCES people(person), substitute text NOT NULL REFERENCES people(person),
      since date NOT NULL, until date NOT NULL, reason text NOT NULL CHECK(length(reason) BETWEEN 1 AND 300), state text NOT NULL DEFAULT 'Programado' CHECK(state IN ('Programado','Em curso','Encerrado','Cancelado')),
      items jsonb NOT NULL DEFAULT '[]', created_by text NOT NULL, created timestamptz NOT NULL DEFAULT now(), started timestamptz, ended timestamptz,
      PRIMARY KEY(org,id), CHECK(until>=since), CHECK(person<>substitute));
    CREATE INDEX absences_open ON absences(org,state) WHERE state IN ('Programado','Em curso');
    ALTER TABLE absences ENABLE ROW LEVEL SECURITY; ALTER TABLE absences FORCE ROW LEVEL SECURITY;
    CREATE POLICY current_org ON absences USING(org IN (SELECT org_id FROM lab_orgs));

    ALTER TABLE factories FORCE ROW LEVEL SECURITY; ALTER TABLE nodes FORCE ROW LEVEL SECURITY; ALTER TABLE people FORCE ROW LEVEL SECURITY;
    ALTER TABLE queue_members FORCE ROW LEVEL SECURITY; ALTER TABLE lab_orgs FORCE ROW LEVEL SECURITY;
    """)


def downgrade():
    raise RuntimeError('Preserve a ficha dos lugares e os afastamentos. Volte à imagem anterior com a cópia feita antes da migração.')
