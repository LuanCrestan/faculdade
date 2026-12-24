# Engenharia Mecatrônica: projetos de estudo

Treze projetos, da lógica básica à robótica, visão computacional e automação industrial.
Rodam no computador, sem hardware, e todos têm testes.

| Nível | Projeto | O que explora |
|---|---|---|
| Básico | [01 Código de resistores](01-codigo-de-resistores) | Cores, tolerância, série e paralelo |
| Básico | [02 Circuitos lógicos](02-circuitos-logicos) | Somador de n bits feito só com NAND |
| Intermediário | [03 Semáforo](03-semaforo-fsm) | Máquina de estados em C++, sem `delay()` |
| Intermediário | [04 PID de motor CC](04-controle-pid-motor) | Modelo do motor, anti-windup, perturbação de carga |
| Intermediário | [05 Braço robótico 2R](05-braco-robotico-2r) | Cinemática direta e inversa, singularidades, trajetória |
| Avançado | [06 Filtro de Kalman](06-filtro-de-kalman) | Posição e velocidade a partir de sensor ruidoso |
| Avançado | [07 Planejamento de rota](07-planejamento-de-rota) | A* para robô móvel, com desvio de obstáculos |
| Avançado | [08 Simulador de CLP](08-simulador-clp) | Varredura, TON e partida estrela-triângulo |
| Complexo | [09 Pêndulo invertido](09-pendulo-invertido-lqr) | Modelo não linear, Riccati e controle ótimo LQR |
| Complexo | [10 Localização de robô](10-localizacao-ekf) | EKF que funde odometria e marcos, com teste de consistência |
| Complexo | [11 Visão computacional](11-visao-computacional) | Otsu, segmentação, orientação e classificação de peças |
| Complexo | [12 Diagnóstico de rolamentos](12-diagnostico-de-rolamentos) | FFT própria e análise de envelope para manutenção preditiva |
| Complexo | [13 Modbus RTU](13-modbus-rtu) | Quadros, CRC-16, exceções, mestre e escravo simulado |

## Resposta do controle PID

![Velocidade do motor ao longo do tempo](04-controle-pid-motor/resposta.svg)

O motor chega à referência de 100 rad/s, perde velocidade quando a carga entra
em t = 1 s e o controlador a recupera.

## Localização com EKF

![Trajetória real, por odometria e estimada pelo EKF](10-localizacao-ekf/trajetoria.svg)

Só com odometria o erro se acumula. O EKF corrige a posição observando um marco
por vez.

## Como executar

Requer Python 3.9 ou mais novo, sem bibliotecas extras. O projeto 03 usa `g++`.

```
python 04-controle-pid-motor/motor_pid.py
python testar.py
```

## Limitações

São modelos didáticos, com sensores, imagens e vibrações simulados. O simulador de CLP e o semáforo não servem para comandar
máquinas ou trânsito reais, e os parâmetros do motor são ilustrativos.

## Sobre a autoria

Código inicial gerado com o auxílio do Claude (Anthropic) como base de estudo,
sem cópia de outros repositórios. Não são trabalhos entregues em disciplinas.
