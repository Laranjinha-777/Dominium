"""Batedor andando de perfil: o passo de 8 quadros do cavalo B; o cavaleiro sobe e desce 1 px
duas vezes por ciclo (acompanha o passo), e a flâmula voa para trás ondulando."""
import math
import batedor_r3 as B
import horse3 as H3

H3.COAT['murzelo'] = [(18, 18, 26), (32, 28, 38), (52, 46, 58), (76, 68, 80), (104, 94, 106)]
DY = [0, 1, 1, 0, 0, 1, 1, 0]
K = 0.6                   # andando, a lança vai um pouco mais inclinada para a frente


def walk(coat='murzelo'):
    out = []
    for k, p in enumerate(H3.walk_poses(8)):
        hz = H3.render(H3.horse(p, coat=coat), mirror=False)
        out.append(B.compose(hz, rider_dy=DY[k], flag=k / 8 * 2 * math.pi, lance_k=K))
    return out
