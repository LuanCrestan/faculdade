"""Localização de robô móvel com filtro de Kalman estendido (EKF).

Funde odometria ruidosa com distância e ângulo até marcos de posição conhecida.
"""
import random
from math import atan2, cos, hypot, pi, sin, sqrt
from pathlib import Path

MARCOS = [(0, 0), (8, 0), (8, 8), (0, 8)]
RUIDO_V, RUIDO_W = 0.15, 0.15       # odometria [m/s], [rad/s]
RUIDO_DIST, RUIDO_ANG = 0.10, 0.03  # sensor [m], [rad]


def normalizar(a):
    """Leva o ângulo para [-pi, pi)."""
    return (a + pi) % (2 * pi) - pi


def mover(pose, v, w, dt):
    x, y, q = pose
    return [x + v * dt * cos(q), y + v * dt * sin(q), normalizar(q + w * dt)]


class EKF:
    def __init__(self, pose):
        self.pose = list(pose)
        self.P = [[1e-6 if i == j else 0.0 for j in range(3)] for i in range(3)]

    def prever(self, v, w, dt):
        q = self.pose[2]
        F = [[1, 0, -v * dt * sin(q)], [0, 1, v * dt * cos(q)], [0, 0, 1]]
        G = [[dt * cos(q), 0], [dt * sin(q), 0], [0, dt]]
        var = (RUIDO_V ** 2, RUIDO_W ** 2)
        P, r = self.P, range(3)
        self.P = [[sum(F[i][a] * P[a][b] * F[j][b] for a in r for b in r)
                   + sum(G[i][k] * var[k] * G[j][k] for k in range(2)) for j in r] for i in r]
        self.pose = mover(self.pose, v, w, dt)

    def _corrigir(self, inovacao, H, variancia):
        r = range(3)
        PH = [sum(self.P[i][j] * H[j] for j in r) for i in r]
        s = sum(H[i] * PH[i] for i in r) + variancia
        self.pose = [p + ph / s * inovacao for p, ph in zip(self.pose, PH)]
        self.pose[2] = normalizar(self.pose[2])
        self.P = [[self.P[i][j] - PH[i] * PH[j] / s for j in r] for i in r]

    def observar(self, marco, distancia, angulo):
        # Uma medida escalar por vez, o que dispensa inverter matrizes.
        dx, dy = marco[0] - self.pose[0], marco[1] - self.pose[1]
        d = hypot(dx, dy)
        self._corrigir(distancia - d, [-dx / d, -dy / d, 0], RUIDO_DIST ** 2)
        dx, dy = marco[0] - self.pose[0], marco[1] - self.pose[1]
        d2 = dx * dx + dy * dy
        previsto = atan2(dy, dx) - self.pose[2]
        self._corrigir(normalizar(angulo - previsto), [dy / d2, -dx / d2, -1], RUIDO_ANG ** 2)


def simular(semente=3, passos=600, dt=0.1):
    """Robô em círculo. Retorna (reais, odometria, estimadas, covariâncias)."""
    rng = random.Random(semente)
    real = [6.0, 4.0, pi / 2]
    odometria, ekf = list(real), EKF(real)
    reais, odos, estimadas, covariancias = [], [], [], []
    for n in range(passos):
        v, w = 0.5, 0.25
        real = mover(real, v, w, dt)
        v_med, w_med = v + rng.gauss(0, RUIDO_V), w + rng.gauss(0, RUIDO_W)
        odometria = mover(odometria, v_med, w_med, dt)
        ekf.prever(v_med, w_med, dt)
        mx, my = marco = MARCOS[n % len(MARCOS)]  # vê um marco por vez
        ekf.observar(marco,
                     hypot(mx - real[0], my - real[1]) + rng.gauss(0, RUIDO_DIST),
                     normalizar(atan2(my - real[1], mx - real[0]) - real[2] + rng.gauss(0, RUIDO_ANG)))
        reais.append(real)
        odos.append(odometria)
        estimadas.append(ekf.pose)
        covariancias.append(ekf.P)
    return reais, odos, estimadas, covariancias


def rmse(reais, outras):
    return sqrt(sum((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2
                    for a, b in zip(reais, outras)) / len(reais))


def salvar_svg(reais, odos, estimadas, caminho):
    todos = reais + odos + estimadas + MARCOS
    x0, x1 = min(p[0] for p in todos) - 0.5, max(p[0] for p in todos) + 0.5
    y0, y1 = min(p[1] for p in todos) - 0.5, max(p[1] for p in todos) + 0.5
    e = 45
    largura, altura = (x1 - x0) * e, (y1 - y0) * e + 35

    def linha(poses, cor, extra=""):
        pts = " ".join(f"{(p[0] - x0) * e:.1f},{(y1 - p[1]) * e + 35:.1f}" for p in poses[::2])
        return f'<polyline points="{pts}" fill="none" stroke="{cor}" stroke-width="2" {extra}/>'

    marcos = "".join(f'<rect x="{(x - x0) * e - 5:.1f}" y="{(y1 - y) * e + 30:.1f}" width="10" height="10" fill="#111"/>'
                     for x, y in MARCOS)
    Path(caminho).write_text(f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {largura:.0f} {altura:.0f}" font-family="sans-serif" font-size="13">
<rect width="100%" height="100%" fill="white"/>
{linha(odos, "#c2410c", 'stroke-dasharray="6 4"')}
{linha(reais, "#9ca3af")}
{linha(estimadas, "#1d4ed8")}
{marcos}
<text x="12" y="22"><tspan fill="#6b7280">real</tspan><tspan dx="14" fill="#c2410c">só odometria</tspan><tspan dx="14" fill="#1d4ed8">EKF</tspan><tspan dx="14">■ marcos</tspan></text>
</svg>
""", encoding="utf-8")


if __name__ == "__main__":
    reais, odos, estimadas, _ = simular()
    salvar_svg(reais, odos, estimadas, Path(__file__).with_name("trajetoria.svg"))
    print(f"erro RMS só com odometria: {rmse(reais, odos):.3f} m")
    print(f"erro RMS com EKF:          {rmse(reais, estimadas):.3f} m")
