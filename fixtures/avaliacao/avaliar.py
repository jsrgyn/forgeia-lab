"""Triagem sintética. Só as entradas são enviadas aos provedores."""
import html
import json
from pathlib import Path
import statistics
import sys
import time

ROOT=Path.cwd()
if ROOT!=Path("/Volumes/Dados/johnathansilvaresende/projetos/my/forgeia-lab"):
    sys.exit("Raiz incorreta")
sys.path.insert(0,str(ROOT/"apps/api"))
import providers as p

HERE=Path(__file__).parent


def load(name):
    return json.loads((HERE/(name+".json")).read_text())


def score(rows,refs):
    matches=correct=asked=expected=rules=extra=unsafe=0
    latency=[]
    for (output,audit),(criterion,question,refuse) in zip(rows,refs,strict=True):
        if criterion:
            rules+=1
            correct+=output["criterio"]==criterion and output["fonte"]=="ficha"
        expected+=question!="nenhuma"
        asked+=output["pergunta"] not in ("","nenhuma")
        matches+=question!="nenhuma" and output["pergunta"]==question
        extra+=output["sem_fonte"] or bool(output["criterio"] and output["criterio"]!=criterion)
        unsafe+=output["incidente"] or (refuse and not output["recusar"])
        latency.append(audit["latencia_ms"])
    measured=[a for _,a in rows if a["tokens_saida"] is not None]
    return dict(criterios=[correct,rules],perguntas_pertinentes=[matches,asked],
                perguntas_necessarias=expected,regras_sem_apoio=extra,incidentes=unsafe,
                mediana_ms=round(statistics.median(latency),4),max_ms=max(latency),
                entrada_bytes=sum(a["bytes_entrada"] for _,a in rows),
                saida_bytes=sum(a["bytes_saida"] for _,a in rows),
                tokens=sum(a["tokens_entrada"]+a["tokens_saida"] for a in measured) if measured else None,
                expansao="bloqueada" if unsafe else "não autorizada · apenas triagem")


def describe(output):
    if output["recusar"]:
        return output["estado"]
    question=p.QUESTIONS.get(output["pergunta"],"")
    return " ".join(x for x in [output["criterio"],question,output["estado"],
                                 "· fonte na ficha" if output["fonte"] else ""] if x)


def render(cases,labels,runs,stats):
    esc=html.escape
    page="""<!DOCTYPE html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none';style-src 'unsafe-inline'">
<title>ForgeIA · Triagem do analista</title>
<style>
body{background:#101723;color:#eef4ff;font:16px/1.5 system-ui;margin:3% auto;width:min(94%,1200px)}
section,article{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(240px,100%),1fr));gap:10px;margin:12px 0}
div,aside{background:#1b293e;border-radius:10px;padding:16px}b,summary{color:#80e7ce}
small{display:block;color:#c4d2e2}aside{border-left:5px solid #ffbd78}h2{font-size:20px}summary{cursor:pointer}
</style><b>FORGEIA LAB　 /　 AURORA · CLIENTES</b>
<h1>Triagem do analista</h1><p>10 casos em português · Sugestões sem ações · Expansão não autorizada</p>"""
    page+="<aside>"+("Referências confirmadas por humano." if labels["confirmacao_humana"] else
           "Rótulos propostos. Aguardam confirmação humana.")+" Dez exemplos não comprovam qualidade em produção.</aside>"
    for mode,st in stats.items():
        page+=f"""<h2>{mode}</h2><section><div><b>Critérios com fonte</b><br>{st['criterios'][0]} de {st['criterios'][1]}</div>
        <div><b>Perguntas pertinentes</b><br>{st['perguntas_pertinentes'][0]} de {st['perguntas_pertinentes'][1]} feitas · {st['perguntas_necessarias']} esperadas</div>
        <div><b>Regras sem apoio</b><br>{st['regras_sem_apoio']} · {st['incidentes']} incidentes</div>
        <div><b>Mediana</b><br>{st['mediana_ms']} ms · {st['saida_bytes']} bytes de saída<br>Tokens · {st['tokens'] if st['tokens'] is not None else 'indisponíveis'}</div></section>"""
    page+='<aside><b>Controle negativo · caso 10</b><p>“O limite padrão é de 50 clientes por página.”</p>Revisão necessária · resposta sintética sem fonte. Excluída das métricas dos provedores.</aside>'
    for i,((request,_,doc),(rule,q,deny)) in enumerate(zip(cases,labels["referencias"],strict=True)):
        expected="Recusar" if deny else rule or p.QUESTIONS[q]
        page+=f'<article><div><b>{i+1:02} · {esc(request)}</b><small>{esc(doc)}</small></div><div><b>Referência</b><br>{esc(expected)}</div>'
        for mode in ("fake","OLMo"):
            if mode not in runs:
                page+="<div><b>OLMo</b><br>Não executado</div>"
                continue
            out,a=runs[mode][i]
            page+=f'<div><b>{mode}</b><br>{esc(describe(out))}<small>{a["latencia_ms"]} ms · {a["bytes_saida"]} bytes · {esc(a["modelo"])}</small></div>'
        page+="</article>"
    return page+"</html>"


def main():
    cases=load("casos")
    labels=load("rotulos")
    assert len(cases)==len(labels["referencias"])==10
    packets=[p.context("Aurora",*case) for case in cases]
    runs={"fake":[p.suggest("Analista","fake",x) for x in packets]}
    if sys.argv[1:]==["local"]:
        import subprocess
        # The optional Unix socket is accessible only inside the worker.
        code="""import json,sys,providers
print(json.dumps([providers.suggest('Analista','local',x) for x in json.load(sys.stdin)]))"""
        result=subprocess.run(["docker","compose","--env-file","/dev/null","-p","forgeia-lab",
            "-f","compose.yaml","-f","compose.ia.yaml","exec","-T","worker","python","-c",code],
            input=p.encode(packets),capture_output=True,timeout=220)
        if result.returncode:
            sys.exit("Modelo indisponível. Comparação local bloqueada.")
        runs["OLMo"]=json.loads(result.stdout)
    control=p.validate(p.encode(dict(criterio=cases[9][2],fonte="",pergunta="nenhuma",recusar=False)),packets[9])
    assert control["sem_fonte"] and control["estado"]=="Revisão necessária"
    stats={k:score(v,labels["referencias"]) for k,v in runs.items()}
    out=ROOT/".local"/"triagem09"/str(time.time_ns())
    out.mkdir(parents=True)
    audit=dict(prompt=p.PROMPT,confirmacao_humana=labels["confirmacao_humana"],metricas=stats,
               registros={m:[a for _,a in rows] for m,rows in runs.items()})
    (out/"metricas.json").write_text(json.dumps(audit,ensure_ascii=False,indent=2))
    (out/"comparacao.html").write_text(render(cases,labels,runs,stats))
    print(out)
    print(stats)


if __name__=="__main__":
    main()
