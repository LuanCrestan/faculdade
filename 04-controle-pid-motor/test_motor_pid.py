import unittest
from motor_pid import MotorCC, PID, simular


class TestMotorPID(unittest.TestCase):
    def test_malha_aberta_confere_com_a_teoria(self):
        m = MotorCC()
        for _ in range(20000):
            m.passo(6.0, 0.0, 1e-4)
        self.assertAlmostEqual(m.velocidade, 6 * m.K / (m.R * m.b + m.K ** 2), places=2)

    def test_atinge_referencia_e_rejeita_carga(self):
        dados = simular()
        antes = [v for t, v, _ in dados if t < 1.0]
        self.assertAlmostEqual(antes[-1], 100, delta=1)
        self.assertLess(max(antes), 110)
        self.assertLess(min(v for t, v, _ in dados if t > 1), 98)
        self.assertAlmostEqual(dados[-1][1], 100, delta=1)

    def test_saturacao_nao_acumula_integral(self):
        pid = PID(kp=1, ki=10)
        for _ in range(1000):
            self.assertEqual(pid.calcular(1000, 0, 0.01), 12)
        self.assertEqual(pid.integral, 0)


if __name__ == "__main__":
    unittest.main()
