"""Etapa 150 · catálogo de provedores e conexões, contra o servidor de contrato, em instância descartável de homologação. Sem serviço real e sem gasto.
Uso: . ./engine.sh; python3 -B tests/provedores150.py <instância>"""
import json,subprocess,sys
from pathlib import Path
sys.path[:0]=['tests','.']
from apoio123 import Instance,ROOT
from rede150 import Rede
t=Instance(sys.argv[1]);assert t.env=='staging'
CASOS=['ok','credencial','permissao','saldo','limite','indisponivel','lento','formato']
if t.sql('select count(*) from people where owner')=='0':t.sql("insert into people(person,name,login,owner) values('Pdonoinstancia','Marta Reis','marta',true)")
with Rede(t,CASOS) as r:
    code=''.join((ROOT/'tests'/f).read_text()+'\n' for f in ('provedores150_base.py','provedores150_api.py'))
    try:out=t.python(code,O=t.sql('select person from people where owner'),K=json.dumps(r.keys),prazo=600)
    except AssertionError as e:print(str(e)[-3500:]);print([x for x in r.seen() if x.get('recusa')][-3:]);raise SystemExit(1)
    print('\n'.join(l for l in out.splitlines() if not l.startswith('DADOS')));assert 'api OK' in out
    seen=r.seen();assert all('recusa' not in x for x in seen),[x for x in seen if 'recusa' in x][:2]
    dump=subprocess.run(['docker','exec',r.box('db'),'pg_dump','-U','postgres','-a','lab'],capture_output=True,check=True).stdout
    for name,data in dict(banco=dump,saida=r.logs().encode(),respostas=out.encode(),api=t.docker('logs',r.box('api')).encode()).items():
        for k in r.keys.values():assert k.encode() not in data,(name,'traz a chave de teste')
    print('· Chave de teste ausente do banco, dos registros e das respostas');print('provedores150 OK')
