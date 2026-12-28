"""Recusa história do projeto na documentação do produto e nos textos da tela: número de etapa ou de ciclo, código de commit, data de validação e caminho do histórico.
Uso: python3 -B tests/guarda142.py   (não precisa de ambiente no ar)"""
import re,subprocess,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
REGRAS={'número de etapa ou ciclo':re.compile(r'(?i)\b(?:etapas?|ciclos?)[\s-]*(?:n[º°o.]\s*)?\d'),
 'histórico':re.compile(r'(?i)(?<!\w)historico/|manuais-anteriores|evolucao-87|relatorio-final'),
 'data de validação':re.compile(r'(?i)\b(?:validad|testad|verificad|conferid)[ao]s? (?:localmente )?em (?:\d{1,2}/|\d{4}-)'),
 'versão da documentação antiga':re.compile(r'(?i)\bForgeIA-Step\b')}
HASH=re.compile(r'(?<![\w:/.-])(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}(?![\w-])')
def achados(texto):
    out=[(n,m[0]) for n,r in REGRAS.items() for m in r.finditer(texto)]
    return out+[('código de commit',m[0]) for m in HASH.finditer(texto) if commit(m[0])]
def commit(h):return subprocess.run(['git','cat-file','-e',h+'^{commit}'],cwd=root,capture_output=True).returncode==0
def alvos():
    d=root/'docs'
    yield root/'README.md';yield from sorted(root.glob('SUBIR-*.md'));yield d/'README.md'
    for pasta in ('instalacao','especificacao','tecnica','manuais','tutoriais'):yield from sorted((d/pasta).rglob('*.md'))
    yield root/'apps/web/telas.json';yield from sorted((root/'apps/web/conteudo').glob('*.json'));yield from sorted((root/'apps/web').glob('*.jsx'))
# A guarda precisa falhar quando a citação existe.
cabeca=subprocess.run(['git','rev-parse','--short=8','HEAD'],cwd=root,capture_output=True,text=True).stdout.strip()
for ruim in ('entregue na etapa 81','Ciclo 4 · agência','etapas 11 a 30','veja docs/historico/ciclo-7/x.md','validada em 25/12/2026',*(['no commit '+cabeca] if re.search('[a-f]',cabeca) and re.search(r'\d',cabeca) else [])):
    assert achados(ruim),'a guarda não pegou: '+ruim
for bom in ('a etapa de revisão','sh lab32 up','sh recovery38 test REF','o ciclo de vida do agente','127.0.0.1:4233'):assert not achados(bom),'a guarda recusou: '+bom
bad=[];n=0
for p in alvos():
    n+=1
    for i,l in enumerate(p.read_text().splitlines(),1):
        for nome,x in achados(l):bad.append(f'{p.relative_to(root)}:{i}: {nome}: {x}')
print(f'{n} arquivos do produto');print('\n'.join(bad))
if bad:sys.exit(f'{len(bad)} citação(ões) recusada(s)')
print('guarda142 OK')
