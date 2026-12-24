"""Somador de n bits construído somente com portas NAND."""


def nand(a, b):
    return 0 if a and b else 1


def inversor(a):
    return nand(a, a)


def e(a, b):
    return inversor(nand(a, b))


def ou(a, b):
    return nand(inversor(a), inversor(b))


def xor(a, b):
    n = nand(a, b)
    return nand(nand(a, n), nand(b, n))


def somador_completo(a, b, vem_um):
    parcial = xor(a, b)
    return xor(parcial, vem_um), ou(e(a, b), e(parcial, vem_um))


def somar(x, y, bits=8):
    """Soma com propagação de vai-um. Retorna (resultado, overflow)."""
    if not (0 <= x < 2 ** bits and 0 <= y < 2 ** bits):
        raise ValueError(f"os operandos devem caber em {bits} bits")
    resultado, vai_um = 0, 0
    for i in range(bits):
        s, vai_um = somador_completo(x >> i & 1, y >> i & 1, vai_um)
        resultado |= s << i
    return resultado, vai_um


if __name__ == "__main__":
    print("A B Cin | S Cout")
    for n in range(8):
        a, b, c = n >> 2 & 1, n >> 1 & 1, n & 1
        s, cout = somador_completo(a, b, c)
        print(f"{a} {b}  {c}  | {s}  {cout}")
    print("100 + 55 =", somar(100, 55)[0])
