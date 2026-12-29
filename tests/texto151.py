"""Etapa 151 · conversa por um contrato único, contra o servidor de contrato, em instância descartável de homologação. Sem serviço real e sem gasto.
Uso: . ./engine.sh; python3 -B tests/texto151.py <instância>"""
import json,subprocess,sys
sys.path[:0]=['tests','.']
from apoio123 import Instance,ROOT
from rede150 import Rede
t=Instance(sys.argv[1]);assert t.env=='staging'
if t.sql('select count(*) from people where owner')=='0':t.sql("insert into people(person,name,login,owner) values('Pdonoinstancia','Marta Reis','marta',true)")
with Rede(t,['ok','passa','credencial','saldo','limite','indisponivel','contexto','formato','json-ruim','queda','devagar','lento']) as r:
    code=''.join((ROOT/'tests'/f).read_text()+'\n' for f in ('provedores150_base.py','texto151_casos.py','texto151_api.py'))
    try:out=t.python(code,O=t.sql('select person from people where owner'),K=json.dumps(r.keys),prazo=500)
    except AssertionError as e:print(str(e)[-3500:]);print([x for x in r.seen() if x.get('recusa')][-2:]);raise SystemExit(1)
    print(out);seen=r.seen();assert all('recusa' not in x for x in seen),[x for x in seen if 'recusa' in x][:2]
    # Cancelar fechou a conexão com o provedor; credencial e saldo não repetiram.
    assert any(x['caso']=='devagar' and x['cortado'] for x in seen),'o provedor não viu o corte'
    talk=lambda c:[x for x in seen if x['caso']==c and x['metodo']=='POST'];assert len(talk('credencial'))==len(talk('saldo'))==1,(len(talk('credencial')),len(talk('saldo')))
    dump=subprocess.run(['docker','exec',r.box('db'),'pg_dump','-U','postgres','-a','lab'],capture_output=True,check=True).stdout
    for k in r.keys.values():assert k.encode() not in dump and k not in out and k not in r.logs()
    print('· Cancelamento visto pelo provedor; credencial e saldo não repetem; chave fora de banco e registros');print('texto151 OK')
