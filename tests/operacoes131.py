"""Nenhuma operação se perdeu na mudança das telas: o que cada painel e cada módulo oferecia na base da etapa continua no mesmo lugar.
Uso: python3 -B tests/operacoes131.py   (só lê o repositório)"""
import pathlib,re,subprocess
BASE='cad5bac'
git=lambda *a:subprocess.run(['git',*a],capture_output=True,text=True,check=True).stdout
NOME=r'''['"]([\w-]+)['"]'''
ENVIO=re.compile(r'\bsend\(\s*'+NOME+r'|\bop=\{?'+NOME+r'|\bop:\s*'+NOME+r'|\bcall\(\s*'+NOME+r'|\baction:\s*'+NOME)
SERVIDOR=re.compile(r"^\s*def do_(\w+)|(?:FORM|form|action)\('([\w-]+)'|\bop=='([\w-]+)'",re.M)
acha=lambda rx,s:{x for t in rx.findall(s) for x in t if x}
# Onde a operação passou a morar quando a peça virou comum a várias telas.
MUDOU={('DesignKit',o):'AreaKit' for o in ('agents','evaluate','setup')}|{('MarketingKit',o):'AreaKit' for o in ('agents','evaluate','setup')}|{('SocialKit',o):'AreaKit' for o in ('agents','evaluate','setup')}
# A Visão geral lia todas as demandas no navegador; os números agora vêm prontos do servidor (tests/painel131.py).
SAIU={('Painel','Consultar')}
faltam=[];n=0
for nome in git('ls-tree','--name-only',BASE,'apps/web/').split():
    if not nome.endswith('.jsx'):continue
    tela=pathlib.Path(nome).stem;agora=pathlib.Path(nome);agora=agora.read_text() if agora.exists() else ''
    for op in sorted(acha(ENVIO,git('show',BASE+':'+nome))):
        n+=1
        if (tela,op) in SAIU:continue
        onde=agora+(pathlib.Path(f'apps/web/{MUDOU[tela,op]}.jsx').read_text() if (tela,op) in MUDOU else '')
        if not re.search(r'(?<![\w-])'+re.escape(op)+r'(?![\w-])',onde):faltam.append((tela,op))
for nome in git('ls-tree','--name-only',BASE,'apps/api/').split():
    if not nome.endswith('.py'):continue
    antes=acha(SERVIDOR,git('show',BASE+':'+nome));n+=len(antes);faltam+=[(nome,op) for op in sorted(antes-acha(SERVIDOR,pathlib.Path(nome).read_text()))]
assert not faltam,faltam
print(f'operacoes131 OK · {n} operações da base conferidas, nenhuma perdida')
