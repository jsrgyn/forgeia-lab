"""Confere a documentação contra o repositório: links, âncoras, comandos, um guia por tela do menu, módulos na referência e nomes de tela.
Uso: python3 -B tests/docs118.py   (não precisa de ambiente no ar; roda em cópia limpa)"""
import json,re,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1];bad=[];docs=[root/'README.md',*sorted(root.glob('SUBIR-*.md')),*sorted((root/'docs').rglob('*.md'))]
vivos=[p for p in docs if 'historico' not in p.parts and p.name not in ('decisoes.md','progresso.md')]
def slug(t):
    t=re.sub(r'\[([^\]]*)\]\([^)]*\)',r'\1',t);t=re.sub(r'[`*]','',t).strip().lower();return re.sub(r'[^\w\- ]','',t).replace(' ','-')
def body(p):return re.sub(r'```.*?```','',p.read_text(),flags=re.S)
def anchors(p):
    seen={};out=set()
    for h in re.findall(r'^#{1,6} +(.+)$',body(p),re.M):
        s=slug(h);n=seen.get(s,0);seen[s]=n+1;out.add(s+(f'-{n}' if n else ''))
    return out
links=local=0
for p in docs:
    for t in re.findall(r'\[[^\]]*\]\(([^)\s]+)\)',re.sub(r'`[^`]*`','',body(p))):
        if re.match(r'(https?|mailto):',t):continue
        if re.search(r'\.local/|fixtures/execucoes/',t):local+=1;continue   # evidência que só existe na máquina do ensaio
        links+=1;f,_,a=t.partition('#');q=(p.parent/f).resolve() if f else p
        if not q.exists():bad.append(f'{p.relative_to(root)}: link quebrado {t}')
        elif a and q.suffix=='.md' and a not in anchors(q):bad.append(f'{p.relative_to(root)}: âncora ausente {t}')
cmds=0
for p in vivos:
    for c,f in re.findall(r'\b(sh|node|python3 -B) ((?:tests/|apps/)?[\w./-]*\w)(?![\w<])',p.read_text()):
        if f.startswith(('.','-','/')) or c=='node' and '/' not in f:continue
        cmds+=1
        if not (root/f).exists():bad.append(f'{p.relative_to(root)}: comando aponta para arquivo ausente: {c} {f}')
    for s in re.findall(r'tests/suite\.sh ([\w .:-]+)',p.read_text()):
        for w in s.split():
            w=w.split(':')[-1]
            if not any((root/'tests'/(w+e)).exists() for e in ('','.py','.mjs','.sh')):bad.append(f'{p.relative_to(root)}: suíte ausente {w}')
# Todo item do menu tem guia, e todo guia é de uma tela que existe e cita as partes dela.
menu=json.loads((root/'apps/web/telas.json').read_text());man=root/'docs/manuais';esperado={}
for t in menu['telas']:
    g=man/t['categoria']/(t['chave']+'.md');esperado[g]=t
    if not g.exists():bad.append(f"menu sem guia: {t['categoria']}/{t['chave']}");continue
    texto=g.read_text()
    if texto.splitlines()[0]!='# '+t['nome']:bad.append(f"{g.relative_to(root)}: o título não é o nome da tela, {t['nome']}")
    for x in t['partes']:
        if x['nome'] not in texto:bad.append(f"{g.relative_to(root)}: falta a parte {x['nome']}")
indice=(man/'README.md').read_text() if (man/'README.md').exists() else ''
for c in menu['categorias']:
    for g in (man/c['chave']).glob('*.md'):
        if g not in esperado:bad.append(f'{g.relative_to(root)}: guia de tela que não existe')
for g in [*esperado,*(man/'papeis').glob('*.md'),*(q for q in man.glob('*.md') if q.name!='README.md')]:
    if f'({g.relative_to(man)})' not in indice:bad.append(f'índice dos manuais sem {g.relative_to(man)}')
ref=(man/'referencia-operacoes.md').read_text() if (man/'referencia-operacoes.md').exists() else ''
src='\n'.join(p.read_text() for p in [*(root/'apps/api').glob('*.py'),*(root/'apps/web').glob('*.js*')])
areas=re.findall(r"'([^']+)'",re.search(r'export const EVO=\[(.*?)\]',src,re.S).group(1))
for a in areas:
    if f'## {a}\n' not in ref:bad.append('referência de operações sem o módulo '+a)
# Negrito, nos guias e tutoriais, é nome que está na tela.
botoes=0;MONTADOS=re.compile(r'(Mover( \d+| +para)?|Mapear (entidade|usuário|categoria|fila)|Criar a partir de .+)$')
for p in vivos:
    if not {'manuais','tutoriais'}&set(p.parts) or p.name=='referencia-operacoes.md':continue
    for b in re.findall(r'\*\*([^*\n]+)\*\*',body(p)):
        for x in re.split(r' → ',b):
            x=re.sub(r'\s+· .*$|…','',x).strip().rstrip('.:')
            if len(x)<4:continue
            botoes+=1
            if x not in src and not MONTADOS.match(x):bad.append(f'{p.relative_to(root)}: "{x}" não existe na aplicação')
print(f"{len(docs)} documentos, {links} links internos, {local} para evidência local fora do Git, {cmds} comandos, {len(esperado)} telas com guia, {len(areas)} módulos, {botoes} nomes de tela");print('\n'.join(bad))
if bad:sys.exit(f'{len(bad)} problema(s)')
