"""Batedor (cavalaria leve romana): o cavalo do próprio jogo (art/fontes/cavalo) com o cavaleiro feito
do aldeão vestido de romano (couro como o Arqueiro, galea com crista), lança na mão.
O cavalo só tem as diagonais (se/ne e espelhos), como os animais; o jogo usa a mais próxima."""
import numpy as np
from PIL import Image
import troops as T
import roman as R
import roman_anim2 as V2
import roman_hold2 as RH
import heads2 as H
import archer as AR
from warrior import rgb, TEAM

OUTL = (32, 32, 32)
HORSE = 'C:/Users/Usuario/Dominium/art/fontes/cavalo/unit_cavalo_%s_%s_%s.png'
CW = CH = 56
HOX, HOY = 8, 15                 # onde o quadro 41x41 do cavalo fica na tela
SEAT = (13, 13)                  # meio do lombo, no quadro do cavalo (x, y da linha do lombo)


def horse_frames(coat, anim, d):
    a = np.array(Image.open(HORSE % (coat, anim, d)).convert('RGBA'))
    return [a[:, i * 41:(i + 1) * 41].copy() for i in range(a.shape[1] // 41)]


def scout_dress(d):
    b = V2.base(d).copy()
    ft = AR.face_top(d)
    for y in range(ft + 5, b.shape[0]):
        for x in range(b.shape[1]):
            if b[y, x, 3] and rgb(b, y, x) in AR.IRON2LEATH:
                b[y, x] = (*AR.IRON2LEATH[rgb(b, y, x)], 255)
    return b


def belt_row(b):
    rows = [y for y in range(b.shape[0]) if any(b[y, x, 3] and rgb(b, y, x) in TEAM for x in range(b.shape[1]))]
    return max(rows)


def rider(d, mirror):
    b = scout_dress(d)
    f = b.copy()
    RH.spear_in_hand(f, b, H.VIEW[d][1])
    by = belt_row(b)
    spear = np.any(f != b, axis=-1)
    legs = b.copy(); legs[:by + 1] = 0
    up = f.copy(); up[by + 1:][~spear[by + 1:]] = 0
    # fecha a cintura cortada
    for x in range(up.shape[1]):
        if up[by, x, 3] and rgb(up, by, x) != OUTL and not up[by + 1, x, 3]: up[by + 1, x] = (*OUTL, 255)
    if mirror: up, legs = up[:, ::-1].copy(), legs[:, ::-1].copy()
    xs = np.where(up[by, :, 3] > 0)[0]
    return up, legs, ((xs.min() + xs.max()) / 2, by)


def paste(c, img, x, y, under=False):
    h, w = img.shape[:2]
    for j in range(h):
        for i in range(w):
            if img[j, i, 3] and 0 <= y + j < c.shape[0] and 0 <= x + i < c.shape[1]:
                if under and c[y + j, x + i, 3] == 255: continue
                c[y + j, x + i] = img[j, i]


def blanket(c, cx, top):
    """Manta na cor do time por baixo do cavaleiro, caindo pelo flanco."""
    px = {}
    for y in range(top, top + 4):
        for x in range(cx - 4, cx + 4):
            k = y - top
            px[(x, y)] = TEAM[3] if k == 3 else TEAM[2] if (x == cx - 4 or k == 2) else TEAM[1] if k else TEAM[0]
    T.paint(c, px)


def mount(coat='baio', anim='parado', d='se', k=0, rider_d='se'):
    horse = horse_frames(coat, anim, d)[k]
    c = np.zeros((CH, CW, 4), np.uint8)
    paste(c, horse, HOX, HOY)
    up, legs, (wx, wy) = rider(rider_d, mirror=True)
    sx, sy = HOX + SEAT[0], HOY + SEAT[1]
    blanket(c, sx, sy)
    ox, oy = int(round(sx - wx)), sy - wy
    paste(c, up, ox, oy)
    return c


if __name__ == '__main__':
    import sys
    c = mount()
    out = sys.argv[1]
    S = 8
    bg = np.zeros_like(c); bg[...] = (236, 232, 220, 255)
    a = c[..., 3:4] / 255.0; bg[..., :3] = (c[..., :3] * a + bg[..., :3] * (1 - a)).astype(np.uint8)
    Image.fromarray(bg).resize((CW * S, CH * S), Image.NEAREST).save(out)


# ---------------------------------------------------------------- v2: cavaleiro de perfil no cavalo B
import archer_atk2 as A2
import horse3 as H3

ARM_E = (30, 34, 31, 43)          # braço do aldeão de perfil (com contorno), como no tiro do Arqueiro
FILL_E = (31, 35, 32, 42)


def rider_side():
    """Cavaleiro de perfil (olhando para a direita): o braço do aldeão girado 90° para a frente,
    segurando a lança na frente do peito; da cintura para baixo some (está sentado)."""
    f = scout_dress('e')
    by = belt_row(f)
    arm = A2.cut_block(f, ARM_E)
    A2.fill_torso(f, FILL_E)
    A2.reseal(f)
    rot = np.rot90(arm, 1)
    ax, ay = 34, 32
    A2.paste(f, rot, ax, ay)
    j, rows = A2.hand_end(rot, 'right')
    hand = (ax + j, ay + (rows[0] + rows[-1]) // 2)
    f[by + 1:] = 0
    for x in range(f.shape[1]):
        if f[by, x, 3] and rgb(f, by, x) != OUTL: f[by + 1, x] = (*OUTL, 255)
    xs = np.where(f[by, :, 3] > 0)[0]
    return f, ((xs.min() + xs.max()) / 2, by), hand


def compose_side(horse, HX=6, HY=21, seat=(18, 14), spear=True):
    c = np.zeros((64, 64, 4), np.uint8)
    paste(c, horse, HX, HY)
    up, (wx, wy), hand = rider_side()
    sx, sy = HX + seat[0], HY + seat[1]
    ox, oy = int(round(sx - wx)), sy - wy
    paste(c, up, ox, oy)
    # manta na cor do time caindo pelo flanco, por baixo do cavaleiro
    px = {}
    for y in range(sy + 1, sy + 6):
        for x in range(sx - 5, sx + 5):
            k = y - sy - 1
            px[(x, y)] = TEAM[3] if k == 4 else TEAM[2] if (x in (sx - 5, sx + 4) or k == 3) else TEAM[0] if k == 0 else TEAM[1]
    T.paint(c, px)
    # a perna montada: canela e sandália descendo pelo flanco, abaixo da manta
    AR.side_legs(c, sy + 4, sy + 11, sx - 1, +1, 0, 0, 0)
    hx, hy = hand[0] + ox, hand[1] + oy
    if spear:
        keep = [(x, y) for y in range(hy - 2, hy + 3) for x in range(hx - 2, hx + 3)
                if c[y, x, 3] and rgb(c, y, x) in T.SKINS]
        T.spear(c, (hx + 0.5, hy + 0.5), (0.22, -1), 9, 16, force_outline=True)
        for (x, y) in keep: pass
    return c


def horse_b(k=0):
    return H3.render(H3.horse(H3.idle_poses(10)[k]), mirror=False)
