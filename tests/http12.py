"""Only for the isolated Compose rehearsal on loopback 4174."""
import json
import sys
import time
from http.client import HTTPConnection

stage=sys.argv[1]
origin="http://127.0.0.1:4174"


def post(path,body,headers=None,status=200):
    c=HTTPConnection("127.0.0.1",4174,timeout=10)
    c.request("POST","/api/"+path,json.dumps(body),{"Origin":origin,"X-Lab":"1",
              "Content-Type":"application/json",**(headers or {})})
    r=c.getresponse()
    result=json.loads(r.read())
    assert r.status==status,(path,body.get("action"),r.status,result.get("detail"))
    return result,r.getheader("Set-Cookie")


def user(person):
    login,cookie=post("session/"+person,{})
    assert cookie.startswith("lab12=")
    return {"Cookie":cookie.split(";")[0],"X-CSRF":login["csrf"]}


def call(person,body,status=200,project="Aurora"):
    return post("backlog/"+project,body,user(person),status)[0]


def state(person="Davi",project="Aurora"):
    return call(person,dict(action="Consultar"),project=project)


def step(actor,action,version,code="D01",status=200,**kwargs):
    return call(actor,dict(action=action,code=code,expected=version,key=f"ensaio-{code}-{version}-{action}",
        reason="Ensaio humano simulado · "+action,evidence="Clientes · "+code+" · "+action,**kwargs),status)


def exercise():
    assert state()["selection"] is None
    assert len(state()["items"]["D02"])==9
    assert state()["items"]["D02"][-1]["invalidated"]=={
        "Plano em revisão":5,"Revisão de código":7,"Especificação em revisão":3}
    # Synthetic Boreal uses the same business code with a distinct payload.
    ticket=dict(problema="Sol Verde",objetivo="Consultar Sol Verde",perfis="Operador",
                fluxo="Clientes",regras="Mostrar ativos",referencias="Boreal · C001",
                prioridade="Baixa",responsavel="Eva",dependencias=[])
    call("Eva",dict(action="Cadastrar",code="D01",key="boreal-1",reason="Cadastro fictício",
                    evidence="C001",content=ticket),project="Boreal")
    assert list(state("Teo","Boreal")["items"])==["D01"]
    step("Lia","Aprovar",2,status=403)
    first=step("Ana","Aprovar",2)
    assert step("Ana","Aprovar",2)==first
    call("Ana",dict(action="Aprovar",code="D01",expected=2,key="outra",
                    reason="obsoleta",evidence="teste"),409)
    print("0006 · leitura, cadastro, decisão, versão antiga, repetição e autoria OK")


def finish():
    assert state()["selection"]["enabled"] is False
    for v,(actor,action) in enumerate([("Lia","Planejar"),("Rui","Aprovar"),("Lia","Programar"),
            ("Rui","Aprovar"),("Lia","Integrar"),("Carla","Aprovar"),("Lia","Documentar")],3):
        step(actor,action,v)
    assert state()["items"]["D01"][-1]["state"]=="Elegível"
    assert "Congelar" in state()["options"]["D01"]
    # D02 must be reviewed and integrated again before a second QA decision.
    step("Lia","Retomar",9,"D02")
    step("Carla","Aprovar",10,"D02",409)
    for v,(actor,action) in enumerate([("Lia","Especificar"),("Ana","Aprovar"),("Lia","Planejar"),
           ("Rui","Aprovar"),("Lia","Programar"),("Rui","Aprovar"),("Lia","Integrar")],10):
        step(actor,action,v,"D02")
    step("Lia","Devolver",17,"D02",403)
    call("Carla",dict(action="Devolver",expected=17,code="D02",key="qa2",
         reason="Reteste · CSV incluiu C002",evidence="QA-02 · C002 inativo apareceu"))
    step("Lia","Retomar",1,"D03",409)
    order=dict(action="solicitar",code="D04",version=1,specialty="Analista")
    h=user("Lia")
    post("jobs/Aurora",order,h)
    for _ in range(40):
        j=post("jobs/Aurora",dict(order,action="listar"),h)[0]["jobs"][0]
        if j["state"]=="aguardando":
            assert j["audit"][-1]["saida"]["pergunta"]
            break
        time.sleep(0.5)
    else:
        raise AssertionError("Analista não perguntou")
    print("0007 desligada · D01 aprovada, D02 devolvida no reteste, D03 bloqueada, D04 com pergunta")


def toggle(rev=0,enabled=True):
    return dict(action="Ativar seleção" if enabled else "Desativar seleção",
                key="config-"+str(rev),reason="Validação local",expected=rev)


def verify():
    view=state()
    org=view["selection"]
    other=state("Teo","Boreal")
    assert org["enabled"] and org["ready"] and org["codes"]==["D01"]
    assert org["org"]!=other["selection"]["org"]
    assert not other["selection"]["enabled"] and other["selection"]["codes"]==[]
    assert other["items"]["D01"][-1]["content"]["problema"]=="Sol Verde"
    assert [v[-1]["state"] for v in view["items"].values()]==["Elegível","Devolvida","Bloqueada","Bloqueada"]
    assert [k for k,x in view["options"].items() if "Congelar" in x]==["D01"]
    call("Teo",dict(action="Consultar"),403)
    call("Lia",toggle(1,False),403)
    call("Davi",dict(toggle(0,False),key="obsoleta"),409)
    step("Davi","Congelar",18,"D02",409)
    step("Davi","Congelar",1,"D03",409)
    step("Davi","Congelar",1,"D04",409)
    print("Elegíveis",org["codes"],"organizações",org["org"],other["selection"]["org"])


if stage=="legacy":
    exercise()
elif stage=="partial":
    assert not state()["selection"]["ready"]
    call("Davi",toggle(),409)
    print("Ativação incompleta bloqueada")
elif stage=="off":
    finish()
elif stage=="verify":
    verify()
elif stage=="select":
    verify()
    selected=step("Davi","Congelar",10)
    assert selected["state"]=="Versão congelada" and state()["selection"]["codes"]==[]
    n=state()["selection"]["revision"]
    cmd=toggle(n,False)
    assert call("Davi",cmd)==call("Davi",cmd)
    assert not state()["selection"]["enabled"]
    assert "Validar" in state("Carla")["options"]["D01"]
    print("Congelamento manual v11 e retorno ao fluxo legado na cópia OK")
else:
    raise SystemExit("Etapa inválida")
