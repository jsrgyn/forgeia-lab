"""Etapa 152 na tela: servidor de modelos deste Mac, imitado, do guia à resposta. Instância descartável vazia.
Uso: . ./engine.sh; python3 -B tests/tela152.py <instância>"""
import subprocess,sys
sys.path[:0]=['tests','.']
from apoio123 import Instance,ROOT
from servidor152 import Mac
t=Instance(sys.argv[1]);assert t.env=='staging' and t.sql('select count(*) from people')=='0','a instância precisa estar vazia'
with Mac():sys.exit(subprocess.run(['node','tests/tela152.mjs',t.name],cwd=ROOT,timeout=300).returncode)
