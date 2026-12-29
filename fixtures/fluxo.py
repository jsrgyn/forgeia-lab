"""Simulador local de PR. Não altera a fila do portal."""
import datetime as dt
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import uuid

ROOT = Path("/Volumes/Dados/johnathansilvaresende/projetos/my/forgeia-lab")
if Path.cwd() != ROOT or Path(__file__).resolve() != ROOT / "fixtures/fluxo.py":
    raise SystemExit("Raiz incorreta")
F = ROOT / "fixtures"
sys.path.insert(0, str(F))
from isolado import executar

RUNS = F / "execucoes"
FILES = ("clientes.py", "exportacao.py", "help_config.py")
ALLOWED = {"D01": "help_config.py", "D02": "exportacao.py"}
ROLES = {"autorizar": "Ana", "planejar": "Lia", "aprovar": "Rui", "programar": "Lia",
         "revisar": "Rui", "integrar": "Lia", "testar": "Carla", "decidir": "Carla"}
ORDER = list(ROLES)
ROLES["devolver"] = "Rui"


def check(condition, error):
    if not condition:
        raise ValueError(error)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def sources(folder):
    return {p.name: p.read_text() for p in sorted((F / "clientes" / folder).glob("*.py"))}


BASE, EXAMPLES = sources("base"), sources("exemplos")
PIN = digest(json.dumps([BASE, EXAMPLES], sort_keys=True).encode())
check(PIN == "e61f70a0ee3c114c8adc474e404c09d9aff0a25596be958b225018ef70c8d173", "Fontes diferentes das previstas no exercício")


def git(repo, *args, permit=""):
    env = dict(os.environ, FORGEIA_INTEGRAR=permit)
    result = subprocess.run(["git", "-C", str(repo), *args], text=True, capture_output=True,
                            timeout=15, env=env)
    check(not result.returncode, result.stderr or "Git recusou a operação")
    return result.stdout.rstrip("\n")


def write(path, text):
    with path.open("x") as out:
        out.write(text)


def init():
    name = uuid.uuid4().hex[:10]
    root = RUNS / name
    check(root.resolve() == root, "Destino inválido")
    root.mkdir(parents=True)
    repo = root / "clientes"
    repo.mkdir()
    git(repo, "init", "-b", "master")
    git(repo, "config", "user.name", "Lia Lab")
    git(repo, "config", "user.email", "lia@forgeia.invalid")
    for key, text in BASE.items():
        write(repo / key, text)
    git(repo, "add", "--", *FILES)
    git(repo, "commit", "-m", "Base fictícia de Clientes")
    git(repo, "branch", "homologacao")
    hook = repo / ".git/hooks/reference-transaction"
    write(hook, (F / "proteger").read_text())
    hook.chmod(0o755)
    check(not git(repo, "remote"), "Remoto proibido")
    return name


def proposal(code, mode):
    file = ALLOWED[code]
    text = EXAMPLES[file]
    if code == "D01":
        choices = {name: len(EXAMPLES[name].splitlines())
                   for name in ("help_config.py", "extensao.py", "propria.py")}
        native = BASE["clientes.py"]
        check(all(marker in native for marker in ('"clientes.ler"', 'nome.casefold()',
              'FILTROS[situacao]', 'r["ativo"] is ativo')), "Help sem suporte nativo")
        check(min(choices, key=choices.get) == file, "Reavaliar custo das alternativas")
        evidence = ("Analista · configurar o Help. clientes.py já verifica clientes.ler, usa "
                    "casefold na busca e compara ativo com FILTROS[situacao]. A base só oferece Todos. "
                    "help_config.py acrescenta dois valores em uma linha. extensao.py repetiria o "
                    "filtro e propria.py repetiria também autorização e busca. Validar com os oito casos de QA. "
                    "Linhas por alternativa · " + ", ".join(f"{k} ({v})" for k,v in choices.items()))
    else:
        evidence = ("Analista · reutilizar consultar com Ativo no CSV. A base exporta Todos. "
                    "Não duplicar a busca ou a autorização.")
        if mode == "falha":
            text = text.replace('"Ativo"', '"Todos"')
            evidence += " Ensaio negativo autorizado somente nesta fixture. Trocar Ativo por Todos."
    return file, text, evidence


def snapshot(repo, sha):
    check(set(git(repo, "ls-tree", "-r", "--name-only", sha).splitlines()) == set(FILES),
          "Árvore fora do escopo")
    return {key: git(repo, "show", sha + ":" + key) + "\n" for key in FILES}


def weekly(events):
    selected = {}
    for e in events:
        if e["acao"] in ("integrar", "reprovado", "defeito"):
            selected.pop(e["codigo"], None)
        if e["acao"] == "aceite":
            selected[e["codigo"]] = e["sha"]
    return selected


def events_at(root):
    return [json.loads(p.read_text()) for p in sorted(root.glob("*.json"))]


def step(root, code, action, actor, reason, mode="normal"):
    repo = root / "clientes"
    check(code in ALLOWED and actor == ROLES.get(action) and reason.strip(), "Papel ou motivo inválido")
    check(not git(repo, "remote"), "Remoto proibido")
    events = events_at(root)
    own = [e for e in events if e["codigo"] == code]
    last = own[-1] if own else {}
    gate = "revisar" if action == "devolver" else action
    check(gate == last.get("proxima", "autorizar"), "Etapa fora de ordem")
    version = last.get("versao", 0) + (action == "autorizar")
    if action != "autorizar":
        mode = last["modo"]
    check(mode == "normal" or (code == "D02" and mode == "falha"), "Modo inválido")
    file, text, evidence = proposal(code, mode)
    tag = f"{code}-v{version}"
    folder = root / tag
    head = git(repo, "rev-parse", "homologacao")
    if action == "autorizar":
        check(not events or events[-1]["proxima"] == "autorizar", "Finalize o PR pendente")
        check(code == "D01" or "D01" in weekly(events), "D02 exige Help aceito")
        check(snapshot(repo, head)[file] != text, "Alteração já integrada")
        folder.mkdir()
        state = dict(base=head, modo=mode, versao=version, codigo=code, projeto="Aurora",
                     modulo="Clientes", ambiente="fixture local", fontes=PIN)
    else:
        state = {k: last[k] for k in ("base","modo","versao","codigo","projeto","modulo",
                 "ambiente","fontes","plano","sha","patch","aprovado") if k in last}
    check(state["fontes"] == PIN, "Plano desatualizado")
    base = state["base"]
    check(head == (state["sha"] if action in ("testar","decidir") else base),
          "Homologação mudou. Não integrar base antiga")
    expected = snapshot(repo, base)
    check(expected["clientes.py"] == BASE["clientes.py"] and
          expected["help_config.py"] == (BASE if code=="D01" else EXAMPLES)["help_config.py"] and
          expected["exportacao.py"] in (BASE["exportacao.py"], EXAMPLES["exportacao.py"],
                                        proposal("D02","falha")[1]), "Base não prevista")
    expected[file] = text
    next_action = ORDER[(ORDER.index(gate)+1) % len(ORDER)]
    branch = "demanda/" + tag
    work = folder / "trabalho"
    extra = {}
    if action == "planejar":
        check(snapshot(repo, base) != expected, "Alteração já integrada")
        state["plano"] = digest((base + file + text + evidence).encode())
        extra["parecer"] = evidence
        write(folder / "plano.md", f"# {tag} · {file}\n\n{evidence}\n\nBase {base}\n\nPlano {state['plano']}\n")
    if action == "aprovar":
        check(reason.startswith(state["plano"]+" ") and reason[65:].strip(), "Informe hash do plano e parecer")
    if action == "programar":
        check(state["plano"] == digest((base + file + text + evidence).encode()), "Plano divergente")
        git(repo, "worktree", "add", "-b", branch, str(work), base)
        check(not (work / file).is_symlink(), "Link não permitido")
        (work / file).write_text(text)
        git(work, "add", "--", file)
        git(work, "commit", "-m", tag + " · " + reason)
        state["sha"] = git(work, "rev-parse", "HEAD")
    if "sha" in state:
        sha = state["sha"]
        check(git(repo,"rev-parse",branch) == sha and git(repo,"rev-parse",sha+"^") == base
              and snapshot(repo, sha) == expected, "SHA ou árvore diferente do plano")
        check(git(repo,"diff","--name-only",base,sha) == file, "Patch fora da lista permitida")
        patch = git(repo, "diff", "--no-ext-diff", "--no-textconv", base, sha, "--", file) + "\n"
        path = folder / "PR.patch"
        if action == "programar":
            write(path, patch)
            state["patch"] = digest(patch.encode())
        check(path.read_text() == patch and state["patch"] == digest(patch.encode()), "Diff alterado")
    if gate == "revisar":
        check(reason.startswith(sha + " ") and reason[len(sha):].strip(), "Informe SHA e parecer")
    if action == "devolver":
        next_action = "autorizar"
    if action == "integrar":
        git(repo, "update-ref", "refs/heads/homologacao", sha, base, permit=base+":"+sha)
    if action == "testar":
        report = executar(code, expected)
        state["aprovado"] = report["aprovado"]
        extra["qa"] = report
        write(folder / "QA.txt", sha + "\n" + report["relatorio"])
        if not state["aprovado"]:
            action = "defeito"
            next_action = "autorizar"
            extra["defeito"] = "BUG-" + tag
            write(folder / "defeito.md", f"# BUG-{tag}\n\nSHA {sha}\n\nRevisão, integração e QA obrigatórios em nova versão.\n\n" + report["relatorio"])
    if action == "decidir":
        check(state["aprovado"] and reason.startswith(sha+" ") and reason[len(sha):].strip(),
              "QA requer relatório aprovado, SHA e parecer")
        action = "aceite"
    event = dict(state, acao=action, pessoa=actor, motivo=reason, proxima=next_action,
                 data=dt.datetime.now(dt.timezone.utc).isoformat(), **extra)
    event["semanal"] = weekly(events+[event])
    event["homologacao"] = git(repo, "rev-parse", "homologacao")
    write(root / f"{len(events)+1:04}-{tag}-{action}.json",
          json.dumps(event, ensure_ascii=False, indent=2)+"\n")
    return event


def main(args):
    RUNS.mkdir(exist_ok=True)
    check(RUNS.resolve() == RUNS, "Diretório inválido")
    with (RUNS / ".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if args == ["iniciar"]:
            print(init())
        elif args == ["ensaio"]:
            import runpy
            runpy.run_path(str(ROOT / "tests/fixture07.py"))["ensaio"](sys.modules[__name__])
        else:
            check(args and re.fullmatch("[0-9a-f]{10}", args[0]), "Identificador inválido")
            root = RUNS / args[0]
            check(root.is_dir() and root.resolve() == root, "Ensaio inexistente")
            if len(args) == 1:
                for e in events_at(root):
                    print(e["codigo"],e["versao"],e["acao"],e["pessoa"],e["motivo"],e["semanal"])
            else:
                check(len(args) in (5, 6), "Use ID D01 ação pessoa 'motivo' [falha]")
                print(json.dumps(step(root,*args[1:]),ensure_ascii=False,indent=2))


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except (ValueError, RuntimeError) as exc:
        sys.exit(str(exc))
