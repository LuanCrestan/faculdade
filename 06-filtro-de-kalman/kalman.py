"""Estima posição e velocidade a partir de um sensor de posição ruidoso."""
import random
from math import sqrt


class Kalman:
    """Modelo de velocidade constante, estado [posição, velocidade]."""

    def __init__(self, dt, desvio_sensor, desvio_aceleracao):
        self.dt = dt
        self.r = desvio_sensor ** 2
        self.q = desvio_aceleracao ** 2
        self.x = self.v = 0.0
        self.p00, self.p01, self.p11 = 100.0, 0.0, 100.0  # covariância simétrica

    def atualizar(self, medida):
        dt, q = self.dt, self.q
        # Predição: x = F x ; P = F P F' + Q
        self.x += self.v * dt
        p00 = self.p00 + 2 * dt * self.p01 + dt ** 2 * self.p11 + q * dt ** 4 / 4
        p01 = self.p01 + dt * self.p11 + q * dt ** 3 / 2
        p11 = self.p11 + q * dt ** 2
        # Correção
        s = p00 + self.r
        k0, k1 = p00 / s, p01 / s
        inovacao = medida - self.x
        self.x += k0 * inovacao
        self.v += k1 * inovacao
        self.p00, self.p01, self.p11 = (1 - k0) * p00, (1 - k0) * p01, p11 - k1 * p01
        return self.x, self.v


def rmse(erros):
    return sqrt(sum(e * e for e in erros) / len(erros))


def experimento(semente=1, passos=500, dt=0.05, ruido=0.5):
    """Carrinho a 1 m/s. Retorna (RMSE do sensor, RMSE do filtro, velocidade final)."""
    rng = random.Random(semente)
    filtro = Kalman(dt, ruido, 0.2)
    sensor, estimado, v = [], [], 0.0
    for n in range(passos):
        real = n * dt
        medida = real + rng.gauss(0, ruido)
        x, v = filtro.atualizar(medida)
        if n >= 50:  # descarta a convergência inicial
            sensor.append(medida - real)
            estimado.append(x - real)
    return rmse(sensor), rmse(estimado), v


if __name__ == "__main__":
    bruto, filtrado, v = experimento()
    print(f"erro RMS do sensor: {bruto:.3f} m")
    print(f"erro RMS do filtro: {filtrado:.3f} m")
    print(f"velocidade estimada: {v:.2f} m/s (real: 1.00)")
