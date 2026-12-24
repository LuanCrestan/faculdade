import unittest
from clp import CLP, ESTRELA_TRIANGULO


class TestCLP(unittest.TestCase):
    def test_partida_estrela_triangulo(self):
        clp = CLP(ESTRELA_TRIANGULO)
        self.assertFalse(clp.ciclo(100)["K1"])
        m = clp.ciclo(100, LIGA=1)
        self.assertTrue(m["K1"] and m["K_EST"])
        viu_triangulo = False
        for _ in range(60):
            m = clp.ciclo(100, LIGA=0)
            self.assertTrue(m["K1"])  # selo mantém ligado
            self.assertFalse(m["K_EST"] and m["K_TRI"])  # nunca juntos
            viu_triangulo |= m["K_TRI"]
        self.assertTrue(viu_triangulo)

    def test_desliga_e_termico_param_o_motor(self):
        for parada in ("DESLIGA", "TERMICO"):
            clp = CLP(ESTRELA_TRIANGULO)
            clp.ciclo(100, LIGA=1)
            m = clp.ciclo(100, LIGA=1, **{parada: 1})
            self.assertFalse(m["K1"] or m["K_EST"] or m["K_TRI"])

    def test_ton_zera_ao_perder_a_entrada(self):
        clp = CLP("LD E\nTON T 300\nST S")
        self.assertEqual([clp.ciclo(100, E=e)["S"] for e in (1, 1, 0, 1, 1, 1)],
                         [False] * 5 + [True])

    def test_instrucao_invalida(self):
        with self.assertRaises(SyntaxError):
            CLP("XYZ A")


if __name__ == "__main__":
    unittest.main()
