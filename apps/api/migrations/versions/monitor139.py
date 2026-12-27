"""Fatos dos agentes: o que cada um recebeu, leu, buscou, produziu, perguntou, passou e entregou. Uma linha por fato, em ordem, sem o conteúdo do trabalho.
O que muda na fila é captado no banco, na mesma transação. As fases de dentro da execução são ditas pelo executor e pelo orquestrador."""
from alembic import op
revision='0025'
down_revision='0024'
READ=('jobs','event_outbox','demand_events','agent_nodes','assignments','lab_orgs','live_clock')


def upgrade():
    op.execute("""
    CREATE TABLE agent_facts(org uuid NOT NULL REFERENCES lab_orgs(org_id), n bigint NOT NULL, utc timestamptz NOT NULL DEFAULT clock_timestamp(),
      agente text NOT NULL CHECK(length(agente)<=80), node uuid, versao integer, tipo text NOT NULL CHECK(tipo IN ('Execução','Tarefa de plano','Delegação','Ajuste de arquivo','Conversa')),
      atividade text NOT NULL CHECK(length(atividade)<=160), demanda text, execucao bigint, tentativa integer, fato text NOT NULL CHECK(length(fato)<=40),
      fase text CHECK(fase IN ('Recebendo','Lendo','Pesquisando','Pensando','Trabalhando','Conversando','Passando','Com dúvida','Aguardando aprovação','Revisando','Pausado','Bloqueado','Falha','Concluindo','Ocioso')),
      marca text NOT NULL DEFAULT 'fato' CHECK(marca IN ('início','fim','fato')), nivel text NOT NULL DEFAULT 'Informação' CHECK(nivel IN ('Informação','Aviso','Erro')),
      de text, para text, texto text NOT NULL DEFAULT '' CHECK(length(texto)<=300), info jsonb NOT NULL DEFAULT '{}', PRIMARY KEY(org,n));
    CREATE INDEX agent_facts_agent ON agent_facts(org,agente,n DESC);
    CREATE INDEX agent_facts_time ON agent_facts(org,utc);
    CREATE INDEX agent_facts_activity ON agent_facts(org,atividade,n);
    CREATE TRIGGER fixed BEFORE UPDATE OR DELETE ON agent_facts FOR EACH ROW EXECUTE FUNCTION immutable_event();
    ALTER TABLE agent_facts ENABLE ROW LEVEL SECURITY; ALTER TABLE agent_facts FORCE ROW LEVEL SECURITY;
    CREATE POLICY current_org ON agent_facts USING(org IN (SELECT org_id FROM lab_orgs));
    CREATE POLICY reach ON agent_facts AS RESTRICTIVE FOR SELECT USING((SELECT lab_open()) OR node::text=ANY((SELECT lab_nodes())::text[]) OR agente=ANY((SELECT lab_agents())::text[]));

    -- Um contador só, na linha que o diário já trava: a ordem dos fatos é a da gravação e não há espera cruzada.
    ALTER TABLE live_clock ADD COLUMN f bigint NOT NULL DEFAULT 0;
    ALTER TABLE activity_notices DROP CONSTRAINT activity_notices_kind_check;
    ALTER TABLE activity_notices ADD CONSTRAINT activity_notices_kind_check CHECK(kind IN ('Decisão','Prazo','Resposta de agente','Alerta de agente'));

    -- Segredo aparente sai antes de gravar: não aparece na tela, na busca nem na exportação.
    CREATE FUNCTION lab_mask(t text) RETURNS text LANGUAGE plpgsql IMMUTABLE AS $$
    BEGIN
      t=regexp_replace(left(coalesce(t,''),4000),'[\\x01-\\x1f\\x7f]+',' ','g');
      t=regexp_replace(t,'-----BEGIN.*','[oculto]','g');
      t=regexp_replace(t,'\\m(senha|password|passwd|token|secret|segredo|api[_-]?key|chave)\\M("?\\s*[=:]\\s*)("[^"]*"|\\S+)','\\1\\2[oculto]','gi');
      t=regexp_replace(t,'\\mbearer\\s+[A-Za-z0-9._~+/=-]+','Bearer [oculto]','gi');
      t=regexp_replace(t,'\\m((sk|pk|rk|ghp|gho|xox[abp])[_-][A-Za-z0-9_-]{8,}|AKIA[A-Z0-9]{12,}|eyJ[A-Za-z0-9_-]{10,}\\.[A-Za-z0-9._-]+)','[oculto]','g');
      t=regexp_replace(t,'(\\w+://)[^\\s:@/]+:[^\\s@/]+@','\\1[oculto]@','g');
      t=regexp_replace(t,'\\m[\\w.+-]+@[\\w-]+(\\.[\\w-]+)+','[e-mail]','g');
      RETURN regexp_replace(t,'\\m\\d{3}\\.?\\d{3}\\.?\\d{3}-?\\d{2}\\M','[documento]','g');
    END $$;

    CREATE FUNCTION agent_fact(o uuid,a text,tipo_ text,ativ text,fato_ text,fase_ text,marca_ text DEFAULT 'fato',nivel_ text DEFAULT 'Informação',de_ text DEFAULT NULL,para_ text DEFAULT NULL,texto_ text DEFAULT '',
      demanda_ text DEFAULT NULL,execucao_ bigint DEFAULT NULL,tentativa_ int DEFAULT NULL,versao_ int DEFAULT NULL,info_ jsonb DEFAULT '{}') RETURNS bigint LANGUAGE plpgsql AS $$
    DECLARE k bigint; lugar uuid;
    BEGIN
      IF a IS NULL OR a='' THEN RETURN NULL; END IF;
      SELECT node INTO lugar FROM agent_nodes WHERE org=o AND agent=a;
      IF lugar IS NULL AND demanda_ IS NOT NULL THEN SELECT node INTO lugar FROM assignments WHERE org=o AND code=demanda_; END IF;
      INSERT INTO live_clock(project,n,f) SELECT project,0,1 FROM lab_orgs WHERE org_id=o ON CONFLICT(project) DO UPDATE SET f=live_clock.f+1 RETURNING f INTO k;
      INSERT INTO agent_facts(org,n,agente,node,versao,tipo,atividade,demanda,execucao,tentativa,fato,fase,marca,nivel,de,para,texto,info)
        VALUES(o,k,a,lugar,versao_,tipo_,ativ,demanda_,execucao_,tentativa_,fato_,fase_,marca_,nivel_,de_,para_,left(lab_mask(texto_),300),info_);
      RETURN k;
    END $$;

    -- Quem está com o trabalho: a última atribuição da trilha.
    CREATE FUNCTION job_agent(audit jsonb) RETURNS jsonb LANGUAGE sql IMMUTABLE AS $$
      SELECT x FROM jsonb_array_elements(audit) WITH ORDINALITY t(x,k) WHERE x ? 'agent' ORDER BY k DESC LIMIT 1 $$;

    CREATE FUNCTION job_fact() RETURNS trigger LANGUAGE plpgsql AS $$
    DECLARE o uuid; w jsonb; a text; antes text; ultimo jsonb; ativ text='execucao-'||NEW.id; v int; erro text; quem text;
    BEGIN
      w=job_agent(NEW.audit); a=w->>'agent';
      IF a IS NULL THEN RETURN NEW; END IF;
      SELECT org_id INTO o FROM lab_orgs WHERE project=NEW.project;
      v=coalesce((w->>'version')::int,1); ultimo=NEW.audit->-1; erro=ultimo->>'erro'; quem=ultimo->>'ator';
      IF TG_OP='INSERT' THEN
        PERFORM agent_fact(o,a,'Execução',ativ,'atribuída','Recebendo','fato','Informação',NEW.requested_by,a,'Recebeu '||NEW.code||' como '||NEW.specialty,NEW.code,NEW.id,NEW.attempts,v);
        RETURN NEW;
      END IF;
      antes=job_agent(OLD.audit)->>'agent';
      IF antes IS DISTINCT FROM a THEN
        IF antes IS NOT NULL THEN PERFORM agent_fact(o,antes,'Execução',ativ,'transferida','Passando','fato','Informação',antes,a,'Passou '||NEW.code||' para outro agente',NEW.code,NEW.id,NEW.attempts); END IF;
        PERFORM agent_fact(o,a,'Execução',ativ,'atribuída','Recebendo','fato','Informação',coalesce(antes,NEW.requested_by),a,'Recebeu '||NEW.code||' como '||NEW.specialty,NEW.code,NEW.id,NEW.attempts,v);
      END IF;
      IF NEW.state=OLD.state THEN RETURN NEW; END IF;
      IF NEW.state='executando' THEN
        PERFORM agent_fact(o,a,'Execução',ativ,'iniciada','Lendo','início','Informação',NULL,NULL,'Abriu a entrada',NEW.code,NEW.id,NEW.attempts,v,jsonb_build_object('entrada',md5((NEW.payload->'entrada')::text)));
      ELSIF NEW.state='concluído' THEN
        PERFORM agent_fact(o,a,'Execução',ativ,'entregue','Passando','fato','Informação',a,NEW.payload->>'responsavel','Entregou o resultado',NEW.code,NEW.id,NEW.attempts,v,
          jsonb_build_object('entrada',md5((NEW.payload->'entrada')::text),'resultado',md5(((NEW.result->'saida')-'recuperacao'-'fontes'-'agente'-'metricas')::text),'ms',NEW.result->'duracao_ms'));
        PERFORM agent_fact(o,a,'Execução',ativ,'aguarda decisão','Aguardando aprovação','início','Informação',a,NEW.payload->>'responsavel','Espera uma pessoa conferir',NEW.code,NEW.id,NEW.attempts,v);
      ELSIF NEW.state='aguardando' THEN
        IF ultimo->'saida' ? 'pergunta' THEN PERFORM agent_fact(o,a,'Execução',ativ,'pergunta','Com dúvida','início','Aviso',a,NEW.payload->>'responsavel','Fez uma pergunta',NEW.code,NEW.id,NEW.attempts,v);
        ELSE PERFORM agent_fact(o,a,'Execução',ativ,'bloqueada','Bloqueado','início','Aviso',NULL,NULL,coalesce(erro,ultimo->>'motivo','Espera uma condição para continuar'),NEW.code,NEW.id,NEW.attempts,v); END IF;
      ELSIF NEW.state='falhas' THEN
        PERFORM agent_fact(o,a,'Execução',ativ,'esgotada','Falha','fato','Erro',NULL,NULL,coalesce(erro,'Tentativas esgotadas'),NEW.code,NEW.id,NEW.attempts,v);
      ELSIF NEW.state='fila' AND OLD.state='executando' AND erro IS NOT NULL THEN
        PERFORM agent_fact(o,a,'Execução',ativ,'falhou','Falha','fato','Erro',NULL,NULL,erro,NEW.code,NEW.id,NEW.attempts,v);
      ELSIF NEW.state='fila' THEN
        PERFORM agent_fact(o,a,'Execução',ativ,'retomada','Recebendo','fato','Informação',quem,a,'Voltou para a fila',NEW.code,NEW.id,NEW.attempts,v);
      ELSIF NEW.state='pausado' THEN
        PERFORM agent_fact(o,a,'Execução',ativ,CASE WHEN erro IS NULL AND NOT ultimo ? 'parada' THEN 'pausada' ELSE 'bloqueada' END,CASE WHEN erro IS NULL AND NOT ultimo ? 'parada' THEN 'Pausado' ELSE 'Bloqueado' END,'início','Aviso',quem,NULL,
          CASE WHEN ultimo ? 'parada' THEN 'Retida por uma parada de emergência' ELSE coalesce(erro,ultimo->>'motivo','Pausada por uma pessoa') END,NEW.code,NEW.id,NEW.attempts,v);
      ELSIF NEW.state='respondido' THEN
        PERFORM agent_fact(o,a,'Execução',ativ,'respondida','Ocioso','fato','Informação',quem,a,'A dúvida foi respondida em outra versão da demanda',NEW.code,NEW.id,NEW.attempts,v);
      ELSIF NEW.state='cancelado' THEN
        PERFORM agent_fact(o,a,'Execução',ativ,'cancelada','Ocioso','fato','Aviso',quem,NULL,coalesce(erro,ultimo->>'motivo',CASE WHEN ultimo ? 'novaVersao' THEN 'A demanda ganhou outra versão' ELSE 'Cancelada por uma pessoa' END),NEW.code,NEW.id,NEW.attempts,v);
      END IF;
      RETURN NEW;
    END $$;

    -- A decisão da pessoa sobre a demanda é também a avaliação da entrega do agente.
    CREATE FUNCTION decision_fact() RETURNS trigger LANGUAGE plpgsql AS $$
    DECLARE o uuid; k text=NEW.event->>'action'; j record; tem boolean;
    BEGIN
      SELECT org_id INTO o FROM lab_orgs WHERE project=NEW.project;
      SELECT EXISTS(SELECT 1 FROM jobs WHERE project=NEW.project AND code=NEW.code AND version=NEW.version-1 AND state='concluído') INTO tem;
      IF NOT tem AND k NOT IN ('Devolver','Rejeitar') THEN RETURN NEW; END IF;
      FOR j IN SELECT id,attempts,job_agent(audit) w FROM jobs WHERE project=NEW.project AND code=NEW.code AND state='concluído'
        AND version=(SELECT max(version) FROM jobs WHERE project=NEW.project AND code=NEW.code AND version<NEW.version AND state='concluído') ORDER BY id LOOP
        IF k='Devolver' THEN PERFORM agent_fact(o,j.w->>'agent','Execução','execucao-'||j.id,'devolvida','Ocioso','fato','Aviso',NEW.actor,j.w->>'agent','A entrega voltou para correção',NEW.code,j.id,j.attempts,(j.w->>'version')::int,jsonb_build_object('demanda',NEW.version));
        ELSIF k='Rejeitar' THEN PERFORM agent_fact(o,j.w->>'agent','Execução','execucao-'||j.id,'reprovada','Ocioso','fato','Aviso',NEW.actor,j.w->>'agent','A demanda foi reprovada',NEW.code,j.id,j.attempts,(j.w->>'version')::int,jsonb_build_object('demanda',NEW.version));
        ELSIF k IN ('Aprovar','Especificar','Planejar','Programar','Integrar','Documentar','Validar','Congelar') THEN PERFORM agent_fact(o,j.w->>'agent','Execução','execucao-'||j.id,'aceita','Concluindo','fato','Informação',NEW.actor,j.w->>'agent','A entrega foi aceita',NEW.code,j.id,j.attempts,(j.w->>'version')::int,jsonb_build_object('demanda',NEW.version));
        ELSE PERFORM agent_fact(o,j.w->>'agent','Execução','execucao-'||j.id,'encerrada','Ocioso','fato','Informação',NEW.actor,NULL,'A demanda mudou sem decidir sobre a entrega',NEW.code,j.id,j.attempts,(j.w->>'version')::int,jsonb_build_object('demanda',NEW.version)); END IF;
      END LOOP;
      RETURN NEW;
    END $$;
    """)
    # O que já aconteceu entra pela ordem em que foi registrado. O arquivo da época não guardava as fases de dentro da execução.
    for t in READ:op.execute(f'ALTER TABLE {t} NO FORCE ROW LEVEL SECURITY')
    op.execute("""ALTER TABLE agent_facts NO FORCE ROW LEVEL SECURITY;
    WITH base AS (
      SELECT e.org,e.seq,e.utc,j.id,j.code,j.payload,j.result,e.attempt,e.kind,lag(e.kind) OVER(PARTITION BY e.execution ORDER BY e.seq) antes,job_agent(j.audit) w,j.audit,j.requested_by
        FROM event_outbox e JOIN jobs j ON j.id=e.execution AND j.project=e.project WHERE job_agent(j.audit) IS NOT NULL),
    linhas AS (
      SELECT b.org,b.seq,x.k,b.utc,b.w->>'agent' a,coalesce((b.w->>'version')::int,1) v,b.id,b.code,b.attempt,x.fato,x.fase,x.marca,x.nivel,x.de,x.para,x.texto,x.info FROM base b CROSS JOIN LATERAL (
        SELECT 1,'atribuída','Recebendo','fato','Informação',b.requested_by,b.w->>'agent','Recebeu '||b.code,'{}'::jsonb WHERE b.antes IS NULL
        UNION ALL SELECT 2,'iniciada','Lendo','início','Informação',NULL,NULL,'Abriu a entrada',jsonb_build_object('entrada',md5((b.payload->'entrada')::text)) WHERE b.kind='executando'
        UNION ALL SELECT 2,'falhou','Falha','fato','Erro',NULL,NULL,left(lab_mask(coalesce((SELECT z->>'erro' FROM jsonb_array_elements(b.audit) z WHERE z->>'erro' IS NOT NULL LIMIT 1),'Sem causa registrada')),300),'{}' WHERE b.kind='fila' AND b.antes='executando'
        UNION ALL SELECT 2,'retomada','Recebendo','fato','Informação',NULL,b.w->>'agent','Voltou para a fila','{}' WHERE b.kind='fila' AND b.antes<>'executando'
        UNION ALL SELECT 2,'esgotada','Falha','fato','Erro',NULL,NULL,left(lab_mask(coalesce((SELECT z->>'erro' FROM jsonb_array_elements(b.audit) WITH ORDINALITY y(z,q) WHERE z->>'erro' IS NOT NULL ORDER BY q DESC LIMIT 1),'Tentativas esgotadas')),300),'{}' WHERE b.kind='falhas'
        UNION ALL SELECT 2,'pausada','Pausado','início','Aviso',NULL,NULL,'Pausada','{}' WHERE b.kind='pausado'
        UNION ALL SELECT 2,'pergunta','Com dúvida','início','Aviso',b.w->>'agent',b.payload->>'responsavel','Fez uma pergunta','{}' WHERE b.kind='aguardando'
        UNION ALL SELECT 2,'respondida','Ocioso','fato','Informação',NULL,b.w->>'agent','A dúvida foi respondida em outra versão da demanda','{}' WHERE b.kind='respondido'
        UNION ALL SELECT 2,'cancelada','Ocioso','fato','Aviso',NULL,NULL,'Cancelada','{}' WHERE b.kind='cancelado'
        UNION ALL SELECT 2,'entregue','Passando','fato','Informação',b.w->>'agent',b.payload->>'responsavel','Entregou o resultado',jsonb_build_object('entrada',md5((b.payload->'entrada')::text),'resultado',md5(((b.result->'saida')-'recuperacao'-'fontes'-'agente'-'metricas')::text),'ms',b.result->'duracao_ms') WHERE b.kind='concluído'
        UNION ALL SELECT 3,'aguarda decisão','Aguardando aprovação','início','Informação',b.w->>'agent',b.payload->>'responsavel','Espera uma pessoa conferir','{}' WHERE b.kind='concluído') x(k,fato,fase,marca,nivel,de,para,texto,info)
      UNION ALL
      SELECT d.org,d.seq,1,d.utc,j.w->>'agent',coalesce((j.w->>'version')::int,1),j.id,d.code,j.attempts,r.fato,r.fase,'fato',r.nivel,d.actor,j.w->>'agent',r.texto,jsonb_build_object('demanda',d.version) FROM (
          SELECT e.org,e.seq,e.utc,e.code,e.version,e.kind,q.actor,(SELECT max(version) FROM jobs m WHERE m.project=e.project AND m.code=e.code AND m.version<e.version AND m.state='concluído') alvo,e.project
            FROM event_outbox e JOIN demand_events q ON q.project=e.project AND q.code=e.code AND q.version=e.version WHERE e.execution IS NULL AND e.code IS NOT NULL) d
        JOIN LATERAL (SELECT id,attempts,job_agent(audit) w FROM jobs WHERE project=d.project AND code=d.code AND version=d.alvo AND state='concluído') j ON j.w IS NOT NULL
        JOIN LATERAL (SELECT 'devolvida','Ocioso','Aviso','A entrega voltou para correção' WHERE d.kind='Devolver' UNION ALL SELECT 'reprovada','Ocioso','Aviso','A demanda foi reprovada' WHERE d.kind='Rejeitar'
          UNION ALL SELECT 'aceita','Concluindo','Informação','A entrega foi aceita' WHERE d.alvo=d.version-1 AND d.kind IN ('Aprovar','Especificar','Planejar','Programar','Integrar','Documentar','Validar','Congelar')
          UNION ALL SELECT 'encerrada','Ocioso','Informação','A demanda mudou sem decidir sobre a entrega' WHERE d.alvo=d.version-1 AND d.kind NOT IN ('Devolver','Rejeitar','Aprovar','Especificar','Planejar','Programar','Integrar','Documentar','Validar','Congelar')) r(fato,fase,nivel,texto) ON true)
    INSERT INTO agent_facts(org,n,utc,agente,node,versao,tipo,atividade,demanda,execucao,tentativa,fato,fase,marca,nivel,de,para,texto,info)
      SELECT l.org,row_number() OVER(PARTITION BY l.org ORDER BY l.seq,l.k,l.id),l.utc,l.a,coalesce(n.node,s.node),l.v,'Execução','execucao-'||l.id,l.code,l.id,l.attempt,l.fato,l.fase,l.marca,l.nivel,l.de,l.para,l.texto,l.info
        FROM linhas l LEFT JOIN agent_nodes n ON n.org=l.org AND n.agent=l.a LEFT JOIN assignments s ON s.org=l.org AND s.code=l.code;
    INSERT INTO live_clock(project,n,f) SELECT o.project,0,x.n FROM (SELECT org,max(n) n FROM agent_facts GROUP BY org) x JOIN lab_orgs o ON o.org_id=x.org ON CONFLICT(project) DO UPDATE SET f=EXCLUDED.f;
    ALTER TABLE agent_facts FORCE ROW LEVEL SECURITY;""")
    for t in READ:op.execute(f'ALTER TABLE {t} FORCE ROW LEVEL SECURITY')
    op.execute("""
    CREATE TRIGGER work_job AFTER INSERT OR UPDATE OF state,audit ON jobs FOR EACH ROW EXECUTE FUNCTION job_fact();
    CREATE TRIGGER work_decision AFTER INSERT ON demand_events FOR EACH ROW EXECUTE FUNCTION decision_fact();
    """)


def downgrade():
    raise RuntimeError('Preserve os fatos. Volte à imagem anterior com a cópia feita antes da migração.')
