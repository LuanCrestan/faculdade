import unittest
from math import pi
from localizacao import normalizar, rmse, simular


def nees(erro, P):
    """erro' P^-1 erro, por eliminação de Gauss."""
    a = [list(P[i]) + [erro[i]] for i in range(3)]
    for i in range(3):
        for k in range(i + 1, 3):
            f = a[k][i] / a[i][i]
            a[k] = [x - f * y for x, y in zip(a[k], a[i])]
    z = [0.0] * 3
    for i in (2, 1, 0):
        z[i] = (a[i][3] - sum(a[i][j] * z[j] for j in range(i + 1, 3))) / a[i][i]
    return sum(e * v for e, v in zip(erro, z))


class TestEKF(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ensaios = [simular(s) for s in range(20)]

    def test_normaliza_angulo(self):
        self.assertAlmostEqual(normalizar(3 * pi / 2), -pi / 2)

    def test_erro_fica_pequeno_em_todas_as_sementes(self):
        for reais, _, est, _ in self.ensaios:
            self.assertLess(rmse(reais, est), 0.10)

    def test_supera_a_odometria_em_media(self):
        odo = sum(rmse(r, o) for r, o, _, _ in self.ensaios)
        ekf = sum(rmse(r, e) for r, _, e, _ in self.ensaios)
        self.assertLess(ekf, odo / 5)

    def test_incerteza_e_consistente(self):
        # Com 3 estados, um filtro bem calibrado tem NEES médio perto de 3.
        valores = [nees([e[0] - r[0], e[1] - r[1], normalizar(e[2] - r[2])], P)
                   for reais, _, est, cov in self.ensaios
                   for r, e, P in zip(reais[50:], est[50:], cov[50:])]
        self.assertAlmostEqual(sum(valores) / len(valores), 3, delta=0.6)


if __name__ == "__main__":
    unittest.main()
