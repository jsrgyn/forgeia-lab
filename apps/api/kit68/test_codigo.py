import unittest
from codigo import codigo_valido


class CodigoCliente(unittest.TestCase):
    def test_aceita_formato_padrao(self):
        self.assertTrue(codigo_valido('C001'))

    def test_recusa_minuscula(self):
        self.assertFalse(codigo_valido('c001'))

    def test_recusa_tamanho(self):
        self.assertFalse(codigo_valido('C0001'))

    def test_recusa_espacos(self):
        self.assertFalse(codigo_valido(' C001'))


if __name__ == '__main__':
    unittest.main()
