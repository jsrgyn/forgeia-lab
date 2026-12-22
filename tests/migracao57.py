"""Etapa 57: migração → recusas → reversão → reaplicação em BANCO DESCARTÁVEL (cópia por pg_dumpall).
Cada operação é confirmada (commit). Recusa rodar fora da cópia descartável. Uso: sh tests/migracao57.sh"""
import os
from fastapi import HTTPException
from admin import manage, Operation
from catalog import connect, dict_row
import kits57 as k

assert os.environ.get('PGHOSTADDR') == '127.0.0.1' and os.environ.get('FORGEIA57_DESCARTAVEL') == '1', \
    'Execute somente pelo tests/migracao57.sh (banco descartável)'
A = k.AREA


def send(op='list', actor='Bia', **args):
    with connect() as db:
        c = db.cursor(row_factory=dict_row)
        view = manage(c, 'Boreal', actor, Operation(area=A))
        if op == 'list':
            return view
        return manage(c, 'Boreal', actor, Operation(area=A, op=op, args=args, expected=view['version']))


def refused(op, actor, status):
    try:
        send(op, actor)
    except HTTPException as e:
        assert e.status_code == status, (e.status_code, e.detail)
        return e.detail
    raise AssertionError(op + ' aceito indevidamente')


live = lambda v: [x for x in v['items']['persona'] if x.get('origin') == 'c4-57' and x['status'] != 'Revogado']
before = send()
if before['migration'] and before['migration']['state'] == 'aplicada':
    send('rollback')
first = send('migrate')
assert first['created'] >= 10 and len(live(send())) >= 10, first
print('Migração confirmada:', first)
print('Migração dupla recusada:', refused('migrate', 'Bia', 409))
print('Reversão sem permissão Estrutura recusada:', refused('rollback', 'Eva', 403))
back = send('rollback')
view = send()
assert view['migration']['state'] == 'revertida' and not live(view), view['migration']
print('Reversão confirmada:', back, '· personas da migração ativas: 0')
again = send('migrate')
assert again['created'] >= 10 and send()['migration']['state'] == 'aplicada'
print('Reaplicação confirmada:', again)
