"""Pêndulo invertido sobre carrinho, equilibrado por um controlador LQR discreto.

O ganho é calculado no modelo linear e testado no modelo não linear.
Estado: [posição x, velocidade, ângulo, velocidade angular]; ângulo 0 = em pé.
"""
from math import cos, degrees, radians, sin

M, m, l, g = 0.5, 0.2, 0.3, 9.81  # carrinho [kg], massa na ponta [kg], haste [m]
FORCA_MAX = 20.0


def mult(a, b):
    colunas = list(zip(*b))
    return [[sum(x * y for x, y in zip(linha, c)) for c in colunas] for linha in a]


def soma(a, b, escala=1.0):
    return [[x + escala * y for x, y in zip(la, lb)] for la, lb in zip(a, b)]


def transposta(a):
    return [list(c) for c in zip(*a)]


def diagonal(*valores):
    return [[v if i == j else 0.0 for j in range(len(valores))] for i, v in enumerate(valores)]


def derivada(estado, forca):
    """Modelo não linear, obtido pelas equações de Lagrange."""
    _, v, q, w = estado
    s, c = sin(q), cos(q)
    a = (forca + m * l * w * w * s - m * g * s * c) / (M + m * s * s)
    return [v, a, w, (g * s - a * c) / l]


def passo_rk4(estado, forca, dt):
    def avancar(k, h):
        return [e + h * d for e, d in zip(estado, k)]
    k1 = derivada(estado, forca)
    k2 = derivada(avancar(k1, dt / 2), forca)
    k3 = derivada(avancar(k2, dt / 2), forca)
    k4 = derivada(avancar(k3, dt), forca)
    return [e + dt / 6 * (a + 2 * b + 2 * c + d)
            for e, a, b, c, d in zip(estado, k1, k2, k3, k4)]


def modelo_discreto(dt):
    """Linearização em torno do ângulo zero e discretização de 2ª ordem."""
    A = [[0, 1, 0, 0], [0, 0, -m * g / M, 0], [0, 0, 0, 1], [0, 0, (M + m) * g / (M * l), 0]]
    B = [[0], [1 / M], [0], [-1 / (M * l)]]
    Ad = soma(soma(diagonal(1, 1, 1, 1), A, dt), mult(A, A), dt * dt / 2)
    Bd = soma([[dt * b[0]] for b in B], mult(A, B), dt * dt / 2)
    return Ad, Bd


def lqr(A, B, Q, r, tolerancia=1e-9, max_iter=20000):
    """Itera a equação de Riccati até convergir. Retorna (K, P)."""
    P, At, Bt = Q, transposta(A), transposta(B)
    for _ in range(max_iter):
        BtP = mult(Bt, P)
        divisor = r + mult(BtP, B)[0][0]
        K = [[v / divisor for v in mult(BtP, A)[0]]]
        novo = soma(Q, mult(mult(At, P), soma(A, mult(B, K), -1)))
        erro = max(abs(x - y) for a, b in zip(novo, P) for x, y in zip(a, b))
        P = novo
        if erro < tolerancia:
            return K[0], P
    raise RuntimeError("Riccati não convergiu")


def simular(angulo_graus=20.0, tempo=6.0, dt=0.01, controlar=True):
    K, _ = lqr(*modelo_discreto(dt), diagonal(10, 1, 100, 1), 0.1)
    estado, historico = [0.0, 0.0, radians(angulo_graus), 0.0], []
    for n in range(round(tempo / dt)):
        u = -sum(k * e for k, e in zip(K, estado)) if controlar else 0.0
        u = max(-FORCA_MAX, min(FORCA_MAX, u))
        historico.append((n * dt, estado, u))
        estado = passo_rk4(estado, u, dt)
    historico.append((tempo, estado, 0.0))
    return historico


if __name__ == "__main__":
    print(" t [s]   x [m]  ângulo [°]  força [N]")
    for t, e, u in simular()[::50]:
        print(f"{t:5.1f}  {e[0]:6.3f}  {degrees(e[2]):9.3f}  {u:9.3f}")
