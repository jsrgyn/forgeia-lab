"""Etapa 87 · diagnóstico não destrutivo: demanda sintética até a primeira lacuna, resposta tecnicamente correta com conteúdo errado
e linha de base de tempo por módulo. Tudo em transações desfeitas. Roda no contêiner da API."""
import json,statistics,time,uuid
import admin,backlog,profiles83,qa50,roster,evo
from catalog import connect,dict_row
from fastapi import HTTPException
from admin import Operation

def code(fn):
    try:fn()
    except HTTPException as e:return e.status_code,str(e.detail)
    return 200,''
def area(c,who,name,op='list',**a):
    v=admin.manage(c,'Aurora',who,Operation(area=name))
    return v if op=='list' else admin.manage(c,'Aurora',who,Operation(area=name,op=op,args=a,expected=v['version']))

with connect() as db:
    c=db.cursor(row_factory=dict_row)
    n='D87'+str(int(time.time())%10000).zfill(4);v=0;trail=[];t0=time.perf_counter()
    def go(who,action,**k):
        global v
        e=backlog.execute(c,'Aurora',who,backlog.Command(action=action,code=n[:8],expected=v,key=uuid.uuid4().hex,reason='Diagnóstico 87',evidence='Evidência fictícia 87',**k))
        v=e['version'];trail.append(f"{e['state']} ({who})")
    ticket=backlog.Ticket(problema='Prazo ausente',objetivo='Exibir prazo de revisão',perfis='Autoria',fluxo='Consultar cadastro',regras='Prazo em dias',referencias='Fictícia',prioridade='Alta',responsavel='Lia',dependencias=[])
    go('Lia','Cadastrar',content=ticket);go('Lia','Especificar')
    self_approval=code(lambda:backlog.execute(c,'Aurora','Lia',backlog.Command(action='Aprovar',code=n[:8],expected=v,key='x'+n,reason='x',evidence='x')))
    go('Ana','Aprovar');go('Lia','Planejar');go('Rui','Aprovar');go('Lia','Programar');go('Rui','Aprovar');go('Lia','Integrar')
    # Lacuna da 87 fechada na 96: sem decisão registrada na Central de qualidade, a fila recusa a aprovação de QA.
    sha=uuid.uuid4().hex+'0'*8
    gate=qa50.gate(qa50.state(c,'Aurora'),sha,n[:8])
    refused=code(lambda:go('Carla','Aprovar'));assert refused[0]==409 and 'Portão de qualidade' in refused[1],refused
    print('RASTREIO',json.dumps(dict(estados=trail,segundos=round(time.perf_counter()-t0,3),autoaprovacao=self_approval,portao_QA=gate['evidence'],motivos=gate['reasons'],recusa=refused[1]),ensure_ascii=False))
    db.rollback()

with connect() as db:
    c=db.cursor(row_factory=dict_row);backlog.context(c,'Aurora','Ana')
    p=area(c,'Ana',profiles83.AREA);ids={v['name']:k for k,v in p['agents'].items()} if isinstance(next(iter(p['agents'].values())),dict) else {v:k for k,v in p['agents'].items()}
    out={}
    for name in ('André DBA','Ricardo DBA'):
        r=area(c,'Ana',profiles83.AREA,'evaluate',exercise='mysql57-otimizacao',agent=ids[name])
        out[name]={k:r[k] for k in r if k in ('score','total','status','result','checks','ms')}
    print('HTTP200_CONTEUDO',json.dumps(out,ensure_ascii=False)[:1500])
    db.rollback()

names=['Conhecimento · RAG','Biblioteca SQL','Personalidades e especializações','Orquestração','QA e evidências','Gateway de IA','Bancos de dados','Transferência de conhecimento','Biblioteca de arquivos','Pessoas e agentes']
base={}
for a in names:
    ms=[]
    for _ in range(5):
        t=time.perf_counter()
        try:evo.call('Aurora','Ana',a)
        except HTTPException as e:base[a]=f'recusado {e.status_code}';break
        ms.append((time.perf_counter()-t)*1000)
    else:base[a]=dict(mediana_ms=round(statistics.median(ms)),maximo_ms=round(max(ms)),amostras=5)
print('LINHA_DE_BASE',json.dumps(base,ensure_ascii=False))
print('maturidade87 OK')
