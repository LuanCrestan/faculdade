"""Visão computacional para pick-and-place, sem OpenCV.

Etapas: limiar de Otsu, componentes conectados, momentos e classificação.
"""
import random
from collections import namedtuple
from math import atan2, cos, degrees, pi, radians, sin, sqrt

Peca = namedtuple("Peca", "tipo x y angulo area")  # pixels e graus


def gerar_imagem(pecas, largura=200, altura=140, ruido=12, semente=0):
    """Desenha discos ('disco', x, y, raio) e blocos ('bloco', x, y, larg, alt, graus)."""
    rng = random.Random(semente)

    def dentro(p, x, y):
        dx, dy = x - p[1], y - p[2]
        if p[0] == "disco":
            return dx * dx + dy * dy <= p[3] ** 2
        a = radians(p[5])
        return (abs(dx * cos(a) + dy * sin(a)) <= p[3] / 2
                and abs(-dx * sin(a) + dy * cos(a)) <= p[4] / 2)

    return [[max(0, min(255, round((190 if any(dentro(p, x, y) for p in pecas) else 60)
                                   + rng.gauss(0, ruido))))
             for x in range(largura)] for y in range(altura)]


def limiar_otsu(imagem):
    """Limiar que maximiza a variância entre fundo e objeto."""
    hist = [0] * 256
    for linha in imagem:
        for v in linha:
            hist[v] += 1
    total, soma_total = sum(hist), sum(i * h for i, h in enumerate(hist))
    melhor, limiar, n0, soma0 = -1.0, 0, 0, 0
    for t in range(255):
        n0 += hist[t]
        soma0 += t * hist[t]
        n1 = total - n0
        if n0 and n1:
            variancia = n0 * n1 * (soma0 / n0 - (soma_total - soma0) / n1) ** 2
            if variancia > melhor:
                melhor, limiar = variancia, t
    return limiar


def componentes(imagem, limiar, area_minima=30):
    """Grupos de pixels claros vizinhos (vizinhança de 4), sem os ruídos pequenos."""
    altura, largura = len(imagem), len(imagem[0])
    visto = [[v <= limiar for v in linha] for linha in imagem]
    grupos = []
    for y0 in range(altura):
        for x0 in range(largura):
            if visto[y0][x0]:
                continue
            visto[y0][x0] = True
            pilha, grupo = [(x0, y0)], []
            while pilha:
                x, y = pilha.pop()
                grupo.append((x, y))
                for a, b in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if 0 <= a < largura and 0 <= b < altura and not visto[b][a]:
                        visto[b][a] = True
                        pilha.append((a, b))
            if len(grupo) >= area_minima:
                grupos.append(grupo)
    return grupos


def medir(pixels):
    """Centro, orientação e tipo, a partir dos momentos de segunda ordem."""
    n = len(pixels)
    cx, cy = sum(x for x, _ in pixels) / n, sum(y for _, y in pixels) / n
    mxx = sum((x - cx) ** 2 for x, _ in pixels) / n
    myy = sum((y - cy) ** 2 for _, y in pixels) / n
    mxy = sum((x - cx) * (y - cy) for x, y in pixels) / n
    raiz = sqrt((mxx - myy) ** 2 + 4 * mxy ** 2)
    alongamento = sqrt((mxx + myy + raiz) / max(mxx + myy - raiz, 1e-9))
    compacidade = n / (2 * pi * (mxx + myy))  # disco = 1; quadrado = 0,955
    if alongamento > 1.2:
        return Peca("retangulo", cx, cy, degrees(atan2(2 * mxy, mxx - myy) / 2) % 180, n)
    # Disco e quadrado não têm eixo principal definido.
    return Peca("disco" if compacidade > 0.98 else "quadrado", cx, cy, None, n)


def inspecionar(imagem):
    return [medir(g) for g in componentes(imagem, limiar_otsu(imagem))]


if __name__ == "__main__":
    cena = [("disco", 40, 40, 18), ("bloco", 110, 45, 50, 20, 30),
            ("bloco", 60, 105, 32, 32, 0), ("bloco", 150, 100, 44, 18, 120)]
    print("peça            x      y  ângulo   área")
    for p in inspecionar(gerar_imagem(cena)):
        angulo = "   -  " if p.angulo is None else f"{p.angulo:5.1f}°"
        print(f"{p.tipo:10}  {p.x:6.1f} {p.y:6.1f}  {angulo}  {p.area:5}")
