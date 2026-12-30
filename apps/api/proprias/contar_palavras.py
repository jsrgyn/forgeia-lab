"""Exemplo de ferramenta própria: copie este arquivo, troque o nome e a função. O código roda isolado, sem rede e sem banco."""
FERRAMENTA = {
    'nome': 'contar_palavras',
    'rotulo': 'Contar palavras',
    'descricao': 'Conta as palavras de um texto e diz quais mais se repetem.',
    'entrada': {
        'type': 'object',
        'properties': {'texto': {'type': 'string', 'maxLength': 20000, 'description': 'O texto a contar'}},
        'required': ['texto'],
        'additionalProperties': False,
    },
    'saida': {
        'type': 'object',
        'properties': {'palavras': {'type': 'integer'}, 'mais_usadas': {'type': 'array', 'items': {'type': 'string'}}},
        'required': ['palavras', 'mais_usadas'],
    },
    'segundos': 5,
}
TESTES = [
    {'entrada': {'texto': 'pera uva pera'}, 'saida': {'palavras': 3, 'mais_usadas': ['pera', 'uva']}},
    {'entrada': {'texto': ''}, 'saida': {'palavras': 0, 'mais_usadas': []}},
]


def executar(entrada):
    from collections import Counter
    palavras = entrada['texto'].lower().split()
    return {'palavras': len(palavras), 'mais_usadas': [p for p, _ in Counter(palavras).most_common(5)]}
