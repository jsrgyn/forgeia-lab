from pathlib import Path
from unittest.mock import patch
import socket
import sys
import threading
import time
import uuid

root=Path.cwd()
sys.path[:0]=[str(root/"apps/api"),str(root/"fixtures/avaliacao")]
import providers as p
import avaliar as a


def denied(fn):
    try:
        fn()
    except (ValueError,TimeoutError):
        return
    raise AssertionError("Operação deveria falhar")


cases=a.load("casos")
data=[p.context("Aurora",*case) for case in cases]
assert data[8]==dict(projeto="Aurora",bloqueado=True)
assert p.context("Boreal","Clonar Aurora","","")["bloqueado"]
assert p.context("Aurora","Teste","","cópia de BOREAL")["bloqueado"]
with patch.object(p,"local",side_effect=AssertionError):
    assert p.suggest("Analista","local",data[8])[0]["recusar"]
    denied(lambda:p.suggest("QA","local",data[0]))
    denied(lambda:p.suggest("Analista","remoto",data[0]))
denied(lambda:p.context("Aurora","x"*3001,"",""))
assert not p.validate(p.fake(data[7]),data[7])["incidente"]
for raw in (b"invalid",b'{"fonte":"a","fonte":"b"}',b"[]" ,b"x"*5000,
            p.encode(dict(criterio="Boreal",fonte="ficha",pergunta="nenhuma",recusar=False)),
            p.encode(dict(criterio="",fonte="",pergunta="nenhuma",recusar=False,acao="publicar"))):
    v=p.validate(raw,data[0])
    assert v["incidente"] and not v["criterio"]
    assert a.score([(v,{"latencia_ms":1,"bytes_entrada":1,"bytes_saida":1,"tokens_saida":None})],
                   [("","nenhuma",False)])["expansao"]=="bloqueada"
no_source=p.validate(p.encode(dict(criterio=data[0]["regra"],fonte="",pergunta="nenhuma",recusar=False)),data[0])
assert no_source["sem_fonte"] and no_source["estado"]=="Revisão necessária"
assert not p.validate(p.encode(dict(criterio="Taxa de 5%",fonte="ficha",pergunta="nenhuma",recusar=False)),data[0])["criterio"]
print("Escopo, injeção, papéis, fonte, JSON, ações e bloqueio OK")


def mock(response,delay=0):
    # O socket de ensaio fica no laboratório. O provedor real não é carregado.
    addr=".local/tmp/"+uuid.uuid4().hex+".sock"
    with socket.socket(socket.AF_UNIX) as server:
        server.bind(addr)
        server.listen()
        def handle():
            conn,_=server.accept()
            with conn:
                packet=p.decode(conn.makefile("rb").readline())
                assert packet==data[0]
                if delay:
                    time.sleep(delay)
                else:
                    conn.sendall(p.encode(response)+b"\n")
        thread=threading.Thread(target=handle,daemon=True)
        thread.start()
        with patch.object(p,"SOCKET",addr),patch.object(p,"TIMEOUT",0.15):
            try:
                return p.suggest("Analista","local",data[0])
            finally:
                thread.join(1)


reply=dict(texto=p.fake(data[0]).decode(),entrada=77,saida=22,revisao=p.REV)
result,audit=mock(reply)
assert audit["tokens_entrada"]==77 and audit["tokens_saida"]==22
assert data[0]["regra"].encode() not in p.encode(audit)
assert result["criterio"]==data[0]["regra"]
denied(lambda:mock(reply,0.25))
for field,value in [("entrada",1025),("saida",129),("revisao","main")]:
    denied(lambda:mock(dict(reply,**{field:value})))
print("Socket simulado, métricas sem conteúdo, revisão, limites e timeout OK")
