from clientes import consultar


def exportar(registros, permissoes, nome=""):
    selecionados = consultar(registros, permissoes, nome, "Ativo")
    return ["codigo"] + [r["codigo"] for r in selecionados]
