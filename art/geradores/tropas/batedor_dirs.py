"""Batedor parado nas outras direções: 's' (de frente), 'n' (de costas) e 'ne' (diagonal de costas).
'e' é o perfil aprovado e 'se' vem do batedor_se; 'w', 'sw' e 'nw' são o espelho de 'e', 'se' e 'ne'.

Mesmas peças do 'se': capacete do helmet3d (o do perfil em volumes), couraça de escamas, capinha
na cor do time, cinto de bronze com pteruges, perna com greva e bota, rosto novo na paleta do aldeão.
A lança fica na mão direita: de frente, por cima da mão; de costas, atrás do corpo (só a ponta)."""
import math
import numpy as np
import troops as T
import roman as R
import archer as AR
import batedor_r3 as B
import horse3 as H3
import horse_death  # registra a pelagem 'murzelo'
import horse25d as H25
import horse_fb as HFB
import helmet3d as HELM
import batedor_se as BS
from warrior import rgb, TEAM

OUTL = B.OUTL
SC, GREAVE, BOOT, PANTS = B.SC, B.GREAVE, B.BOOT, B.PANTS
BRASS, LEATHER, S = R.BRASS, AR.LEATHER, R.SKIN
HAIR = [(39, 40, 53), (58, 54, 54), (75, 74, 74)]
# quadro de 72 (8 linhas a mais em cima, 4 colunas de cada lado do de 64): a crista cabe na altura do
# perfil; o jogo mede o quadro pela altura da imagem e o pé pela última linha com pixel, então o
# Batedor fica no mesmo lugar na tela
W = Hh = 72
G, CX = 64, 33.0
PAD_T, PAD_X = 8, 4
BS.W = BS.Hh = W; BS.G = G; BS.CX = CX
BS.CREST_K = 1.0
BS.LANCE_TIP = PAD_T + 1
SEAT_H = BS.SEAT_H
CREST_K = 1.0
KEY = {'0': S[0], '1': S[1], '2': S[2], '3': S[3], 'W': (252, 254, 254), 'P': OUTL, 'T': (133, 65, 71),
       'M': (189, 104, 96), 'O': OUTL, 'h': HAIR[0], 'H': HAIR[1], 'g': HAIR[2],
       'a': SC[0], 'b': SC[1], 'c': SC[2], 'd': SC[3], 'e': SC[4]}


def grid(x0, y0, rows, key=KEY):
    px = {}
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch in key: px[(x0 + i, y0 + j)] = key[ch]
    return px


def raw(f, px):
    for (x, y), c in px.items(): f[y, x] = (*c, 255)


def belt(px, x0=20, x1=28, y=30):
    for x in range(x0, x1 + 1):
        px[(x, y)] = BRASS[2] if x % 3 == 0 else BRASS[1]
        px[(x, y + 1)] = LEATHER[2] if x % 2 else LEATHER[1]
        if x % 2: px[(x, y + 2)] = BRASS[1]


def belt_gaps(f, x0=20, x1=28, y=32):
    for x in range(x0, x1 + 1):
        if x % 2 == 0: f[y, x] = (*OUTL, 255)


def leg(xs_thigh, x_greave, xs_boot, light_left=True, splay=0):
    """Coxa (linhas 31-33), greva (34-37) e bota (38-39) penduradas no flanco.
    splay: a coxa desce abrindo para fora (de frente/costas a perna abraça o lombo)."""
    px = {}
    for k, y in enumerate(range(31, 34)):
        sh = -splay * (k // 2) if light_left else splay * (k // 2)
        for x in range(xs_thigh[0] + sh, xs_thigh[1] + 1 + sh):
            px[(x, y)] = PANTS[2] if (x == xs_thigh[0] + sh) == light_left else PANTS[1]
    for y in range(34, 38):
        px[(x_greave, y)] = GREAVE[2] if light_left else GREAVE[1]
        px[(x_greave + 1, y)] = GREAVE[1] if light_left else GREAVE[0]
    for i, x in enumerate(range(xs_boot[0], xs_boot[1] + 1)):
        px[(x, 38)] = BOOT[2] if i in (1, 2) else BOOT[1]
        px[(x, 39)] = BOOT[1] if i > 0 else BOOT[0]
    return px


# ================================================================== 's': de frente
FACE_S = ['.0000000.',
          '.1WP3PW1.',
          '.1233321.',
          '.012M210.',
          '..01210..']


def rider_s():
    f = np.zeros((48, 48, 4), np.uint8)
    px = {}
    for y in range(22, 30):                                       # couraça de escamas (peito)
        for x in range(19, 30):
            if y == 22 and 22 <= x <= 26: continue                  # o queixo fica por cima
            px[(x, y)] = B.scale_tone(x, y, 19, 29, 22)
    for x in range(22, 27): px[(x, 23)] = SC[3] if x < 25 else SC[2]   # gola
    belt(px)
    B.paint_outlined(f, px)
    belt_gaps(f)
    # braço da lança (à esquerda na tela: a mão direita do cavaleiro), capinha atrás no sovaco
    arm = {}
    for y, (a, b) in {22: (16, 18), 23: (15, 18), 24: (15, 18), 25: (16, 18)}.items():
        for x in range(a, b + 1): arm[(x, y)] = SC[4] if (y <= 23 and x <= 16) else SC[3] if y <= 23 else SC[2] if y == 24 else SC[1]
    for y in (26, 27): arm[(16, y)] = SC[2]; arm[(17, y)] = SC[1]
    for y in range(26, 30): arm[(18, y)] = TEAM[2] if y < 29 else TEAM[3]
    arm.update({(15, 28): S[2], (16, 28): S[3], (17, 28): S[1], (15, 29): S[1], (16, 29): S[2], (17, 29): S[0]})
    B.paint_outlined(f, arm)
    # braço da rédea (à direita), na sombra; a mão vem para a frente
    arm = {}
    for y, (a, b) in {22: (30, 32), 23: (30, 33), 24: (30, 33), 25: (30, 32)}.items():
        for x in range(a, b + 1): arm[(x, y)] = SC[3] if y == 22 else SC[2] if y == 23 else SC[1]
    for y in (26, 27): arm[(31, y)] = SC[1]; arm[(32, y)] = SC[0]
    for y in range(26, 29): arm[(30, y)] = TEAM[3]
    arm.update({(30, 29): S[2], (31, 29): S[1], (31, 28): S[1], (32, 28): S[0], (32, 29): S[0]})
    B.paint_outlined(f, arm)
    B.paint_outlined(f, leg((17, 19), 16, (15, 17), True, splay=1))
    B.paint_outlined(f, leg((29, 31), 31, (31, 33), False, splay=1))
    # rosto e capacete
    raw(f, grid(20, 17, FACE_S))
    for x in (21, 27): f[21, x] = (*OUTL, 255)
    for x in range(22, 27): f[22, x] = (*OUTL, 255)
    HELM.paint(f, HELM.render('s', (24.0, 15.0), yaw=90, crest_k=0.9, crest_w=3.4, taper=True))
    jug = {}
    for y in range(17, 21): jug[(20, y)] = SC[3] if y < 20 else SC[2]; jug[(28, y)] = SC[1] if y < 20 else SC[0]
    HELM.paint(f, jug)
    return f, (24, 32), (16, 28.5)


# ================================================================== 'n': de costas
def rider_n():
    f = np.zeros((48, 48, 4), np.uint8)
    raw(f, grid(22, 19, ['21110', '21110', '10000']))                  # nuca e pescoço (embaixo do guarda-nuca)
    px = {}
    for y in range(22, 30):
        for x in range(19, 30): px[(x, y)] = B.scale_tone(x, y, 19, 29, 22)
    CAPE = {22: (20, 28), 23: (19, 29), 24: (19, 29), 25: (19, 29), 26: (19, 29), 27: (19, 29), 28: (18, 30)}
    for y, (x0, x1) in CAPE.items():                              # capinha nas costas: abre embaixo, com dobras
        for x in range(x0, x1 + 1):
            if y == 22: t = 0 if x < 25 else 1
            elif y == 28: t = 2 if x % 2 else 3                   # barra
            elif x in (22, 25, 28): t = 2                         # dobras na sombra
            elif x in (20, 23) and y < 26: t = 0                  # dobras na luz (cima-esquerda)
            elif x >= 27: t = 2
            else: t = 1
            px[(x, y)] = TEAM[t]
    belt(px)
    B.paint_outlined(f, px)
    belt_gaps(f)
    for side, xs, tone in ((-1, (16, 18), (4, 3, 2, 1)), (1, (30, 32), (3, 2, 1, 0))):
        arm = {}
        for k, y in enumerate(range(22, 26)):
            for x in range(xs[0], xs[1] + 1): arm[(x, y)] = SC[tone[k]]
        ux = (16, 17) if side < 0 else (31, 32)
        for y in (26, 27): arm[(ux[0], y)] = SC[2 if side < 0 else 1]; arm[(ux[1], y)] = SC[1 if side < 0 else 0]
        B.paint_outlined(f, arm)
    B.paint_outlined(f, leg((17, 19), 15, (14, 16), True, splay=1))
    B.paint_outlined(f, leg((29, 31), 32, (32, 34), False, splay=1))
    HELM.paint(f, HELM.render('n', (24.0, 15.0), yaw=-90, crest_k=0.9, crest_w=3.4, taper=True))
    return f, (24, 32), (31, 27.0)


# ================================================================== 'ne': diagonal de costas
def rider_ne():
    f = np.zeros((48, 48, 4), np.uint8)
    # cabelo sob o guarda-nuca, jugular de perto no lado direito, um fio de rosto e o pescoço
    raw(f, grid(21, 17, ['hHHgh.1',
                         'hHHgh.1',
                         'hhHHh.0',
                         '.hhhh0O',
                         '..1110.']))
    px = {}
    for y in range(22, 30):
        for x in range(19, 30): px[(x, y)] = B.scale_tone(x, y, 19, 29, 22)
    for y in range(22, 29):                                       # capinha cobrindo as costas (lado de longe)
        for x in range(19, 27 if y < 28 else 26):
            if y == 22: px[(x, y)] = TEAM[0]
            elif y == 28: px[(x, y)] = TEAM[2] if x % 2 else TEAM[3]
            elif x in (21, 24): px[(x, y)] = TEAM[2]
            else: px[(x, y)] = TEAM[1]
    belt(px)
    B.paint_outlined(f, px)
    belt_gaps(f)
    far = {}                                                      # ombro de longe (a mão da lança vai para a frente)
    for y, (a, b) in {22: (17, 18), 23: (17, 18), 24: (17, 18)}.items():
        for x in range(a, b + 1): far[(x, y)] = SC[3] if y == 22 else SC[2]
    far[(17, 25)] = SC[1]
    B.paint_outlined(f, far)
    near = {}                                                     # braço de perto (rédea), na sombra
    for y, (a, b) in {22: (28, 30), 23: (28, 31), 24: (28, 31), 25: (29, 31)}.items():
        for x in range(a, b + 1): near[(x, y)] = SC[3] if y == 22 else SC[2] if y == 23 else SC[1]
    for y in (26, 27): near[(30, y)] = SC[1]; near[(31, y)] = SC[0]
    B.paint_outlined(f, near)
    B.paint_outlined(f, leg((28, 30), 29, (29, 31), False))
    HELM.paint(f, HELM.render('ne', (24.0, 15.0), yaw=-42, crest_k=CREST_K))
    jug = {}
    for y in range(17, 21): jug[(26, y)] = SC[3] if y < 19 else SC[2]; jug[(27, y)] = SC[2] if y < 20 else SC[1]
    HELM.paint(f, jug)
    return f, (24, 32), (15, 26.0)


rider_s, rider_n, rider_ne = BS.headroom(rider_s), BS.headroom(rider_n), BS.headroom(rider_ne)


# ================================================================== montagem
def saddle(c, proj, z):
    """Manta na cor do time no flanco (z = +-4.9), borda de bronze; couro da sela em cima."""
    px = {}
    for xi in np.arange(-10.0, 1.51, 0.25):
        for h in np.arange(18.25, 25.01, 0.25):
            zz = z if h < 23.5 else math.copysign(abs(z) - (h - 23.5) * 2.2, z)
            X, Y = proj(xi, h, zz)
            if h <= 18.75: col = BRASS[2] if int(math.floor(X)) % 2 == 0 else BRASS[1]
            elif xi <= -9.75 or xi >= 1.25: col = BRASS[1]
            else: col = TEAM[0] if 25.0 - h < 1.2 else TEAM[2] if h < 20.0 else TEAM[1]
            px[(int(math.floor(X)), int(math.floor(Y)))] = col
    B.paint_outlined(c, px)


def saddle_fb(c, pj):
    """De frente/costas a manta fica de quina: uma faixa na cor do time de cada lado do lombo,
    debaixo da coxa, com a barra de bronze embaixo."""
    sx, sy = pj(-3.0, SEAT_H, 0.0)
    y0 = int(round(sy)) - 1
    for side in (-1, 1):
        px = {}
        xa = int(round(sx)) + (-7 if side < 0 else 5)
        for y in range(y0, y0 + 7):
            for i, x in enumerate((xa, xa + 1)):
                last = y == y0 + 6
                if last: col = BRASS[2] if x % 2 == 0 else BRASS[1]
                elif y == y0: col = TEAM[1]
                else: col = (TEAM[1] if i == 0 else TEAM[2]) if side < 0 else (TEAM[2] if i == 0 else TEAM[3])
                px[(x, y)] = col
        B.paint_outlined(c, px)


def pennant(c, x0, y0, side, sway=0.0, flag=None):
    """Flâmula na cor do time presa no anel (x0 = coluna da esquerda da haste, y0 = linha do anel).
    side = +1 à direita da haste, -1 à esquerda.  Parada: pendurada, a brisa (sway) empurra a barra
    para fora; andando (flag = fase): voa para fora ondulando, como a do perfil."""
    px = {}
    if flag is None:
        for dy in range(4):
            sh = 1 if (sway >= 1 and dy >= 2) or (sway >= 0.5 and dy >= 3) else 0
            for i in range(3):
                if dy == 3 and i == 1: continue                                   # rabo de andorinha
                t = 0 if dy == 0 else 2 if (dy == 3 or i == 2) else 2 if (i == 1 and dy == 1) else 1
                x = (x0 + 3 + i + sh) if side > 0 else (x0 - 2 - i - sh)
                px[(x, y0 + dy)] = TEAM[t]
    else:
        Lf = 5
        for i in range(Lf):
            x = (x0 + 2 + i) if side > 0 else (x0 - 1 - i)
            top = y0 + round(i * 0.45 + 0.75 * math.sin(i * 1.3 - flag) * (i / (Lf - 1)))
            slope = math.cos(i * 1.15 - flag)
            for j in range(3):
                if i == Lf - 1 and j == 1: continue
                if j == 0: t = 0 if slope > -0.3 else 1
                elif j == 2: t = 2 if slope > -0.3 else 3
                else: t = 1 if slope > -0.3 else 2
                px[(x, top + j)] = TEAM[t]
    B.paint_outlined(c, px, over=False)


def lance(c, grip, k, back, keep=(), tip_y=PAD_T + 1, side=1, sway=0.0, flag=None):
    """Lança de elite com a flâmula do lado de fora (side)."""
    B.elite_lance(c, (grip[0], int(grip[1])), k=k, tip_y=tip_y, back=back, pennant=False, keep=keep)
    gy = int(grip[1]); y0 = tip_y + len(B.LEAF) + 2
    pennant(c, int(math.floor(grip[0] + 1 + (gy - y0) * k - 1)), y0, side, sway, flag)


LANCE = {                       # direção: (inclinação parada, andando, quanto passa da mão, lado da flâmula)
    's': (-0.16, -0.22, 8, -1), 'n': (0.12, 0.20, 4, 1), 'ne': (-0.16, -0.24, 4, -1)}


def compose(dirn, pose=None, coat='murzelo', rider_dy=0, sway=0.0, flag=None, walking=False):
    pose = pose or H3.idle_poses()[0]
    if dirn == 'se':
        return BS.compose(coat, pose, rider_dy=rider_dy, sway=sway, flag=flag, lance_k=0.3 if walking else None)[0]
    if dirn in ('s', 'n'):
        c, pj = HFB.render(dirn, pose, coat=coat, W=W, H=Hh, G=G, CX=CX)
        saddle_fb(c, pj)
    else:
        c, pj = H25.render(dirn, pose, coat=coat, W=W, H=Hh, G=G, CX=CX)
        saddle(c, pj, 4.9)
    rid, (hx, hy), hand = {'s': rider_s, 'n': rider_n, 'ne': rider_ne}[dirn]()
    sx, sy = pj(-3.0, SEAT_H, 0.0)
    ox, oy = int(round(sx - hx)), int(round(sy - hy)) + rider_dy
    grip = (hand[0] + ox, hand[1] + oy)
    k0, kw, back, side = LANCE[dirn]
    k = kw if walking else k0
    tip = PAD_T + 1 + rider_dy
    if dirn == 's':                                               # de frente: lança por cima da mão
        B.paste(c, rid, ox, oy)
        keep = [(y, x) for y in range(int(grip[1]) - 2, int(grip[1]) + 3) for x in range(int(grip[0]) - 2, int(grip[0]) + 3)
                if c[y, x, 3] and rgb(c, y, x) in B.SKINSET]
        lance(c, grip, k, back, keep, tip, side, sway, flag)
        head, _ = HFB.render('s', pose, coat=coat, W=W, H=Hh, G=G, CX=CX, shadow=False, only=('neck', 'ears', 'head'))
        m = head[..., 3] == 255
        c[m] = head[m]                                            # cabeça e pescoço do cavalo na frente do cavaleiro
    else:                                                         # de costas: lança atrás do corpo
        lance(c, grip, k, back, (), tip, side, sway, flag)
        B.paste(c, rid, ox, oy)
    return c


def profile(kind):
    """Tiras de perfil já aprovadas, na moldura de 72."""
    import pickle
    SPP = r"C:/Users/Usuario/Dominium/art/geradores/tropas/dados/"
    fr = pickle.load(open(SPP + {'idle': 'idle14.pkl', 'walk': 'walk.pkl'}[kind], 'rb'))
    return [np.pad(f, ((PAD_T, 0), (PAD_X, PAD_X), (0, 0))) for f in fr]


IDLE_DY = [0, 0, 0, 0, 0, 0, 1, 1, 1, 1]            # como no perfil: afunda 1 px quando o cavalo solta o ar
IDLE_SWAY = [0, 0.5, 1, 1, 1, 0.5, 0, 0, 0, 0]
WALK_DY = [0, 1, 1, 0, 0, 1, 1, 0]


def idle(dirn):
    if dirn == 'e': return profile('idle')
    return [compose(dirn, p, rider_dy=IDLE_DY[k], sway=IDLE_SWAY[k]) for k, p in enumerate(H3.idle_poses(10))]


def walk(dirn):
    if dirn == 'e': return profile('walk')
    return [compose(dirn, p, rider_dy=WALK_DY[k], flag=k / 8 * 2 * math.pi, walking=True) for k, p in enumerate(H3.walk_poses(8))]


MIRROR = {'w': 'e', 'sw': 'se', 'nw': 'ne'}
ORDER = ('s', 'se', 'e', 'ne', 'n', 'nw', 'w', 'sw')


def all_dirs(pose=None):
    base = {d: (profile('idle')[0] if d == 'e' else compose(d, pose)) for d in ('e', 'se', 's', 'ne', 'n')}
    for d, m in MIRROR.items(): base[d] = base[m][:, ::-1].copy()
    return base
