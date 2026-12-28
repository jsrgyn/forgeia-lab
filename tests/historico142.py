"""Confere que nada do histórico se perdeu ao ir para docs/historico: cada arquivo antigo existe no lugar novo, com o mesmo conteúdo, salvo o endereço dos links.
Uso: python3 -B tests/historico142.py            confere contra o commit de base
     python3 -B tests/historico142.py --mover    faz a mudança de lugar (só na primeira vez)"""
import hashlib,os,re,subprocess,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1];BASE='d842a0b'
def git(*a):return subprocess.run(['git',*a],cwd=root,capture_output=True,check=True).stdout
PASTAS={'docs/ciclo-3/':'docs/historico/ciclo-3/','docs/ciclo-4/':'docs/historico/ciclo-4/','docs/ciclo-4-81-86/':'docs/historico/ciclo-4-81-86/','docs/ciclo-7/':'docs/historico/ciclo-7/',
 'docs/evolucao-87-118/':'docs/historico/evolucao-87-118/','docs/refatoracao/':'docs/historico/refatoracao/','docs/manuais/':'docs/historico/manuais-anteriores/'}
SOLTOS={'docs/MANUAL.md':'docs/historico/manuais-anteriores/MANUAL.md','docs/recuperacao.md':'docs/historico/manuais-anteriores/recuperacao.md','README.md':'docs/historico/manuais-anteriores/README-raiz.md'}
# Reescritos com outro nome: só o endereço do link muda. O texto antigo está no Git.
REESCRITOS={'docs/transicoes.md':'docs/tecnica/transicoes.md',
 'docs/tutoriais/01-primeira-resposta-rag.md':'docs/tutoriais/primeira-resposta-com-fonte.md',
 'docs/tutoriais/02-dba-mysql57.md':'docs/tutoriais/dba-mysql57.md',
 'docs/tutoriais/03-markdown-ate-recuperacao.md':'docs/tutoriais/markdown-ate-recuperacao.md',
 'docs/tutoriais/04-sql-ate-ferramenta.md':'docs/tutoriais/sql-ate-ferramenta.md',
 'docs/tutoriais/05-diagnostico-sem-resultado.md':'docs/tutoriais/diagnostico-sem-resultado.md',
 'docs/tutoriais/06-transferencia-ambientes.md':'docs/tutoriais/transferencia-entre-fabricas.md',
 'docs/tutoriais/07-primeiro-projeto.md':'docs/tutoriais/primeiro-projeto.md',
 'docs/tutoriais/08-primeiro-pipeline.md':'docs/tutoriais/primeiro-pipeline.md',
 'docs/tutoriais/09-primeiro-atendimento-glpi.md':'docs/tutoriais/primeiro-atendimento-glpi.md',
 'docs/tutoriais/10-primeira-avaliacao.md':'docs/tutoriais/primeira-avaliacao.md',
 'docs/tutoriais/11-regressao-retorno.md':'docs/tutoriais/regressao-e-retorno.md',
 'docs/tutoriais/12-opentelemetry.md':'docs/tutoriais/opentelemetry.md',
 'docs/tutoriais/13-ragas-promptfoo.md':'docs/tutoriais/ragas-promptfoo.md',
 'docs/tutoriais/14-orcamento-cache.md':'docs/tutoriais/orcamento-e-cache.md',
 'docs/tutoriais/15-fornecedor-auditoria.md':'docs/tutoriais/fornecedor-e-auditoria.md',
 'docs/tutoriais/16-primeiro-relatorio.md':'docs/tutoriais/primeiro-relatorio.md',
 'docs/tutoriais/17-escolher-hospedagem.md':'docs/tutoriais/escolher-hospedagem.md'}
def novo(p):
    if p in SOLTOS:return SOLTOS[p]
    return next((n+p[len(a):] for a,n in PASTAS.items() if p.startswith(a)),p)
antigos=[p for p in git('ls-tree','-r','--name-only','-z',BASE).decode().split('\0') if p]
movidos=[p for p in antigos if novo(p)!=p]
VIVOS={'docs/ciclo-7/progresso.md'}   # recebe as linhas das duas últimas entregas
def texto(p):
    """O conteúdo antigo com os links apontando para os lugares novos."""
    b=git('show',f'{BASE}:{p}')
    if not p.endswith('.md'):return b
    de=os.path.dirname(p);para=os.path.dirname(novo(p));pastas={os.path.dirname(x) for x in antigos}
    def troca(m):
        alvo,j,anc=m[2].partition('#')
        if not alvo or re.match(r'[a-z]+:|/',alvo):return m[0]
        velho=os.path.normpath(os.path.join(de,alvo));pasta=alvo.endswith('/') or velho in pastas
        destino=novo(velho+'/')[:-1] if pasta else REESCRITOS.get(velho) or novo(velho)
        return m[1]+os.path.relpath(destino,para)+('/' if alvo.endswith('/') else '')+j+anc+m[3]
    partes=re.split(r'(```.*?```)',b.decode(),flags=re.S)
    return ''.join(x if x.startswith('```') else re.sub(r'(\]\()([^)\s]+)(\))',troca,x) for x in partes).encode()
if '--mover' in sys.argv:
    for p in movidos:
        d=root/novo(p);d.parent.mkdir(parents=True,exist_ok=True)
        if p=='README.md':d.write_bytes(texto(p));continue
        git('mv',p,novo(p));d.write_bytes(texto(p))
falta=[p for p in movidos if not (root/novo(p)).exists()]
muda=[p for p in movidos if p not in VIVOS and p not in falta and hashlib.sha256(texto(p)).digest()!=hashlib.sha256((root/novo(p)).read_bytes()).digest()]
if falta or muda:sys.exit('perdidos: %s\nalterados: %s'%(falta,muda))
print(f'historico142 OK · {len(movidos)} arquivos no lugar novo, {len(movidos)-len(VIVOS)} com o mesmo conteúdo (sha256, salvo links)')
