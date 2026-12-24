"""Manutenção preditiva: identifica defeito de rolamento pela vibração.

Usa FFT própria, filtro passa-faixa e análise de envelope (sinal analítico).
"""
import random
from cmath import exp as cexp
from math import cos, exp, pi, sin
from statistics import mean, median

FS, N = 12000, 16384           # amostragem [Hz] e número de amostras
ROTACAO = 30.0                 # eixo [Hz] = 1800 rpm
RESSONANCIA = 3000.0           # frequência excitada pelos impactos [Hz]


def fft(x):
    """FFT radix-2 recursiva; o tamanho deve ser potência de 2."""
    n = len(x)
    if n == 1:
        return [complex(x[0])]
    if n == 0 or n % 2:
        raise ValueError("o tamanho deve ser potência de 2")
    par, impar = fft(x[::2]), fft(x[1::2])
    t = [cexp(-2j * pi * k / n) * impar[k] for k in range(n // 2)]
    return [p + q for p, q in zip(par, t)] + [p - q for p, q in zip(par, t)]


def ifft(X):
    return [v.conjugate() / len(X) for v in fft([v.conjugate() for v in X])]


def frequencias_de_defeito(rotacao, esferas=8, d=7.94, D=39.04, contato=0.0):
    """Frequências cinemáticas; d = diâmetro da esfera, D = diâmetro primitivo [mm]."""
    r = d / D * cos(contato)
    return {"pista externa": esferas / 2 * rotacao * (1 - r),
            "pista interna": esferas / 2 * rotacao * (1 + r),
            "esfera": D / (2 * d) * rotacao * (1 - r * r)}


def gerar_vibracao(defeito=None, ruido=0.5, semente=0):
    """Desbalanceamento + ruído + impactos periódicos que excitam a ressonância."""
    rng = random.Random(semente)
    sinal = [2 * sin(2 * pi * ROTACAO * i / FS) + rng.gauss(0, ruido) for i in range(N)]
    if defeito:
        periodo = FS / frequencias_de_defeito(ROTACAO)[defeito]
        k = 0
        while (inicio := int(k * periodo)) < N:
            for i in range(inicio, min(inicio + 100, N)):
                t = (i - inicio) / FS
                sinal[i] += 1.5 * exp(-800 * t) * sin(2 * pi * RESSONANCIA * t)
            k += 1
    return sinal


def espectro_do_envelope(sinal, faixa=(2000, 4000)):
    n = len(sinal)
    X = fft(sinal)
    # Só frequências positivas dentro da faixa: resulta no sinal analítico filtrado.
    X = [2 * v if faixa[0] <= k * FS / n <= faixa[1] else 0j for k, v in enumerate(X)]
    envelope = [abs(v) for v in ifft(X)]
    media = mean(envelope)
    janela = [(v - media) * (0.5 - 0.5 * cos(2 * pi * i / n)) for i, v in enumerate(envelope)]
    return [abs(v) for v in fft(janela)[:n // 2]]


def diagnosticar(sinal, limiar=4.0):
    """Retorna (diagnóstico, índices). Índice = pico médio de 3 harmônicas / fundo."""
    espectro = espectro_do_envelope(sinal)
    df = FS / len(sinal)
    fundo = median(espectro[int(5 / df):int(500 / df)])
    indices = {}
    for nome, f in frequencias_de_defeito(ROTACAO).items():
        centros = [round(h * f / df) for h in (1, 2, 3)]
        indices[nome] = mean(max(espectro[c - 1:c + 2]) for c in centros) / fundo
    pior = max(indices, key=indices.get)
    return (pior if indices[pior] > limiar else "normal"), indices


if __name__ == "__main__":
    for defeito in (None, "pista externa", "pista interna", "esfera"):
        resultado, indices = diagnosticar(gerar_vibracao(defeito))
        print(f"simulado: {defeito or 'normal':14} diagnóstico: {resultado:14}",
              {k: round(v, 1) for k, v in indices.items()})
