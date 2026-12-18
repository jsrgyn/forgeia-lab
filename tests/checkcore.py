from backlog import connect,dict_row,context
import hashlib
with connect() as db:
    c=db.cursor(row_factory=dict_row)
    c.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
    for project,user in [('Aurora','Ana'),('Boreal','Bia')]:
        context(c,project,user)
        for table in ('nodes','affiliations','assignments','admin_log','principals','grants_lab','event_outbox','live_events','live_clock','effects'):
            rows=c.execute(f"SELECT to_jsonb(t)::text v FROM {table} t ORDER BY 1").fetchall()
            print(project,table,len(rows),hashlib.sha256(str(rows).encode()).hexdigest())
