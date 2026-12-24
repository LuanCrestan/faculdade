"""Simulador didático de CLP: lista de instruções e temporizador TON.

Instruções: LD, LDN, AND, ANDN, OR, ORN, ST e TON <nome> <tempo em ms>.
O sufixo N usa o valor negado. Comentários começam com ';'.
"""

LOGICAS = {"LD", "LDN", "AND", "ANDN", "OR", "ORN"}

ESTRELA_TRIANGULO = """
LD   LIGA        ; botão liga
OR   K1          ; contato de selo
ANDN DESLIGA     ; botão desliga
ANDN TERMICO     ; relé térmico
ST   K1          ; contator principal
LD   K1
TON  T1 5000     ; tempo em estrela
LD   K1
ANDN T1
ANDN K_TRI       ; intertravamento
ST   K_EST
LD   K1
AND  T1
ANDN K_EST       ; intertravamento
ST   K_TRI
"""


class CLP:
    def __init__(self, programa):
        self.programa = [self._ler(n, linha) for n, linha in
                         enumerate(programa.splitlines(), 1) if linha.split(";")[0].strip()]
        self.memoria = {}
        self.acumulado = {}

    @staticmethod
    def _ler(numero, linha):
        op, *args = linha.split(";")[0].split()
        op = op.upper()
        if (op in LOGICAS or op == "ST") and len(args) == 1:
            return op, args[0], 0
        if op == "TON" and len(args) == 2 and args[1].isdigit():
            return op, args[0], int(args[1])
        raise SyntaxError(f"linha {numero}: instrução inválida: {linha.strip()}")

    def ciclo(self, dt_ms, **entradas):
        """Executa uma varredura: lê entradas, roda o programa, devolve a memória."""
        self.memoria.update({nome: bool(v) for nome, v in entradas.items()})
        acc = False
        for op, nome, tempo in self.programa:
            if op == "ST":
                self.memoria[nome] = acc
            elif op == "TON":
                self.acumulado[nome] = min(tempo, self.acumulado.get(nome, 0) + dt_ms) if acc else 0
                acc = self.memoria[nome] = acc and self.acumulado[nome] >= tempo
            else:
                valor = self.memoria.get(nome, False)
                if op.endswith("N"):
                    valor, op = not valor, op[:-1]
                acc = {"LD": valor, "AND": acc and valor, "OR": acc or valor}[op]
        return dict(self.memoria)


if __name__ == "__main__":
    clp, anterior = CLP(ESTRELA_TRIANGULO), None
    for t in range(0, 9000, 100):
        m = clp.ciclo(100, LIGA=t == 500, DESLIGA=t == 8000, TERMICO=False)
        saidas = {k: int(m[k]) for k in ("K1", "K_EST", "K_TRI")}
        if saidas != anterior:
            print(f"t = {t / 1000:3.1f} s  {saidas}")
            anterior = saidas
