import unittest
from ok import total

class Total(unittest.TestCase):
    def test_ignora_nulos(self):
        self.assertEqual(total([1, None, 2]), 3)

if __name__ == '__main__':
    unittest.main()
