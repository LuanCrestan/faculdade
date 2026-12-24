"""Controle PID da velocidade de um motor CC, com perturbação de carga."""
from dataclasses import dataclass
from pathlib import Path


@dataclass
class MotorCC:
    R: float = 1.5      # resistência da armadura [ohm]
    L: float = 2e-3     # indutância [H]
    K: float = 0.05     # constante de torque e de fcem [N.m/A = V.s/rad]
    J: float = 2e-4     # inércia [kg.m2]
    b: float = 1e-4     # atrito viscoso [N.m.s/rad]
    corrente: float = 0.0
    velocidade: float = 0.0

    def passo(self, tensao, carga, dt):
        di = (tensao - self.R * self.corrente - self.K * self.velocidade) / self.L
        dw = (self.K * self.corrente - self.b * self.velocidade - carga) / self.J
        self.corrente += di * dt
        self.velocidade += dw * dt


@dataclass
class PID:
    kp: float
    ki: float
    kd: float = 0.0
    limite: float = 12.0
    integral: float = 0.0
    medida_anterior: float = 0.0

    def calcular(self, referencia, medida, dt):
        erro = referencia - medida
        # Derivada da medida: evita o pico quando a referência muda.
        derivada = -(medida - self.medida_anterior) / dt
        self.medida_anterior = medida
        candidata = self.integral + self.ki * erro * dt
        saida = self.kp * erro + candidata + self.kd * derivada
        saturada = max(-self.limite, min(self.limite, saida))
        # Anti-windup: só integra se não agravar a saturação.
        if saida == saturada or erro * saida < 0:
            self.integral = candidata
        return saturada


def simular(referencia=100.0, tempo=2.0, dt=1e-4, carga=0.02, instante_carga=1.0):
    """Retorna uma lista de (tempo, velocidade, tensão)."""
    motor, pid, historico = MotorCC(), PID(kp=0.1, ki=1.0), []
    for n in range(round(tempo / dt)):
        t = n * dt
        tensao = pid.calcular(referencia, motor.velocidade, dt)
        motor.passo(tensao, carga if t >= instante_carga else 0.0, dt)
        historico.append((t + dt, motor.velocidade, tensao))
    return historico


def salvar_svg(historico, referencia, caminho):
    largura, altura, margem = 720, 320, 45
    t_max, v_max = historico[-1][0], referencia * 1.2

    def x(t):
        return margem + t / t_max * (largura - 2 * margem)

    def y(v):
        return altura - margem - v / v_max * (altura - 2 * margem)

    pontos = " ".join(f"{x(t):.1f},{y(v):.1f}" for t, v, _ in historico[::50])
    Path(caminho).write_text(f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {largura} {altura}" font-family="sans-serif" font-size="13">
<rect width="100%" height="100%" fill="white"/>
<path d="M{margem} {margem}V{altura - margem}H{largura - margem}" fill="none" stroke="#444"/>
<path d="M{margem} {y(referencia):.1f}H{largura - margem}" stroke="#c2410c" stroke-dasharray="6 4"/>
<polyline points="{pontos}" fill="none" stroke="#1d4ed8" stroke-width="2"/>
<text x="{margem}" y="25">Velocidade do motor (rad/s); carga aplicada em t = 1 s</text>
<text x="{margem + 5}" y="{y(referencia) - 6:.1f}" fill="#c2410c">referência: {referencia:g}</text>
<text x="{margem}" y="{altura - 20}">0 s</text>
<text x="{largura - margem}" y="{altura - 20}" text-anchor="end">{t_max:g} s</text>
</svg>
""", encoding="utf-8")


if __name__ == "__main__":
    dados = simular()
    salvar_svg(dados, 100.0, Path(__file__).with_name("resposta.svg"))
    apos_carga = min(v for t, v, _ in dados if t > 1.0)
    print(f"velocidade máxima: {max(v for _, v, _ in dados):.1f} rad/s")
    print(f"mínima após a carga: {apos_carga:.1f} rad/s")
    print(f"velocidade final: {dados[-1][1]:.2f} rad/s")
