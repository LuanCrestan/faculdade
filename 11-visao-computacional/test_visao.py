import unittest
from visao import gerar_imagem, inspecionar, limiar_otsu


class TestVisao(unittest.TestCase):
    def test_otsu_separa_dois_tons(self):
        self.assertTrue(50 <= limiar_otsu([[50, 50, 200, 200]]) < 200)

    def test_orientacao_e_centro_em_varios_angulos(self):
        for angulo in range(0, 180, 15):
            img = gerar_imagem([("bloco", 50, 50, 50, 20, angulo)], 100, 100, semente=angulo)
            pecas = inspecionar(img)
            self.assertEqual([p.tipo for p in pecas], ["retangulo"])
            erro = (pecas[0].angulo - angulo + 90) % 180 - 90
            self.assertLess(abs(erro), 1.5)
            self.assertAlmostEqual(pecas[0].x, 50, delta=0.5)
            self.assertAlmostEqual(pecas[0].y, 50, delta=0.5)

    def test_classifica_disco_e_quadrado(self):
        for semente in range(5):
            cena = [("disco", 40, 40, 20), ("bloco", 110, 40, 36, 36, semente * 18)]
            tipos = {p.tipo for p in inspecionar(gerar_imagem(cena, 150, 80, semente=semente))}
            self.assertEqual(tipos, {"disco", "quadrado"})

    def test_area_do_disco(self):
        p, = inspecionar(gerar_imagem([("disco", 40, 40, 20)], 80, 80))
        self.assertAlmostEqual(p.area, 3.14159 * 400, delta=40)


if __name__ == "__main__":
    unittest.main()
