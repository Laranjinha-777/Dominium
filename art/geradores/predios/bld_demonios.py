"""Demônios: a Horda base (antes de escolher um Deus) e um estilo para cada um dos Quatro Maiores.
Amostra de estilo: a Casa (2x2) em cinco versões.
  horda     : basalto negro com rachaduras em brasa, telhado de couro esticado sobre costelas,
              chifres nas pontas da cumeeira, emblema do Véu Rasgado na cor do time, braseiro de osso.
  arnylke   : barraco de tábuas podres e palha mofada, cogumelos gigantes, limo pingando,
              bolsa de pus que pulsa, moscas, caldeirão borbulhando com miasma verde.
  vastrak   : bunker de chapas de ferro negro com rebites de latão, telhado em pirâmide com espigões,
              pilha de crânios, crânio na lança, estandarte do time, manchas de sangue.
  azkhem    : torre-casa redonda de pedra azul com faixas de ouro, janelas com luz ciano,
              agulha fina com cristal, anel de runas flutuando e girando, braseiro de fogo azul.
  ashaeloth : pavilhão de mármore sobre ruínas, cúpula em cebola roxa com nervuras de ouro,
              cortinas de seda balançando, coluna quebrada, incensário com fumaça rosada."""
import sys, os, math
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from iso import *
from bld_all import post, BONEC
import bld_v2 as V2
from bld_v2 import FR, blend, smoke, GOLD, IRON
from bld_chefatura3 import cylinder, disc, cone, pyramid_roof, pennant
from bld_chefatura4 import fire2
from gore import *

# ----------------------------------------------------------------------------- paletas
BASALT = [(14, 10, 16), (26, 18, 26), (40, 28, 36), (58, 40, 48), (82, 58, 62), (110, 80, 80)]
HIDE = [(52, 20, 24), (86, 30, 32), (122, 44, 40), (160, 66, 52), (196, 98, 72)]
BONE = [(96, 80, 64), (150, 128, 98), (200, 180, 140), (236, 222, 186)]
RUST = [(36, 24, 28), (70, 46, 44), (112, 68, 52), (150, 96, 64)]
EMBER = [(120, 20, 20), (190, 44, 28), (240, 110, 40), (255, 196, 90)]

ROTW = [(28, 30, 24), (46, 48, 34), (68, 68, 44), (92, 90, 56), (120, 116, 72), (150, 144, 96)]
MOLD = [(40, 44, 24), (66, 74, 34), (98, 108, 44), (132, 140, 60), (170, 172, 88)]
SLIME = [(58, 100, 36), (100, 160, 50), (160, 210, 80), (214, 240, 150)]
FLESH = [(70, 34, 50), (112, 58, 74), (150, 90, 96), (190, 128, 118)]
PUS = [(176, 160, 70), (220, 206, 110), (246, 238, 170)]
CAP = [(92, 60, 30), (140, 96, 40), (186, 140, 60), (220, 186, 100)]
MOSSBONE = [(70, 72, 44), (126, 124, 80), (170, 166, 110), (208, 204, 150)]

IRONB = [(12, 10, 14), (24, 22, 28), (40, 36, 44), (62, 56, 66), (90, 82, 92)]
BRASS = [(80, 46, 18), (138, 88, 30), (192, 134, 48), (236, 196, 110)]
BLOOD = [(70, 8, 12), (120, 16, 22), (170, 30, 32)]

AZ = [(14, 16, 38), (26, 32, 70), (40, 52, 108), (62, 84, 150), (96, 124, 190), (150, 176, 226)]
CYAN = [(40, 120, 150), (80, 190, 210), (170, 240, 248), (236, 255, 255)]
DARK = [(40, 10, 60), (90, 30, 130), (160, 70, 220), (220, 170, 255)]

MARB = [(96, 78, 98), (140, 120, 140), (190, 172, 190), (226, 214, 226), (246, 240, 246)]
PURP = [(30, 12, 38), (56, 22, 66), (88, 36, 100), (124, 56, 134), (164, 92, 168)]
SILK = [(120, 30, 70), (176, 52, 100), (222, 96, 140), (246, 160, 186)]


# ----------------------------------------------------------------------------- ajudantes
def near_seg(u, v, a, b, w=0.6):
    (x0, y0), (x1, y1) = a, b
    dx, dy = x1 - x0, y1 - y0
    t = max(0, min(1, ((u - x0) * dx + (v - y0) * dy) / (dx * dx + dy * dy + 1e-9)))
    return math.hypot(u - x0 - t * dx, v - y0 - t * dy) < w


def on_path(u, v, pts, w=0.6):
    return any(near_seg(u, v, pts[i], pts[i + 1], w) for i in range(len(pts) - 1))


def sag_roof_x(I, x0, y0, x1, y1, ze, zr, sag=3.0, over=0.18, front_fn=None, back_fn=None, gable_fn=None, N=16):
    """Telhado de duas águas com a cumeeira afundada no meio (casa velha cedendo)."""
    ym = (y0 + y1) / 2
    xa, xb, ya, yb = x0 - over, x1 + over, y0 - over, y1 + over
    sg = lambda t: sag * math.sin(math.pi * t)
    ridge = [I.P(xa + (xb - xa) * k / N, ym, zr - sg(k / N)) for k in range(N + 1)]
    back = I.poly([I.P(xa, ya, ze), I.P(xb, ya, ze)] + ridge[::-1])
    front = I.poly(ridge + [I.P(xb, yb, ze), I.P(xa, yb, ze)])
    gable = I.poly([I.P(x1, y0, ze), I.P(x1, ym, zr - sg((x1 - xa) / (xb - xa))), I.P(x1, y1, ze)])
    R0, R1 = I.P(xa, ym, zr), I.P(xb, ym, zr)
    def uv(x, y, E0):
        eu = (R1[0] - R0[0], R1[1] - R0[1]); ev = (E0[0] - R0[0], E0[1] - R0[1])
        t, v = I.face_uv(x, y, R0, eu, ev)
        for _ in range(3):
            d = sg(min(1, max(0, t))) * (1 - v)
            t, v = I.face_uv(x, y - d, R0, eu, ev)
        return t * math.hypot(*eu), v
    if gable_fn: I.fill(gable, gable_fn)
    if back_fn: I.fill(back, lambda x, y: back_fn(x, y, uv(x, y, I.P(xa, ya, ze))))
    if front_fn: I.fill(front, lambda x, y: front_fn(x, y, uv(x, y, I.P(xa, yb, ze))))
    return ridge


def veil_tear(I, x, y, f, big=False):
    """Emblema da Horda: o Véu Rasgado - um rasgo vertical em brasa cercado por quatro marcas (os Quatro)."""
    h = 4 if big else 3
    glow = [EMBER[3], EMBER[2], EMBER[3], EMBER[3], EMBER[2], EMBER[1], EMBER[2], EMBER[3]][f % FR]
    for j in range(-h, h + 1):
        w = int(round((1 - (j / (h + 0.5)) ** 2) * (2 if big else 1.6)))
        for i in range(-w, w + 1):
            c = TEAM[2] if i < 0 else TEAM[1]
            if abs(i) == w: c = TEAM[0]
            if i == 0 and abs(j) < h: c = glow if abs(j) < h - 1 else EMBER[1]
            I.px(x + i, y + j, c)
    r = h + 2
    for dx, dy in ((0, -r), (0, r), (-r + 1, 0), (r - 1, 0)):
        I.px(x + dx, y + dy, TEAM[3])


def horn(I, x, y, side, L=11, f=0, pal=None):
    """Chifre curvo saindo da ponta da cumeeira, para fora e para cima."""
    BONE = pal or globals()['BONE']
    for k in range(L * 3):
        t = k / (L * 3 - 1)
        cx = x + side * (5 * t + 2.5 * t * t - 3.5 * t ** 3)
        cy = y - L * (t ** 0.8)
        w = 2.4 * (1 - t) + 0.4
        for i in range(-2, 3):
            if abs(i) > w: continue
            c = BONE[2] if i * side < 0 else BONE[1]
            if t > 0.75: c = BONE[3] if i * side <= 0 else BONE[2]
            if int(t * 9) % 3 == 0 and t < 0.7: c = BONE[0] if i * side > 0 else BONE[1]     # anéis
            I.px(cx + i, cy, c)


def skull(I, x, y, s=5, lit=True):
    rows5 = [".BBB.", "BBBBB", "BdBdB", "BBBBB", ".bBb."]
    rows4 = [".BB.", "BBBB", "dBBd", ".bb."]
    rows = rows5 if s == 5 else rows4
    col = {'B': BONE[3] if lit else BONE[2], 'b': BONE[1], 'd': BASALT[0]}
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch != '.':
                c = col[ch]
                if ch == 'B' and i >= len(r) - 2: c = BONE[2] if lit else BONE[1]
                I.px(x - len(r) // 2 + i, y - len(rows) + 1 + j, c)


def mushroom(I, x, y, w, h, stem=3, pal=CAP, spots=True, seed=0):
    """Cogumelo: chapéu em meia-elipse com pintas, lamelas escuras embaixo, talo pálido."""
    for j in range(stem):
        for i in range(-max(1, w // 4), max(1, w // 4) + 1):
            I.px(x + i, y - j, MOLD[4] if i <= 0 else MOLD[3])
    top = y - stem
    for j in range(h + 1):
        yy = top - j
        hw = w * math.sqrt(max(0, 1 - (j / (h + 0.5)) ** 2))
        for i in range(-int(round(hw)), int(round(hw)) + 1):
            c = pal[2] if i < 0 else pal[1]
            if j == 0: c = pal[0]
            elif j >= h - 1 and i < 0: c = pal[3]
            if spots and j > 0 and hsh(i + seed, j) > 0.86: c = BONEC
            I.px(x + i, yy, c)


def drip(I, x, y, f, k, n=4, pal=SLIME):
    """Fio de limo pingando: escorre e cai em loop."""
    ph = (f + k * 3) % FR
    L = min(n, 1 + ph // 2)
    for j in range(L): I.px(x, y + j, pal[1] if j < L - 1 else pal[2])
    if ph >= 6: I.px(x, y + n + (ph - 5) * 2, pal[2])


def flies(I, cx, cy, f, n=5, r=6):
    for k in range(n):
        a = 2 * math.pi * (f / FR + k / n) * (1 if k % 2 else -1) + k
        I.px(cx + math.cos(a) * r * (0.6 + 0.4 * hsh(k, 1)), cy + math.sin(a * 1.3) * r * 0.5, BASALT[0])


def iron_bowl_fire(I, tx, ty, f, z=0, pal=None, seed=0, legs=BONE, bowl=None):
    bx, by = I.P(tx, ty, z)
    for dx in (-3, 0, 3):
        I.line((bx + dx * 0.3, by - 6), (bx + dx, by), legs[1] if dx >= 0 else legs[2])
    if bowl == 'skull':                                                    # crânio virado servindo de bacia
        for i in range(-3, 4): I.px(bx + i, by - 7, BONE[3] if i < 0 else BONE[2])
        for i in range(-2, 3): I.px(bx + i, by - 6, BONE[2] if i < 0 else BONE[1])
        I.px(bx - 1, by - 6, BASALT[0]); I.px(bx + 1, by - 6, BASALT[0])
    else:
        for i in range(-3, 4):
            I.px(bx + i, by - 7, RUST[2] if i < 0 else RUST[1])
            if abs(i) < 3: I.px(bx + i, by - 6, RUST[0])
    if pal is None:
        for i in range(-2, 3): I.px(bx + i, by - 8, EMBER[0] if i % 2 else EMBER[1])
        fire2(I, bx, by - 9, f, w=3, h=9, seed=seed)
    else:
        for i in range(-2, 3): I.px(bx + i, by - 8, pal[0])
        for i in range(-3, 4):
            base = 9 * (1 - (abs(i) / 3.8) ** 2)
            tip = base * (0.7 + 0.45 * hsh(i * 7 + seed, f))
            for j in range(int(tip + 0.5)):
                r = max(abs(i) / 3.5, j / max(tip, 1))
                c = pal[0] if r > 0.78 else (pal[1] if r > 0.5 else (pal[2] if r > 0.25 else pal[3]))
                I.px(bx + i + int(round(math.sin(f * 0.8 + j * 0.6 + seed) * j / 9 * 1.3)), by - 9 - j, c)
    return bx, by - 9


# ----------------------------------------------------------------------------- horda
def basalt_wall(lit, cracks=(), f=0):
    base = 4 if lit else 3
    glow = [EMBER[1], EMBER[2], EMBER[2], EMBER[1], EMBER[0], EMBER[1], EMBER[2], EMBER[1]][f % FR]
    def fn(u, v, x, y):
        for pts in cracks:
            if on_path(u, v, pts, 0.55): return glow
        row = int(v) // 4
        off = (row * 5) % 9
        if int(v) % 4 == 0: return BASALT[1]
        if int(u + off) % 9 == 0: return BASALT[1]
        c = BASALT[base] if hsh(int((u + off) / 9), row) > 0.35 else BASALT[base - 1]
        if int(v) % 4 == 3 and lit and hsh(int(u), row) > 0.55: c = BASALT[base + 1]
        return c
    return fn


def hide_roof(lit):
    def fn(x, y, uv):
        u, v = uv
        if v > 0.92: return HIDE[0]
        if int(u) % 7 == 0: return BONE[2] if lit else BONE[1]                    # costelas de osso
        if int(u) % 7 in (1, 6) and int(v * 20) % 2 == 0: return HIDE[0]           # costura
        base = 3 if lit else 2
        c = HIDE[base] if hsh(int(u / 3), int(v * 6)) > 0.25 else HIDE[base - 1]
        if lit and hsh(int(u), int(v * 14)) > 0.9: c = HIDE[4]
        return c
    return fn


def skin_roof(lit):
    """Telhado de peles esfoladas costuradas sobre costelas de osso, manchado de sangue."""
    def fn(x, y, uv):
        u, v = uv
        if v > 0.92: return SKIN[0]
        if int(u) % 8 == 0: return BONE[2] if lit else BONE[1]
        if int(u) % 8 in (1, 7) and int(v * 22) % 2 == 0: return SKIN[0]
        base = 2 if lit else 1
        c = SKIN[base] if hsh(int(u / 3), int(v * 6)) > 0.25 else SKIN[base - 1]
        if lit and hsh(int(u), int(v * 13)) > 0.93: c = SKIN[3]
        bl = math.sin(u * 0.45 + 2) + math.sin(v * 8 + u * 0.21)
        if bl > 1.3: c = GORE[2] if lit else GORE[1]
        if v > 0.7 and hsh(int(u), 5) > 0.78: c = GORE[2] if lit else GORE[1]        # sangue escorrendo
        return c
    return fn


def skull_band(lit, rows=(2,)):
    """Alicerce de pedra negra com crânios cravados."""
    def fn(u, v, x, y):
        k = int(u) % 5
        for r in rows:
            if int(v) == r + 1 and k in (1, 2, 3): return BONE[3 if lit else 2] if k < 3 else BONE[1]
            if int(v) == r and k in (1, 3): return BASALT[0]
            if int(v) == r and k == 2: return BONE[2 if lit else 1]
            if int(v) == r - 1 and k == 2: return BONE[1]
        return (BASALT[3] if lit else BASALT[2]) if int(v) % 5 else BASALT[1]
    return fn


def casa_horda(f):
    I = Iso(2, 76)
    x0, y0, x1, y1 = 0.4, 0.5, 1.66, 1.62
    I.box(x0 - 0.07, y0 - 0.07, x1 + 0.07, y1 + 0.07, 0, 5, skull_band(True), skull_band(False))
    L = (x1 - x0) * 16 * 1.118
    Lr = (y1 - y0) * 16 * 1.118
    cl = [[(2, 0), (3, 4), (1.5, 8), (3, 13)], [(L - 3, 0), (L - 4, 5), (L - 2.5, 9)]]
    cr = [[(Lr - 6, 2), (Lr - 4, 6), (Lr - 5, 12)]]
    I.box(x0, y0, x1, y1, 5, 22, basalt_wall(True, cl, f), basalt_wall(False, cr, f))
    box = (x0, y0, x1, y1, 5, 22)
    I.wall_paint(*box, 'left', L * 0.5 - 5, L * 0.5 + 5, 0, 13, maw_door(f))
    wall_stamp(I, box, 'right', Lr - 11, 1, FLAYED, flayed_col(True))
    zr = 45
    I.gable_roof_x(x0, y0, x1, y1, 22, zr, over=0.16, front_fn=skin_roof(True), back_fn=skin_roof(False),
                   gable_fn=lambda x, y: SKIN[1] if x % 3 else SKIN[0])
    ym = (y0 + y1) / 2
    R0, R1 = I.P(x0 - 0.16, ym, zr), I.P(x1 + 0.16, ym, zr)
    ex, ey = I.P((x0 + x1) / 2 + 0.1, y1 - 0.12, 33)
    veil_tear(I, ex, ey, f, big=True)
    rp = lambda q: (R0[0] + (R1[0] - R0[0]) * q, R0[1] + (R1[1] - R0[1]) * q)
    for q in (0.2, 0.5, 0.8):
        x, y = rp(q); spike(I, x, y - 1, L=4)
    # a empena vira uma cara de demônio: olhos em brasa e dentes
    glow = [EMBER[3], EMBER[2], EMBER[3], EMBER[3], EMBER[2], EMBER[1], EMBER[2], EMBER[3]][f]
    for sgn in (1, -1):
        X, Y = I.P(x1, ym + sgn * 0.24, 30)
        for i in range(-2, 3):
            yy = Y - i * 0.5 * (1 if True else 0) + (abs(i) == 2) * (-1 if i * sgn > 0 else 0)
            I.px(X + i, yy, glow if abs(i) < 2 else EMBER[1])
            I.px(X + i, yy + 1, BASALT[0])
    for k in range(-4, 5):
        X, Y = I.P(x1, ym - k * 0.09, 24)
        I.px(X, Y, BONE[3] if k % 2 else BASALT[0])
        if k % 2: I.px(X, Y - 1, BONE[2])
    I.outline()
    horn(I, R0[0] + 1, R0[1], -1, L=14)
    horn(I, R1[0] - 1, R1[1], +1, L=14)
    for q, L_ in ((0.35, 9), (0.66, 7)):
        x, y = rp(q); head_on_spike(I, int(x), int(y) - 1, L=L_, f=f, k=int(q * 10))
    # espigões na quina da direita
    qx, qy = I.P(x1 + 0.07, y0 - 0.07, 0)
    for z in (8, 17): hspike(I, qx + 1, qy - z, 1, L=4)
    impaled(I, *I.P(0.3, 1.95, 0))
    iron_bowl_fire(I, 1.95, 1.42, f, bowl='skull')
    I.outline()
    bx, by = I.P(0.3, 1.95, 0)
    blood_pool(I, bx, by + 1, w=4)
    falling_drop(I, bx + 1, by - 13, by, f)
    dx, dy = I.P(x0 + (x1 - x0) * 0.5, y1 + 0.3, 0)
    blood_pool(I, dx, dy, w=3, seed=1)
    sx_, sy_ = I.P(1.3, 1.2)
    I.shadow(sx_, sy_, 30, 12, 0.4)
    return I


# ----------------------------------------------------------------------------- arnylke
def rot_planks(lit):
    base = 4 if lit else 3
    def fn(u, v, x, y):
        col = int(u) // 3
        if int(u) % 3 == 0: return ROTW[0]
        c = ROTW[base - (col % 2)]
        if hsh(col, int(v / 3)) < 0.18: c = ROTW[base - 2]                   # mancha úmida
        if v < 2.5 + 3 * hsh(col, 3): c = MOLD[2] if lit else MOLD[1]        # limo subindo do chão
        if hsh(int(u), int(v)) > 0.97: c = PUS[0]                           # pústulas
        return c
    return fn


def moldy_thatch(lit):
    """Palha morta cinza-oliva, com placas de musgo verde e um remendo de tábuas."""
    def fn(x, y, uv):
        u, v = uv
        if v > 0.9: return ROTW[1] if int(u) % 2 else ROTW[0]
        base = 4 if lit else 3
        c = ROTW[base] if int(u) % 3 else ROTW[base - 1]
        if hsh(int(u / 3), int(v * 6)) < 0.2: c = ROTW[base - 2]                          # palha podre
        m = math.sin(u * 0.35 + 1.3) + math.sin(v * 7.0 + u * 0.12)                        # placas de musgo
        if m > 1.15: c = MOLD[3 if lit else 2] if int(u) % 3 else MOLD[2 if lit else 1]
        if lit and hsh(int(u), int(v * 11)) > 0.94: c = ROTW[5]
        if lit and 17 <= u < 25 and 0.38 <= v < 0.72:                                    # remendo de tábuas
            c = WOOD[3] if int(u) % 3 == 1 else WOOD[2] if int(u) % 3 else WOOD[1]
            if v < 0.43 or v > 0.67 or u >= 24: c = WOOD[1]
            if (int(u) - 17) % 3 == 1 and abs(v - 0.47) < 0.04: c = RUST[3]
        return c
    return fn


def bracket_fungus(I, x, y, w, pal=CAP):
    """Orelha-de-pau: cogumelo de prateleira saindo de uma quina."""
    for i in range(w + 1): I.px(x - i, y, pal[0])
    for i in range(w): I.px(x - i, y - 1, pal[2] if i > 0 else pal[1])
    for i in range(max(1, w - 2)): I.px(x - 1 - i, y - 2, pal[3])


TOX = [(52, 70, 22), (120, 170, 30), (184, 226, 60), (232, 250, 150)]


def miasma(I, x, y, f, n=3, rise=20, drift=7, pal=TOX):
    """Nuvem tóxica: bolhas que sobem e se abrem; borda escura para destacar do chão."""
    puffs = []
    for k in range(n):
        ph = ((f / FR) + k / n) % 1.0
        puffs.append((ph, x + ph * drift + math.sin(ph * 6 + k) * 1.0, y - ph * rise, 1.6 + ph * 2.4, 0.95 * (1 - ph) ** 0.6))
    for ph, cx, cy, r, a in sorted(puffs, reverse=True):
        for dy in range(-5, 6):
            for dx in range(-5, 6):
                d = math.hypot(dx, dy * 1.15)
                if d > r + 0.6: continue
                if d > r - 0.4: c = pal[0]
                elif dx + dy < -r * 0.6: c = pal[3]
                elif dx + dy < r * 0.3: c = pal[2]
                else: c = pal[1]
                blend(I, cx + dx, cy + dy, c, a)


def cauldron(I, tx, ty, f):
    kx, ky = I.P(tx, ty, 0)
    for i in (-4, 4): I.px(kx + i, ky, IRONB[1])
    for i in (-1, 0, 1): I.px(kx + i, ky + 1, EMBER[[1, 2, 1, 3][(f + i) % 4]])
    for j, hw in enumerate((3, 4, 5, 5, 5)):
        for i in range(-hw, hw + 1):
            I.px(kx + i, ky - 1 - j, IRONB[4] if i < -2 else (IRONB[3] if i < 2 else IRONB[2]))
    for i in range(-6, 7): I.px(kx + i, ky - 6, IRONB[4] if i < 0 else IRONB[3])
    for i in range(-5, 6): I.px(kx + i, ky - 7, SLIME[2] if (i + f) % 4 else SLIME[3])
    bx = kx + [-3, 1, 3, -1, 2, -2, 0, 3][f]
    I.px(bx, ky - 8, SLIME[3]); I.px(bx + 1, ky - 8, SLIME[2])
    return kx, ky - 9


SICK = [(62, 32, 40), (112, 66, 70), (160, 108, 100), (198, 148, 126), (226, 190, 160)]


def blob(I, cx, cy, R, z0, H, fn, prof=lambda h: math.sqrt(max(0.0, 1 - h ** 2.2))):
    """Massa arredondada (cúpula de carne): discos empilhados do chão até o topo."""
    steps = int(H * 2.5)
    for k in range(steps + 1):
        h = k / steps
        rr = R * prof(h)
        if rr <= 0.02: continue
        Cx, Cy = I.P(cx, cy, z0 + H * h)
        rx, ry = rr * 16 * math.sqrt(2), rr * 8 * math.sqrt(2)
        for y in range(int(Cy - ry) - 1, int(Cy + ry) + 2):
            for x in range(int(Cx - rx) - 1, int(Cx + rx) + 2):
                ex, ey = (x + 0.5 - Cx) / rx, (y + 0.5 - Cy) / ry
                d = ex * ex + ey * ey
                if d > 1: continue
                c = fn(ex, ey, h, d, x, y)
                if c is not None: I.px(x, y, c)


def on_blob(I, cx, cy, R, z0, H, th, h, prof=lambda h: math.sqrt(max(0.0, 1 - h ** 2.2)), out=1.0):
    r = R * prof(h) * out
    return I.P(cx + r * math.cos(th), cy + r * math.sin(th), z0 + H * h)


def pustule(I, x, y, big=False):
    rows = [".pp.", "pPHp", "pPPp", ".pp."] if big else [".p.", "pHp", ".p."]
    stamp(I, x, y, rows, {'p': PUS[0], 'P': PUS[1], 'H': PUS[2]})


def sore(I, x, y):
    stamp(I, x, y, [".rrr.", "rgDgr", ".rTr."], {'r': GORE[2], 'g': GORE[1], 'D': HOLE, 'T': TOX[2]})


def plague_thatch(lit):
    """Palha morta cinza-oliva com placas de musgo e um rombo mostrando as costelas e a luz verde lá dentro."""
    def fn(x, y, uv):
        u, v = uv
        if v > 0.9: return ROTW[1] if int(u) % 2 else ROTW[0]
        base = 4 if lit else 3
        c = ROTW[base] if int(u) % 3 else ROTW[base - 1]
        if hsh(int(u / 3), int(v * 6)) < 0.2: c = ROTW[base - 2]
        m = math.sin(u * 0.35 + 1.3) + math.sin(v * 7.0 + u * 0.12)
        if m > 1.15: c = MOLD[3 if lit else 2] if int(u) % 3 else MOLD[2 if lit else 1]
        if lit and 16 <= u < 25 and 0.34 <= v < 0.74:                                     # rombo no telhado
            e = abs(u - 20.5) / 4.5 + abs(v - 0.54) / 0.2
            if e < 1:
                if int(u) % 3 == 1: return BONE[2]                                          # costelas da estrutura
                return TOX[1] if e < 0.45 else (TOX[0] if e < 0.75 else ROTW[0])
            if e < 1.25: return ROTW[0] if hsh(int(u), int(v * 20)) > 0.4 else ROTW[1]      # borda podre
        return c
    return fn


def bile_cauldron(I, tx, ty, f):
    """Caldeirão enferrujado de bile verde, com um crânio boiando e ossos em volta."""
    kx, ky = I.P(tx, ty, 0)
    for i in (-4, 4): I.px(kx + i, ky, RUST[1])
    for i in (-1, 0, 1): I.px(kx + i, ky + 1, EMBER[[1, 2, 1, 3][(f + i) % 4]])
    for j, hw in enumerate((3, 4, 5, 5, 5)):
        for i in range(-hw, hw + 1):
            c = RUST[3] if i < -2 else (RUST[2] if i < 2 else RUST[1])
            if hsh(i, j + 40) > 0.8: c = MOLD[2]
            I.px(kx + i, ky - 1 - j, c)
    for i in range(-6, 7): I.px(kx + i, ky - 6, RUST[3] if i < 0 else RUST[2])
    for i in range(-5, 6): I.px(kx + i, ky - 7, TOX[2] if (i + f) % 4 else TOX[3])
    bob = [0, 0, -1, -1, 0, 0, 0, 0][f]
    stamp(I, kx - 2, ky - 7 + bob, [".BB.", "BdBd"], {'B': BONE[3], 'd': HOLE})
    bx = kx + [3, 1, 4, -1, 2, 3, 0, 4][f]
    I.px(bx, ky - 8, TOX[3])
    return kx, ky - 9


def casa_arnylke(f):
    I = Iso(2, 70)
    x0, y0, x1, y1 = 0.36, 0.5, 1.66, 1.64
    stones = lambda lit: (lambda u, v, x, y: (MOLD[2] if hsh(int(u / 2), 1) > 0.55 else (ROTW[3] if lit else ROTW[2])) if v > 1.5 else ROTW[1])
    I.box(x0 - 0.05, y0 - 0.05, x1 + 0.05, y1 + 0.05, 0, 3, stones(True), stones(False))
    I.box(x0, y0, x1, y1, 3, 21, rot_planks(True), rot_planks(False))
    L = (x1 - x0) * 16 * 1.118
    Lr = (y1 - y0) * 16 * 1.118
    box = (x0, y0, x1, y1, 3, 21)
    def door(u, v, w, h):                                                  # porta torta com trapo do time
        if u < 1 or u >= w - 1 or v >= h - 1 - (u > w / 2): return ROTW[0]
        if v < 1 + 3 * hsh(int(u), 2): return (16, 18, 12)
        return (TEAM[2] if int(v) % 4 else TEAM[1]) if u < w / 2 else (TEAM[1] if int(v) % 4 else TEAM[0])
    I.wall_paint(*box, 'left', L * 0.3 - 1, L * 0.3 + 8, 0, 12, door)
    blink = (f % FR) == 5
    def win(u, v, w, h):                                                   # janela: escuro com dois olhos verdes
        if u < 1 or u >= w - 1 or v < 1 or v >= h - 1: return ROTW[0]
        if int(v) == 3 and int(u) in (2, 4) and not blink: return TOX[3]
        return (14, 16, 10)
    I.wall_paint(*box, 'left', L * 0.72, L * 0.72 + 7, 7, 13, win)
    def sores(u, v, w, h):                                                 # feridas abertas na madeira
        for cu, cv in ((3, 4), (w - 4, 9)):
            d = abs(u - cu) / 1.6 + abs(v - cv) / 1.2
            if d < 0.6: return HOLE
            if d < 1.1: return GORE[2]
            if d < 1.5: return FLESH[1]
        return None
    I.wall_paint(*box, 'right', 0, Lr, 0, 14, sores)
    ridge = sag_roof_x(I, x0, y0, x1, y1, 21, 41, sag=4.5, over=0.18,
                       front_fn=plague_thatch(True), back_fn=moldy_thatch(False),
                       gable_fn=lambda x, y: ROTW[1] if x % 2 else ROTW[0])
    # tumores de carne estourando entre as tábuas
    for (tx, ty, z, r, k) in ((x0 + 0.12, y1, 9, 3, 0), (x1, y0 + 0.8, 7, 3, 2)):
        X, Y = I.P(tx, ty, z)
        tumor(I, X, Y, r=r, f=f, k=k)
    # bolsa de pus pulsando na parede de sombra
    pulse = [0, 0.3, 0.6, 0.8, 0.6, 0.3, 0, -0.2][f]
    sx, sy = I.P(x1 + 0.03, y0 + 0.3, 13)
    r = 3.6 + pulse
    for j in range(-6, 7):
        for i in range(-6, 7):
            d = (i / r) ** 2 + (j / (r * 1.15)) ** 2
            if d > 1: continue
            c = FLESH[2] if i + j < 0 else FLESH[1]
            if d > 0.72: c = FLESH[0]
            if (i, j) in ((-1, -1), (1, 1), (-2, 1), (1, -2)): c = PUS[1]
            if (i, j) == (-1, -2): c = PUS[2]
            I.px(sx + i, sy + j, c)
    # chifres podres nas pontas da cumeeira
    hl, hr = ridge[0], ridge[-1]
    I.outline()
    horn(I, hl[0] + 1, hl[1], -1, L=10, pal=MOSSBONE)
    horn(I, hr[0] - 1, hr[1], +1, L=10, pal=MOSSBONE)
    # crânio de demônio podre sobre a porta, olhos verdes
    dx_, dy_ = I.P(x0 + (L * 0.3 + 3.5) / L * (x1 - x0), y1, 21)
    horned_skull(I, dx_, dy_ + 4, TOX[3], pal=BONE, horn=BONE)
    gx2, gy2 = I.P(0.26, 1.94, 0)
    gibbet(I, gx2, gy2, f, rot=True, H=23, arm=6)
    kx, ky = bile_cauldron(I, 1.93, 0.92, f)
    bx_, by_ = I.P(1.6, 1.95, 0)                                              # ossos roídos no chão
    I.line((bx_ - 3, by_), (bx_ + 2, by_ - 1), BONE[2]); I.px(bx_ - 4, by_, BONE[3]); I.px(bx_ + 3, by_ - 1, BONE[3])
    skull(I, bx_ + 6, by_ + 1, 4)
    I.outline()
    # palha podre pendurada no beiral, limo pingando, larvas
    E0, E1 = I.P(x0 - 0.18, y1 + 0.18, 21), I.P(x1 + 0.18, y1 + 0.18, 21)
    for k in range(int(E1[0] - E0[0])):
        if hsh(k, 11) < 0.45: continue
        ex, ey = E0[0] + k, E0[1] + (E1[1] - E0[1]) * k / (E1[0] - E0[0])
        for j in range(1, 1 + int(hsh(k, 12) * 3) + 1): I.px(ex, ey + j, MOLD[0] if j > 1 else MOLD[1])
    for k, tx in enumerate((0.55, 1.05, 1.45)):
        ex, ey = I.P(tx, y1 + 0.18, 21)
        drip(I, ex, ey + 2, f, k, n=5, pal=[TOX[1], TOX[2], TOX[3]])
    miasma(I, kx + 1, ky - 1, f)
    flies(I, *I.P(1.0, 1.0, 48), f, n=6, r=9)
    flies(I, gx2 + 6, gy2 - 15, (f + 3) % FR, n=4, r=5)
    flies(I, bx_ + 3, by_ - 4, (f + 5) % FR, n=3, r=3)
    sx_, sy_ = I.P(1.3, 1.2)
    I.shadow(sx_, sy_, 30, 12, 0.4)
    return I


# ----------------------------------------------------------------------------- vastrak
CRIM = [(40, 8, 12), (78, 14, 20), (120, 24, 28), (162, 40, 36), (200, 72, 54)]


def iron_plates(lit):
    base = 3 if lit else 2
    def fn(u, v, x, y):
        if int(u) % 6 == 0: return IRONB[0]
        if int(v) % 5 == 0: return IRONB[1]
        if int(u) % 6 in (1, 5) and int(v) % 5 in (1, 4): return BRASS[2] if lit else BRASS[1]
        c = IRONB[base] if hsh(int(u / 6), int(v / 5)) > 0.3 else IRONB[base - 1]
        if v < 3 and hsh(int(u), 4) > 0.5: c = BLOOD[1]                       # respingo de sangue
        return c
    return fn


def war_standard(I, x, y, f, h=14):
    """Haste de ferro com travessa, estandarte do time pendurado e crânio espetado no topo."""
    for j in range(h): I.px(x, y - j, IRONB[4] if j % 3 else IRONB[3])
    top = y - h
    for i in range(-4, 5): I.px(x + i, top + 3, IRONB[3])
    sway = [0, 0, 1, 1, 0, 0, -1, -1][f]
    for j in range(10):
        d = int(round(sway * j / 9))
        for i in range(-3, 4):
            if j == 9 and i in (-1, 0, 1): continue                          # rabo de andorinha
            c = TEAM[2] if i < 1 else TEAM[1]
            if i == -3: c = TEAM[3]
            sk = ['.BBB.', 'BdBdB', 'BBBBB', '.B.B.']                         # crânio pintado
            if 2 <= j <= 5 and abs(i) <= 2 and sk[j - 2][i + 2] != '.':
                c = BASALT[0] if sk[j - 2][i + 2] == 'd' else (BONE[3] if i < 1 else BONE[2])
            I.px(x + i + d, top + 4 + j, c)
    skull(I, x, top + 1, 5)
    I.px(x, top - 4, IRONB[4]); I.px(x, top - 5, IRONB[4])


def chopping_block(I, x, y, f):
    """Toco de carrasco com machado cravado, cabeça cortada ao lado e sangue."""
    for j in range(5):
        for i in range(-3, 4):
            c = WOOD[3] if i < 0 else WOOD[2]
            if j == 4: c = GORE[2] if abs(i) < 2 else WOOD[4]
            I.px(x + i, y - j, c)
    for j in range(6): I.px(x + 1 + j // 2, y - 5 - j, WOOD[4] if j % 2 else WOOD[3])     # cabo
    for i in range(3): I.px(x - 1 + i, y - 5, IRONG[4] if i == 0 else IRONG[3])        # lâmina
    I.px(x - 1, y - 6, IRONG[4])


def casa_vastrak(f):
    I = Iso(2, 80)
    x0, y0, x1, y1 = 0.38, 0.5, 1.64, 1.62
    I.box(x0 - 0.08, y0 - 0.08, x1 + 0.08, y1 + 0.08, 0, 6, skull_band(True, (2,)), skull_band(False, (2,)))
    I.box(x0, y0, x1, y1, 6, 20, iron_plates(True), iron_plates(False))
    L = (x1 - x0) * 16 * 1.118
    Lr = (y1 - y0) * 16 * 1.118
    box = (x0, y0, x1, y1, 6, 20)
    def door(u, v, w, h):
        cx = w / 2 - 0.5
        if v > h - 1 - abs(u - cx) * 0.8: return None
        if u < 1 or u >= w - 1 or v > h - 2 - abs(u - cx) * 0.8: return BRASS[1]
        if v < 1.5 and int(u) % 2: return IRONB[4]
        return IRONB[0] if int(u) % 2 else BLOOD[0]
    I.wall_paint(*box, 'left', L * 0.5 - 4.5, L * 0.5 + 4.5, 0, 11, door)
    def streaks(u, v, w, h):                                                  # sangue escorrendo do beiral
        k = int(u)
        if hsh(k, 21) > 0.72 and v > h - 3 - 8 * hsh(k, 22): return BLOOD[2] if hsh(k, 23) > 0.5 else BLOOD[1]
        return None
    I.wall_paint(*box, 'left', 0, L, 0, 14, streaks)
    I.wall_paint(*box, 'right', 0, Lr, 0, 14, streaks)
    wall_stamp(I, box, 'right', Lr * 0.5 - 4.5, 1, FLAYED, flayed_col(False))
    def roof(lit):
        def fn(x, y, uv):
            u, v = uv
            if v > 0.88: return IRONB[2] if lit else IRONB[1]
            if int(u) % 6 == 0: return BRASS[1] if lit else BRASS[0]
            c = CRIM[3 if lit else 2] if hsh(int(u / 6), int(v * 7)) > 0.3 else CRIM[2 if lit else 1]
            if lit and int(u) % 6 == 1: c = CRIM[4]
            return c
        return fn
    ze, za = 20, 41
    apex = pyramid_roof(I, x0, y0, x1, y1, ze, za, over=0.12, lit_fn=roof(True), shade_fn=roof(False))
    hx_, hy_ = I.P(x0 + (x1 - x0) * 0.42, y1 - 0.02, 29)
    horned_skull(I, hx_, hy_, (230, 30, 30), pal=[BRASS[0], BRASS[1], BRASS[2], BRASS[3]], horn=[IRONB[1], IRONB[3], IRONB[4], IRONB[4]])
    I.outline()
    # cabeças espetadas nas quinas do beiral
    for tx, ty, k in ((x0 - 0.12, y1 + 0.12, 0), (x1 + 0.12, y0 - 0.12, 4)):
        hx, hy = I.P(tx, ty, ze)
        head_on_spike(I, hx, hy, L=10, f=f, k=k)
    # cabeças penduradas em correntes no beiral da frente
    for k, t in enumerate((0.25, 0.55, 0.85)):
        sx, sy = I.P(x0 - 0.12 + (x1 - x0 + 0.24) * t, y1 + 0.12, ze)
        hanging_head(I, sx, sy + 1, f, k=k, chain_len=2 + k % 2)
    # pilha de crânios
    px_, py_ = I.P(0.3, 1.95, 0)
    for j, n in enumerate((4, 3, 2, 1)):
        for k in range(n):
            skull(I, px_ - (n - 1) * 2.5 + k * 5, py_ - j * 4, 4, lit=(k < n - 1))
    bx, by = I.P(1.3, 2.0, 0)
    chopping_block(I, bx, by, f)
    head(I, bx + 6, by + 1)
    I.outline()
    blood_pool(I, bx, by + 1, w=4, seed=2)
    dx_, dy_ = I.P(x0 + (x1 - x0) * 0.5, y1 + 0.28, 0)
    blood_pool(I, dx_, dy_, w=3)
    war_standard(I, apex[0], apex[1] + 2, f, h=16)
    I.outline()
    sx_, sy_ = I.P(1.3, 1.2)
    I.shadow(sx_, sy_, 30, 12, 0.4)
    return I


# ----------------------------------------------------------------------------- azkhem
def hat(I, cx, cy, R, z0, z1, fn, k=1.5, bend=0.0):
    """Telhado cônico côncavo (chapéu de mago): raio R*(1-h)^k; a ponta entorta para a direita (bend)."""
    steps = int((z1 - z0) * 2.5)
    for s in range(steps + 1):
        h = s / steps
        rr = R * (1 - h) ** k
        if rr <= 0.01: continue
        off = bend * h ** 2.2
        Cx, Cy = I.P(cx + off, cy - off, z0 + (z1 - z0) * h)
        rx, ry = rr * 16 * math.sqrt(2), rr * 8 * math.sqrt(2)
        for x in range(int(Cx - rx) - 1, int(Cx + rx) + 2):
            nx = (x + 0.5 - Cx) / rx
            if abs(nx) > 1: continue
            yb = Cy + ry * math.sqrt(1 - nx * nx)
            c = fn(math.asin(nx) * R * 16 * math.sqrt(2), h, nx)
            if c is not None:
                I.px(x, int(yb), c)
                if h > 0.5: I.px(x, int(yb) - 1, c)
    return I.P(cx + bend, cy - bend, z1)


def casa_azkhem(f):
    I = Iso(2, 72)
    cx, cy, r = 1.02, 0.98, 0.54
    disc(I, cx, cy, r + 0.12, 0, lambda x, y: AZ[3])
    cylinder(I, cx, cy, r + 0.12, 0, 4, lambda s, v, nx, x, y: AZ[1] if int(v) in (0, 3) else (AZ[4] if nx < -0.2 else AZ[3] if nx < 0.5 else AZ[2]))
    disc(I, cx, cy, r + 0.12, 4, lambda x, y: AZ[4])
    def wall(s, v, nx, x, y):
        if abs(s) < 3.2 and v < 11:
            top = 8 + math.sqrt(max(0, 3.2 ** 2 - s ** 2)) * 0.9
            if v < top:
                if abs(s) > 2.2 or v > top - 1: return GOLD[1] if abs(s) > 2.2 else GOLD[2]
                return CYAN[0] if v < 2 else AZ[0]
        row = int(v) // 3
        if int(v) % 3 == 0: return AZ[1]
        if int(s + (row % 2) * 3) % 6 == 0: return AZ[1]
        c = AZ[4] if nx < -0.2 else AZ[3] if nx < 0.5 else AZ[2]
        if hsh(int(s / 2), int(v / 2)) > 0.88: c = (110, 70, 120) if nx < 0.3 else (80, 50, 96)   # carne roxa brotando da pedra
        for k_, sc in enumerate((-8.5, 8.5)):                                              # colunas de runas profanas
            if abs(s - sc) < 0.7 and 3 <= v < 15 and int(v) % 4 != 0:
                return DARK[3] if (int(v) + f + k_ * 2) % 6 == 0 else DARK[2]
        return c
    Cx, Cy, rx, ry = cylinder(I, cx, cy, r, 4, 20, wall)
    def tiles(s, h, nx):
        if h < 0.035: return GOLD[2] if nx < 0.3 else GOLD[1]
        if 0.06 < h < 0.13: return TEAM[2] if nx < -0.2 else TEAM[1] if nx < 0.5 else TEAM[0]
        if 0.13 <= h < 0.155: return GOLD[1]
        if abs(((s + 5.5) % 11) - 5.5) < 0.55 and h > 0.15: return GOLD[1] if nx < 0.3 else GOLD[0]
        return AZ[3] if nx < -0.35 else AZ[2] if nx < 0.4 else AZ[1]
    ring_z = 32
    Rx, Ry = I.P(cx, cy, ring_z)
    rr_x, rr_y = 0.8 * 16 * math.sqrt(2), 0.8 * 8 * math.sqrt(2)
    def ring(front):
        for k in range(90):
            a = 2 * math.pi * k / 90
            if (math.sin(a) > 0) != front: continue
            ph = (k + f * 3) % 10
            if ph in (0, 1): continue
            x, y = Rx + math.cos(a) * rr_x, Ry + math.sin(a) * rr_y
            if front:
                c = CYAN[3] if ph == 5 else (CYAN[2] if ph in (4, 6) else GOLD[2])
                I.px(x, y, c); I.px(x, y + 1, GOLD[0] if c == GOLD[2] else CYAN[0])
            else:
                I.px(x, y, CYAN[1] if ph == 5 else GOLD[1]); I.px(x, y + 1, GOLD[0])
    ring(False)
    apex = hat(I, cx, cy, r + 0.24, 20, 52, tiles, k=1.35, bend=0.32)
    I.outline()
    # olhos na parede (no lugar das janelas), no chapéu e sobre a porta
    for k, nx_ in enumerate((-0.62, 0.6)):
        ex = Cx + rx * nx_
        ey = Cy + ry * math.sqrt(1 - nx_ ** 2) - 4 - 9
        eye(I, ex, ey, f, k=k, big=False)
    eye(I, Cx, Cy + ry - 4 - 13, f, k=2)
    hx, hy = I.P(cx + 0.04, cy - 0.04, 20 + 32 * 0.32)
    eye(I, hx - 2, hy + 3, f, k=5)
    ring(True)
    bob = [0, -1, -1, -2, -2, -1, -1, 0][f]
    floating_eye(I, apex[0] + 1, apex[1] - 5 + bob, f, r=3)
    # cérebros em jarras e mesa de dissecação na frente
    jx, jy = I.P(0.6, 1.95, 0)
    for k, dx in enumerate((-3, 3, 0)):
        brain_jar(I, jx + dx, jy + (2 if k == 2 else 0), f, k)
    tx, ty = I.P(1.78, 1.88, 0)
    dissection_table(I, tx, ty, f, slab=(BASALT[4], BASALT[2], BASALT[1]))           # altar de sacrifício
    candle(I, tx - 7, ty - 3, f, k=1); candle(I, tx + 7, ty - 3, f, k=4)
    gx, gy = I.P(0.22, 1.42, 0)
    skin_grimoire(I, gx, gy, f)
    # amuletos de ossos pendurados na aba do chapéu
    Bx, By = I.P(cx, cy, 20)
    brx, bry = (r + 0.24) * 16 * math.sqrt(2), (r + 0.24) * 8 * math.sqrt(2)
    for k, nx_ in enumerate((-0.78, -0.3, 0.32, 0.8)):
        talisman(I, Bx + brx * nx_, By + bry * math.sqrt(1 - nx_ ** 2) + 1, f, k=k, L=3 + k % 2)
    I.outline()
    blood_pool(I, tx + 1, ty + 1, w=3, seed=3)
    # círculo de invocação no chão em volta da torre (atrás dela só onde o chão aparece)
    Gx, Gy = I.P(cx, cy, 0)
    def ground(x, y, c):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < I.W and 0 <= y < I.H and I.img[y, x, 3] == 0: I.img[y, x] = (*c, 255)
    for rad, col in ((1.0, DARK[1]), (0.86, DARK[1])):
        ex_, ey_ = rad * 16 * math.sqrt(2), rad * 8 * math.sqrt(2)
        for k in range(160):
            a_ = 2 * math.pi * k / 160
            ground(Gx + math.cos(a_) * ex_, Gy + math.sin(a_) * ey_, col)
    ex_, ey_ = 0.93 * 16 * math.sqrt(2), 0.93 * 8 * math.sqrt(2)
    for k in range(28):                                                              # runas acesas girando
        a_ = 2 * math.pi * (k + f / FR * 2) / 28
        lit = (k + f) % 7 == 0
        x_, y_ = Gx + math.cos(a_) * ex_, Gy + math.sin(a_) * ey_
        ground(x_, y_, DARK[3] if lit else DARK[2])
        if k % 2: ground(x_ + 1, y_, DARK[2] if lit else DARK[1])
    for k, a_ in enumerate((0.12, 0.38, 0.62, 0.88, 1.0, 0.0)):                      # velas pretas no círculo
        a_ *= math.pi
        x_, y_ = Gx + math.cos(a_) * 1.02 * 16 * math.sqrt(2), Gy + math.sin(a_) * 1.02 * 8 * math.sqrt(2)
        if I.img[int(y_), int(x_), 3] == 0 or a_ > 0.05:
            candle(I, int(x_), int(y_), f, k=k)
    sx_, sy_ = I.P(1.3, 1.2)
    I.shadow(sx_, sy_, 28, 12, 0.4)
    return I


# ----------------------------------------------------------------------------- ashaeloth
STATUE2 = [
    "a.......a",
    "aa.....aa",
    ".aa.h.aa.",
    "..aFFFa..",
    "...tTT...",
    "..TTBTt..",
    "...TBt...",
    "....Tt...",
    "...TTt...",
    "..LL.Lt..",
    "..L...LL.",
    ".LL....L.",
    "PPPPPPPPP",
    "ppppppppp",
    ".ppppppp.",
]


def marble(lit):
    base = 3 if lit else 2
    def fn(u, v, x, y):
        if int(v) % 6 == 0: return MARB[1] if lit else MARB[0]
        c = MARB[base]
        vein = math.sin(u * 0.7 + v * 0.45) + 0.6 * math.sin(u * 0.23 - v * 0.9)
        if abs(vein) < 0.06: c = (206, 160, 196) if lit else (168, 128, 164)
        return c
    return fn


def onion_dome(I, cx, cy, r, z0, z1, fn):
    steps = int((z1 - z0) * 2.5)
    for k in range(steps + 1):
        h = k / steps
        prof = (0.75 + 0.55 * math.sin(math.pi * min(1, h * 1.7))) * (1 - h) ** 1.2 if h < 0.6 else (0.75 + 0.55 * math.sin(math.pi * 1.02)) * 0 + 0.6 * (1 - h) ** 1.6 / (0.4 ** 1.6) * (0.75 + 0.55 * math.sin(math.pi * min(1, 0.6 * 1.7))) * (0.4 ** 1.2) / 0.6
        rr = r * prof
        if rr <= 0.01: continue
        Cx, Cy = I.P(cx, cy, z0 + (z1 - z0) * h)
        rx, ry = rr * 16 * math.sqrt(2), rr * 8 * math.sqrt(2)
        for x in range(int(Cx - rx) - 1, int(Cx + rx) + 2):
            nx = (x + 0.5 - Cx) / rx
            if abs(nx) > 1: continue
            yb = Cy + ry * math.sqrt(1 - nx * nx)
            c = fn(math.asin(nx) * r * 16 * math.sqrt(2), h, nx)
            if c is not None: I.px(x, int(yb), c)
    return I.P(cx, cy, z1)


def gold_mask(I, x, y):
    """Uma das Mil Faces: máscara dourada sorrindo."""
    rows = [".GGG.", "GdGdG", "GGGGG", "GsssG", ".GGG."]
    col = {'G': GOLD[2], 'd': PURP[0], 's': PURP[1]}
    for j, rw in enumerate(rows):
        for i, ch in enumerate(rw):
            if ch != '.':
                c = col[ch]
                if ch == 'G' and i >= 3: c = GOLD[1]
                if ch == 'G' and j == 0 and i < 3: c = GOLD[3]
                I.px(x - 2 + i, y - 4 + j, c)


def casa_ashaeloth(f):
    I = Iso(2, 74)
    I.box(0.15, 0.25, 1.85, 1.85, 0, 2, marble(True), marble(False))
    I.box(0.25, 0.35, 1.75, 1.75, 2, 4, marble(True), marble(False))
    x0, y0, x1, y1 = 0.42, 0.55, 1.58, 1.58
    I.box(x0, y0, x1, y1, 4, 17, marble(True), marble(False))
    L = (x1 - x0) * 16 * 1.118
    Lr = (y1 - y0) * 16 * 1.118
    box = (x0, y0, x1, y1, 4, 17)
    sway = [0, 1, 1, 0, 0, -1, -1, 0][f]
    def door(u, v, w, h):
        cx_ = w / 2 - 0.5
        top = h - 3 + math.sqrt(max(0, (w / 2) ** 2 - (u - cx_) ** 2)) * 0.7
        if v > top: return None
        if u < 1 or u >= w - 1 or v > top - 1: return GOLD[1]
        edge = 2.5 + (v / h) * 1.5 + (sway if v < h / 2 else 0) * 0.5
        if u < edge: return SILK[2] if int(u) % 2 else SILK[1]
        if u > w - 1 - edge: return SILK[1] if int(u) % 2 else SILK[0]
        return PURP[0]
    I.wall_paint(*box, 'left', L * 0.5 - 4.5, L * 0.5 + 4.5, 0, 12, door)
    for side, Lw in (('left', L), ('right', Lr)):
        for u0 in (0, Lw - 1.5):
            I.wall_paint(*box, side, u0, u0 + 1.5, 0, 13, lambda u, v, w, h: MARB[4] if side == 'left' else MARB[3])
    wall_stamp(I, box, 'right', Lr * 0.5 - 4.5, 0, FLAYED, flayed_col(False))         # pele exposta como tapeçaria
    def smear(u, v, w, h):                                                             # marcas de mãos de sangue
        if (int(u), int(v)) in ((1, 4), (2, 4), (1, 5), (2, 5), (3, 6), (1, 6)): return GORE[2]
        return None
    I.wall_paint(*box, 'left', 1.5, 5.5, 1, 8, smear)
    def cornice(lit):
        return lambda u, v, x, y: GOLD[2 if lit else 1] if v > 2 else (TEAM[2] if lit else TEAM[1]) if int(u) % 3 else GOLD[1]
    I.box(x0 - 0.06, y0 - 0.06, x1 + 0.06, y1 + 0.06, 17, 20, cornice(True), cornice(False),
          top=lambda x, y: PURP[2] if (x + y) % 2 else PURP[1])
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    cylinder(I, cx, cy, 0.4, 20, 24, lambda s, v, nx, x, y: GOLD[1] if int(v) == 3 else ((MARB[3] if nx < 0 else MARB[2]) if int(s) % 4 else PURP[2]))
    def dome(s, h, nx):
        if abs(((s + 2.5) % 5) - 2.5) < 0.5: return GOLD[2] if nx < 0.2 else GOLD[1]
        c = PURP[4] if nx < -0.4 else PURP[3] if nx < 0.3 else PURP[2]
        if -0.65 < nx < -0.35 and 0.18 < h < 0.4: c = (214, 156, 214)
        return c
    apex = onion_dome(I, cx, cy, 0.46, 24, 52, dome)
    for j in range(4): I.px(apex[0], apex[1] - j, GOLD[2] if j % 2 else GOLD[1])
    I.px(apex[0], apex[1] - 4, SILK[3])
    horn(I, apex[0] - 1, apex[1] + 1, -1, L=8, pal=GOLD)
    horn(I, apex[0] + 1, apex[1] + 1, +1, L=8, pal=GOLD)
    I.outline()
    mx, my = I.P(x0 + (x1 - x0) * 0.5, y1 + 0.06, 18)
    gold_mask(I, mx, my + 2)
    # tripas penduradas na cornija da frente e da direita
    A = I.P(x0 - 0.06, y1 + 0.06, 17); B = I.P(x1 + 0.06, y1 + 0.06, 17); C = I.P(x1 + 0.06, y0 - 0.06, 17)
    lerp = lambda P0, P1, t: (P0[0] + (P1[0] - P0[0]) * t, P0[1] + (P1[1] - P0[1]) * t + 1)
    entrails(I, [lerp(A, B, t) for t in (0.02, 0.3, 0.62)], f, sag=3)
    entrails(I, [lerp(B, C, t) for t in (0.05, 0.4, 0.75, 0.98)], f, sag=2.5)
    # cadáver retorcido exposto como estátua e lira de ossos com tendões
    sx, sy = I.P(0.2, 1.72, 2)
    stamp(I, sx, sy, STATUE2, {'a': CORPSE[3], 'h': HAIR, 'F': CORPSE[4], 'T': CORPSE[3], 't': CORPSE[2], 'B': GORE[3],
                               'L': CORPSE[2], 'P': MARB[4], 'p': MARB[2]})
    lx, ly = I.P(1.88, 1.42, 0)
    bone_lyre(I, lx, ly)
    I.outline()
    for k in range(6):
        px_, py_ = I.P(0.65 + 0.2 * k, 1.92 - 0.05 * (k % 2), 0)
        I.px(px_, py_, (SILK[2], GORE[2], SILK[3])[k % 3])
    falling_drop(I, sx + 1, sy - 8, sy - 1, f)
    sx_, sy_ = I.P(1.3, 1.2)
    I.shadow(sx_, sy_, 30, 12, 0.4)
    return I


CASAS = {'horda': casa_horda, 'arnylke': casa_arnylke, 'vastrak': casa_vastrak,
         'azkhem': casa_azkhem, 'ashaeloth': casa_ashaeloth}

if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for k in (sys.argv[2:] or list(CASAS)):
        im = V2.strip(CASAS[k], 2)
        im.save(f'{out}/casa_{k}.png')
        print(k, im.size)
