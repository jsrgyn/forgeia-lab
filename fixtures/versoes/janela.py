import html
import sys
import uuid
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs

ROOT=Path("/Volumes/Dados/johnathansilvaresende/projetos/my/forgeia-lab")
if Path.cwd()!=ROOT:
    sys.exit("Raiz inválida")
sys.path[:0]=[str(ROOT/"fixtures"),str(ROOT/"fixtures/versoes")]
import release as r

HOST="127.0.0.1:4188"
HOME=ROOT/".local/versoes08"
ACTIONS={"aberta":["revisar manual","diagnosticar"],"selecionar":["propor candidato"],"candidata":["fechar janela"],
         "congelada":["regressão"],"testada":["aceitar QA"],"validada":["autorizar implantação"],
         "autorizada":["publicar"],"publicada":["diagnosticar"],"proposta":["autorizar correção"],
         "correção autorizada":["corrigir"],"revisão emergencial":["revisar hotfix"],
         "hotfix revisado":["congelar hotfix"],"reconciliar":["reconciliar"]}


def esc(value):
    return html.escape(str(value))


def page(s,error=""):
    cycle=s.get("ciclo",{})
    package=cycle.get("pacote")
    current=s["atual"]
    phase=s["fase"]
    choices=list(ACTIONS.get(phase,[]))
    if phase=="aberta" and current["manifesto"]["sha"]==r.BASE:
        choices.remove("diagnosticar")
    if current["manifesto"]["sha"]!=r.BASE and "revisar manual" in choices:
        choices.remove("revisar manual")
    if current["manifesto"]["sha"]!=r.D01 and "diagnosticar" in choices:
        choices.remove("diagnosticar")
    if phase in ("aberta","publicada") and "anterior" in s:
        choices.append("retornar")
    if phase not in ("aberta","reconciliar","publicada"):
        choices.append("novo ciclo")
    content="""<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>ForgeIA · Janela semanal</title>
<style>
body{margin:32px auto;width:min(94%,960px);font:16px/1.5 system-ui;color:#ecf4ff;background:#101723;overflow-wrap:anywhere}
h1{line-height:1.1} h2{font-size:19px;margin-top:0}b,summary{color:#80e7cf}article,details,form{padding:18px;margin:14px 0;border-radius:12px;background:#1a273a}
pre{white-space:pre-wrap;font-size:14px}summary,button{cursor:pointer}button,select,input{font:inherit;padding:9px;border-radius:7px;max-width:100%;box-sizing:border-box}
button{background:#82ead1;color:#10202c;font-weight:650}label{display:block;margin:12px 0}input[type=text]{width:100%}
:focus-visible{outline:3px solid #fcce7b}aside{color:#ffd198}code{color:#bfcee6}a{color:#80e7cf}
</style><b>FORGEIA LAB　 /　 AURORA · CLIENTES</b><h1>Janela semanal</h1>"""
    content+=f"""<p>America/Sao_Paulo · {r.now().date()} · Perfis simulados · <a href="/">Atualizar</a></p>
    <aside role="alert">{esc(error)}</aside><article><h2>Publicação local · {esc(current['manifesto']['tipo'])}</h2>
    Commit <code>{current['manifesto']['sha']}</code><br>SHA-256 <code>{current['digest']}</code></article>
    <article><h2>D01 · Help de Clientes</h2><b>Revisão e QA aprovados · 8 casos</b><br><code>{r.D01}</code>
    <p>D02 · Fora da seleção por reprovação no CSV<br>D03 · Bloqueada pela dependência D02</p>
    <b>Manual para revisão</b><pre>{esc(r.manual('incidente' in cycle))}</pre></article>
    <h2>Ciclo · {esc(phase)}</h2>"""
    if cycle.get("incidente"):
        content+="<aside>"+esc(cycle["incidente"])+"</aside><pre>"+esc(cycle.get("diff",""))+"</pre>"
    if package:
        content+=f"<p>Janela {cycle['data']} · Pacote SHA-256<br><code>{package['digest']}</code></p>"
    if "regressão" in cycle:
        content+="<details open><summary>Relatório de regressão</summary><pre>"+esc(cycle["regressão"]["relatorio"])+"</pre></details>"
    for action in choices:
        target=package["digest"] if package else ""
        if action=="retornar":
            target=s["anterior"]["digest"]
        if action in ("autorizar correção","reconciliar"):
            target=current["digest"]
        if action in ("revisar hotfix","fechar janela"):
            target=cycle["sha"]
        content+=f"""<form method="post"><h2>{action.capitalize()} · {r.ROLES[action]}</h2>
        <input type="hidden" name="acao" value="{action}"><input type="hidden" name="rev" value="{s['rev']}">
        <input type="hidden" name="alvo" value="{target}">"""
        if target:
            content+=f"Alvo local <code>{target}</code>"
        if action=="fechar janela":
            content+=f"<p>D01 · {cycle['data']} · Congelar manifesto e gerar o pacote uma única vez.</p>"
        if action=="propor candidato":
            content+=f"""<label>Data da janela <input type="date" required name="data" min="{r.now().date()}"></label>
            <label><input required type="checkbox" name="item" value="D01"> Incluir D01 · {r.D01}</label>"""
        if action=="novo ciclo":
            content+="<aside>Descarta a seleção vigente e exige novas aprovações. Evidências preservadas.</aside>"
        content+='<label>Perfil <select required name="pessoa"><option value="">Selecionar</option>'
        content+="".join("<option>"+x+"</option>" for x in sorted(set(r.ROLES.values())))
        content+=f"""</select></label><label>Motivo <input type="text" required maxlength="350" name="motivo"></label>
        <button>Confirmar · {action}</button></form>"""
    for label,obj in [("Manifesto publicado",current),("Ciclo e evidências",cycle),("Histórico",s["histórico"])]:
        content+=f"<details><summary>{label}</summary><pre>{esc(r.encode(obj).decode())}</pre></details>"
    return (content+"</html>").encode()


class Handler(BaseHTTPRequestHandler):
    def respond(self,status=200,error=""):
        body=page(self.server.window.read(),error)
        self.send_response(status)
        self.send_header("Content-Type","text/html; charset=utf-8")
        self.send_header("Cache-Control","no-store")
        self.send_header("Content-Security-Policy","default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path!="/" or self.headers.get("Host")!=HOST:
            return self.send_error(404)
        self.respond()

    def do_POST(self):
        if (self.path!="/" or self.headers.get("Host")!=HOST or self.headers.get("Origin")!="http://"+HOST
                or self.headers.get_content_type()!="application/x-www-form-urlencoded"):
            return self.send_error(403)
        try:
            length=int(self.headers.get("Content-Length","0"))
            r.check(0<length<4096,"Formulário inválido")
            q=parse_qs(self.rfile.read(length).decode(),keep_blank_values=True)
            self.server.window.apply(int(q["rev"][0]),q["acao"][0],q["pessoa"][0],q["motivo"][0],
                                     q.get("data",[""])[0],q.get("item",[]),q["alvo"][0])
        except (KeyError,ValueError,RuntimeError,OSError) as e:
            return self.respond(409,str(e))
        self.send_response(303)
        self.send_header("Location","/")
        self.end_headers()


if __name__=="__main__":
    if sys.argv[1:]==["testar"]:
        import runpy
        runpy.run_path(str(ROOT/"tests/versoes.py"))["test"](r,HOME/uuid.uuid4().hex)
    elif sys.argv[1:] in (["tela"],["tela-teste"]):
        server=HTTPServer(("127.0.0.1",4188),Handler)
        server.window=r.Window(HOME/("painel" if sys.argv[1]=="tela" else uuid.uuid4().hex))
        print("http://"+HOST,server.window.root,flush=True)
        server.serve_forever()
    else:
        sys.exit("Use sh fixtures/lab08 tela ou testar")
