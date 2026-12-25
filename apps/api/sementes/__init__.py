"""Dados fictícios da simulação. Só aqui podem existir nomes de pessoas e de fábricas de exemplo."""
import os


def allowed():
    """Exemplo só na simulação. Sem perfil declarado, é a bancada de testes antiga, que também é simulação."""
    return os.getenv('FORGEIA_ENV','simulation')=='simulation'


def only_simulation():
    if not allowed():raise SystemExit('A carga de exemplos só roda na simulação. Nada foi gravado')
