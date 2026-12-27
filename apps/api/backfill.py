"""Run inside the lab API container. Each batch commits independently."""
import people
from backlog import connect,context,history,dict_row
from selection import batch, read


def fill(project,person,limit=100):
    total=0
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        while True:
            with db.transaction():
                context(c,project,person)
                c.execute("SELECT pg_advisory_xact_lock(hashtext(%s))",('fila:'+project,))
                count=batch(c,limit)
                total+=count
                if not count:
                    state=read(c,history(c))
                    if not state or not state['ready']:
                        raise ValueError('Projeção divergente')
                    return total


if __name__=='__main__':
    for project,found in people.everywhere().items():
        # Fábrica sem Operações ainda não tem versões a projetar.
        if any(job=='Operações' for job in found.jobs.values()):
            print(project,fill(project,people.pick(found,'Operações')))


def seed_structure():
    from structure import seed
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        if not c.execute("SELECT to_regclass('public.nodes') AS t").fetchone()['t']:
            return
        for project,found in people.system(c).items():
            if not any(job=='Produto' for job in found.jobs.values()):
                continue
            person=people.pick(found,'Produto')
            context(c,project,person)
            org=c.execute("SELECT org_id FROM lab_orgs").fetchone()['org_id']
            seed(c,org,project,person,found.name)
            if c.execute("SELECT to_regclass('public.principals') AS t").fetchone()['t']:
                import access
                access.seed(c,org,project)
            if c.execute("SELECT to_regclass('public.files') AS t").fetchone()['t']:
                import arquivos
                print('arquivos',project,arquivos.recupera(c,org))
            import sementes
            if sementes.allowed():
                from sementes import agentes
                print('agentes',project,agentes.seed(c,org,project,person))


if __name__=='__main__':
    seed_structure()
