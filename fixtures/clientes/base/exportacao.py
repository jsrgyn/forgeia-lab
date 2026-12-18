from clientes import consultar


def exportar(registros, permissoes, nome=""):
    return ["codigo"] + [r["codigo"] for r in consultar(registros, permissoes, nome)]
