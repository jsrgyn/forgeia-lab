"""Help de Clientes. A autorização antecede qualquer consulta."""
from help_config import FILTROS


def consultar(registros, permissoes, nome="", situacao="Todos"):
    if "clientes.ler" not in permissoes:
        raise PermissionError("Consulta de clientes negada")
    if situacao not in FILTROS:
        raise ValueError("Situação inválida")
    ativo = FILTROS[situacao]
    return [r for r in registros if nome.casefold() in r["nome"].casefold()
            and (ativo is None or r["ativo"] is ativo)]
