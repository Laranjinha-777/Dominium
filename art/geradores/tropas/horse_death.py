"""Cavalo B morrendo (de perfil, olhando para a direita), com as mesmas peças sombreadas do horse3:
se assusta (ergue a frente), as patas da frente dobram e ele ajoelha, a traseira cai e ele deita
de peito, depois tomba de lado.  Deitado de lado ele é o desenho de perfil achatado na vertical
(a câmera do jogo vê de cima: o flanco fica virado para ela e as patas esticadas apontam para a câmera).
Coordenadas relativas: x para a frente, y para cima negativo, chão em 0."""
import math
import numpy as np
import horse3 as H3
from horse3 import Layer, ellipse, capsule, leg, lerp, bez, MANE

OUTL = (32, 32, 32)
H3.COAT.setdefault('murzelo', [(18, 18, 26), (32, 28, 38), (52, 46, 58), (76, 68, 80), (104, 94, 106)])
FORE = [(8.0, -15.5), (8.5, -7.5), (9.0, -2.4), (9.2, 0.0)]
HIND = [(-8.0, -16.5), (-6.4, -11.0), (-8.8, -3.0), (-8.6, 0.0)]


def draw(spec, coat='murzelo', W=64, H=48, G=44, X0=26):
    pal = H3.COAT[coat]
    lay = Layer(W, H)
    df, dh = spec.get('df', 0.0), spec.get('dh', 0.0)
    def drop(x):
        t = min(1.0, max(0.0, (x + 8) / 16)); return dh + (df - dh) * t
    P = lambda x, y: (X0 + x, G + y - (3.0 if y < -10.5 else 0.0) + drop(x))
    Q = lambda x, y: (X0 + x, G + y)
    legs = spec.get('legs') or {}
    def L(name, std, shift):
        j = legs.get(name)
        if j is None:
            j = [(x, y) for x, y in std]
            d = drop(j[0][0]); j[0] = (j[0][0], j[0][1] + d)
        return [Q(x + shift, y) for x, y in j]
    leg(lay, pal, L('fore_far', FORE, -2.2), (1.9, 1.1, 0.8), 1)
    leg(lay, pal, L('hind_far', HIND, 2.2), (2.6, 1.2, 0.8), 1)
    sw = spec.get('tail', 0.0)
    tl = spec.get('tail_pts') or [(-12.2, -19.0), (-14.5 + sw * 0.3, -16.0), (-15.3 + sw, -11.0), (-14.6 + sw * 1.5, -6.5)]
    tail = [P(*p) for p in tl]
    capsule(lay, MANE, tail, 1.7, 1.0, base=0.1)
    if spec.get('tail_pts'): inner = [lerp(tail[0], tail[1], 0.2), tail[1], lerp(tail[2], tail[3], 0.3)]
    else: inner = [P(-12.6, -18.6), P(-15.0 + sw * 0.6, -14.0), P(-16.0 + sw * 1.2, -9.5)]
    capsule(lay, MANE, inner, 0.8, 0.6, solid=MANE[2])
    ellipse(lay, pal, *P(-7.6, -17.2), 5.6, 5.4, base=0.05)
    ellipse(lay, pal, *P(0.0, -16.0), 9.4, 4.9)
    ellipse(lay, pal, *P(7.6, -16.2), 4.8, 5.2, base=0.05)
    leg(lay, pal, L('fore_near', FORE, 0.0), (2.0, 1.15, 0.85), 0)
    leg(lay, pal, L('hind_near', HIND, 0.0), (2.8, 1.25, 0.85), 0)
    # pescoço e cabeça
    hd = spec.get('head', 0.0)
    base_n = P(8.4, -19.0)
    if 'poll' in spec:                                     # posição livre (absoluta relativa ao chão)
        poll = Q(*spec['poll']); ctrl = Q(*spec['ctrl'])
    else:
        poll = lerp(P(14.4, -29.5), P(17.0, -22.0), hd)
        ctrl = lerp(P(12.6, -28.0), P(15.5, -24.0), hd)
    neck = [bez(base_n, ctrl, poll, t / 6) for t in range(7)]
    S = H3.HEAD; NT = 2.6 + 0.9 * (S - 1)
    capsule(lay, pal, neck, 4.4, NT, base=0.08)
    free = 'poll' in spec
    hv = spec.get('hv') or lerp((4.6, 5.0), (3.0, 6.0), min(1.0, max(0.0, hd)))
    hv = (hv[0] * S, hv[1] * S)
    muzzle = (poll[0] + hv[0], poll[1] + hv[1])
    n_ = math.hypot(*hv); ux, uy = hv[0] / n_, hv[1] / n_
    jx = -uy * 0.4 if free else 0.0                        # cabeça livre: a bochecha fica do lado de baixo
    ellipse(lay, pal, poll[0] + hv[0] * 0.25 + jx, poll[1] + hv[1] * 0.35 + 0.4, 2.6 * S, 2.5 * S, base=0.1)
    capsule(lay, pal, [poll, muzzle], 2.3 * S, 1.6 * S, base=0.12)
    lay.put(int(muzzle[0] + 0.3), int(muzzle[1] - 0.3), pal[0])
    lay.put(int(muzzle[0] - 0.6), int(muzzle[1] + 0.9), pal[1])
    ex, ey = lerp(poll, muzzle, 0.28)
    if spec.get('eye') == 'fechado':                       # olho fechado: um risquinho
        lay.put(int(ex + 0.3), int(ey - 0.6), pal[1]); lay.put(int(ex - 0.7), int(ey - 0.6), pal[1])
    else:
        lay.put(int(ex + 0.3), int(ey - 0.6), MANE[0])
    ear = spec.get('ear', 0)
    eo = 2.3 * (S - 1)
    if not free:                                           # orelhas iguais às do horse3
        ears = [(-0.6, -2.0), (-0.9, -3.0)] + ([(-1.1, -4.0)] if S > 1.15 else [])
        for k, (ox, oy) in enumerate(ears):
            lay.put(int(poll[0] + ox + ear * 0.6 * min(k, 1)), int(poll[1] + oy - eo), pal[2] if k == 0 else pal[1])
        lay.put(int(poll[0] + 0.5), int(poll[1] - 2.0 - eo), pal[1])
        if S > 1.15: lay.put(int(poll[0] + 0.5), int(poll[1] - 1.0 - eo), pal[2])
    else:                                                  # cabeça deitada: orelhas para trás, rente ao chão
        bx, by = -ux, -uy
        for k, (a_, b_) in enumerate([(1.5, 1.6), (2.5, 2.0), (3.5, 2.2)]):
            lay.put(int(poll[0] + bx * a_ - uy * b_ * 0.3), int(poll[1] + by * a_ - b_ * 0.6), pal[2] if k == 0 else pal[1])
    # crina
    crest = []
    for k in range(11):
        t = k / 10
        p = bez(poll, ctrl, base_n, t); q = bez(poll, ctrl, base_n, min(1, t + 0.05))
        vx, vy = q[0] - p[0], q[1] - p[1]; n = math.hypot(vx, vy) or 1
        nx, ny = vy / n, -vx / n
        if ny > 0: nx, ny = -nx, -ny
        r = NT + (4.4 - NT) * t
        crest.append((p[0] + nx * (r - 0.6), p[1] + ny * (r - 0.6)))
    capsule(lay, MANE, crest, 1.1, 1.3, solid=MANE[1])
    for k, (x, y) in enumerate(crest[1:-1]):
        if k % 2 == 0: lay.put(int(math.floor(x - 0.6)), int(math.floor(y - 1.2)), MANE[1])
        else: lay.put(int(math.floor(x)), int(math.floor(y)), MANE[2])
    lay.put(int(poll[0] + 1.0), int(poll[1] - 0.3), MANE[1]); lay.put(int(poll[0] + 1.5), int(poll[1] + 0.6), MANE[1])
    return lay


def squash(lay, s, pivot, dy=0):
    """Achata o desenho na vertical em volta da linha pivot (amostragem do vizinho mais perto,
    antes do contorno, então o contorno sai certo)."""
    out = Layer(lay.W, lay.H)
    ys = [y for _, y in lay.c]
    y0 = int(math.floor(pivot + (min(ys) - pivot) * s)) - 1
    for yd in range(y0, lay.H):
        ysrc = int(math.floor(pivot + (yd + 0.5 - pivot) / s))
        for x in range(lay.W):
            if (x, ysrc) in lay.c: out.put(x, yd + dy, lay.c[(x, ysrc)])
    return out


def render(lay, shadow=None):
    """Como horse3.render, com sombra configurável (cx, gy, rx, ry, força)."""
    W, H = lay.W, lay.H
    img = np.zeros((H, W, 4), np.uint8)
    keys = set(lay.c)
    if shadow:
        cx, gy, rx, ry, k = shadow
        yy, xx = np.mgrid[0:H, 0:W] + 0.5
        d = ((xx - cx) / rx) ** 2 + ((yy - gy) / ry) ** 2
        a = np.clip(1 - d, 0, 1) ** 0.8 * k
        img[..., :3] = (21, 29, 40); img[..., 3] = (a * 255).astype(np.uint8)
    for (x, y), c in lay.c.items(): img[y, x] = (*c, 255)
    for (x, y) in keys:
        for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            X, Y = x + ex, y + ey
            if (X, Y) not in keys and 0 <= X < W and 0 <= Y < H: img[Y, X] = (*OUTL, 255)
    return img
