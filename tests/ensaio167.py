"""Ensaio da fase 5 pela tela, em instância descartável vazia: do convite à primeira entrega aceita por um setor, seguindo o roteiro. Servidor de contrato, sem serviço real.
Uso: . ./engine.sh; python3 -B tests/ensaio167.py <instância vazia>"""
import json,os,subprocess,sys
sys.path[:0]=['tests','.']
from apoio123 import Instance,ROOT
from rede150 import Rede
nome=sys.argv[1];t=Instance(nome);corre=lambda parte:subprocess.run(['node','tests/ensaio167.mjs',nome,parte],cwd=ROOT,env=dict(os.environ),timeout=900).returncode
if '--setor' not in sys.argv and corre('entrega'):raise SystemExit(1)
from equipe_base import prepara
with Rede(t,['kit']) as r:
    g=prepara(nome);F=t.sql('select project from projects order by 1 limit 1');P=dict(l.split('|') for l in t.sql(f"select responsibility,person from queue_members where project='{F}' and responsibility<>'' order by lead").splitlines() if l);g.update(r=r,F=F,P=P)
    # A chave é de ensaio e só vale no servidor de contrato. Numa instalação de verdade, a pessoa a cadastra na tela.
    # Os termos do provedor são aprovados por outra pessoa de Produto que administra. O perfil é dado aqui, em nome de quem administra a instância.
    OUTRA=t.sql(f"select q.person from queue_members q join people p using(person) where q.project='{F}' and q.responsibility='Produto' and not p.owner limit 1")
    print(g['dentro'](f'OUTRA={OUTRA!r}\n'+r"""
tx(lambda c:c.execute('UPDATE people SET admin=true WHERE person=%s',(OUTRA,)),F,OWNER)
i=nova('Mistral','kit',F,who=OWNER);aprova(i,F,OUTRA);op('liberar',F=F,id=i,modelo='contrato-1',trabalhos=['Análise','Raciocínio complexo','Revisão','QA','Programação'],contexto=32000,saida=2000,preco_entrada=1,preco_saida=2,preco_cache=.1,fonte='Tarifa de ensaio');assert op('conferir',F=F,id=i)['ok'];print('· Conexão de ensaio conferida')"""))
    code=corre('setor')
    if not code:assert r.seen();print('ensaio167 OK ·',len(r.seen()),'pedidos ao contrato')
raise SystemExit(code)
