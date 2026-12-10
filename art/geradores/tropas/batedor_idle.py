"""Batedor parado de perfil: o ciclo de 10 quadros do cavalo B (respira, abana o rabo, mexe a orelha);
o cavaleiro afunda 1 px na sela quando o cavalo solta o ar, e a flâmula balança com a brisa."""
import numpy as np
import batedor_r3 as B
import horse3 as H3

H3.COAT['murzelo'] = [(18, 18, 26), (32, 28, 38), (52, 46, 58), (76, 68, 80), (104, 94, 106)]
DY = [0, 0, 0, 0, 0, 0, 1, 1, 1, 1]
SWAY = [0, 0.5, 1, 1, 1, 0.5, 0, 0, 0, 0]


def idle(coat='murzelo'):
    out = []
    for k, p in enumerate(H3.idle_poses(10)):
        hz = H3.render(H3.horse(p, coat=coat), mirror=False)
        out.append(B.compose(hz, rider_dy=DY[k], sway=SWAY[k]))
    return out
