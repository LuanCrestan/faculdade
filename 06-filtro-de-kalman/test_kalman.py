import unittest
from kalman import Kalman, experimento


class TestKalman(unittest.TestCase):
    def test_reduz_erro_pela_metade_em_varias_sementes(self):
        for semente in range(20):
            bruto, filtrado, _ = experimento(semente)
            self.assertLess(filtrado, bruto / 2)

    def test_converge_sem_ruido(self):
        k = Kalman(0.1, 0.1, 0.1)
        for n in range(200):
            x, v = k.atualizar(2 * n * 0.1)
        self.assertAlmostEqual(x, 39.8, places=2)
        self.assertAlmostEqual(v, 2, places=2)


if __name__ == "__main__":
    unittest.main()
