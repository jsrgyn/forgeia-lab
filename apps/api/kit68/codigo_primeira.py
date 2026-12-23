def codigo_valido(codigo):
    codigo = codigo.strip().upper()
    return len(codigo) == 4 and codigo[0] == 'C' and codigo[1:].isdigit()
