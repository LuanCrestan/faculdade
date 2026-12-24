"""Cinemática direta e inversa de um braço planar com duas juntas."""
from dataclasses import dataclass
from math import acos, atan2, cos, degrees, hypot, sin


@dataclass(frozen=True)
class Braco2R:
    l1: float = 0.30
    l2: float = 0.20

    def direta(self, q1, q2):
        """Ângulos [rad] -> posição da garra [m]."""
        return (self.l1 * cos(q1) + self.l2 * cos(q1 + q2),
                self.l1 * sin(q1) + self.l2 * sin(q1 + q2))

    def inversa(self, x, y, cotovelo_acima=False):
        """Posição da garra [m] -> ângulos [rad]."""
        c2 = (x * x + y * y - self.l1 ** 2 - self.l2 ** 2) / (2 * self.l1 * self.l2)
        if abs(c2) > 1 + 1e-9:
            raise ValueError(f"ponto ({x:.3f}, {y:.3f}) fora do alcance")
        q2 = acos(max(-1.0, min(1.0, c2)))
        if cotovelo_acima:
            q2 = -q2
        q1 = atan2(y, x) - atan2(self.l2 * sin(q2), self.l1 + self.l2 * cos(q2))
        return q1, q2

    def determinante_jacobiano(self, q2):
        """Zero indica singularidade (braço esticado ou dobrado)."""
        return self.l1 * self.l2 * sin(q2)

    def reta(self, inicio, fim, pontos=20):
        """Ângulos para a garra seguir uma reta com partida e parada suaves."""
        if pontos < 2:
            raise ValueError("use ao menos 2 pontos")
        caminho = []
        for i in range(pontos):
            u = i / (pontos - 1)
            s = 3 * u ** 2 - 2 * u ** 3
            caminho.append(self.inversa(inicio[0] + s * (fim[0] - inicio[0]),
                                        inicio[1] + s * (fim[1] - inicio[1])))
        return caminho


if __name__ == "__main__":
    braco = Braco2R()
    print("   q1      q2       x      y     alcance")
    for q1, q2 in braco.reta((0.40, 0.00), (0.20, 0.30), 8):
        x, y = braco.direta(q1, q2)
        print(f"{degrees(q1):6.1f}  {degrees(q2):6.1f}  {x:6.3f} {y:6.3f}  {hypot(x, y):6.3f}")
