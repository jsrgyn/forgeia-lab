from pathlib import Path
import sys,json,uuid,runpy
root=Path.cwd()
sys.path[:0]=[str(root/'fixtures'),str(root/'fixtures/versoes')]
import release as r
import fluxo as f

if sys.argv[1:]==['ensaio']:
    folder=root/'.local/versoes08'/uuid.uuid4().hex
    runpy.run_path(str(root/'tests/versoes.py'))['test'](r,folder)
elif len(sys.argv)==2 and len(sys.argv[1])==32 and uuid.UUID(sys.argv[1]).hex==sys.argv[1]:
    folder=root/'.local/versoes08'/sys.argv[1]
else:
    raise SystemExit('Use ensaio ou identificador local')
f.check(folder.resolve()==folder,'Diretório não permitido')
def states(path):
    return [json.loads(p.read_text()) for p in sorted(path.glob('[0-9]*.json'))]
weekly=states(folder)
hot=states(folder/'suporte')
assert weekly[-1]['atual']==weekly[0]['atual']==hot[-1]['atual']
assert any(x['fase']=='bloqueada' for x in weekly)
published=next(x for x in weekly if x['fase']=='publicada')
fix=next(x for x in hot if 'reconciliação' in x.get('ciclo',{}))
for state,path in ((published,folder),(fix,folder/'suporte')):
    cycle=state['ciclo']
    r.verify(path,state['atual'])
    assert cycle['autorização']['digest']==state['atual']['digest']==cycle['QA']['digest']
    assert cycle['QA']['prova']==r.sha(r.encode(cycle['regressão']))
    assert cycle['regressão']['aprovado']
source=r.inputs()
assert source==published['ciclo']['entradas']
assert r.resolve(['D01'],source['catalog'],{})==['D01']
events=f.events_at(r.SOURCE)
assert 'D02' not in f.weekly(events)
doc=dict(run=folder.name,manifest=published['atual']['manifesto'],digest=published['atual']['digest'],
         patch=next(e['patch'] for e in events if e['codigo']=='D01' and 'patch' in e),
         review=published['ciclo']['revisão'],qa=published['ciclo']['QA'],manual=r.manual(),
         rules=source['dna']['regras'],migration=source['dna']['migracoes'],auth=published['ciclo']['autorização'],
         rollback=weekly[-1]['atual']['digest'],incident=fix['ciclo']['incidente'],
         hotfix=fix['atual']['digest'],branches=list(fix['ciclo']['reconciliação']))
out=root/'.local/share/software28'
out.mkdir(exist_ok=True)
dest=out/(folder.name+'.json')
if not dest.exists():
    f.write(dest,r.encode(doc).decode())
assert json.loads(dest.read_text())==doc
print('Relatório de ensaio verificado',folder.name)
