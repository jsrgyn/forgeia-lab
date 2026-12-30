"""Base das provas de agentes e equipes contra o servidor de contrato, em instância descartável. Uso: `t,ok,casa=preparar(sys.argv[1])` e `with Rede(t,[...]) as r:`.
Reaproveita a fábrica, a fila e as chamadas de motor154."""
import json,sys,time
sys.path[:0]=['tests','.']
from apoio123 import ROOT
from rede150 import Rede
def prepara(nome):
    """Nomes de motor154 (t, ok, executa, dentro, see, ate, fim, pede, fixa), sem rodar as provas dele."""
    src=(ROOT/'tests/motor154.py').read_text();src=src[:src.index("casos=['ok'")].replace('sys.argv[1]',repr(nome));g=dict(__name__='base');exec(src,g);return g
def fabrica(g,r,trabalhos,caso='roteiro',prov='Mistral',demandas=12):
    """Fábrica pronta, com um agente, regras, demandas D01 em diante e uma conexão do caso pedido para cada tipo de trabalho. Devolve os dados."""
    g['r']=r;out=g['executa'](f"""
a=ligada({prov!r},{caso!r},{list(trabalhos)!r})
for n in range(1,{demandas}+1):demand('Autoria','Cadastrar',0,code=f'D{{n:02}}',content=T)
import roster
job('Autoria','solicitar',specialty='Analista');print('DADOS',json.dumps(dict(F=F,P=P,a=a,M=modelos(),H=HEAD,ag=ag)))""")
    d=json.loads(out.split('DADOS ')[1]);g.update(F=d['F'],P=d['P'],M=d['M']);return d
AJUDA=r'''
import time,roster,equipes,formato
from fastapi import HTTPException
def ed(i,**a):
    """Muda o agente e põe a mudança em uso, com exercício."""
    # O executor da preparação grava no diário enquanto isto roda. Só o conflito de versão da fábrica é repetido.
    def firme(o,**k):
        for n in range(6):
            try:return op(o,'Pessoas e agentes',F=F,id=i,**k)
            except HTTPException as e:
                if n==5 or e.detail!='Atualize o cadastro':raise
                time.sleep(.5)
    firme('edit',**a);firme('activate',conferir=True);return tx(lambda c:roster.roster(c,c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id'],F)[i],F,OWNER)
def em_uso(ident):
    """Põe a versão atual de uma equipe em uso sem a execução de teste, para provar outra coisa."""
    def fn(x):e=x.get('equipe',ident);return x.save('equipe',dict(e,estado='Ativa',ativo={k:e[k] for k in ('version','spec','agentes','hash','nome')}),'ativar equipe')
    evo.within(F,OWNER,'Equipes de agentes',fn);return ident
'''
def corpos(r,caso='roteiro'):return [json.loads(x['corpo']) for x in r.seen() if x['caso']==caso and x['metodo']=='POST']
