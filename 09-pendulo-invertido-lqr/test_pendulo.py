import unittest
from math import cos, radians
from pendulo import M, derivada, diagonal, g, l, lqr, m, modelo_discreto, passo_rk4, simular


def energia(e):
    _, v, q, w = e
    return (M + m) * v * v / 2 + m * l * v * w * cos(q) + m * l * l * w * w / 2 + m * g * l * cos(q)


class TestPendulo(unittest.TestCase):
    def test_modelo_conserva_energia_sem_forca(self):
        e = [0.0, 0.0, radians(60), 0.0]
        inicial = energia(e)
        for _ in range(5000):
            e = passo_rk4(e, 0.0, 0.001)
        self.assertAlmostEqual(energia(e), inicial, places=6)

    def test_modelo_linear_confere_com_o_nao_linear(self):
        A, B = modelo_discreto(0.001)
        e, u = [0.0, 0.001, 0.001, -0.001], 0.002
        linear = [sum(a * x for a, x in zip(A[i], e)) + B[i][0] * u for i in range(4)]
        for x, y in zip(linear, passo_rk4(e, u, 0.001)):
            self.assertAlmostEqual(x, y, places=8)

    def test_riccati_da_o_custo_da_simulacao(self):
        A, B = modelo_discreto(0.01)
        Q, r = diagonal(10, 1, 100, 1), 0.1
        K, P = lqr(A, B, Q, r)
        x = inicial = [0.1, 0.0, 0.1, 0.0]
        custo = 0.0
        for _ in range(5000):
            u = -sum(k * v for k, v in zip(K, x))
            custo += sum(Q[i][i] * x[i] ** 2 for i in range(4)) + r * u * u
            x = [sum(a * v for a, v in zip(A[i], x)) + B[i][0] * u for i in range(4)]
        previsto = sum(inicial[i] * P[i][j] * inicial[j] for i in range(4) for j in range(4))
        self.assertAlmostEqual(custo / previsto, 1, places=6)

    def test_equilibra_a_partir_de_20_graus(self):
        for angulo in (-20, 20):
            final = simular(angulo)[-1][1]
            self.assertTrue(all(abs(v) < 0.02 for v in final), final)

    def test_cai_sem_controle(self):
        self.assertGreater(max(abs(e[2]) for _, e, _ in simular(1, 3, controlar=False)), radians(90))


if __name__ == "__main__":
    unittest.main()
