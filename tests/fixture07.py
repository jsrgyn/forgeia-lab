"""Somente no ensaio, interpretar os papéis fictícios em uma instância nova."""
import hashlib


def ensaio(f):
    name = f.init()
    root = f.RUNS / name
    repo = root / "clientes"
    print("Ensaio", name, flush=True)
    master = f.git(repo, "rev-parse", "master")

    def refused(fn):
        try:
            fn()
        except ValueError:
            return
        raise AssertionError("Operação indevida passou")

    def cycle(code, mode="normal"):
        def do(action, actor, reason):
            return f.step(root, code, action, actor, reason, mode)
        do("autorizar","Ana","Escopo sintético autorizado para " + mode)
        plan = do("planejar","Lia","Usar recurso nativo com testes separados")
        refused(lambda: do("programar","Lia","sem aprovação"))
        refused(lambda: do("aprovar","Lia","autoria"))
        refused(lambda: do("aprovar","Rui","plano sem hash"))
        do("aprovar","Rui",plan["plano"]+" Plano conferido")
        pr = do("programar","Lia","Aplicar somente o plano aprovado")
        sha = pr["sha"]
        tag = code + "-v" + str(pr["versao"])
        patch = (root/tag/"PR.patch").read_text()
        assert patch.count("diff --git") == 1 and ("b/"+f.ALLOWED[code]) in patch
        print(tag, sha, patch, flush=True)
        for target in ("master","homologacao"):
            refused(lambda: f.git(repo,"update-ref","refs/heads/"+target,sha))
        refused(lambda: do("integrar","Lia","sem revisão"))
        refused(lambda: do("revisar","Lia",sha+" autor"))
        refused(lambda: do("revisar","Rui",master+" SHA antigo"))
        do("revisar","Rui",sha+" Diff limitado ao arquivo aprovado. "+mode)
        refused(lambda: do("testar","Carla","sem integração"))
        do("integrar","Lia","Avanço direto do SHA revisado")
        refused(lambda: do("decidir","Carla",sha+" sem testes"))
        refused(lambda: do("testar","Rui","revisor"))
        result = do("testar","Carla","Executar oráculo independente")
        print(result["qa"]["relatorio"], flush=True)
        assert f.git(repo,"rev-parse","homologacao") == sha
        if mode == "falha":
            assert not result["aprovado"] and result["defeito"] == "BUG-D02-v2"
            assert "FAILED (failures=2)" in result["qa"]["relatorio"]
            refused(lambda: do("decidir","Carla",sha+" reaproveitar parecer"))
            refused(lambda: do("integrar","Lia","reintegrar"))
            refused(lambda: do("testar","Carla","retestar"))
            return result
        assert result["aprovado"]
        return do("decidir","Carla",sha+" Casos independentes aprovados")
    first = cycle("D01")
    good = cycle("D02")
    assert good["semanal"] == {"D01":first["sha"],"D02":good["sha"]}
    prior = {p:hashlib.sha256(p.read_bytes()).digest() for p in
             [*root.glob("*.json"),*root.glob("*-v1/QA.txt"),*root.glob("*-v1/PR.patch")]}
    bad = cycle("D02","falha")
    assert bad["semanal"] == {"D01":first["sha"]}
    assert all(hashlib.sha256(p.read_bytes()).digest()==h for p,h in prior.items())
    assert f.git(repo,"rev-parse","master") == master
    assert not f.git(repo,"remote")
    assert f.git(repo,"merge-base","--is-ancestor",good["sha"],bad["sha"]) == ""
    print("Seleção",list(good["semanal"]),"→",list(bad["semanal"]),bad["defeito"])
    print(len(prior),"evidências preservadas. Sem reversão. Master intacta. Sem remoto.")
    # A versão corretiva só pode avançar com outra revisão. Recusa manual mantém homologação.
    def fix(action, actor, reason):
        return f.step(root, "D02", action, actor, reason)
    fix("autorizar","Ana","Ensaiar revisão da correção em branch isolada")
    plan = fix("planejar","Lia","Restabelecer somente ativos")
    fix("aprovar","Rui",plan["plano"]+" Plano de correção conferido")
    pr = fix("programar","Lia","Correção candidata")
    refused(lambda: fix("integrar","Lia","Sem revisão da correção"))
    fix("devolver","Rui",pr["sha"]+" Exercício de recusa antes de integrar")
    refused(lambda: fix("integrar","Lia","PR devolvido"))
    assert f.git(repo,"rev-parse","homologacao") == bad["sha"]
    assert f.weekly(f.events_at(root)) == first["semanal"]
    print("Recusa da correção isolada OK, sem integração ou retorno à seleção")
