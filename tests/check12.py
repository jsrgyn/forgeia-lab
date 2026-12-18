"""Read-only inventory, including events from both scopes without bypassing RLS."""
import json
import hashlib
from backlog import connect,context,history,dict_row
from selection import read,valid

with connect() as db:
    c=db.cursor(row_factory=dict_row)
    c.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
    print("revisão",c.execute("SELECT version_num FROM alembic_version").fetchone()["version_num"])
    assert not c.execute("SELECT rolsuper OR rolbypassrls AS elevated FROM pg_roles WHERE rolname=current_user").fetchone()["elevated"]
    if c.execute("SELECT to_regclass('public.org_events') AS t").fetchone()['t']:
        for table in ('org_events','lab_orgs','selection_flags'):
            assert not c.execute(f"SELECT * FROM {table}").fetchall()
    for project,person in [("Aurora","Ana"),("Boreal","Eva")]:
        context(c,project,person)
        items=history(c)
        assert all(valid(events) for events in items.values())
        assert all(e["project"]==project for events in items.values() for e in events)
        view=read(c,items)
        print(project,"demandas",len(items))
        for table in ("demand_events","ledger","jobs","defects","lab_orgs","org_events","selection_flags"):
            if view is None and table in ("lab_orgs","org_events","selection_flags"):
                continue
            rows=[x["v"] for x in c.execute(f"SELECT to_jsonb(t)::text v FROM {table} t ORDER BY 1")]
            assert all(json.loads(x)['project']==project for x in rows)
            print(project,table,len(rows),hashlib.sha256(json.dumps(rows).encode()).hexdigest())
        if view:
            print(project,view["org"],view["ready"],view["enabled"],view["codes"])
