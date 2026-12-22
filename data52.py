"""Synthetic BI dataset for the disposable PostgreSQL of etapa 48. Called by profiles32 after data48."""
ROWS=[
 (1,'Técnico','D1',0,'2026-11-02 09:00','2026-11-02 17:00','Concluída','Lia'),
 (2,'Técnico','D2',2,'2026-11-03 08:00','2026-11-04 08:00','Concluída','Rui'),
 (3,'Técnico','D3',1,'2026-11-05 10:00','2026-11-05 22:00','Concluída','Lia'),
 (4,'Técnico','D4',None,'2026-11-06 09:00','2026-11-06 13:00','Concluída','Rui'),
 (5,'Técnico','D5',0,'2026-11-07 09:00',None,'Em andamento','Lia'),
 (6,'Técnico','D2',2,'2026-11-03 08:00','2026-11-04 08:00','Concluída','Rui'),
 (7,'Técnico','D6',0,'2026-10-20 09:00','2026-10-21 09:00','Concluída','Lia'),
 (8,'QA','Q1',1,'2026-11-02 10:00','2026-11-03 10:00','Concluída','Carla'),
 (9,'QA','Q2',0,'2026-11-04 08:00','2026-11-04 14:00','Concluída','Carla')]


def sql():
    def v(x):return 'NULL' if x is None else str(x) if type(x) is int else "'"+x+"'"
    values=',\n'.join('('+','.join(v(x) for x in r)+')' for r in ROWS)
    return f"""CREATE TABLE work_items(id integer PRIMARY KEY, sector text NOT NULL, demand text NOT NULL, returns integer,
 submitted_at timestamp NOT NULL, approved_at timestamp, state text NOT NULL, responsible text NOT NULL);
INSERT INTO work_items VALUES
{values};
GRANT SELECT (id,sector,demand,returns,submitted_at,approved_at,state) ON work_items TO reader;
"""


def configure(config,folder,profile,action):
    base=folder/'data48'
    if not base.exists():return
    seed=base/'data52.sql'
    if not seed.exists():
        seed.write_text(sql())
        seed.chmod(0o444)
    config['services']['data48']['volumes'].append(str(seed)+':/docker-entrypoint-initdb.d/02.sql:ro')
