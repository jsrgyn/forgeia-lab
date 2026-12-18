from jobs import *
from scheduler import scheduler
import time
for _ in range(36):
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        scheduler(c)
        row=c.execute("""SELECT j.id,j.state,j.attempts,j.result=e.result same,
          (SELECT count(*) FROM effects WHERE job=j.id) n FROM jobs j JOIN effects e ON e.job=j.id
          WHERE j.engine='durável' ORDER BY j.id DESC LIMIT 1""").fetchone()
        if row and row['state']=='concluído' and not c.execute("SELECT 1 FROM jobs WHERE state IN ('fila','executando')").fetchone():
            assert row['same'] and row['attempts']>=2 and row['n']==1
            print('Entrega única após reinício',row)
            break
    time.sleep(1)
else:
    raise AssertionError(row)
