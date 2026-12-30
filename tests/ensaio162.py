"""Ensaio da fase 4 pela tela, em instância descartável: kit instalado numa fábrica vazia, aprovado por outra pessoa, avaliado, ativado e usado numa partida de equipe até a entrega. Servidor de contrato, sem serviço real.
Uso: . ./engine.sh; python3 -B tests/ensaio162.py <instância>"""
import os,subprocess
from pathlib import Path
# Mesma fábrica vazia da prova dos kits.
exec(Path('tests/kits162.py').read_text().split("with Rede(t,['kit','midia'])")[0])
with Rede(t,['kit','midia']) as r:
    d=corre(r"""
F,P=vazia('Fábrica Ensaio');liga(F,P,'Mistral','kit',['Análise','Raciocínio complexo','Revisão','QA','Programação'])
print('DADOS',json.dumps(dict(F=F,ap=next(k for k in ('Operações','QA','Engenharia') if P[k] in W(lambda x:partidas.aprovadores(x),F)))))""")
    code=subprocess.run(['node','tests/ensaio162.mjs',t.name,json.dumps(d)],cwd=ROOT,env=dict(os.environ),timeout=400).returncode
    if not code:assert all(k not in json.dumps([x['corpo'] for x in r.seen()]) for k in r.keys.values());print('ensaio162 OK')
raise SystemExit(code)
