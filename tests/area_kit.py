from fastapi import HTTPException
from admin import manage, Operation
from catalog import connect, dict_row
import kits57,sys
A,K=sys.argv[1].replace('Kit de Jurídico','Kit Jurídico'),kits57.AREA



def call(area, actor, op='list', project='Aurora', **args):
    with connect() as conn:
        c = conn.cursor(row_factory=dict_row)
        view = manage(c, project, actor, Operation(area=area))
        if op == 'list':
            return view
        return manage(c, project, actor, Operation(area=area, op=op, args=args, expected=view.get('version', 0)))


soc = lambda actor, op='list', **a: call(A, actor, op, **a)
kit = lambda actor, op='list', **a: call(K, actor, op, **a)


def refused(fn, status, text=''):
    try:
        fn()
    except HTTPException as e:
        assert e.status_code == status and text in str(e.detail), (e.status_code, e.detail)
        return e.detail
    raise AssertionError('esperava recusa ' + text)


def item(kind, id):
    return next(x for x in kit('Ana')['items'][kind] if x['id'] == id)


def activate(kind, id):
    """Fluxo da 57: autor envia, outra pessoa aprova, uma terceira ativa."""
    cur = item(kind, id)
    if cur['status'] == 'Ativo':
        return cur
    if cur['status'] == 'Rascunho':
        kit(cur['author'], 'submit', type=kind, id=id)
    if item(kind, id)['status'] == 'Em revisão':
        kit('Ana' if cur['author'] != 'Ana' else 'Davi', 'approve', type=kind, id=id)
    kit('Davi' if cur['author'] != 'Davi' else 'Ana', 'activate', type=kind, id=id)
    return item(kind, id)

seed=soc('Lia','setup')
agents=soc("Ana","agents")
agent=agents["agent"]
for sk in seed['skills']:
    assert soc('Lia','evaluate',id=sk)['passed']
for kind,ids in [('skill',seed['skills']),('tool',seed['tools']),('persona',[seed['persona']]),('kit',[seed['kit']])]:
    for key in ids:assert activate(kind,key)['status']=='Ativo'
kit('Ana','assign',type='kit',persona=seed['persona'],kit=seed['kit'],scope='organização',mode='conceder')
kit('Ana','assign',type='agent',agent=agent,persona=seed['persona'])
st=soc('Ana')
assert st['status']['agent']['effective']['persona_name']==item('persona',seed['persona'])['name']
print('Kit ativo',A)
if seed.get('operator'):
    activate('persona',seed['operator'])
    kit('Ana','assign',type='kit',persona=seed['operator'],kit=seed['kit'],scope='organização',mode='conceder')
    kit('Ana','assign',type='agent',agent=agents['operator'],persona=seed['operator'])
