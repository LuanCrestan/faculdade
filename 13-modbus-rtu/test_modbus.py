import unittest
from modbus import ErroModbus, Escravo, Mestre, crc16, quadro


class TestModbus(unittest.TestCase):
    def setUp(self):
        self.escravo = Escravo(1)
        self.mestre = Mestre(self.escravo.responder)

    def test_crc_com_valores_de_referencia(self):
        self.assertEqual(crc16(b"123456789"), 0x4B37)
        self.assertEqual(quadro(1, bytes.fromhex("030000000a")).hex(), "01030000000ac5cd")

    def test_escreve_e_le(self):
        self.mestre.escrever(1, 10, 65535)
        self.mestre.escrever(1, 11, 7, 8, 9)
        self.assertEqual(self.mestre.ler(1, 10, 4), [65535, 7, 8, 9])

    def test_qualquer_bit_trocado_e_ignorado(self):
        original = quadro(1, bytes.fromhex("0600050063"))
        for bit in range(len(original) * 8):
            ruim = bytearray(original)
            ruim[bit // 8] ^= 1 << bit % 8
            self.assertIsNone(self.escravo.responder(bytes(ruim)))
        self.assertEqual(self.escravo.registradores[5], 0)

    def test_excecoes(self):
        for pdu, codigo in (("2b00000001", 1), ("0300630002", 2), ("0300000000", 3),
                            ("1000000002020001", 3), ("06", 3)):
            resposta = self.escravo.responder(quadro(1, bytes.fromhex(pdu)))
            self.assertEqual(resposta[1], int(pdu[:2], 16) | 0x80)
            self.assertEqual(resposta[2], codigo)

    def test_broadcast_escreve_em_silencio(self):
        self.mestre.escrever(0, 3, 42)
        self.assertEqual(self.mestre.ler(1, 3, 1), [42])

    def test_outro_endereco_nao_responde(self):
        with self.assertRaises(ErroModbus):
            self.mestre.ler(2, 0, 1)


if __name__ == "__main__":
    unittest.main()
