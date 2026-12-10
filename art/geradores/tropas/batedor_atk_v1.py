"""Batedor atacando de perfil: estocada de lança montado.  O braço é o do aldeão girado 90° para a
frente; ele recolhe 1 px no preparo e estica 2 px no golpe.  A lança fica em pé e inclina para trás
no preparo, desce passando por 60° e estoca para a frente e um pouco para baixo, mirando a infantaria;
a mão escorrega para perto do pé da lança no golpe, para a ponta alcançar longe sem cruzar o rosto."""
import math
import batedor_r3 as B
import horse3 as H3

H3.COAT['murzelo'] = [(18, 18, 26), (32, 28, 38), (52, 46, 58), (76, 68, 80), (104, 94, 106)]
IDLE = (math.degrees(math.atan(0.45)), 28.5, 12.1)
SEQ = [  # (ângulo, frente, trás), braço, balanço da flâmula
    (IDLE, 0, 0.0),
    ((17, 27.5, 12.5), 0, 0.5),
    ((12, 27.0, 13.5), -1, 1.0),
    ((60, 27.0, 9.0), 0, 1.0),
    ((105, 28.0, 5.0), 2, 0.0),
    ((105, 28.0, 5.0), 2, 0.0),
    ((62, 27.0, 9.0), 1, 0.0),
    ((38, 28.0, 11.0), 0, 0.5),
]


def attack(coat='murzelo'):
    out = []
    poses = H3.idle_poses(10)
    for k, (pose, arm, sw) in enumerate(SEQ):
        hz = H3.render(H3.horse(poses[k], coat=coat), mirror=False)
        out.append(B.compose(hz, arm_dx=arm, lance_pose=pose, sway=sw, phase=k / 8 * 2 * math.pi))
    return out
