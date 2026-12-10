"""Batedor v3: cavaleiro romano com armadura pesada, diferente do Lanceiro (faixas de ferro) e do
Arqueiro (couro): couraça de escamas de bronze OU cota de malha, ombreiras, capa na cor do time
caindo sobre a garupa, penacho comprido no capacete, sela de quatro cornos com manta franjada,
perna com grevas e bota.  Corpo, cabeça e braço são os do aldeão (braço girado 90° para a frente)."""
import math
import numpy as np
import troops as T
import roman as R
import roman_anim2 as V2
import archer as AR
import archer_atk2 as A2
import horse3 as H3
from warrior import rgb, TEAM

OUTL = (32, 32, 32)
SCALE = [(96, 58, 30), (150, 96, 40), (200, 140, 50), (234, 190, 90), (250, 226, 150)]   # escamas de bronze
MAIL = [(52, 56, 66), (100, 106, 118), (134, 142, 154), (164, 172, 184), (204, 212, 222)]   # malha de ferro
GREAVE = [(90, 96, 108), (160, 168, 180), (214, 222, 230)]
BOOT = [(52, 28, 39), (90, 52, 39), (136, 82, 52)]
PANTS = [(60, 34, 40), (92, 52, 58), (122, 72, 76)]
SKINSET = set(T.SKINS) | {(150, 73, 76), (189, 104, 96), (166, 78, 81), (207, 123, 105), (174, 88, 87), (197, 115, 102), (133, 65, 71)}

ARM_E = (30, 34, 31, 43)
FILL_E = (31, 35, 32, 42)


def belt_row(b):
    rows = [y for y in range(b.shape[0]) if any(b[y, x, 3] and rgb(b, y, x) in TEAM for x in range(b.shape[1]))]
    return max(rows)


def armour_px(x, y, base, kind):
    """Cor da armadura num pixel: base 1..3 (sombra..luz)."""
    if kind == 'escamas':
        k = (x + (y // 2) % 2) % 2
        if y % 2 == 0: s = base + (1 if k == 0 else 0)          # borda de cima de cada escama, clara
        else: s = base - (1 if k == 1 else 0)                    # a sombra embaixo da escama
        return SCALE[max(0, min(4, s))]
    s = base + (1 if (x + y) % 2 == 0 else 0)                    # malha: xadrez miúdo
    return MAIL[max(0, min(4, s))]


def rider(kind):
    """Cavaleiro de perfil (olhando para a direita), vestido e com o braço da lança para a frente."""
    f = V2.base('e').copy()
    ft = AR.face_top('e')
    by = belt_row(f)
    arm = A2.cut_block(f, ARM_E)
    A2.fill_torso(f, FILL_E)
    A2.reseal(f)
    top = ft + 6                                                   # ombro
    # tronco: tudo que não é contorno nem pele vira armadura, com luz na frente e sombra atrás
    h, w = f.shape[:2]
    for y in range(top, by):
        xs = [x for x in range(w) if f[y, x, 3] and rgb(f, y, x) != OUTL]
        if not xs: continue
        x0, x1 = min(xs), max(xs)
        for x in xs:
            if rgb(f, y, x) in SKINSET and y < top + 2: continue
            t = (x - x0) / max(1, x1 - x0)
            base = 1 if t < 0.3 else 3 if t > 0.75 else 2
            f[y, x] = (*armour_px(x, y, base, kind), 255)
    # volume da armadura: um pixel a mais nas costas e no peito
    for y in range(top + 1, by):
        xs = [x for x in range(w) if f[y, x, 3] and rgb(f, y, x) != OUTL]
        if not xs: continue
        for x, d in ((min(xs) - 1, -1), (max(xs) + 1, +1)):
            if f[y, x, 3] and rgb(f, y, x) == OUTL:
                f[y, x] = (*armour_px(x, y, 1 if d < 0 else 3, kind), 255)
                if not f[y, x + d, 3]: f[y, x + d] = (*OUTL, 255)
    # cinto de bronze
    for x in range(w):
        if f[by, x, 3] and rgb(f, by, x) != OUTL: f[by, x] = (*(R.BRASS[2] if x % 2 else R.BRASS[1]), 255)
    # braço: girado 90° para a frente; a manga vira armadura até o cotovelo
    rot = np.rot90(arm, 1)
    pts = {}
    for i in range(rot.shape[0]):
        for j in range(rot.shape[1]):
            if rot[i, j, 3] and tuple(rot[i, j, :3]) != OUTL:
                c = tuple(int(v) for v in rot[i, j, :3])
                if c not in SKINSET: c = armour_px(34 + j, 32 + i, 2 + (i == 1), kind)
                pts[(34 + j, 32 + i)] = c
    A2.paste(f, rot, 34, 32)
    for (x, y), c in pts.items(): f[y, x] = (*c, 255)
    j, rows = A2.hand_end(rot, 'right')
    hand = (34 + j, 32 + (rows[0] + rows[-1]) // 2)
    # ombreira (humeral) arredondada por cima do braço
    sh = {}
    for dx, dy in ((0, 0), (1, 0), (2, 0), (-1, 1), (0, 1), (1, 1), (2, 1), (3, 1)):
        sh[(33 + dx, 31 + dy)] = armour_px(33 + dx, 31 + dy, 3 if dy == 0 else 2, kind)
    T.paint(f, sh)
    # penacho de crina comprido caindo para trás
    crest = [(x, y) for y in range(0, ft) for x in range(w) if f[y, x, 3] and rgb(f, y, x) in TEAM]
    if crest:
        cx = min(x for x, y in crest); cy = min(y for x, y in crest)
        tail = {}
        for k in range(7):
            x = cx - 1 - k; y = cy + 1 + round(k * 0.8)
            tail[(x, y)] = TEAM[1] if k % 2 else TEAM[0]
            tail[(x, y + 1)] = TEAM[2]
        tmp = f.copy(); outline_dict(tmp, tail)
        m = np.any(tmp != f, axis=-1) & ((f[..., 3] == 0) | np.array([[(x, y) in tail for x in range(w)] for y in range(h)]))
        f[m] = tmp[m]
    f[by + 1:] = 0
    for x in range(w):
        if f[by, x, 3] and rgb(f, by, x) != OUTL: f[by + 1, x] = (*OUTL, 255)
    xs = np.where(f[by, :, 3] > 0)[0]
    return f, ((xs.min() + xs.max()) / 2, by), hand, top


def paste(c, img, x, y):
    h, w = img.shape[:2]
    for j in range(h):
        for i in range(w):
            if img[j, i, 3] and 0 <= y + j < c.shape[0] and 0 <= x + i < c.shape[1]:
                c[y + j, x + i] = img[j, i]


def outline_dict(c, px, over=False):
    h, w = c.shape[:2]
    for (x, y), col in px.items():
        if 0 <= x < w and 0 <= y < h: c[y, x] = (*col, 255)
    for (x, y) in px:
        for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            X, Y = x + ex, y + ey
            if (X, Y) not in px and 0 <= X < w and 0 <= Y < h and (over or not c[Y, X, 3] or c[Y, X, 3] < 255):
                c[Y, X] = (*OUTL, 255)


def cloak(c, sx_back, sy_sh, seat_y):
    """Capa (sagum) na cor do time: presa no ombro, caindo pelas costas sobre a garupa."""
    px = {}
    for y in range(sy_sh, seat_y + 8):
        k = y - sy_sh
        x1 = sx_back + (1 if k > 2 else 0)
        x0 = sx_back - 1 - min(10, int(k * 0.9))
        for x in range(x0, x1 + 1):
            fold = (x - x0) % 3
            px[(x, y)] = TEAM[3] if y == seat_y + 7 else TEAM[2] if fold == 0 else TEAM[0] if fold == 2 and k < 4 else TEAM[1]
    outline_dict(c, px, over=True)


def saddle(c, sx, sy):
    """Sela romana de quatro cornos (couro) sobre a manta franjada na cor do time."""
    px = {}
    for y in range(sy + 1, sy + 6):                                # manta
        k = y - sy - 1
        for x in range(sx - 6, sx + 5):
            px[(x, y)] = R.BRASS[2] if (k == 4 and x % 2 == 0) else R.BRASS[1] if k == 4 else TEAM[2] if k == 3 else TEAM[1] if (x + k) % 4 else TEAM[0]
    outline_dict(c, px, over=True)
    s = {}
    for x in range(sx - 5, sx + 4): s[(x, sy + 1)] = AR.LEATHER[1]; s[(x, sy + 2)] = AR.LEATHER[0]
    s[(sx + 4, sy)] = AR.LEATHER[2]; s[(sx + 4, sy + 1)] = AR.LEATHER[1]      # cornos da frente
    s[(sx - 6, sy)] = AR.LEATHER[2]; s[(sx - 6, sy + 1)] = AR.LEATHER[1]      # cornos de trás
    outline_dict(c, s, over=True)


def leg(c, sx, sy, kind):
    """Coxa para a frente sobre a sela, joelho, canela com greva e bota descendo pelo flanco."""
    px = {}
    for k in range(4):                                             # coxa (calça escura de cavaleiro)
        x = sx - 1 + k; y = sy + 1 + k // 2
        px[(x, y)] = PANTS[2]; px[(x, y + 1)] = PANTS[1]
    kx, ky = sx + 3, sy + 3                                        # joelho
    for y in range(ky, ky + 6):                                    # greva
        r = y - ky
        px[(kx, y)] = GREAVE[1] if r < 4 else BOOT[1]
        px[(kx + 1, y)] = GREAVE[2] if r < 4 else BOOT[2]
    px[(kx + 2, ky + 5)] = BOOT[2]; px[(kx - 1, ky + 5)] = BOOT[0]
    px[(kx, ky)] = GREAVE[2]
    outline_dict(c, px, over=True)


def compose(kind='escamas', horse=None, HX=6, HY=21, seat=(18, 14), shield=False):
    if horse is None: horse = H3.render(H3.horse(H3.idle_poses(10)[0]), mirror=False)
    c = np.zeros((64, 64, 4), np.uint8)
    paste(c, horse, HX, HY)
    up, (wx, wy), hand, top = rider(kind)
    sx, sy = HX + seat[0], HY + seat[1]
    ox, oy = int(round(sx - wx)), sy - wy
    # capa atrás de tudo do cavaleiro
    back = min(x for x in range(up.shape[1]) if up[top + 1, x, 3])
    cloak(c, ox + back + 1, oy + top, sy)
    if shield:
        cx, cy = ox + back - 4, oy + top + 5
        px = {}
        for y in range(cy - 5, cy + 6):
            for x in range(cx - 5, cx + 6):
                dd = math.hypot(x - cx, (y - cy) * 1.05)
                if dd <= 5.2:
                    px[(x, y)] = R.BRASS[1] if dd > 4.2 else (R.BRASS[2] if dd < 1.3 else TEAM[1] if (x + y) % 5 else TEAM[2])
        outline_dict(c, px, over=True)
    saddle(c, sx, sy)
    paste(c, up, ox, oy)
    leg(c, sx, sy, kind)
    hx, hy = hand[0] + ox, hand[1] + oy
    keep = [(y, x) for y in range(hy - 2, hy + 3) for x in range(hx - 1, hx + 2) if c[y, x, 3] and rgb(c, y, x) in SKINSET]
    T.spear(c, (hx + 0.5, hy + 0.5), (0.45, -1), 8, 17, keep=keep, force_outline=True)
    for (y, x) in keep: pass
    return c
