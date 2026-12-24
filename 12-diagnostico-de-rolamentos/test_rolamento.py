import cmath
import random
import unittest
from rolamento import diagnosticar, fft, frequencias_de_defeito, gerar_vibracao, ifft


class TestRolamento(unittest.TestCase):
    def test_fft_confere_com_a_definicao(self):
        rng = random.Random(1)
        x = [rng.random() for _ in range(32)]
        for k, v in enumerate(fft(x)):
            dft = sum(a * cmath.exp(-2j * cmath.pi * k * i / 32) for i, a in enumerate(x))
            self.assertAlmostEqual(abs(v - dft), 0)
        for a, b in zip(x, ifft(fft(x))):
            self.assertAlmostEqual(abs(a - b), 0)

    def test_fft_recusa_tamanho_invalido(self):
        with self.assertRaises(ValueError):
            fft([1, 2, 3])

    def test_pistas_somam_esferas_vezes_rotacao(self):
        f = frequencias_de_defeito(30)
        self.assertAlmostEqual(f["pista externa"] + f["pista interna"], 8 * 30)

    def test_diagnostico(self):
        for defeito in (None, "pista externa", "pista interna", "esfera"):
            for semente in range(3):
                with self.subTest(defeito=defeito, semente=semente):
                    obtido, _ = diagnosticar(gerar_vibracao(defeito, semente=semente))
                    self.assertEqual(obtido, defeito or "normal")


if __name__ == "__main__":
    unittest.main()
