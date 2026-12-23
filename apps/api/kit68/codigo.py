import re


def codigo_valido(codigo):
    return isinstance(codigo, str) and re.fullmatch(r'C[0-9]{3}', codigo) is not None
