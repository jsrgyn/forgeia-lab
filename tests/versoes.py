from copy import deepcopy


def test(r,root):
    print(root,flush=True)
    w=r.Window(root)
    today=r.now().date()
    def act(action,person=None,why="Decisão simulada",**kw):
        s=w.read()
        c=s.get("ciclo",{})
        kw.setdefault("target",c.get("pacote",{}).get("digest",""))
        return w.apply(s["rev"],action,person or r.ROLES[action],why,**kw)

    def deny(fn,msg):
        try:
            fn()
        except ValueError as error:
            assert msg in str(error),error
            print("Bloqueado",error)
        else:
            raise AssertionError(msg)

    catalog=r.inputs()["catalog"]
    for code in ["D02","D03"]:
        deny(lambda:r.resolve(["D01",code],catalog,{}),"reprovada" if code=="D02" else "ausente")
    for field,value,message in [("deps",["D02"],"Ciclo"),("sha",r.D01,"compartilhado"),
                                ("paths",["help_config.py"],"Conflito"),("migration",["remover"],"incompatível")]:
        items=deepcopy(catalog)
        items["D02"].update(ok=True,sha="outra")
        items["D01" if field=="deps" else "D02"][field]=value
        deny(lambda:r.resolve(["D01","D02"],items,{}),message)
    initial=w.read()["atual"]
    deny(lambda:act("fechar janela"),"ordem")
    def weekly(day):
        act("revisar manual")
        deny(lambda:act("propor candidato",day=str(day),chosen=[]),"vazia")
        act("propor candidato",day=str(day),chosen=["D01"])
        return act("fechar janela",target=r.D01)
    def approve():
        deny(lambda:act("autorizar implantação"),"ordem")
        act("regressão")
        act("aceitar QA")
        deny(lambda:act("autorizar implantação",target="0"*64),"Digest")
        act("autorizar implantação")
    weekly(today+r.dt.timedelta(days=1))
    approve()
    deny(lambda:act("publicar"),"Janela")
    act("novo ciclo")
    s=weekly(today)
    pkg=s["ciclo"]["pacote"]
    assert pkg["manifesto"]["demandas"]=={"D01":r.D01}
    approve()
    altered=root/"copia-alterada.zip"
    altered.write_bytes((root/(pkg["digest"]+".zip")).read_bytes()+b"alterada")
    deny(lambda:act("publicar",copy=altered),"SHA-256")
    assert w.read()["atual"]==initial
    deny(lambda:act("publicar"),"ordem")
    act("novo ciclo")
    pkg=weekly(today)["ciclo"]["pacote"]
    approve()
    released=act("publicar")
    assert released["atual"]==pkg
    print("Publicação",pkg["digest"])
    hot=r.Window(root/"suporte")
    # Fluxo independente de suporte usando cópias intactas da versão publicada.
    import shutil
    for artifact in [initial,pkg]:
        src=root/(artifact["digest"]+".zip")
        shutil.copyfile(src,hot.root/src.name)
    hot.save(released)
    restored=act("retornar",target=initial["digest"])
    assert restored["atual"]==initial
    print("Retorno",initial["digest"])
    result=r.recovery(root/"banco")
    r.f.write(root/"banco/relatorio.json",r.encode(result).decode())
    print(result)
    w=hot
    act("diagnosticar")
    deny(lambda:act("corrigir"),"ordem")
    act("autorizar correção",target=pkg["digest"])
    deny(lambda:act("corrigir","Eva"),"Papel")
    c=act("corrigir")["ciclo"]
    deny(lambda:act("congelar hotfix"),"ordem")
    act("revisar hotfix",target=c["sha"])
    act("congelar hotfix")
    deny(lambda:act("publicar"),"ordem")
    approve()
    act("publicar")
    before=r.git("rev-parse","homologacao")
    s=act("reconciliar")
    assert r.git("rev-parse","homologacao")==before
    print("Hotfix",s["atual"]["digest"],list(s["ciclo"]["reconciliação"]))
    assert act("retornar",target=pkg["digest"])["atual"]==pkg
    assert act("retornar",target=initial["digest"])["atual"]==initial
