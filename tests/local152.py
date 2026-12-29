"""Etapa 152 · modelo local, contra imitações de Ollama, LM Studio e llama.cpp neste Mac, em instância descartável de homologação. Sem modelo real.
Uso: . ./engine.sh; python3 -B tests/local152.py <instância>"""
import json,re,sys,time
sys.path[:0]=['tests','.']
from apoio123 import Instance,ROOT
from rede150 import Rede
from servidor152 import Mac
t=Instance(sys.argv[1]);assert t.env=='staging'
if t.sql('select count(*) from people where owner')=='0':t.sql("insert into people(person,name,login,owner) values('Pdonoinstancia','Marta Reis','marta',true)")
base=(ROOT/'tests/provedores150_base.py').read_text();api=(ROOT/'tests/local152_api.py').read_text();dono=t.sql('select person from people where owner');mac=Mac()
def dentro(fase,r,dados='{}'):
    code='FASE=%r\nDADOS=%r\n'%(fase,dados)+(base if fase=='ligado' else base.replace("A,RUI=crew('Fábrica Farol')",''))+'\n'+api
    try:out=t.python(code,O=dono,K=json.dumps(r.keys),prazo=300)
    except AssertionError as e:print(str(e)[-3000:]);raise SystemExit(1)
    print('\n'.join(l for l in out.splitlines() if not l.startswith('DADOS')),flush=True);assert 'api OK' in out;return next((l[6:] for l in out.splitlines() if l.startswith('DADOS')),'')
with Rede(t,['ok']) as r:
    mac.liga()
    try:
        d=dentro('ligado',r);assert mac.pico==1,mac.pico
        assert not any('Authorization' in h for *_,h in mac.vistos);chat=[v for v in mac.vistos if v[2]=='/v1/chat/completions'];assert len({v[0] for v in chat})==3
    finally:mac.desliga()
    dentro('desligado',r,d);assert not any('MARCA-SENSIVEL' in x['corpo'] for x in r.seen());print('· Dado Sensível: nenhum pedido chegou ao externo, com o local no ar e fora dele')
print('local152 OK')
