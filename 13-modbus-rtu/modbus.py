"""Modbus RTU: montagem de quadros, CRC-16 e um escravo simulado.

Funções: 03 (ler registradores), 06 (escrever um) e 16 (escrever vários).
Trata os quadros em bytes; a temporização da porta serial não é simulada.
"""
import struct

FUNCAO_INVALIDA, ENDERECO_INVALIDO, VALOR_INVALIDO = 1, 2, 3


class ErroModbus(Exception):
    pass


def crc16(dados):
    crc = 0xFFFF
    for byte in dados:
        crc ^= byte
        for _ in range(8):
            crc = crc >> 1 ^ 0xA001 if crc & 1 else crc >> 1
    return crc


def quadro(endereco, pdu):
    corpo = bytes([endereco]) + pdu
    return corpo + struct.pack("<H", crc16(corpo))  # CRC: byte baixo primeiro


def abrir(dados):
    """Valida o CRC. Retorna (endereço, PDU)."""
    if len(dados) < 4 or struct.unpack("<H", dados[-2:])[0] != crc16(dados[:-2]):
        raise ErroModbus("quadro corrompido")
    return dados[0], dados[1:-2]


class Escravo:
    def __init__(self, endereco, quantidade=100):
        self.endereco = endereco
        self.registradores = [0] * quantidade

    def responder(self, dados):
        """Retorna o quadro de resposta, ou None quando deve ficar em silêncio."""
        try:
            destino, pdu = abrir(dados)
        except ErroModbus:
            return None
        if destino not in (0, self.endereco):
            return None
        if destino == 0 and pdu[0] == 3:
            return None  # não existe leitura em broadcast
        resposta = self._executar(pdu)
        if isinstance(resposta, int):  # código de exceção
            resposta = bytes([pdu[0] | 0x80, resposta])
        return None if destino == 0 else quadro(self.endereco, resposta)

    def _executar(self, pdu):
        funcao, total = pdu[0], len(self.registradores)
        if funcao not in (3, 6, 16):
            return FUNCAO_INVALIDA
        if len(pdu) < 5 or (funcao != 16 and len(pdu) != 5):
            return VALOR_INVALIDO
        inicio, valor = struct.unpack(">HH", pdu[1:5])
        if funcao == 6:
            if inicio >= total:
                return ENDERECO_INVALIDO
            self.registradores[inicio] = valor
            return pdu
        limite = 125 if funcao == 3 else 123
        if not 1 <= valor <= limite:
            return VALOR_INVALIDO
        if funcao == 16 and (len(pdu) != 6 + 2 * valor or pdu[5] != 2 * valor):
            return VALOR_INVALIDO
        if inicio + valor > total:
            return ENDERECO_INVALIDO
        if funcao == 3:
            return struct.pack(f">BB{valor}H", 3, 2 * valor,
                               *self.registradores[inicio:inicio + valor])
        self.registradores[inicio:inicio + valor] = struct.unpack(f">{valor}H", pdu[6:])
        return pdu[:5]


class Mestre:
    """`transmitir` recebe os bytes do pedido e devolve os da resposta (ou None)."""

    def __init__(self, transmitir):
        self.transmitir = transmitir

    def _pedir(self, endereco, pdu):
        resposta = self.transmitir(quadro(endereco, pdu))
        if endereco == 0:
            return None
        if resposta is None:
            raise ErroModbus("sem resposta")
        origem, dados = abrir(resposta)
        if origem != endereco or dados[0] & 0x7F != pdu[0]:
            raise ErroModbus("resposta inesperada")
        if dados[0] & 0x80:
            raise ErroModbus(f"exceção {dados[1]}")
        return dados

    def ler(self, endereco, inicio, quantidade):
        dados = self._pedir(endereco, struct.pack(">BHH", 3, inicio, quantidade))
        if len(dados) != 2 + 2 * quantidade or dados[1] != 2 * quantidade:
            raise ErroModbus("tamanho inesperado")
        return list(struct.unpack(f">{quantidade}H", dados[2:]))

    def escrever(self, endereco, inicio, *valores):
        if len(valores) == 1:
            pdu = struct.pack(">BHH", 6, inicio, valores[0])
        else:
            n = len(valores)
            pdu = struct.pack(f">BHHB{n}H", 16, inicio, n, 2 * n, *valores)
        self._pedir(endereco, pdu)


if __name__ == "__main__":
    inversor = Escravo(endereco=1)

    def cabo(pedido):
        resposta = inversor.responder(pedido)
        print("  mestre  ->", pedido.hex(" "))
        print("  escravo ->", resposta.hex(" ") if resposta else "(silêncio)")
        return resposta

    mestre = Mestre(cabo)
    print("Liga o inversor e ajusta 45,00 Hz:")
    mestre.escrever(1, 0, 1, 4500)
    print("Lê de volta:")
    print("  valores:", mestre.ler(1, 0, 2))
    print("Lê um endereço que não existe:")
    try:
        mestre.ler(1, 500, 1)
    except ErroModbus as erro:
        print("  erro:", erro)
