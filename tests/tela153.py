"""Etapa 153 na tela: a ponte pessoal com programa falso, do código do terminal ao desligar. Instância descartável vazia.
Uso: . ./engine.sh; python3 -B tests/tela153.py <instância>"""
import os,re,signal,subprocess,sys,tempfile
from pathlib import Path
sys.path[:0]=['tests','.']
from apoio123 import Instance,ROOT
t=Instance(sys.argv[1]);assert t.env=='staging' and t.sql('select count(*) from people')=='0','a instância precisa estar vazia'
fake=Path(tempfile.mkdtemp(prefix='tela153-'))/'claude';fake.write_text(f"""#!{sys.executable}
import json,sys
if '--version' in sys.argv:print('9.9.9 (falso)');sys.exit()
sys.stdin.read();print(json.dumps(dict(is_error=False,result='Bom dia da ponte',usage=dict(input_tokens=40,output_tokens=9))))
""");fake.chmod(0o755)
q=subprocess.Popen([sys.executable,'-u','-B','-c',f'import ponte_ia;ponte_ia.servir({t.project!r},{str(fake)!r})'],cwd=ROOT,stdout=subprocess.PIPE,text=True,start_new_session=True)
try:
    codigo=next(m[1] for l in q.stdout if (m:=re.search(r'uso único: (\S+)',l)));r=subprocess.run(['node','tests/tela153.mjs',t.name],cwd=ROOT,timeout=200,env=dict(os.environ,CODIGO=codigo)).returncode
finally:os.killpg(q.pid,signal.SIGTERM);q.wait(15)
sys.exit(r)
