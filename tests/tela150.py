"""Etapa 150 na tela: conexão cadastrada, conferida e liberada com o servidor de contrato no lugar do provedor. Instância descartável vazia.
Uso: . ./engine.sh; python3 -B tests/tela150.py <instância>"""
import json,os,subprocess,sys
sys.path[:0]=['tests','.']
from apoio123 import Instance,ROOT
from rede150 import Rede
t=Instance(sys.argv[1]);assert t.env=='staging' and t.sql('select count(*) from people')=='0','a instância precisa estar vazia'
with Rede(t,['ok','credencial','saldo','limite','indisponivel','devagar']) as r:
    code=subprocess.run(['node','tests/tela150.mjs',t.name],cwd=ROOT,env=dict(os.environ,CHAVES=json.dumps(r.keys)),timeout=300).returncode
    if not code:assert any(x['caso']=='devagar' and x['cortado'] for x in r.seen()),'Parar não encerrou o pedido no provedor'
    dump=subprocess.run(['docker','exec',r.box('db'),'pg_dump','-U','postgres','-a','lab'],capture_output=True,check=True).stdout;logs=(r.logs()+t.docker('logs',r.box('api'))+t.docker('logs',r.box('web'))).encode()
    assert not any(k.encode() in d for k in r.keys.values() for d in (dump,logs)),'a chave de teste vazou'
sys.exit(code)
