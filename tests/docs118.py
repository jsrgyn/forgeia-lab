"""Etapa 118 · confere a documentação contra o repositório: links, âncoras, comandos, módulos e nomes de botões.
Uso: python3 -B tests/docs118.py   (não precisa da simulação; roda em cópia limpa)"""
import re,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1];bad=[];docs=[root/'README.md',*sorted((root/'docs').rglob('*.md'))]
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
    for t in re.findall(r'(?<!!)\[[^\]]*\]\(([^)\s]+)\)',re.sub(r'`[^`]*`','',body(p))):
        if re.match(r'(https?|mailto):',t):continue
        if re.search(r'\.local/|fixtures/execucoes/',t):local+=1;continue   # evidência que só existe na máquina do ensaio
        links+=1;f,_,a=t.partition('#');q=(p.parent/f).resolve() if f else p
        if not q.exists():bad.append(f'{p.relative_to(root)}: link quebrado {t}')
        elif a and q.suffix=='.md' and a not in anchors(q):bad.append(f'{p.relative_to(root)}: âncora ausente {t}')
new=[*sorted((root/'docs/manuais').glob('[34][0-9]-*.md')),*sorted((root/'docs/tutoriais').glob('*.md')),*sorted((root/'docs/tecnica').glob('*.md')),root/'README.md',root/'docs/manuais/README.md',*sorted((root/'docs/manuais').glob('0[123]-*.md')),*(p for n in ('117','118') if (p:=root/f'docs/evolucao-87-118/etapa-{n}.md').exists())]
cmds=0
for p in new:
    for c,f in re.findall(r'\b(sh|node|python3 -B) ((?:tests/|apps/)?[\w./-]*\w)(?![\w<])',p.read_text()):
        if f.startswith(('.','-','/')) or c=='node' and '/' not in f or re.search(r'(ciclo|tela)$',f):continue
        cmds+=1
        if not (root/f).exists():bad.append(f'{p.relative_to(root)}: comando aponta para arquivo ausente: {c} {f}')
    for s in re.findall(r'tests/suite\.sh ([\w .:-]+)',p.read_text()):
        for w in s.split():
            w=w.split(':')[-1]
            if not any((root/'tests'/(w+e)).exists() for e in ('','.py','.mjs','.sh')):bad.append(f'{p.relative_to(root)}: suíte ausente {w}')
src='\n'.join(p.read_text() for p in [*(root/'apps/api').glob('*.py'),*(root/'apps/web').glob('*.js*')])
ref=(root/'docs/manuais/31-referencia-operacoes.md').read_text();modules=re.findall(r'^## (.+)$',ref,re.M);evo=re.search(r'export const EVO=\[(.*?)\]',src,re.S).group(1);areas=re.findall(r"'([^']+)'",evo)
guides={p:p.read_text() for p in new if p.parent.name=='manuais' and re.match(r'3[2-9]|40',p.name)};alltext='\n'.join(p.read_text() for p in (root/'docs/manuais').glob('*.md') if p.name[:2]!='31')
LABELS={'Para quem','Menu','Menus','Comece por','Campos','Campos de cada formulário','Como confirmar','Como ler','Situação','Sombra e canário','Canário de software','Trace','Promptfoo'}
DYNAMIC=re.compile(r'(Mover( \d+| +para)?|Mapear (entidade|usuário|categoria|fila)|Criar a partir de .+)$')
# No menu, o módulo aparece com o nome da tela que o reúne.
import json
menu={p['modulo']:t['nome'] for t in json.loads((root/'apps/web/telas.json').read_text())['telas'] for p in t['partes'] if 'modulo' in p}
for a in areas:
    if f'## {a}\n' not in ref:bad.append('referência 31 sem o módulo '+a)
    if not re.search(r'\*\*[^*\n]*'+'(?:'+re.escape(a)+'|'+re.escape(menu.get(a,a))+')'+r'[^*\n]*\*\*',alltext):bad.append('nenhum guia cita o módulo '+a)
buttons=0
for p in [*guides,*(q for q in new if q.parent.name=='tutoriais' and re.match(r'0[7-9]|1\d',q.name))]:
    for b in re.findall(r'\*\*([^*\n]+)\*\*',body(p)):
        for part in re.split(r' → ',b):
            part=re.sub(r'\s+· .*$|…','',part).strip().rstrip('.:')
            if len(part)<4 or not part[0].isupper():continue
            buttons+=1
            if part not in src and part not in LABELS and not DYNAMIC.match(part):bad.append(f'{p.relative_to(root)}: "{part}" não existe na aplicação')
print(f'{len(docs)} documentos, {links} links internos, {local} para evidência local fora do Git, {cmds} comandos, {len(areas)} módulos, {buttons} nomes de tela');print('\n'.join(bad))
if bad:sys.exit(f'{len(bad)} problema(s)')
