"""Paired reproducibility check of two synthetic artifacts, no claims about human time."""
from pathlib import Path
import sys,time,json
sys.path.insert(0,str(Path.cwd()/'fixtures'))
import fluxo as f
import isolado
source=f.RUNS/'f9494c01f9'
pr=f.events_at(source)[-1]
assert pr['acao']=='programar' and pr['sha']=='346dff68d7338e8d74a2ad11a8f4361b40afef9c'
manual={**f.BASE,'help_config.py':'FILTROS = {"Todos": None, "Ativo": True, "Inativo": False}\n'}
simulated=f.snapshot(source/'clientes',pr['sha'])
assert manual==simulated
for mode,files in [('referência declarada manualmente',manual),('simulador',simulated)]:
    start=time.perf_counter()
    r=isolado.executar('D01',files)
    elapsed=time.perf_counter()-start
    assert r['aprovado'] and 'Ran 8 tests' in r['relatorio']
    print(mode,'8/8',round(elapsed,3),'s de QA isolado',r['oraculo'])
