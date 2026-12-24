import unittest
from resistores import decodificar, paralelo, serie


class TestResistores(unittest.TestCase):
    def test_decodifica_4k7(self):
        self.assertEqual(decodificar("amarelo", "violeta", "vermelho", "ouro"), (4700, 5))

    def test_cor_invalida(self):
        with self.assertRaises(ValueError):
            decodificar("rosa", "preto", "preto", "ouro")

    def test_associacoes(self):
        self.assertEqual(serie(100, 220), 320)
        self.assertAlmostEqual(paralelo(100, 100), 50)
        with self.assertRaises(ValueError):
            paralelo(100, 0)


if __name__ == "__main__":
    unittest.main()
