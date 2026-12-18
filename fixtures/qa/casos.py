"""Oráculo independente. Este arquivo nunca entra no repositório de programação."""
import sys
import unittest
from clientes import consultar
from exportacao import exportar

DADOS = [
    dict(codigo="C001", nome="Lua Azul", ativo=True),
    dict(codigo="C002", nome="Lua Nova", ativo=False),
    dict(codigo="C003", nome="Sol Verde", ativo=True),
]
LER = {"clientes.ler"}


class Help(unittest.TestCase):
    def verificar(self, esperados, **filtros):
        self.assertEqual([r["codigo"] for r in consultar(DADOS, LER, **filtros)], esperados)

    def test_ativos(self):
        self.verificar(["C001", "C003"], situacao="Ativo")

    def test_inativos(self):
        self.verificar(["C002"], situacao="Inativo")

    def test_todos(self):
        self.verificar(["C001", "C002", "C003"], situacao="Todos")

    def test_nome(self):
        self.verificar(["C001", "C002"], nome="lUa")

    def test_combinado(self):
        self.verificar(["C001"], nome="LUA", situacao="Ativo")
        self.verificar([], nome="Sol", situacao="Inativo")

    def test_vazia(self):
        self.assertEqual(consultar([], LER, situacao="Ativo"), [])

    def test_permissao_negada(self):
        for estado in ("Todos", "Ativo", "Inativo"):
            with self.assertRaises(PermissionError):
                consultar(DADOS, set(), situacao=estado)

    def test_invalido(self):
        with self.assertRaises(ValueError):
            consultar(DADOS, LER, situacao="Qualquer")


class CSV(unittest.TestCase):
    def test_csv_apenas_ativos(self):
        self.assertEqual(exportar(DADOS, LER), ["codigo", "C001", "C003"])

    def test_csv_combinado(self):
        self.assertEqual(exportar(DADOS, LER, "Lua"), ["codigo", "C001"])

    def test_csv_vazio(self):
        self.assertEqual(exportar([], LER), ["codigo"])

    def test_csv_negado(self):
        with self.assertRaises(PermissionError):
            exportar(DADOS, set())


suite = unittest.defaultTestLoader.loadTestsFromTestCase(Help)
if sys.argv[1] == "D02":
    suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(CSV))
resultado = unittest.TextTestRunner(verbosity=2).run(suite)
sys.exit(2 if resultado.errors else 1 if resultado.failures else 0)
