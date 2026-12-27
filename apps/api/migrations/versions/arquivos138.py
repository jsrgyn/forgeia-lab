"""Arquivos produzidos: registro único, conteúdo por impressão, trilha e pedidos de ajuste ou de revisão."""
from alembic import op
revision='0024'
down_revision='0023'


def upgrade():
    op.execute("""
    -- O conteúdo entra uma vez só por fábrica, pela impressão dele. EXTERNAL guarda sem comprimir: um trecho é lido sem abrir o resto.
    CREATE TABLE file_blobs(org uuid NOT NULL REFERENCES lab_orgs(org_id), hash text NOT NULL CHECK(hash ~ '^[0-9a-f]{64}$'), size integer NOT NULL CHECK(size BETWEEN 1 AND 20971520),
      body bytea NOT NULL CHECK(octet_length(body)=size), created timestamptz NOT NULL DEFAULT now(), PRIMARY KEY(org,hash));
    ALTER TABLE file_blobs ALTER COLUMN body SET STORAGE EXTERNAL;

    CREATE TABLE files(org uuid NOT NULL REFERENCES lab_orgs(org_id), id uuid NOT NULL, grupo uuid NOT NULL, versao integer NOT NULL CHECK(versao>0),
      nome text NOT NULL CHECK(length(nome) BETWEEN 1 AND 120), tipo text NOT NULL CHECK(tipo IN ('PDF','Documento','Planilha','Texto','Imagem','Áudio','Vídeo','Outro')),
      formato text NOT NULL CHECK(formato ~ '^[A-Z0-9]{1,8}$'), tamanho integer NOT NULL CHECK(tamanho>0), hash text NOT NULL CHECK(hash ~ '^[0-9a-f]{64}$'),
      demanda text, execucao bigint, agente uuid, node uuid, autor text, origem jsonb NOT NULL, chave text NOT NULL CHECK(length(chave)<=200),
      sensibilidade text NOT NULL DEFAULT 'Interna' CHECK(sensibilidade IN ('Interna','Restrita')), pedido uuid, previa text, legenda text CHECK(length(legenda)<=200000),
      situacao text NOT NULL CHECK(situacao IN ('Aguardando decisão','Em revisão','Ajustes pedidos','Aprovado','Reprovado','Substituído')), criado timestamptz NOT NULL DEFAULT now(), mudou timestamptz NOT NULL DEFAULT now(),
      PRIMARY KEY(org,id), UNIQUE(org,grupo,versao), UNIQUE(org,chave));
    CREATE INDEX files_recent ON files(org,criado DESC,id);
    CREATE INDEX files_demand ON files(org,demanda) WHERE demanda IS NOT NULL;

    CREATE TABLE file_requests(org uuid NOT NULL REFERENCES lab_orgs(org_id), id uuid NOT NULL, arquivo uuid NOT NULL, tipo text NOT NULL CHECK(tipo IN ('Ajuste','Revisão')),
      autor text NOT NULL REFERENCES people(person), pessoa text REFERENCES people(person), agente uuid, node uuid, demanda text, texto text NOT NULL CHECK(length(texto) BETWEEN 3 AND 1000), ponto text NOT NULL DEFAULT '' CHECK(length(ponto)<=120),
      situacao text NOT NULL CHECK(situacao IN ('Aberto','Com dúvida','Concluído','Cancelado')), pergunta text NOT NULL DEFAULT '', entrega uuid, criado timestamptz NOT NULL DEFAULT now(), mudou timestamptz NOT NULL DEFAULT now(),
      PRIMARY KEY(org,id), FOREIGN KEY(org,arquivo) REFERENCES files(org,id), CHECK(pessoa IS NOT NULL OR agente IS NOT NULL));
    CREATE INDEX file_requests_open ON file_requests(org,criado) WHERE situacao IN ('Aberto','Com dúvida');
    CREATE INDEX file_requests_file ON file_requests(org,arquivo);

    CREATE TABLE file_events(org uuid NOT NULL REFERENCES lab_orgs(org_id), id bigint GENERATED ALWAYS AS IDENTITY, arquivo uuid NOT NULL, pessoa text, ato text NOT NULL CHECK(length(ato)<=40),
      versao integer NOT NULL, hash text NOT NULL, info jsonb NOT NULL DEFAULT '{}', criado timestamptz NOT NULL DEFAULT now(), PRIMARY KEY(org,id), FOREIGN KEY(org,arquivo) REFERENCES files(org,id));
    CREATE INDEX file_events_file ON file_events(org,arquivo,id DESC);

    -- O que identifica a versão não muda depois de registrado: a decisão vale para aquele conteúdo.
    CREATE FUNCTION keep_file() RETURNS trigger LANGUAGE plpgsql AS $$
    BEGIN
      IF TG_OP='DELETE' THEN RAISE EXCEPTION 'O arquivo registrado não é apagado'; END IF;
      IF (NEW.org,NEW.id,NEW.grupo,NEW.versao,NEW.tipo,NEW.formato,NEW.tamanho,NEW.hash,NEW.demanda,NEW.execucao,NEW.agente,NEW.autor,NEW.origem,NEW.chave,NEW.pedido,NEW.criado)
        IS DISTINCT FROM (OLD.org,OLD.id,OLD.grupo,OLD.versao,OLD.tipo,OLD.formato,OLD.tamanho,OLD.hash,OLD.demanda,OLD.execucao,OLD.agente,OLD.autor,OLD.origem,OLD.chave,OLD.pedido,OLD.criado)
        THEN RAISE EXCEPTION 'A versão registrada não muda'; END IF;
      RETURN NEW;
    END $$;
    CREATE TRIGGER keep_file BEFORE UPDATE OR DELETE ON files FOR EACH ROW EXECUTE FUNCTION keep_file();
    CREATE TRIGGER fixed BEFORE UPDATE OR DELETE ON file_blobs FOR EACH ROW EXECUTE FUNCTION immutable_event();
    CREATE TRIGGER fixed BEFORE UPDATE OR DELETE ON file_events FOR EACH ROW EXECUTE FUNCTION immutable_event();
    CREATE TRIGGER fixed BEFORE DELETE ON file_requests FOR EACH ROW EXECUTE FUNCTION immutable_event();
    """)
    for t in ('file_blobs','files','file_requests','file_events'):
        op.execute(f"""ALTER TABLE {t} ENABLE ROW LEVEL SECURITY; ALTER TABLE {t} FORCE ROW LEVEL SECURITY;
        CREATE POLICY current_org ON {t} USING(org IN (SELECT org_id FROM lab_orgs));""")
    # Quem tem alcance limitado vê o que é do seu setor ou agente, o que enviou e o que lhe pediram.
    op.execute("""
    CREATE POLICY reach ON file_requests AS RESTRICTIVE FOR SELECT USING((SELECT lab_open()) OR node::text=ANY((SELECT lab_nodes())::text[]) OR agente::text=ANY((SELECT lab_agents())::text[]) OR lab_person() IN (pessoa,autor));
    CREATE POLICY reach ON files AS RESTRICTIVE FOR SELECT USING((SELECT lab_open()) OR node::text=ANY((SELECT lab_nodes())::text[]) OR agente::text=ANY((SELECT lab_agents())::text[]) OR autor=lab_person()
      OR id IN (SELECT arquivo FROM file_requests WHERE pessoa=lab_person() AND situacao<>'Cancelado'));
    CREATE POLICY reach ON file_events AS RESTRICTIVE FOR SELECT USING((SELECT lab_open()) OR arquivo IN (SELECT id FROM files));
    """)


def downgrade():
    raise RuntimeError('Preserve os arquivos. Volte à imagem anterior com a cópia feita antes da migração.')
