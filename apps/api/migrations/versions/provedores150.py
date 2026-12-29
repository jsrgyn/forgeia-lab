"""Cadastro único de conexões: o provedor da fila simulada vira conexão do tipo Simulador e os registros antigos ganham os campos novos.
Nada é apagado: cada mudança é uma versão nova no diário, assinada por quem cadastrou."""
from alembic import op
revision='0030'
down_revision='0029'
# Sem suspender a regra de leitura, quem migra não vê linha nenhuma e a cópia termina vazia, sem erro.
TOUCHED=('admin_log','lab_orgs','event_outbox','live_clock')


def upgrade():
    for t in TOUCHED:op.execute(f'ALTER TABLE {t} NO FORCE ROW LEVEL SECURITY')
    op.execute("""
    INSERT INTO admin_log(org,actor,area,action,info)
    SELECT org,info->>'author','IA · Conexões','migrar',jsonb_build_object('item',jsonb_build_object('id',info->>'id','provider','Simulador','account',info->>'name','expires','2099-01-01','scope',info->>'project','owner',info->>'author',
      'teto',info->'budget','moeda','BRL','alcance','[]'::jsonb,'ajustes','{}'::jsonb,'status','Configurado','situacao','Não verificada','conferida',null,'last',null,'ensaio','','criada',null,
      'fila',jsonb_build_object('ref',info->'ref','budget',info->'budget','quota',info->'quota','enabled',info->'enabled')))
    FROM (SELECT DISTINCT ON (org,info->>'id') org,info FROM admin_log WHERE area='Gateway de IA' AND info->>'kind'='provider' ORDER BY org,info->>'id',seq DESC) p
    WHERE NOT EXISTS(SELECT 1 FROM admin_log a WHERE a.org=p.org AND a.area='IA · Conexões' AND a.info->'item'->>'id'=p.info->>'id');
    INSERT INTO admin_log(org,actor,area,action,info)
    SELECT org,info->'item'->>'owner','IA · Conexões','migrar',jsonb_build_object('item',(info->'item')-'quota'-'used'-'real'-'enabled'-'product'-'runtime'-'region'-'ref'||jsonb_build_object('teto',null,'moeda','BRL','alcance','[]'::jsonb,'ajustes','{}'::jsonb,'situacao','Não verificada','conferida',null,'ensaio','','criada',null))
    FROM (SELECT DISTINCT ON (org,info->'item'->>'id') org,info FROM admin_log WHERE area='IA · Conexões' AND info ? 'item' ORDER BY org,info->'item'->>'id',seq DESC) c
    WHERE NOT info->'item' ? 'teto';
    DO $$ BEGIN
      IF EXISTS(SELECT 1 FROM admin_log p WHERE p.area='Gateway de IA' AND p.info->>'kind'='provider' AND NOT EXISTS(SELECT 1 FROM admin_log a WHERE a.org=p.org AND a.area='IA · Conexões' AND a.info->'item'->>'id'=p.info->>'id')) THEN RAISE EXCEPTION 'Provedor da fila ficou sem conexão'; END IF;
    END $$;
    """)
    for t in TOUCHED:op.execute(f'ALTER TABLE {t} FORCE ROW LEVEL SECURITY')


def downgrade():
    raise RuntimeError('Preserve os cadastros. Volte à imagem anterior com a cópia feita antes da migração.')
