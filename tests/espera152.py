"""Etapa 152 · o worker usa o modelo deste Mac; com o servidor desligado no meio, o trabalho espera com motivo e volta sozinho.
Uso: . ./engine.sh; python3 -B tests/espera152.py <instância>"""
import json,re,sys,time
sys.path[:0]=['tests','.']
from apoio123 import Instance,ROOT
from servidor152 import Mac
t=Instance(sys.argv[1]);assert t.env=='staging'
if t.sql("select count(*) from people where person='Pdonoinstancia'")=='0':t.sql("insert into people(person,name,login,owner) values('Pdonoinstancia','Marta Reis','marta',true)")
src=(ROOT/'tests/essencial122.py').read_text();src=src[src.index("INSIDE=r'''")+11:];src=src[:src.index("demand('Autoria','Cadastrar',0,content=T);v=job")]
mac=Mac({11434:'ollama'}).liga()
try:
    out=t.python(src+"""
C='IA · Conexões';i=area('Operações',C,'create',provider='Ollama',account='mac',expires='2030-01-01')['id'];assert area('Operações',C,'conferir',id=i)['ok']
area('Operações',C,'liberar',id=i,modelo='calmo:8b',trabalhos=['Análise'],origem='Página',licenca='Apache-2.0',lido=True)
demand('Autoria','Cadastrar',0,content=T);v=job('Autoria');assert v['engines']['Analista']['name']=='calmo:8b · Ollama' and v['engines']['Suporte']['apt'],v['engines']
job('Autoria','solicitar',specialty='Analista')
print('FAB',F)""",prazo=170);F=re.search(r'FAB (\S+)',out)[1]
    see=lambda c='D01':json.loads(t.sql(f"select row_to_json(j) from (select id,state,attempts,audit,result from jobs where project='{F}' and code='D01' order by id desc limit 1) j"))
    def ate(ok,s=60):
        end=time.time()+s
        while time.time()<end:
            j=see()
            if ok(j):return j
            time.sleep(.3)
        raise AssertionError((j['state'],j['audit'][-2:]))
    chat=lambda:[v for v in mac.vistos if v[2]=='/v1/chat/completions']
    end=time.time()+30
    while not chat() and time.time()<end:time.sleep(.1)
    assert chat();mac.desliga()
    j=ate(lambda j:j['state']!='executando',60);m=j['audit'][-1];assert j['state']=='aguardando' and j['attempts']==0 and m['volta'] and 'Ollama · mac' in m['motivo'] and 'volta sozinho' in m['motivo'],(j['state'],m);print('· Servidor desligado no meio: o trabalho espera, sem gastar tentativa:',m['motivo'])
    mac.liga();j=ate(lambda j:j['state']=='concluído',120);s=j['result']['saida'];assert any('retomada' in a for a in j['audit']) and s['metricas']['modelo']=='calmo:8b' and s['metricas']['custo']=='sem cobrança, roda no seu Mac' and s['metricas']['classe']=='Sensível' and s['fontes'][0]['fonte']=='Prazo de pedidos' and set(s['entrevista']),s
    print('· Servidor de volta: o trabalho retoma sozinho e entrega com modelo, tokens, tempo e fonte');print('espera152 OK')
finally:mac.desliga()
