"""Pacotes da web: só os aprovados, travados por hash e com licença aceita; origem das peças registrada; nada do template pago.
Uso: python3 -B tests/pacotes146.py [--construcao]   (a segunda forma refaz a construção sem rede e compara os arquivos)"""
import json,re,subprocess,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1];W=R/'apps/web'
# Antes do ciclo 8 e a lista aprovada na etapa 143, com a versão exata.
ANTES=set(json.loads(subprocess.check_output(['git','show','25522e7:apps/web/package.json'],cwd=R))['dependencies'])
LISTA=dict(re.findall(r'^\| \d+ \| `([^`]+)`[^|]*\| ([\d.]+) \|',(R/'docs/ciclo-8/etapa-143.md').read_text(),re.M))
ACEITAS={'MIT','ISC','Apache-2.0','0BSD','BSD-2-Clause','BSD-3-Clause','BlueOak-1.0.0','CC0-1.0','Unlicense','Python-2.0','OFL-1.1'}
SO_CONSTRUCAO={'lightningcss':'MPL-2.0'} # transforma o CSS na construção; não vai para a tela
p=json.loads((W/'package.json').read_text());deps={**p.get('dependencies',{}),**p.get('devDependencies',{})}
def confere(deps,lock):
 ruins=[]
 for n,v in deps.items():
  if n not in ANTES and n not in LISTA:ruins.append(f'{n}: fora da lista aprovada')
  elif n in LISTA and v!=LISTA[n]:ruins.append(f'{n}: versão {v}, aprovada {LISTA[n]}')
  if not re.fullmatch(r'\d+\.\d+\.\d+',v):ruins.append(f'{n}: versão não é exata')
 for k,x in lock.items():
  if not k:continue
  n=k.split('node_modules/')[-1]
  if not x.get('inBundle'):
   if not x.get('integrity','').startswith('sha512-'):ruins.append(f'{k}: sem hash')
   if not x.get('resolved','').startswith('https://registry.npmjs.org/'):ruins.append(f'{k}: origem {x.get("resolved")}')
  lic=x.get('license','')
  if lic not in ACEITAS and not any(n==b or n.startswith(b+'-') for b,l in SO_CONSTRUCAO.items() if l==lic):ruins.append(f'{k}: licença {lic or "ausente"}')
 return ruins
lock=json.loads((W/'package-lock.json').read_text())['packages']
assert not (r:=confere(deps,lock)),r
assert lock['']['dependencies']==p['dependencies'],'lock e package.json diferem'
# O teste acusa os três defeitos quando eles existem.
falso={'node_modules/x':{'resolved':'https://registry.npmjs.org/x','integrity':'sha1-1','license':'GPL-3.0'}}
assert len(confere({'intruso':'^1.0.0'},falso))==4
# Cada peça da pasta tem origem escrita, e a licença acompanha o código.
lic=(W/'componentes/LICENCA.md').read_text();assert 'Permission is hereby granted' in lic and re.search(r'`[0-9a-f]{40}`',lic)
assert not (f:=[a.name for a in (W/'componentes').glob('*.js*') if f'`{a.name}`' not in lic]),f
# Nada do template pago nem dos blocos Pro, e nenhum endereço externo de letra, imagem ou estilo.
textos=[a for a in W.rglob('*') if a.is_file() and a.suffix in {'.js','.jsx','.css','.html','.json','.svg'} and 'node_modules' not in a.parts and a.name!='package-lock.json']
PAGO=re.compile(r'pro-blocks|@tailgrids/|tailgrids\.com|file.?manager',re.I);FORA=re.compile(r'''(?:url\(|@import |src=|href=)\s*["']?https?://''')
assert not (a:=[str(x.relative_to(R)) for x in textos if PAGO.search(x.read_text(errors='replace'))]),a
assert not (a:=[str(x.relative_to(R)) for x in textos if FORA.search(x.read_text(errors='replace'))]),a
novos=len([d for d in deps if d in LISTA]);print(f'pacotes146 OK · {novos} pacotes aprovados, {len(lock)-1} no total, com hash e licença')
if '--construcao' in sys.argv:
 assert subprocess.check_output(['docker','info','--format','{{.Name}}'],text=True).strip()=='colima-forgeia-lab'
 img=(R/'.local/share/33/web.id').read_text().strip()
 # O Vite resolve tudo do que já está na imagem; sem rede, qualquer busca externa falharia.
 cmd='for d in a b; do node_modules/.bin/vite build --outDir /tmp/$d >/dev/null 2>/tmp/e || { cat /tmp/e; exit 1; }; done; s(){ (cd $1 && find . -type f | sort | xargs sha256sum); }; s /tmp/a >/tmp/1; s /tmp/b >/tmp/2; s /srv/dist >/tmp/3; cmp /tmp/1 /tmp/2 && cmp /tmp/1 /tmp/3 && wc -l </tmp/1'
 n=subprocess.check_output(['docker','run','--rm','--network','none','--user','0','--memory','2g',img,'sh','-c',cmd],text=True).strip();print(f'construção sem rede repetida duas vezes: {n} arquivos iguais aos da imagem')
