def buscar(registros, permissoes, nome="", situacao="Todos"):
    if "clientes.ler" not in permissoes:
        raise PermissionError
    alvo = {"Todos": None, "Ativo": True, "Inativo": False}[situacao]
    return [r for r in registros if nome.casefold() in r["nome"].casefold()
            and (alvo is None or r["ativo"] is alvo)]
