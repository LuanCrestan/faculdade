"""Decodifica resistores de 4 faixas e calcula associações."""

CORES = ["preto", "marrom", "vermelho", "laranja", "amarelo",
         "verde", "azul", "violeta", "cinza", "branco"]
MULTIPLICADOR = {cor: 10 ** i for i, cor in enumerate(CORES)}
MULTIPLICADOR.update({"ouro": 0.1, "prata": 0.01})
TOLERANCIA = {"marrom": 1, "vermelho": 2, "ouro": 5, "prata": 10}


def decodificar(faixa1, faixa2, multiplicador, tolerancia):
    """Retorna (resistência em ohms, tolerância em %)."""
    try:
        base = CORES.index(faixa1) * 10 + CORES.index(faixa2)
        return base * MULTIPLICADOR[multiplicador], TOLERANCIA[tolerancia]
    except (ValueError, KeyError) as erro:
        raise ValueError(f"cor inválida: {erro}") from erro


def serie(*resistores):
    return sum(resistores)


def paralelo(*resistores):
    if not resistores or any(r <= 0 for r in resistores):
        raise ValueError("informe resistências positivas")
    return 1 / sum(1 / r for r in resistores)


if __name__ == "__main__":
    ohms, tol = decodificar("amarelo", "violeta", "vermelho", "ouro")
    print(f"amarelo-violeta-vermelho-ouro = {ohms} ohms, tolerância {tol}%")
    print(f"dois em série: {serie(ohms, ohms)} ohms")
    print(f"dois em paralelo: {paralelo(ohms, ohms):.0f} ohms")
