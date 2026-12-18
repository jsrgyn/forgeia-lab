from clientes import consultar


def buscar(registros, permissoes, nome="", situacao="Todos"):
    alvo = {"Todos": None, "Ativo": True, "Inativo": False}[situacao]
    return [r for r in consultar(registros, permissoes, nome)
            if alvo is None or r["ativo"] is alvo]
