import unittest
from math import pi
from braco import Braco2R


class TestBraco(unittest.TestCase):
    def setUp(self):
        self.b = Braco2R()

    def test_posicao_conhecida(self):
        x, y = self.b.direta(0, pi / 2)
        self.assertAlmostEqual(x, 0.30)
        self.assertAlmostEqual(y, 0.20)

    def test_inversa_desfaz_direta_nas_duas_solucoes(self):
        for alvo in [(0.4, 0.1), (-0.2, 0.3), (0.1, -0.25)]:
            for acima in (False, True):
                x, y = self.b.direta(*self.b.inversa(*alvo, acima))
                self.assertAlmostEqual(x, alvo[0])
                self.assertAlmostEqual(y, alvo[1])

    def test_limites(self):
        self.assertAlmostEqual(self.b.determinante_jacobiano(self.b.inversa(0.5, 0)[1]), 0, places=6)
        for alvo in [(0.51, 0), (0.05, 0)]:
            with self.assertRaises(ValueError):
                self.b.inversa(*alvo)

    def test_trajetoria_e_reta(self):
        for q in self.b.reta((0.4, 0.0), (0.2, 0.3)):
            x, y = self.b.direta(*q)
            self.assertAlmostEqual(y, -1.5 * (x - 0.4))


if __name__ == "__main__":
    unittest.main()
