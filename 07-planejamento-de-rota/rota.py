"""Planejamento de rota de um robô móvel em grade, com o algoritmo A*."""
from heapq import heappop, heappush
from math import inf, sqrt

MAPA = """
S..#......
.#.#.####.
.#...#....
.#####.##.
.......#.G
"""


def ler_mapa(texto):
    linhas = texto.strip().splitlines()
    if len({len(l) for l in linhas}) != 1:
        raise ValueError("todas as linhas devem ter o mesmo tamanho")
    posicao = {c: (i, j) for i, l in enumerate(linhas) for j, c in enumerate(l) if c in "SG"}
    if set(posicao) != {"S", "G"}:
        raise ValueError("o mapa precisa de S (início) e G (destino)")
    return linhas, posicao["S"], posicao["G"]


def vizinhos(mapa, no):
    def livre(i, j):
        return 0 <= i < len(mapa) and 0 <= j < len(mapa[0]) and mapa[i][j] != "#"

    i, j = no
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            if (di or dj) and livre(i + di, j + dj):
                # Na diagonal, não corta a quina de um obstáculo.
                if di and dj and not (livre(i + di, j) and livre(i, j + dj)):
                    continue
                yield (i + di, j + dj), sqrt(2) if di and dj else 1.0


def heuristica(a, b):
    """Distância octil: nunca superestima o custo real."""
    di, dj = abs(a[0] - b[0]), abs(a[1] - b[1])
    return max(di, dj) + (sqrt(2) - 1) * min(di, dj)


def a_estrela(mapa, inicio, destino):
    """Retorna (caminho, custo) ou (None, inf) se não houver rota."""
    custo, origem = {inicio: 0.0}, {}
    fila, fechados = [(heuristica(inicio, destino), inicio)], set()
    while fila:
        _, atual = heappop(fila)
        if atual == destino:
            caminho = [atual]
            while atual in origem:
                atual = origem[atual]
                caminho.append(atual)
            return caminho[::-1], custo[destino]
        if atual in fechados:
            continue
        fechados.add(atual)
        for prox, distancia in vizinhos(mapa, atual):
            novo = custo[atual] + distancia
            if novo < custo.get(prox, inf):
                custo[prox], origem[prox] = novo, atual
                heappush(fila, (novo + heuristica(prox, destino), prox))
    return None, inf


if __name__ == "__main__":
    mapa, s, g = ler_mapa(MAPA)
    caminho, total = a_estrela(mapa, s, g)
    if caminho is None:
        print("sem rota")
    else:
        for i, linha in enumerate(mapa):
            print("".join("*" if (i, j) in caminho and c == "." else c
                          for j, c in enumerate(linha)))
        print(f"custo: {total:.2f}")
