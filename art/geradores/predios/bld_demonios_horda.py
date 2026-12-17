"""Prédios da Horda (Demônios antes de escolher um Deus), no estilo da casa aprovada em 10/12/2026:
basalto negro com rachaduras em brasa, telhados de pele esfolada sobre costelas de osso, chifres,
espetos com cabeças, corpos empalados, crânios e o Véu Rasgado na cor do time.
Uso: python bld_demonios_horda.py SAIDA [centro serraria ...]  -> SAIDA/bld_demonios_<tipo>.png"""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from bld_demonios import *
from bld_all import log_end
import bld_v2 as V2


# ----------------------------------------------------------------------------- peças da Horda
SIGNCOL = {'S': GORE[1], 'G': GORE[1], 'W': BASALT[1], 'R': GORE[2], 'T': GORE[2], 'B': BONE[3]}


def skin_sign(I, tx, ty, icon, z=13, f=0):
    """Placa de pele esticada num poste de osso, com o desenho pintado em sangue seco."""
    x, y = I.P(tx, ty, 0)
    for j in range(z + 3): I.px(x, y - j, BONE[2] if j % 4 else BONE[1])
    I.px(x, y - z - 3, BONE[3])
    swing = [0, 0, 1, 1, 0, 0, 0, 0][f % FR]
    I.line((x, y - z - 1), (x + 6, y - z - 1), BONE[1])
    bx, by = x + 1 + swing, y - z + 1
    for j in range(11):
        for i in range(11):
            if (i in (0, 10)) and (j in (0, 10)): continue
            edge = i in (0, 10) or j in (0, 10)
            c = SKIN[0] if edge else (SKIN[2] if (i + j) % 7 else SKIN[1])
            I.px(bx + i, by + j, c)
    for j, row in enumerate(V2.ICONS[icon]):
        for i, ch in enumerate(row):
            if ch != '.': I.px(bx + 2 + i, by + 2 + j, SIGNCOL[ch])
    I.px(bx + 2, by - 1, IRONG[3]); I.px(bx + 8, by - 1, IRONG[3])


def skin_banner(I, x, y, f, h=24, w=7, k=0):
    """Mastro de osso com estandarte de pele na cor do time e o Véu Rasgado; crânio no topo."""
    for j in range(h): I.px(x, y - j, BONE[2] if j % 3 else BONE[1])
    top = y - h
    for i in range(-1, w + 1): I.px(x + i, top + 2, BONE[1])
    sway = [0, 0, 1, 1, 0, 0, -1, -1][(f + k * 2) % FR]
    for j in range(11):
        d = int(round(sway * j / 10))
        for i in range(1, w + 1):
            if j == 10 and i % 2 == 0: continue
            c = TEAM[2] if i < w * 0.6 else TEAM[1]
            if i == 1: c = TEAM[3]
            I.px(x + i + d, top + 3 + j, c)
    cx = x + (w + 1) // 2
    for j in range(-2, 3):                                             # Véu Rasgado pintado
        I.px(cx + int(round(sway * (5 + j) / 10)), top + 8 + j, EMBER[3] if abs(j) < 2 else EMBER[1])
    I.px(cx - 2 + int(round(sway * 0.5)), top + 8, BASALT[0]); I.px(cx + 2 + int(round(sway * 0.5)), top + 8, BASALT[0])
    skull(I, x, top + 1, 4)


def wall_horned_skull(fw, fh, eye_f):
    """Fachada: crânio de demônio gigante pintado em osso na parede, olhos em brasa.
    Devolve fn(u, v, w, h) para wall_paint; a boca do crânio fica vazia (a porta vem por cima)."""
    def fn(u, v, w, h):
        cx = w / 2 - 0.5
        du, dv = (u - cx) / (w / 2), (v - h * 0.55) / (h * 0.5)
        if du * du + dv * dv * 1.2 > 1 and v > h * 0.3: return None
        if v <= h * 0.3 and abs(u - cx) > w * 0.32: return None
        for sx in (-1, 1):                                            # órbitas em brasa
            ex, ey = cx + sx * w * 0.22, h * 0.68
            d = math.hypot((u - ex) / 2.3, (v - ey) / 1.8)
            if d < 1:
                return eye_f if d < 0.5 else EMBER[1] if d < 0.8 else BASALT[0]
        if abs(u - cx) < 1.2 and h * 0.46 < v < h * 0.56: return BASALT[0]       # nariz
        lit = u < cx
        c = BONE[3] if lit else BONE[2]
        if (int(u) + int(v)) % 9 == 0: c = BONE[1]                                 # rachaduras
        return c
    return fn


def corpse_x(I, x, y, f):
    """Corpo pregado num X de madeira (alvo / troféu)."""
    for t in range(-7, 8):
        I.px(x + t * 0.7, y - 9 + t, WOOD[3]); I.px(x - t * 0.7, y - 9 + t, WOOD[2])
    rows = ["a...a", ".aha.", "..F..", ".TTT.", ".TBT.", "..T..", ".L.L.", "L...L"]
    stamp(I, x, y - 4, rows, {'a': CORPSE[2], 'h': HAIR, 'F': CORPSE[3], 'T': CORPSE[3], 'B': GORE[2], 'L': CORPSE[2]})
    I.px(x, y, WOOD[1])


def spiked_club_rack(I, tx, ty):
    """Suporte de ossos com clavas de espinhos e cutelos."""
    x, y = I.P(tx, ty, 0)
    for dx in (-6, 6):
        for j in range(12): I.px(x + dx, y - j + dx * 0.25, BONE[2] if dx < 0 else BONE[1])
    for j in (4, 10):
        I.line((x - 6, y - j - 1.5), (x + 6, y - j + 1.5), BONE[1])
    for k, dx in enumerate((-3, 0, 3)):
        bx = x + dx
        by = y - 2 + dx * 0.25
        for j in range(11): I.px(bx, by - j, WOOD[3] if j < 7 else WOOD[4])
        if k != 1:                                                       # clava com espinhos
            for j in range(7, 11):
                I.px(bx - 1, by - j, WOOD[3]); I.px(bx + 1, by - j, WOOD[2])
            for j in (8, 10): I.px(bx - 2, by - j, IRONG[4]); I.px(bx + 2, by - j, IRONG[3])
        else:                                                            # cutelo
            for j in range(8, 12):
                for i in range(1, 4): I.px(bx + i, by - j, IRONG[4] if i < 3 else IRONG[3])
            I.px(bx + 2, by - 8, GORE[2])


def bone_pile(I, x, y, n=7, seed=0):
    for k in range(n):
        a = hsh(k, seed) * math.pi
        dx, dy = (hsh(k, seed + 1) - 0.5) * 10, (hsh(k, seed + 2) - 0.5) * 3
        L = 3
        x0_, y0_ = x + dx - math.cos(a) * L / 2, y + dy - math.sin(a) * L / 4
        I.line((x0_, y0_), (x0_ + math.cos(a) * L, y0_ + math.sin(a) * L / 2), BONE[2])
        I.px(x0_, y0_, BONE[3])
    skull(I, x + 1, y, 4)


# ----------------------------------------------------------------------------- centro
def centro(f):
    I = Iso(3, 112)
    x0, y0, x1, y1 = 0.45, 0.55, 2.55, 2.1
    I.box(x0 - 0.08, y0 - 0.08, x1 + 0.08, y1 + 0.08, 0, 6, skull_band(True, (2,)), skull_band(False, (2,)))
    L = (x1 - x0) * 16 * 1.118
    Lr = (y1 - y0) * 16 * 1.118
    cl = [[(3, 0), (4, 5), (2, 10), (4, 16)], [(L - 4, 2), (L - 5, 8), (L - 3, 15)]]
    cr = [[(4, 1), (5, 7), (3.5, 12)], [(Lr - 5, 3), (Lr - 3, 9), (Lr - 4, 16)]]
    zw = 28
    I.box(x0, y0, x1, y1, 6, zw, basalt_wall(True, cl, f), basalt_wall(False, cr, f))
    box = (x0, y0, x1, y1, 6, zw)
    glow = [EMBER[3], EMBER[2], EMBER[3], EMBER[3], EMBER[2], EMBER[1], EMBER[2], EMBER[3]][f]
    # fachada: crânio de demônio gigante; a porta é a bocarra dele
    I.wall_paint(*box, 'left', L * 0.5 - 10, L * 0.5 + 10, 0, 21, wall_horned_skull(20, 21, glow))
    I.wall_paint(*box, 'left', L * 0.5 - 5.5, L * 0.5 + 5.5, 0, 10, maw_door(f))
    def slit(u, v, w, h):
        if u < 0.8 or u >= w - 0.8 or v < 0.8 or v >= h - 0.8: return BASALT[0]
        return glow if v > 2 else EMBER[1]
    for fp in (0.1, 0.83):
        I.wall_paint(*box, 'left', L * fp, L * fp + 4, 9, 16, slit)
    wall_stamp(I, box, 'right', 3, 2, FLAYED, flayed_col(True))
    wall_stamp(I, box, 'right', Lr - 12, 2, FLAYED, flayed_col(True))
    zr = 46
    ym = (y0 + y1) / 2
    # telhado do salão: água de trás, depois a torre, depois a água da frente (a torre sai do telhado)
    I.gable_roof_x(x0, y0, x1, y1, zw, zr, over=0.14, back_fn=skin_roof(False),
                   gable_fn=lambda x, y: SKIN[1] if x % 3 else SKIN[0])
    tx0, ty0, tx1, ty1 = 1.15, 0.95, 1.85, 1.65
    TL = (tx1 - tx0) * 16 * 1.118
    zt = 68
    I.box(tx0, ty0, tx1, ty1, zw, zt, basalt_wall(True, [[(2, 0), (3, 8), (1.5, 16), (3, 26)]], f),
          basalt_wall(False, [[(TL - 3, 4), (TL - 4, 14), (TL - 2.5, 24)]], f))
    tbox = (tx0, ty0, tx1, ty1, zw, zt)
    I.wall_paint(*tbox, 'left', TL * 0.5 - 2, TL * 0.5 + 2, 33, 41, slit)
    I.wall_paint(*tbox, 'right', TL * 0.5 - 2, TL * 0.5 + 2, 22, 30, slit)
    def tower_banner(u, v, w, h):                                         # estandarte comprido do time descendo a torre
        if v < 2 and int(u) % 2 == 0: return None
        if u < 0.8 or u >= w - 0.8: return TEAM[1]
        if abs(u - w / 2 + 0.5) < 1 and 7 < v < 14: return glow if 9 < v < 12 else EMBER[1]
        return TEAM[2] if u < w / 2 else TEAM[1]
    I.wall_paint(*tbox, 'left', TL * 0.5 - 4, TL * 0.5 + 4, 15, 31, tower_banner)
    # coroa de espetos no alto da torre
    I.box(tx0 - 0.06, ty0 - 0.06, tx1 + 0.06, ty1 + 0.06, zt, zt + 3, skull_band(True, (1,)), skull_band(False, (1,)),
          top=lambda x, y: BASALT[1])
    I.gable_roof_x(x0, y0, x1, y1, zw, zr, over=0.14, front_fn=skin_roof(True))
    R0, R1 = I.P(x0 - 0.14, ym, zr), I.P(x1 + 0.14, ym, zr)
    for (qx, qy) in ((tx0 - 0.06, ty1 + 0.06), (tx1 + 0.06, ty1 + 0.06), (tx1 + 0.06, ty0 - 0.06), (0.5 * (tx0 + tx1), ty1 + 0.06), (tx1 + 0.06, 0.5 * (ty0 + ty1))):
        X, Y = I.P(qx, qy, zt + 3)
        spike(I, X, Y, L=5)
    I.outline()
    horn(I, R0[0] + 1, R0[1], -1, L=15)
    horn(I, R1[0] - 1, R1[1], +1, L=15)
    A, B = I.P(tx0 - 0.06, ty1 + 0.06, zt + 3), I.P(tx1 + 0.06, ty0 - 0.06, zt + 3)
    horn(I, A[0] + 1, A[1] + 1, -1, L=16)
    horn(I, B[0] - 1, B[1] + 1, +1, L=16)
    # fogo no alto da torre (farol do Arauto)
    Fx, Fy = I.P(0.5 * (tx0 + tx1), 0.5 * (ty0 + ty1), zt + 3)
    fire2(I, Fx, Fy, f, w=4, h=12, seed=2)
    sx, sy = I.P(x0 + (x1 - x0) * 0.5, y1, 6 + 21 * 0.78)
    for sd in (-1, 1):
        horn(I, sx + sd * 10, sy + sd * 5 - 2, sd, L=8)
    # mastros com estandarte, braseiros de crânio ao lado da porta, empalados
    skin_banner(I, *I.P(0.2, 2.7, 0), f, h=30, w=7)
    skin_banner(I, *I.P(2.85, 0.55, 0), f, h=30, w=7, k=3)
    iron_bowl_fire(I, 0.72, 2.42, f, bowl='skull', seed=1)
    iron_bowl_fire(I, 2.28, 2.42, f, bowl='skull', seed=4)
    impaled(I, *I.P(0.12, 2.0, 0))
    impaled(I, *I.P(2.9, 2.35, 0), flip=True)
    bone_pile(I, *I.P(1.0, 2.85, 0), seed=3)
    I.outline()
    for tx, ty in ((0.12, 2.0), (2.9, 2.35)):
        X, Y = I.P(tx, ty, 0)
        blood_pool(I, X, Y + 1, w=4, seed=int(tx * 10))
        falling_drop(I, X + 1, Y - 13, Y, f, int(tx * 10))
    dx_, dy_ = I.P(x0 + (x1 - x0) * 0.5, y1 + 0.35, 0)
    blood_pool(I, dx_, dy_, w=5, seed=2)
    old = V2.SMOKE
    V2.SMOKE = [(110, 80, 80), (82, 58, 62), (58, 40, 48)]
    smoke(I, Fx, Fy - 12, f, n=4, rise=18, drift=5, size=2.6)
    V2.SMOKE = old
    for k in range(3):
        ph = ((f + k * 3) % FR) / FR
        I.px(Fx - 2 + k * 2 + int(ph * 3), Fy - 12 - ph * 14, EMBER[3] if ph < 0.5 else EMBER[2])
    sx_, sy_ = I.P(1.6, 1.5)
    I.shadow(sx_, sy_, 44, 18, 0.4)
    return I


# ----------------------------------------------------------------------------- serraria
def bone_post(I, tx, ty, z0, z1, lit=True):
    x, y = I.P(tx, ty, z0)
    for j in range(int(z1 - z0)):
        I.px(x, y - j, BONE[2] if lit else BONE[1]); I.px(x + 1, y - j, BONE[1] if lit else BONE[0])
    I.px(x, y - (z1 - z0), BONE[3])


def lean_skin_roof(I, x0, y0, x1, y1, z_hi, z_lo, over=0.15):
    """Telhado de uma água (alto atrás, baixo na frente) de pele sobre costelas."""
    xa, xb, ya, yb = x0 - over, x1 + over, y0 - over, y1 + over
    A, B = I.P(xa, ya, z_hi), I.P(xb, ya, z_hi)
    C, D = I.P(xb, yb, z_lo), I.P(xa, yb, z_lo)
    m = I.poly([A, B, C, D])
    fn = skin_roof(True)
    I.fill(m, lambda x, y: fn(x, y, I._roof_uv(x, y, A, B, D)))
    side = I.poly([B, I.P(xb, ya, z_lo - 3), C])
    I.fill(side, lambda x, y: SKIN[0] if x % 3 else SKIN[1])


def bone_saw(I, x, y, f):
    """Serrote grande de dentes de osso, cortando uma tora num cavalete (vai e vem)."""
    # cavalete
    for dx in (-6, 6):
        I.line((x + dx - 2, y), (x + dx + 1, y - 6), WOOD[2]); I.line((x + dx + 2, y), (x + dx - 1, y - 6), WOOD[3])
    # tora deitada
    for t in range(-9, 10):
        I.px(x + t, y - 7 - t * 0.0, WOOD[4]); I.px(x + t, y - 8, WOOD[3]); I.px(x + t, y - 6, WOOD[2])
    log_end(I, x - 10, y - 7, 2)
    # serrote
    s = [0, 1, 2, 3, 2, 1, 0, -1][f]
    sx = x + 1 + s
    for j in range(-4, 8):
        I.px(sx, y - 12 + j, IRONG[4] if j < 0 else IRONG[3])
        if j > 0 and j % 2 == 0: I.px(sx - 1, y - 12 + j, BONE[3])                 # dentes
    for i in range(-2, 3): I.px(sx + i, y - 17, BONE[2])                          # cabo de osso
    I.px(sx, y - 7, GORE[2])
    for k in range(2):                                                             # serragem caindo
        ph = ((f + k * 4) % FR) / FR
        I.px(x + 1 + k, y - 5 + ph * 5, WOOD[5])


def serraria(f):
    I = Iso(2, 56)
    x0, y0, x1, y1 = 0.3, 0.25, 1.2, 1.15
    I.box(x0, y0, x0 + 0.1, y1, 0, 18, basalt_wall(True), basalt_wall(False))
    I.box(x0, y0, x1, y0 + 0.1, 0, 18, basalt_wall(True), basalt_wall(False))
    for (tx, ty) in ((x1, y0), (x1, y1), (x0, y1)):
        bone_post(I, tx, ty, 0, 18, lit=tx < 1)
    I.gable_roof_x(x0, y0, x1, y1, 18, 28, over=0.16, front_fn=skin_roof(True), back_fn=skin_roof(False),
                   gable_fn=lambda x, y: SKIN[1] if x % 3 else SKIN[0])
    ym = (y0 + y1) / 2
    R0, R1 = I.P(x0 - 0.16, ym, 28), I.P(x1 + 0.16, ym, 28)
    # pilha de toras, com sangue escorrendo por cima dela
    bx, by = I.P(1.05, 1.95, 0)
    r = 3
    ends = []
    for k, (n, off) in enumerate([(4, 0), (3, 1), (2, 2)]):
        for i in range(n):
            cx = bx - 12 + i * 7 + off * 3.5
            cy = by - 3 - k * 6
            for t in range(1, 9):
                I.px(cx + t, cy - t * 0.5 - r, WOOD[3]); I.px(cx + t, cy - t * 0.5 - r + 1, WOOD[2])
            for dy in range(-r, r + 1):
                for dx in range(-r, r + 1):
                    d = dx * dx + dy * dy
                    if d <= r * r + 1:
                        c = WOOD[1] if d > (r - 0.5) ** 2 else (WOOD[5] if d > 2 else WOOD[4])
                        if d in (4, 5): c = WOOD[4]
                        I.px(cx + dx, cy + dy, c)
            ends.append((cx, cy))
    for (ex_, ey_), L_ in zip(ends[::3], (6, 9, 5)):                         # sangue escorrendo pelas pontas
        for j in range(L_): I.px(ex_ + 1, ey_ - 2 + j, GORE[2] if j < L_ - 1 else GORE[3])
    I.outline()
    horn(I, R0[0] + 1, R0[1], -1, L=10)
    horn(I, R1[0] - 1, R1[1], +1, L=10)
    # carcaça esfolada pendurada no beiral (o galpão também é açougue)
    hx_, hy_ = I.P(x1 + 0.12, y1 + 0.16, 18)
    hanging_body(I, hx_ - 1, hy_, f, k=2, chain_len=2)
    # toco de carrasco com machado ensanguentado
    cx, cy = I.P(1.85, 1.55, 0)
    for j in range(4):
        for i in range(-3, 4): I.px(cx + i, cy - j, WOOD[3] if i < 1 else WOOD[2])
    for i in range(-3, 4): I.px(cx + i, cy - 4, GORE[2] if abs(i) < 2 else WOOD[4])
    I.line((cx + 1, cy - 5), (cx + 3, cy - 10), WOOD[3]); I.px(cx + 3, cy - 11, IRONG[4]); I.px(cx + 4, cy - 11, IRONG[4]); I.px(cx + 4, cy - 10, IRONG[3])
    I.px(cx + 2, cy - 11, GORE[3])
    head_on_spike(I, *I.P(1.9, 0.3, 0), L=14, f=f, k=2)
    I.outline()
    skin_sign(I, 2.0, 1.05, 'axe', z=13, f=f)
    I.outline()
    blood_pool(I, cx, cy + 2, w=2, seed=1)
    sx_, sy_ = I.P(1.1, 1.1)
    I.shadow(sx_, sy_, 30, 12, 0.4)
    return I


# ----------------------------------------------------------------------------- mineracao
def thick_line(I, a, b, c1, c2):
    """Viga de 2 px: lado claro à esquerda, escuro à direita."""
    I.line(a, b, c1)
    I.line((a[0] + 1, a[1]), (b[0] + 1, b[1]), c2)


def overlay(I, draw):
    """Desenha numa camada separada com contorno próprio e cola por cima (não contorna o que já está em I)."""
    L = Iso(I.ox // 16, I.oy)
    draw(L)
    L.outline()
    m = L.img[..., 3] == 255
    I.img[m] = L.img[m]


def shaft_mine(I, f, M, behind=None):
    """Mina em poço: colar de pedra no chão com a boca do poço brilhando lá de baixo, torre de vigas sobre o
    poço com roda no alto, corrente descendo com o balde de minério (sobe e desce), corda até o sarilho,
    trilho com carrinho. M = materiais (ver HORDA_MINE). Devolve pontos úteis para os enfeites."""
    x0, y0, x1, y1 = 0.45, 0.42, 1.25, 1.22
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    zc = 5
    gl = M['glow']
    pulse = [0, 1, 1, 2, 1, 1, 0, 0][f % FR]
    def pit(x, y):
        tx, ty = tile_at_(I, x, y, zc)
        a, b = x0 + 0.13, y0 + 0.13
        if tx < a or ty < b or tx > x1 - 0.13 or ty > y1 - 0.13: return M['rim'][0] if (int(x) + int(y)) % 5 else M['rim'][1]
        if tx - a < 0.07 or ty - b < 0.07: return M['wall'][0]                              # parede de dentro (fundo)
        if tx - a < 0.15 or ty - b < 0.15: return M['wall'][1] if hsh(int(x), int(y)) > 0.25 else gl[1]
        d = max(abs(tx - cx), abs(ty - cy)) / (0.4 - 0.13)
        if d < 0.35 + 0.05 * pulse: return gl[3] if (int(x) + int(y) + f) % 3 else gl[2]
        if d < 0.6: return gl[2]
        if d < 0.8: return gl[1]
        return gl[0]
    I.box(x0, y0, x1, y1, 0, zc, M['collar'][0], M['collar'][1], top=pit)
    if behind: behind(I)
    I.outline()
    # torre: quatro pernas dos cantos do colar até a plataforma no alto
    zt = 40
    t0, t1 = cx - 0.17, cx + 0.17
    Lg = {}
    for (bx_, by_, tx_, ty_, k) in ((x0, y0, t0, t0, 'A'), (x1, y0, t1, t0, 'B'), (x0, y1, t0, t1, 'D'), (x1, y1, t1, t1, 'C')):
        Lg[k] = (I.P(bx_, by_, zc), I.P(tx_, ty_, zt))
    def leg(k):
        a, b = Lg[k]
        thick_line(I, a, b, M['leg'][0], M['leg'][1])
        for t in (0.33, 0.66):
            X, Y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            I.px(X, Y, M['leg'][2]); I.px(X + 1, Y, M['leg'][2])
    def brace(k1, k2):
        (a1, b1), (a2, b2) = Lg[k1], Lg[k2]
        for t in (0.3, 0.62):
            p = (a1[0] + (b1[0] - a1[0]) * t, a1[1] + (b1[1] - a1[1]) * t)
            q = (a2[0] + (b2[0] - a2[0]) * t, a2[1] + (b2[1] - a2[1]) * t)
            I.line(p, q, M['brace'])
        p = (a1[0] + (b1[0] - a1[0]) * 0.3, a1[1] + (b1[1] - a1[1]) * 0.3)
        q = (a2[0] + (b2[0] - a2[0]) * 0.62, a2[1] + (b2[1] - a2[1]) * 0.62)
        I.line(p, q, M['brace'])
    brace('A', 'B'); brace('A', 'D')
    leg('A'); leg('B'); leg('D')
    # sarilho no chão à direita, com corda até a roda
    wx, wy = I.P(1.82, 0.42, 0)
    def winch(L):
        for dx in (-4, 4):
            for j in range(9): L.px(wx + dx, wy - j + dx * 0.25, M['leg'][0] if dx < 0 else M['leg'][1])
        for i in range(-3, 4):
            for j in range(4): L.px(wx + i, wy - 6 - j + i * 0.25, M['rope'] if (i + j) % 2 else M['bucket'][1])
        cr = [(0, -3), (2, -2), (3, 0), (2, 2), (0, 3), (-2, 2), (-3, 0), (-2, -2)][f % FR]
        L.line((wx + 5, wy - 6), (wx + 5 + cr[0], wy - 6 + cr[1]), M['iron'])                   # manivela
        L.px(wx + 5 + cr[0], wy - 6 + cr[1], M['leg'][0])
    overlay(I, winch)
    # balde subindo e descendo pela corrente
    zb = [8, 14, 20, 26, 30, 26, 20, 14][f % FR]
    Bx, By = I.P(cx, cy, zb)
    Wx, Wy = I.P(cx, cy, zt + 9)
    Wx += 5
    chain_x = Wx - 5
    for j, yy in enumerate(range(int(Wy), int(By) - 5)):
        I.px(chain_x, yy, M['iron'] if j % 2 else M['rope'])
    for j in range(5):
        hw = 3 if j < 4 else 2
        for i in range(-hw, hw + 1): I.px(chain_x + i, By - j, M['bucket'][0] if i < 0 else M['bucket'][1])
    for i in range(-2, 3): I.px(chain_x + i, By - 5, M['ore'][0] if (i + f) % 2 else M['ore'][1])
    I.px(chain_x - 1, By - 6, M['ore'][1])
    I.line((chain_x - 3, By - 5), (chain_x, By - 8), M['iron']); I.line((chain_x + 3, By - 5), (chain_x, By - 8), M['iron'])
    leg('C')
    brace('D', 'C'); brace('C', 'B')
    # plataforma, roda girando, corda para o sarilho
    I.box(t0 - 0.03, t0 - 0.03, t1 + 0.03, t1 + 0.03, zt, zt + 3, M['plat'][0], M['plat'][1], top=lambda x, y: M['plat'][2])
    r = 6
    ang0 = f * math.pi / 4 / 2
    for dy in range(-r - 1, r + 2):
        for dx in range(-r - 1, r + 2):
            d = math.hypot(dx, dy)
            if d > r + 0.5: continue
            if d > r - 1.2: c = M['wheel'][0] if dx < 0 else M['wheel'][1]
            elif d < 1.3: c = M['wheel'][2]
            else:
                a = math.atan2(dy, dx) - ang0
                q = a * 4 / math.pi
                if abs(q - round(q)) < 0.18: c = M['wheel'][1]
                else: continue
            I.px(Wx + dx, Wy + dy, c)
    I.line((Wx + r, Wy), (wx + 1, wy - 9), M['rope'])
    return {'top': I.P(cx, cy, zt + 3), 'wheel': (Wx, Wy), 'pit': I.P(cx, cy, zc), 'corners': Lg, 'zt': zt,
            'winch': (wx, wy)}


def rails_cart(I, f, M, a=(0.62, 1.3), b=(0.62, 1.97), cart_t=0.55):
    """Trilho saindo do poço para a frente, com carrinho de minério."""
    for off in (-0.09, 0.09):
        p, q = I.P(a[0] + off, a[1], 0), I.P(b[0] + off, b[1], 0)
        I.line(p, q, M['iron'])
    n = 7
    for k in range(n):
        t = (k + 0.5) / n
        p = I.P(a[0] - 0.14, a[1] + (b[1] - a[1]) * t, 0); q = I.P(a[0] + 0.14, a[1] + (b[1] - a[1]) * t, 0)
        I.line((p[0], p[1] + 1), (q[0], q[1] + 1), M['tie'])
    cx, cy = I.P(a[0], a[1] + (b[1] - a[1]) * cart_t, 0)
    for j in range(5):
        for i in range(-5, 6): I.px(cx + i, cy - j, (M['bucket'][0] if i < 0 else M['bucket'][1]) if j > 0 else M['iron'])
    for i in (-3, 3):
        I.px(cx + i, cy + 1, M['iron'])
    for i in range(-4, 5):
        for j in range(3):
            if j == 2 and abs(i) > 2: continue
            I.px(cx + i, cy - 5 - j, M['ore'][0] if (i * 3 + j + f) % 4 else M['ore'][1])
    return cx, cy


def slag_heap(I, x, y, M, w=9, h=7, seed=0):
    """Monte de escória pontudo (lascas angulosas), com brilho entre as pedras."""
    for j in range(h):
        hw = int(w * (1 - j / h) + 0.5)
        for i in range(-hw, hw + 1):
            r = hsh(i + seed, j)
            c = M['slag'][2] if i < -hw / 3 else M['slag'][1] if i < hw / 3 else M['slag'][0]
            if r > 0.88: c = M['ore'][0]
            elif r > 0.8: c = M['slag'][0]
            I.px(x + i, y - j, c)
    for (dx, dy) in ((-w + 1, 0), (w - 1, 0), (-2, -h)):
        I.px(x + dx, y + dy - 1, M['slag'][2])


HORDA_MINE = {
    'collar': (skull_band(True, (2,)), skull_band(False, (2,))),
    'rim': (BASALT[3], BASALT[2]), 'wall': (BASALT[2], BASALT[1]),
    'glow': [EMBER[0], EMBER[1], EMBER[2], EMBER[3]],
    'leg': (BONE[2], BONE[1], IRONG[1]), 'brace': IRONG[3], 'iron': IRONG[4],
    'plat': (lambda u, v, x, y: IRONG[3], lambda u, v, x, y: IRONG[2], IRONG[1]),
    'wheel': (BONE[3], BONE[1], IRONG[4]), 'rope': (110, 80, 70),
    'bucket': (RUST[2], RUST[1]), 'ore': (EMBER[2], EMBER[3]), 'tie': BASALT[2],
    'slag': (BASALT[1], BASALT[2], BASALT[4]),
}


def mineracao(f):
    """Mina da Horda: poço de basalto brilhando em brasa lá do fundo, torre de ossos e ferro negro com
    chifres e roda, balde de minério em brasa subindo pela corrente, sarilho, trilho com carrinho, escória,
    cabeças de escravos em espetos."""
    I = Iso(2, 76)
    M = HORDA_MINE
    pts = shaft_mine(I, f, M, behind=lambda L: head_on_spike(L, *L.P(1.3, 0.15, 0), L=14, f=f, k=4))
    A, B = pts['corners']['D'][1], pts['corners']['B'][1]
    tx, ty = pts['top']
    def top(L):
        horn(L, A[0] - 1, A[1] + 1, -1, L=11)
        horn(L, B[0] + 1, B[1] + 1, +1, L=11)
        horned_skull(L, tx - 7, ty + 2, glow_of_(f))
    overlay(I, top)
    def front(L):
        rails_cart(L, f, M)
        slag_heap(L, *L.P(1.4, 1.72, 0), M, seed=3)
        head_on_spike(L, *L.P(0.2, 1.3, 0), L=16, f=f, k=1)
        bone_pile(L, *L.P(1.0, 1.95, 0), n=5, seed=7)
        skin_sign(L, 2.0, 1.3, 'pick', z=12, f=f)
    overlay(I, front)
    for tx_, ty_ in ((0.2, 1.3),):
        X, Y = I.P(tx_, ty_, 0); blood_pool(I, X, Y + 1, w=2, seed=4)
    px, py = pts['pit']
    for k in range(3):                                                         # brasas subindo do poço
        ph = ((f + k * 3) % FR) / FR
        I.px(px - 3 + k * 3 + int(ph * 2), py - 2 - ph * 18, EMBER[3] if ph < 0.5 else EMBER[2])
    sx_, sy_ = I.P(1.0, 1.0)
    I.shadow(sx_, sy_, 30, 12, 0.4)
    return I


def tile_at_(I, x, y, z):
    d1 = (x + 0.5 - I.ox) / 16; d2 = (y + 0.5 - I.oy + z) / 8
    return (d1 + d2) / 2, (d2 - d1) / 2


def glow_of_(f):
    return [EMBER[3], EMBER[2], EMBER[3], EMBER[3], EMBER[2], EMBER[1], EMBER[2], EMBER[3]][f % FR]


# ----------------------------------------------------------------------------- moinho
def moinho(f):
    """Moinho de ossos: torre de basalto, velas de pele esticada em costelas, pilha de ossos para moer."""
    I = Iso(2, 80)
    I.box(0.6, 0.6, 1.4, 1.4, 0, 5, skull_band(True, (2,)), skull_band(False, (2,)))
    x0, y0, x1, y1 = 0.66, 0.66, 1.34, 1.34
    L = (x1 - x0) * 16 * 1.118
    I.box(x0, y0, x1, y1, 5, 34, basalt_wall(True, [[(2, 0), (3, 6), (1.5, 12)]], f), basalt_wall(False, [[(L - 3, 4), (L - 4, 10)]], f))
    box = (x0, y0, x1, y1, 5, 34)
    I.wall_paint(*box, 'left', L * 0.5 - 3.5, L * 0.5 + 3.5, 0, 9, maw_door(f))
    I.gable_roof_x(x0, y0, x1, y1, 34, 46, over=0.16, front_fn=skin_roof(True), back_fn=skin_roof(False),
                   gable_fn=lambda x, y: SKIN[1] if x % 3 else SKIN[0])
    R0, R1 = I.P(x0 - 0.16, 1.0, 46), I.P(x1 + 0.16, 1.0, 46)
    I.outline()
    horn(I, R0[0] + 1, R0[1], -1, L=8)
    horn(I, R1[0] - 1, R1[1], +1, L=8)
    # pilha de ossos e crânios esperando a moenda, sacos de farinha de osso
    bone_pile(I, *I.P(1.75, 1.6, 0), n=9, seed=2)
    bone_pile(I, *I.P(1.9, 1.25, 0), n=6, seed=5)
    from bld_all import sack
    sack(I, 1.55, 1.9)
    I.outline()
    # velas: costelas de osso com pele esticada e manchada de sangue, girando
    hx, hy = I.P((x0 + x1) / 2, y1 + 0.12, 28)
    rot = f * (90 / FR)
    for k in range(4):
        a = math.radians(45 + rot + k * 90); ux, uy = math.cos(a), math.sin(a); px, py = -uy, ux
        for t in range(2, 28):
            I.px(hx + ux * t, hy + uy * t, BONE[1])
            if t > 6:
                for s in range(1, 6):
                    c = SKIN[3] if s < 3 else SKIN[2]
                    if t % 5 == 0 or s == 5: c = BONE[2]                              # costelas
                    elif hsh(t + k * 31, s) > 0.86: c = GORE[2]                        # manchas de sangue
                    elif (t + s + k) % 11 == 0: c = SKIN[0]                            # costura
                    I.px(hx + ux * t + px * s, hy + uy * t + py * s, c)
        I.px(hx + ux * 28, hy + uy * 28, BONE[3])
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            d = dx * dx + dy * dy
            if d <= 9: I.px(hx + dx, hy + dy, BONE[1] if d > 4 else (BONE[3] if d > 1 else BASALT[0]))
    I.px(hx - 1, hy - 1, BASALT[0]); I.px(hx + 1, hy - 1, BASALT[0])                 # cubo = crânio
    I.outline()
    skin_sign(I, 2.0, 1.0, 'wheat', z=12, f=f)                           # longe do giro das velas
    I.outline()
    sx_, sy_ = I.P(1.1, 1.1)
    I.shadow(sx_, sy_, 28, 12, 0.4)
    return I


# ----------------------------------------------------------------------------- quartel
def stake(I, x, y, h=12, skull_top=True):
    """Estaca grossa de madeira apontada, com crânio espetado."""
    for j in range(h):
        I.px(x, y - j, WOOD[4] if j % 4 else WOOD[3]); I.px(x + 1, y - j, WOOD[2])
    I.px(x, y - h, WOOD[4])
    if skull_top: skull(I, x + 1, y - h + 3, 4)


def quartel(f):
    """Casa de guerra: salão comprido de basalto, poço de luta com espetos, alvo de corpo, armas de osso."""
    I = Iso(3, 78)
    x0, y0, x1, y1 = 0.3, 0.3, 2.65, 1.2
    I.box(x0 - 0.06, y0 - 0.06, x1 + 0.06, y1 + 0.06, 0, 5, skull_band(True, (2,)), skull_band(False, (2,)))
    L = (x1 - x0) * 16 * 1.118
    cl = [[(4, 0), (5, 6), (3, 12)], [(L - 5, 2), (L - 4, 9)], [(L * 0.3, 0), (L * 0.3 + 1, 5)]]
    I.box(x0, y0, x1, y1, 5, 22, basalt_wall(True, cl, f), basalt_wall(False, [[(4, 2), (5, 9)]], f))
    box = (x0, y0, x1, y1, 5, 22)
    I.wall_paint(*box, 'left', L * 0.5 - 5, L * 0.5 + 5, 0, 13, maw_door(f))
    def shield(u, v, w, h):                                                   # escudos de pele com o Véu
        d = ((u - w / 2) / (w / 2)) ** 2 + ((v - h / 2) / (h / 2)) ** 2
        if d > 1: return None
        if d > 0.6: return BONE[1]
        if abs(u - w / 2 + 0.5) < 0.6 and abs(v - h / 2) < 2: return EMBER[2]
        return TEAM[2] if u < w / 2 else TEAM[1]
    for fx_ in (0.12, 0.27, 0.73, 0.88):
        I.wall_paint(*box, 'left', L * fx_, L * fx_ + 7, 7, 14, shield)
    I.gable_roof_x(x0, y0, x1, y1, 22, 37, over=0.2, front_fn=skin_roof(True), back_fn=skin_roof(False),
                   gable_fn=lambda x, y: SKIN[1] if x % 3 else SKIN[0])
    ym = (y0 + y1) / 2
    R0, R1 = I.P(x0 - 0.2, ym, 37), I.P(x1 + 0.2, ym, 37)
    rp = lambda q: (R0[0] + (R1[0] - R0[0]) * q, R0[1] + (R1[1] - R0[1]) * q)
    for q in (0.15, 0.35, 0.65, 0.85):
        x, y = rp(q); spike(I, x, y - 1, L=5)
    I.outline()
    horn(I, R0[0] + 1, R0[1], -1, L=13)
    horn(I, R1[0] - 1, R1[1], +1, L=13)
    x, y = rp(0.5); head_on_spike(I, int(x), int(y) - 1, L=10, f=f, k=3)
    # arena de luta: estacas grossas com crânios em volta, alvo de corpo pregado num X, chão de sangue
    pcx, pcy = 1.75, 2.2
    pts = [(pcx + math.cos(a) * 0.68, pcy + math.sin(a) * 0.68, a) for a in [2 * math.pi * k / 8 + 0.39 for k in range(8)] if not (0.9 < a < 2.3)]
    for tx, ty, a in pts:
        if math.sin(a) <= 0: stake(I, *I.P(tx, ty, 0), h=8)
    corpse_x(I, *I.P(pcx, pcy, 0), f)
    spiked_club_rack(I, 0.55, 1.75)
    for tx, ty, a in pts:
        if math.sin(a) > 0: stake(I, *I.P(tx, ty, 0), h=8)
    I.outline()
    X, Y = I.P(pcx, pcy, 0)
    for i in range(-8, 9):
        for j in range(-3, 4):
            yy, xx = int(Y + j), int(X + i)
            if (i / 8.5) ** 2 + (j / 3.6) ** 2 < 1 and hsh(i, j) > 0.4 and 0 <= yy < I.H and I.img[yy, xx, 3] == 0:
                I.px(xx, yy, GORE[1] if hsh(i, j + 5) > 0.5 else GORE[0])
    skin_banner(I, *I.P(0.12, 2.2, 0), f, h=26, w=7)
    skin_banner(I, *I.P(2.95, 1.6, 0), f, h=26, w=7, k=3)
    skin_sign(I, 0.62, 2.62, 'war', z=13, f=f)
    I.outline()
    sx_, sy_ = I.P(1.5, 1.0)
    I.shadow(sx_, sy_, 44, 16, 0.4)
    return I


ALL = {'centro': (centro, 3), 'casa': (casa_horda, 2), 'serraria': (serraria, 2), 'mineracao': (mineracao, 2),
       'moinho': (moinho, 2), 'quartel': (quartel, 3)}

if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for k in (sys.argv[2:] or list(ALL)):
        fn, n = ALL[k]
        im = V2.strip(fn, n)
        im.save(f'{out}/bld_demonios_{k}.png')
        print(k, im.size)
