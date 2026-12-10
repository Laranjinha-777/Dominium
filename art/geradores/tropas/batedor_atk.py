"""Batedor atacando de perfil: estocada de cavaleiro veterano.  Preparação clara (o tronco recua,
o braço recolhe e a lança desliza para trás e desce, armada), disparo num quadro só com rastro de
velocidade, acerto com o tronco todo projetado para a frente e faíscas na ponta, segura o golpe e
volta firme.  O cavalo abaixa a cabeça na estocada (abre caminho para a lança).
O braço é o do aldeão girado 90°; o tronco inclina por linhas (ombros e cabeça andam mais que a
cintura) e a sela e a perna ficam no lugar."""
import math
import batedor_r3 as B
import horse3 as H3

H3.COAT['murzelo'] = [(18, 18, 26), (32, 28, 38), (52, 46, 58), (76, 68, 80), (104, 94, 106)]
SIZE, PX, PY = 80, 8, 16   # quadro maior que o do parado (64): a estocada e as faíscas cabem; o jogo centra pelo meio e pelo pé
IDLE = (math.degrees(math.atan(0.45)), 28.5, 12.1)
SEQ = [  # lança (ângulo, frente, trás), braço, inclinação, cabeça do cavalo, flâmula, efeito
    (IDLE,               0,  0, 0.05, 0.0, None),
    ((18, 27.0, 13.0),  -1, -1, 0.05, 0.5, None),       # recua e ergue
    ((40, 23.0, 17.0),  -2, -1, 0.10, 1.0, None),       # armada: lança desliza para trás e desce
    ((40, 23.0, 17.0),  -2, -1, 0.15, 1.0, None),       # segura a tensão
    ((100, 26.0, 5.0),   1,  1, 0.45, 0.0, 'rastro'),   # dispara
    ((102, 29.0, 4.0),   2,  2, 0.70, 0.0, 'acerto'),   # acerta
    ((102, 29.0, 4.0),   2,  2, 0.70, 0.0, 'acerto2'),
    ((102, 28.0, 4.5),   2,  1, 0.55, 0.0, None),       # segura o golpe
    ((62, 27.0, 9.0),    1,  0, 0.25, 0.0, None),       # recolhe
    ((38, 28.0, 11.0),   0,  0, 0.10, 0.5, None),
]


def attack(coat='murzelo'):
    out = []
    poses = H3.idle_poses(10)
    for k, (pose, arm, lean, hd, sw, fx) in enumerate(SEQ):
        p = dict(poses[k % 10]); p['head'] = hd
        hz = H3.render(H3.horse(p, coat=coat), mirror=False)
        out.append(B.compose(hz, HX=6 + PX, HY=20 + PY, arm_dx=arm, lance_pose=pose, sway=sw,
                             phase=k / len(SEQ) * 2 * math.pi, lean=lean, fx=fx, W=SIZE, H=SIZE))
    return out
