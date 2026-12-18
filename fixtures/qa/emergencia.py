class Emergencia(unittest.TestCase):
    def test_espacos_externos(self):
        self.assertEqual(consultar(DADOS, LER, "  Lua  ", "Ativo"), [DADOS[0]])

    def test_espacos_internos(self):
        self.assertEqual(consultar(DADOS, LER, "Lua Nova"), [DADOS[1]])


suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(Emergencia))
