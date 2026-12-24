import unittest
from circuitos import somar


class TestSomador(unittest.TestCase):
    def test_todas_as_somas_de_4_bits(self):
        for x in range(16):
            for y in range(16):
                self.assertEqual(somar(x, y, 4), ((x + y) % 16, (x + y) // 16))

    def test_operando_fora_da_faixa(self):
        with self.assertRaises(ValueError):
            somar(256, 0)


if __name__ == "__main__":
    unittest.main()
