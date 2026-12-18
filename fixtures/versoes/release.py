import datetime as dt
import io
import json
import sqlite3
import subprocess
import uuid
import zipfile
from pathlib import Path
from zoneinfo import ZoneInfo

import fluxo as f
from isolado import executar, QA

HERE = Path(__file__).parent
SOURCE = f.RUNS / "e37c934b98"
REPO = SOURCE / "clientes"
BASE = "5203204fae548d40684e836150a46eda0873e9c2"
D01 = "a53add8a37a457d57007b88a3177571fd7d0cbe3"
TZ = ZoneInfo("America/Sao_Paulo")
check = f.check
sha = f.digest
FILES = dict(f.BASE, **{"help_config.py": f.EXAMPLES["help_config.py"]})
FIX = FILES["clientes.py"].replace("nome.casefold()", "nome.strip().casefold()")
HOT = dict(FILES, **{"clientes.py": FIX})
NOTE = "HF01 · A busca ignora espaços externos e preserva os internos."
ROLES = {"propor candidato":"Davi", "revisar manual":"Rui", "fechar janela":"Davi", "regressão":"Carla",
         "aceitar QA":"Carla", "autorizar implantação":"Davi", "publicar":"Davi",
         "retornar":"Davi", "novo ciclo":"Davi", "diagnosticar":"Eva",
         "autorizar correção":"Ana", "corrigir":"Lia", "revisar hotfix":"Rui",
         "congelar hotfix":"Davi", "reconciliar":"Rui"}


def now():
    return dt.datetime.now(TZ)


def encode(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, indent=2).encode()


def git(*args, data=None):
    result = subprocess.run(["git","-C",str(REPO),*args],input=data,capture_output=True,timeout=10)
    check(result.returncode == 0, "Git local recusou a operação")
    return result.stdout.decode().strip()


def commit(parent, content, ref):
    # Criar objetos locais sem checkout, sem alterar branches do exercício.
    lines = []
    for path in sorted(f.FILES):
        blob = git("hash-object","-w","--stdin",data=content[path].encode())
        lines.append(f"100644 blob {blob}\t{path}\n")
    tree = git("mktree",data="".join(lines).encode())
    rev = git("commit-tree",tree,"-p",parent,"-m","HF01 · normalizar busca")
    git("update-ref","refs/lab08/"+ref,rev,"0"*40)
    return rev


def resolve(chosen, catalog, published):
    check(chosen and len(set(chosen)) == len(chosen), "Seleção vazia ou duplicada")
    done, visiting, paths, commits = set(), set(), set(), set()
    def visit(code):
        if code in done:
            return
        check(code not in visiting, "Ciclo de dependências")
        check(code in catalog, "Dependência desconhecida")
        visiting.add(code)
        item = catalog[code]
        for dep in item["deps"]:
            visit(dep)
        visiting.remove(code)
        check(code in chosen or published.get(code) == item["sha"] and item["sha"],
              "Dependência ausente · "+code)
        check(item["ok"], "Revisão ou QA ausente ou reprovada · "+code)
        check(item["sha"] not in commits, "Commit compartilhado")
        commits.add(item["sha"])
        if code in chosen:
            check(not paths.intersection(item["paths"]), "Conflito de arquivos")
            paths.update(item["paths"])
            check(item["migration"] in ([],["expandir"],["expandir","preencher"]),
                  "Migração incompatível")
        done.add(code)
    for code in chosen:
        visit(code)
    return sorted(done)


def manual(hot=False):
    return (HERE/"manual.md").read_text() + (NOTE+"\n" if hot else "")


def inputs():
    events = f.events_at(SOURCE)
    approved = f.weekly(events)
    evidence = [e for e in events if e["codigo"]=="D01" and e["versao"]==1]
    check(len(evidence)==8 and approved.get("D01")==D01, "D01 sem aceite vigente")
    patch = (SOURCE/"D01-v1/PR.patch").read_bytes()
    for e,action,person in zip(evidence[4:],["revisar","integrar","testar","aceite"],
                               ["Rui","Lia","Carla","Carla"]):
        check((e["acao"],e["pessoa"],e["sha"],e["base"],e["patch"]) ==
              (action,person,D01,BASE,sha(patch)), "Evidência divergente")
    qa = evidence[6]["qa"]
    check(qa["aprovado"] and evidence[7]["aprovado"] and qa["oraculo"]==QA and
          (SOURCE/"D01-v1/QA.txt").read_text()==D01+"\n"+qa["relatorio"],"QA sem prova")
    check(git("rev-parse",D01+"^")==BASE and f.snapshot(REPO,D01)==FILES
          and git("diff",BASE,D01)+"\n"==patch.decode(), "Conflito com a base")
    dna = json.loads((HERE/"dna.json").read_text())
    catalog = {}
    for code,deps in dna["dependencias"].items():
        catalog[code]=dict(deps=deps,sha=approved.get(code),ok=code=="D01",
                           paths=[f.ALLOWED.get(code,"")],migration=dna["migracoes"].get(code,[]))
    tracked = [HERE/"dna.json",HERE/"manual.md",HERE/"release.py",HERE/"janela.py",
               f.F/"qa/casos.py",f.F/"qa/emergencia.py",f.F/"isolado.py",f.F/"fluxo.py"]
    fingerprint = sha(encode([events,[sha(p.read_bytes()) for p in tracked]]))
    return dict(dna=dna,catalog=catalog,origem=fingerprint,provas=sha(encode(evidence)))


def pack(root, manifest, files, doc):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf,"w") as archive:
        for key,value in files.items():
            archive.writestr(key,value)
        archive.writestr("manifesto.json",encode(manifest))
        archive.writestr("manual.md",doc)
    raw = buf.getvalue()
    digest = sha(raw)
    with (root/(digest+".zip")).open("xb") as out:
        out.write(raw)
    return dict(digest=digest,manifesto=manifest)


def verify(root, artifact, copy=None):
    digest = artifact["digest"]
    raw = (copy or root/(digest+".zip")).read_bytes()
    check(sha(raw)==digest,"SHA-256 divergente. Publicação bloqueada")
    m = artifact["manifesto"]
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        check(z.read("manifesto.json")==encode(m),"Manifesto alterado")
        files={name:z.read(name).decode() for name in f.FILES}
        check(sha(z.read("manual.md"))==m["manual"],"Manual alterado")
    expected = {"base":f.BASE,"semanal":FILES,"emergência":HOT}[m["tipo"]]
    check(files==expected and f.snapshot(REPO,m["sha"])==expected,"Árvore divergente")
    return files


def recovery(root):
    root.mkdir()
    live = sqlite3.connect(root/"ensaio.db")
    backup = sqlite3.connect(root/"backup.db")
    restored = sqlite3.connect(root/"restaurado.db")
    live.execute("CREATE TABLE clientes(codigo TEXT PRIMARY KEY, nome TEXT, ativo INTEGER)")
    live.executemany("INSERT INTO clientes VALUES (?,?,?)",[("C001","Lua Azul",1),("C002","Lua Nova",0)])
    live.commit()
    def dump(db):
        return sha("\n".join(db.iterdump()).encode())
    before = dump(live)
    live.backup(backup)
    # Expansão aditiva e preenchimento separados. Leitores antigos continuam válidos.
    live.execute("ALTER TABLE clientes ADD COLUMN situacao TEXT")
    live.commit()
    live.execute("UPDATE clientes SET situacao=CASE ativo WHEN 1 THEN 'Ativo' ELSE 'Inativo' END")
    live.commit()
    sql = "SELECT codigo,nome,ativo FROM clientes ORDER BY codigo"
    check(live.execute(sql).fetchall()==backup.execute(sql).fetchall(),"Leitor antigo incompatível")
    check(live.execute("SELECT situacao FROM clientes ORDER BY codigo").fetchall()==
          [("Ativo",),("Inativo",)],"Preenchimento inválido")
    live.execute("INSERT INTO clientes VALUES ('C003','Ensaio',1,'Ativo')")
    live.commit()
    backup.backup(restored)
    after = dump(restored)
    check(before==after and before!=dump(live) and restored.execute("PRAGMA integrity_check").fetchone()==("ok",),
          "Restauração divergente")
    result=dict(antes=before,restaurado=after,alterado=dump(live),dados=restored.execute(sql).fetchall())
    for db in (live,backup,restored):
        db.close()
    return result


class Window:
    def __init__(self, root):
        self.root = root
        check(root.resolve()==root,"Destino inválido")
        root.mkdir(parents=True,exist_ok=True)
        if not list(root.glob("*.json")):
            check(not git("remote") and git("rev-parse","master")==BASE and
                  f.snapshot(REPO,BASE)==f.BASE,"Base inicial inválida")
            doc="Versão inicial · busca por nome e permissão clientes.ler."
            initial=pack(root,dict(tipo="base",sha=BASE,demandas={},manual=sha(doc.encode())),f.BASE,doc)
            self.save(dict(atual=initial,fase="aberta",histórico=[],rev=0))

    def read(self):
        return json.loads(max(self.root.glob("*.json")).read_text())

    def save(self,s):
        path=self.root/f"{s['rev']:08}.json"
        tmp=self.root/(uuid.uuid4().hex+".tmp")
        with tmp.open("xb") as out:
            out.write(encode(s))
        check(not path.exists(),"Concorrência")
        tmp.rename(path)

    def apply(self,rev,action,person,reason,day="",chosen=(),target="",copy=None):
        try:
            return self._apply(rev,action,person,reason,day,chosen,target,copy)
        except (ValueError,FileNotFoundError) as err:
            state=self.read()
            if state["rev"]==rev and state["fase"] in ("congelada","testada","validada","autorizada"):
                cycle=state["ciclo"]
                try:
                    check(inputs()==cycle["entradas"],"Entradas alteradas")
                    verify(self.root,cycle["pacote"],copy)
                except (ValueError,FileNotFoundError):
                    state["fase"]="bloqueada"
                    state["histórico"].append(dict(ação="bloqueio de integridade",motivo=str(err),
                                                 data=now().isoformat(),ciclo=cycle["id"]))
                    state["rev"]+=1
                    self.save(state)
            raise

    def _apply(self,rev,action,person,reason,day,chosen,target,copy):
        s=self.read()
        check(s["rev"]==rev,"Tela desatualizada")
        check(action in ROLES and ROLES[action]==person and reason.strip(),"Papel ou motivo inválido")
        check(action=="propor candidato" or not day and not chosen,"Seleção congelada. Inicie novo ciclo")
        phase=s["fase"]
        current=s["atual"]
        base=current["manifesto"]
        cycle=s.get("ciclo",{})
        hot=bool(cycle.get("incidente"))
        package=cycle.get("pacote")
        stamp=now()
        today=stamp.date()
        def require(*phases):
            check(phase in phases,"Etapa fora de ordem")
        def fresh():
            check(cycle["base"]==current["digest"] and cycle["entradas"]==inputs(),
                  "Base ou evidências alteradas. Inicie novo ciclo")
            verify(self.root,current)
            if hot and "sha" in cycle:
                check(git("rev-parse","refs/lab08/"+cycle["id"])==cycle["sha"] and
                      git("rev-parse",cycle["sha"]+"^")==base["sha"],"Hotfix divergente")
            if package:
                if not hot:
                    check(git("rev-parse",cycle["ref"])==D01,"Candidato divergente")
                check(target==package["digest"],"Digest não corresponde à decisão")
                check(package["manifesto"]["janela"]==cycle["data"],"Data alterada")
                return verify(self.root,package,copy)
        def start():
            verify(self.root,current)
            return dict(id=uuid.uuid4().hex,base=current["digest"],entradas=inputs())
        if action=="novo ciclo":
            check(phase!="reconciliar","Reconciliação pendente")
            if not hot and cycle.get("data") and cycle["data"]<today.isoformat():
                s["última"]=cycle["data"]
            s.pop("ciclo",None)
            s["fase"]="aberta"
        elif action=="revisar manual":
            require("aberta")
            check(base["sha"]==BASE,"Sem novas demandas aprovadas")
            cycle=s["ciclo"]=start()
            cycle["manual"]=sha(manual().encode())
            cycle["revisão"]=dict(pessoa=person,motivo=reason,sha=D01)
            s["fase"]="selecionar"
        elif action=="propor candidato":
            require("selecionar")
            fresh()
            date=dt.date.fromisoformat(day)
            check(date>=today and day==date.isoformat(),"Janela vencida")
            check(not s.get("última") or date>=dt.date.fromisoformat(s["última"])+dt.timedelta(days=7),
                  "Aguarde a próxima janela semanal")
            codes=resolve(chosen,cycle["entradas"]["catalog"],base["demandas"])
            check(codes==["D01"] and git("rev-parse",D01+"^")==base["sha"],"Conflito com a base")
            # O único commit elegível já é filho direto do publicado. Preservar seu SHA revisado.
            ref="refs/lab08/candidatos/"+cycle["id"]
            git("update-ref",ref,D01,"0"*40)
            cycle.update(data=day,seleção=codes,ref=ref,sha=D01)
            s["fase"]="candidata"
        elif action=="diagnosticar":
            require("aberta","publicada")
            check(base["sha"]==D01,"O incidente exige D01 publicada")
            cycle=s["ciclo"]=start()
            diagnosis=executar("HF01",verify(self.root,current))
            check(not diagnosis["aprovado"] and "FAIL: test_espacos_externos" in diagnosis["relatorio"],
                  "Sintoma não reproduzido")
            cycle["diagnóstico"]=dict(diagnosis,digest=current["digest"])
            cycle["incidente"]="INC01 · espaços externos em ‘ Lua ’ impedem encontrar C001. Proposta HF01 · normalizar apenas as bordas."
            s["fase"]="proposta"
        elif action=="autorizar correção":
            require("proposta")
            fresh()
            check(target==current["digest"],"Base divergente")
            cycle["permissão"]=dict(proposta=cycle["incidente"],base=target,pessoa=person,motivo=reason)
            s["fase"]="correção autorizada"
        elif action=="corrigir":
            require("correção autorizada")
            fresh()
            check(cycle["permissão"]["base"]==current["digest"],"Sem autorização específica")
            cycle["sha"]=commit(base["sha"],HOT,cycle["id"])
            cycle["diff"]=git("diff",base["sha"],cycle["sha"])
            s["fase"]="revisão emergencial"
        elif action=="revisar hotfix":
            require("revisão emergencial")
            fresh()
            check(target==cycle["sha"] and f.snapshot(REPO,target)==HOT,"SHA emergencial divergente")
            cycle["revisão"]=dict(pessoa=person,sha=target,motivo=reason)
            cycle["manual"]=sha(manual(True).encode())
            s["fase"]="hotfix revisado"
        elif action in ("fechar janela","congelar hotfix"):
            require("hotfix revisado" if action=="congelar hotfix" else "candidata")
            fresh()
            source=cycle["entradas"]
            catalog=source["catalog"]
            if hot:
                check(not chosen and not day,"Seleção inesperada")
                selected={"HF01":cycle["sha"]}
                deps={**base["dependencias"],"HF01":["D01"]}
                check(base["demandas"].get("D01")==D01,"Dependência emergencial ausente")
                day=today.isoformat()
            else:
                day=cycle["data"]
                check(target==cycle["sha"]==D01 and git("rev-parse",cycle["ref"])==D01,"Candidato divergente")
                check(dt.date.fromisoformat(day)>=today,"Janela vencida")
                codes=resolve(cycle["seleção"],catalog,base["demandas"])
                selected={"D01":D01}
                deps={k:catalog[k]["deps"] for k in codes}
            candidate=next(iter(selected.values()))
            check(cycle["revisão"]["sha"]==candidate,"Revisão desatualizada")
            cycle["data"]=day
            manifest=dict(tipo="emergência" if hot else "semanal",janela=day,ciclo=cycle["id"],
                          base=base["sha"],anterior=current["digest"],sha=candidate,
                          demandas={**base["demandas"],**selected},dependencias=deps,
                          DNA=source["dna"],origem=source["origem"],provas=source["provas"],
                          manual=cycle["manual"],revisão=cycle["revisão"])
            package=cycle["pacote"]=pack(self.root,manifest,f.snapshot(REPO,candidate),manual(hot))
            s["fase"]="congelada"
        elif action=="regressão":
            require("congelada")
            files=fresh()
            qa=executar("HF01" if hot else "D01",files)
            banco=recovery(self.root/("banco-"+cycle["id"])) if not hot else None
            cycle["regressão"]=dict(qa,digest=target,sha=package["manifesto"]["sha"],banco=banco)
            s["fase"]="testada" if qa["aprovado"] else "bloqueada"
        elif action=="aceitar QA":
            require("testada")
            fresh()
            report=cycle["regressão"]
            check(report["digest"]==target and report["aprovado"],"Regressão inválida")
            cycle["QA"]=dict(pessoa=person,motivo=reason,digest=target,prova=sha(encode(report)))
            s["fase"]="validada"
        elif action=="autorizar implantação":
            require("validada")
            fresh()
            cycle["autorização"]=dict(pessoa=person,motivo=reason,digest=target,
                                      ambiente="laboratório",janela=cycle["data"],QA=cycle["QA"])
            s["fase"]="autorizada"
        elif action=="publicar":
            require("autorizada")
            fresh()
            auth=cycle["autorização"]
            check(auth["digest"]==target==auth["QA"]["digest"]==cycle["regressão"]["digest"]
                  and auth["QA"]["prova"]==sha(encode(cycle["regressão"]))
                  and auth["janela"]==now().date().isoformat()==cycle["data"],"Janela ou aprovação inválida")
            if not hot:
                resolve(list(package["manifesto"]["demandas"]),inputs()["catalog"],base["demandas"])
                s["última"]=cycle["data"]
            s.setdefault("retornos",[]).append(current)
            s["anterior"],s["atual"]=current,package
            s["fase"]="reconciliar" if hot else "publicada"
        elif action=="reconciliar":
            require("reconciliar")
            check(target==current["digest"],"Publicação divergente")
            verify(self.root,current)
            refs=git("for-each-ref","--format=%(refname:short)","refs/heads/demanda","refs/heads/homologacao")
            check("homologacao" in refs.splitlines(),"Homologação ausente")
            results={}
            for branch in refs.splitlines():
                parent=git("rev-parse",branch)
                files=f.snapshot(REPO,parent)
                check(files["clientes.py"]==FILES["clientes.py"],"Conflito de reconciliação · "+branch)
                files["clientes.py"]=FIX
                ref=uuid.uuid4().hex
                tip=commit(parent,files,ref)
                results[branch]=dict(base=parent,proposta=tip,ref="refs/lab08/"+ref,
                                     estado="aguarda revisão e integração humana")
            cycle["reconciliação"]=results
            s["fase"]="publicada"
        elif action=="retornar":
            require("publicada","aberta")
            check("anterior" in s and target==s["anterior"]["digest"]==base["anterior"],"Retorno inválido")
            verify(self.root,s["anterior"])
            s["atual"]=s.pop("anterior")
            s["retornos"].pop()
            if s["retornos"]:
                s["anterior"]=s["retornos"][-1]
            s.pop("ciclo",None)
            s["fase"]="aberta"
        else:
            raise ValueError("Ação desconhecida")
        s["rev"]+=1
        s["histórico"].append(dict(ação=action,perfil=person,motivo=reason,data=stamp.isoformat(),
                                    ciclo=cycle.get("id"),alvo=target,publicado=s["atual"]["digest"]))
        self.save(s)
        return s
