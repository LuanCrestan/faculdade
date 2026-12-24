import random
import unittest
from math import inf, sqrt
from rota import a_estrela, ler_mapa, vizinhos


def custo_por_relaxamento(mapa, inicio, destino):
    """Bellman-Ford: lento, mas independente do A*."""
    custo, mudou = {inicio: 0.0}, True
    while mudou:
        mudou = False
        for no in list(custo):
            for prox, d in vizinhos(mapa, no):
                if custo[no] + d < custo.get(prox, inf) - 1e-12:
                    custo[prox], mudou = custo[no] + d, True
    return custo.get(destino, inf)


class TestRota(unittest.TestCase):
    def test_diagonal_livre(self):
        self.assertAlmostEqual(a_estrela(*ler_mapa("S..\n...\n..G"))[1], 2 * sqrt(2))

    def test_nao_corta_quina(self):
        self.assertAlmostEqual(a_estrela(*ler_mapa("S#\n.G"))[1], 2)

    def test_sem_rota(self):
        self.assertEqual(a_estrela(*ler_mapa("S#G")), (None, inf))

    def test_otimo_em_mapas_aleatorios(self):
        rng = random.Random(7)
        for _ in range(100):
            celulas = [["#" if rng.random() < 0.3 else "." for _ in range(8)] for _ in range(8)]
            celulas[0][0], celulas[7][7] = "S", "G"
            mapa = ler_mapa("\n".join(map("".join, celulas)))
            obtido, esperado = a_estrela(*mapa)[1], custo_por_relaxamento(*mapa)
            if esperado == inf:
                self.assertEqual(obtido, inf)
            else:
                self.assertAlmostEqual(obtido, esperado)


if __name__ == "__main__":
    unittest.main()
