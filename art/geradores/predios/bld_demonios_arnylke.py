"""Prédios de Arnylke, o Deus da Decadência, no estilo da casa aprovada em 10/12/2026:
tábuas podres e pedra com musgo, palha mofada cedendo, ferrugem, tumores de carne estourando nas paredes,
bolsas de pus, feridas abertas, limo verde pingando, moscas, miasma, fogo verde de praga, corpos inchados,
chifres de osso com musgo e a Marca da Praga (três pústulas) nos trapos da cor do time.
Mesma forma de cada prédio da Horda (para ler a função de relance), material e enfeites de Arnylke.
Uso: python bld_demonios_arnylke.py SAIDA [centro serraria ...]  -> SAIDA/bld_arnylke_<tipo>.png"""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from bld_demonios_horda import *
import bld_demonios_horda as HH
import bld_chefatura4 as C4
from bld_all import log_end, sack
import bld_v2 as V2

# ----------------------------------------------------------------------------- paletas de Arnylke
GFIRE = [(40, 70, 24), (80, 140, 34), (136, 200, 52), (196, 240, 110), (236, 255, 196)]   # fogo verde
VERD = [(30, 46, 40), (52, 86, 70), (84, 128, 100), (130, 170, 130), (180, 206, 160)]     # bronze azinhavrado
BLOAT = {'h': HAIR, 'F': (170, 176, 130), 'n': (138, 148, 100), 'T': (150, 160, 110), 'B': (120, 150, 60),
         'L': (138, 148, 100), 'l': (100, 110, 74), 'f': (138, 148, 100), 'a': (138, 148, 100)}
ROTSIGN = {'S': ROTW[0], 'G': ROTW[0], 'W': ROTW[1], 'R': TOX[1], 'T': TOX[1], 'B': PUS[2], 'K': GORE[1]}


def gtick(f, k=0):
    return [TOX[3], TOX[2], TOX[3], TOX[3], TOX[2], TOX[1], TOX[2], TOX[3]][(f + k) % FR]


def green_fire(I, x, y, f, w=3, h=9, seed=0):
    old = C4.FIRE
    C4.FIRE = GFIRE
    fire2(I, x, y, f, w=w, h=h, seed=seed)
    C4.FIRE = old


def mossy_stones(lit):
    return lambda u, v, x, y: (MOLD[2] if hsh(int(u / 2), 1) > 0.55 else (ROTW[3] if lit else ROTW[2])) if v > 1.5 else ROTW[1]


def rot_post(I, tx, ty, z0, z1, lit=True):
    """Poste de tora podre com musgo no pé."""
    x, y = I.P(tx, ty, z0)
    for j in range(int(z1 - z0)):
        c0, c1 = (ROTW[4], ROTW[2]) if lit else (ROTW[3], ROTW[1])
        if j < 3: c0, c1 = MOLD[2], MOLD[1]
        I.px(x, y - j, c0); I.px(x + 1, y - j, c1)
    I.px(x, y - (z1 - z0), ROTW[4])


def plague_mark(I, x, y, pal=PUS):
    """Marca da Praga: três pústulas em triângulo."""
    for (dx, dy) in ((0, -2), (-2, 1), (2, 1)):
        I.px(x + dx, y + dy, pal[1]); I.px(x + dx - 1, y + dy, pal[0]); I.px(x + dx, y + dy - 1, pal[2])


def plague_sign(I, tx, ty, icon, z=13, f=0):
    """Placa de tábua podre pregada num poste torto, com o desenho pintado em piche; limo escorrendo."""
    x, y = I.P(tx, ty, 0)
    for j in range(z + 3): I.px(x + (1 if j > z * 0.6 else 0), y - j, ROTW[3] if j % 4 else ROTW[2])
    I.px(x + 1, y - z - 3, ROTW[4])
    swing = [0, 0, 1, 1, 0, 0, 0, 0][f % FR]
    I.line((x + 1, y - z - 1), (x + 6, y - z - 1), ROTW[2])
    bx, by = x + 1 + swing, y - z + 1
    for j in range(11):
        for i in range(11):
            if (i in (0, 10)) and (j in (0, 10)): continue
            edge = i in (0, 10) or j in (0, 10)
            c = ROTW[1] if edge else (ROTW[5] if (j // 4) % 2 == 0 else ROTW[4])
            if not edge and j % 4 == 3: c = ROTW[2]                                       # frestas das tábuas
            if not edge and hsh(i, j + 70) > 0.88: c = MOLD[3]                            # mofo
            I.px(bx + i, by + j, c)
    for j, row in enumerate(V2.ICONS[icon]):
        for i, ch in enumerate(row):
            if ch != '.': I.px(bx + 2 + i, by + 2 + j, ROTSIGN[ch])
    I.px(bx + 2, by - 1, RUST[3]); I.px(bx + 8, by - 1, RUST[3])
    drip(I, bx + 9, by + 11, f, 1, n=3, pal=[TOX[1], TOX[2], TOX[3]])


def rag_banner(I, x, y, f, h=24, w=7, k=0):
    """Mastro podre com trapo esfarrapado na cor do time e a Marca da Praga; crânio com musgo no topo; moscas."""
    for j in range(h): I.px(x, y - j, ROTW[3] if j % 3 else ROTW[2])
    top = y - h
    for i in range(-1, w + 1): I.px(x + i, top + 2, ROTW[2])
    sway = [0, 0, 1, 1, 0, 0, -1, -1][(f + k * 2) % FR]
    for j in range(12):
        d = int(round(sway * j / 10))
        for i in range(1, w + 1):
            if j >= 9 and hsh(i, j + k) > 0.45: continue                                   # barra rasgada
            if 3 < j < 9 and hsh(i * 3, j + k * 7) > 0.92: continue                       # furos
            c = TEAM[2] if i < w * 0.6 else TEAM[1]
            if i == 1: c = TEAM[3]
            if hsh(i, j + 30 + k) > 0.85: c = TEAM[0]                                     # manchas
            I.px(x + i + d, top + 3 + j, c)
    cx = x + (w + 1) // 2
    plague_mark(I, cx + int(round(sway * 0.6)), top + 8)
    skull(I, x, top + 1, 4)
    I.px(x - 1, top - 2, MOLD[2]); I.px(x + 1, top - 3, MOLD[3])
    flies(I, x + 3, top + 2, (f + k) % FR, n=3, r=4)


def moss_skull_wall(eye_c):
    """Fachada: crânio de demônio gigante de osso com musgo, olhos verdes; a boca fica vazia (porta por cima)."""
    def fn(u, v, w, h):
        cx = w / 2 - 0.5
        du, dv = (u - cx) / (w / 2), (v - h * 0.55) / (h * 0.5)
        if du * du + dv * dv * 1.2 > 1 and v > h * 0.3: return None
        if v <= h * 0.3 and abs(u - cx) > w * 0.32: return None
        for sx in (-1, 1):
            ex, ey = cx + sx * w * 0.22, h * 0.68
            d = math.hypot((u - ex) / 2.3, (v - ey) / 1.8)
            if d < 1:
                return eye_c if d < 0.5 else TOX[0] if d < 0.8 else ROTW[0]
        if abs(u - cx) < 1.2 and h * 0.46 < v < h * 0.56: return ROTW[0]
        lit = u < cx
        c = BONE[3] if lit else BONE[2]
        m = math.sin(u * 0.9 + 1) + math.sin(v * 0.7 + u * 0.3)
        if m > 1.45 and v > h * 0.3: c = MOLD[3] if lit else MOLD[2]                     # musgo
        if (int(u) + int(v)) % 9 == 0: c = BONE[1]
        return c
    return fn


def pus_sac(I, x, y, f, r=3.6, k=0):
    """Bolsa de pus pulsando, presa na parede."""
    pulse = [0, 0.3, 0.6, 0.8, 0.6, 0.3, 0, -0.2][(f + k * 3) % FR]
    rr = r + pulse
    for j in range(-6, 7):
        for i in range(-6, 7):
            d = (i / rr) ** 2 + (j / (rr * 1.15)) ** 2
            if d > 1: continue
            c = FLESH[2] if i + j < 0 else FLESH[1]
            if d > 0.72: c = FLESH[0]
            if (i, j) in ((-1, -1), (1, 1), (-2, 1), (1, -2)): c = PUS[1]
            if (i, j) == (-1, -2): c = PUS[2]
            I.px(x + i, y + j, c)


def veins(I, x, y, k=0, n=5, L=7):
    """Veias escuras espalhando pela parede a partir de um tumor."""
    for m in range(n):
        a = 2 * math.pi * (m / n + hsh(m, k) * 0.15)
        px_, py_ = x, y
        for t in range(L):
            a += (hsh(m * 7 + t, k + 3) - 0.5) * 0.8
            px_ += math.cos(a); py_ += math.sin(a) * 0.7
            I.px(px_, py_, (128, 46, 70) if t < L * 0.6 else FLESH[0])


def wall_sores(spots):
    """Feridas abertas na madeira (para wall_paint): lista de (u, v) em coordenadas do retângulo."""
    def fn(u, v, w, h):
        for cu, cv in spots:
            d = abs(u - cu) / 1.6 + abs(v - cv) / 1.2
            if d < 0.6: return HOLE
            if d < 1.1: return GORE[2]
            if d < 1.5: return FLESH[1]
        return None
    return fn


def green_slit(f):
    g = gtick(f)
    def fn(u, v, w, h):
        if u < 0.8 or u >= w - 0.8 or v < 0.8 or v >= h - 0.8: return ROTW[0]
        return g if v > 2 else TOX[1]
    return fn


def eave_rot(I, A, B, f, k0=0, drips=3, at=None):
    """Palha podre pendurada e limo pingando ao longo de um beiral (A e B são pontos de tela)."""
    n = int(abs(B[0] - A[0]))
    for k in range(n):
        if hsh(k, 11 + k0) < 0.45: continue
        ex = A[0] + k * (1 if B[0] > A[0] else -1)
        ey = A[1] + (B[1] - A[1]) * k / max(1, n)
        for j in range(1, 1 + int(hsh(k, 12 + k0) * 3) + 1): I.px(ex, ey + j, MOLD[0] if j > 1 else MOLD[1])
    for d, t in enumerate(at or [(d + 0.5) / drips for d in range(drips)]):
        ex, ey = A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t
        drip(I, int(ex), int(ey) + 2, f, d + k0, n=5, pal=[TOX[1], TOX[2], TOX[3]])


def rot_barrel(I, x, y, f, k=0):
    """Barril podre de aros enferrujados, vazando limo verde."""
    for j in range(8):
        hw = 3 if j in (0, 7) else 4
        for i in range(-hw, hw + 1):
            c = ROTW[4] if i < -1 else ROTW[3] if i < 2 else ROTW[2]
            if j in (1, 6): c = RUST[3] if i < 0 else RUST[2]
            if hsh(i, j + k * 9) > 0.9: c = MOLD[2]
            I.px(x + i, y - j, c)
    for i in range(-3, 4): I.px(x + i, y - 8, TOX[2] if (i + f) % 3 else TOX[3])
    I.px(x + 2, y - 4, HOLE)
    drip(I, x + 2, y - 3, f, k, n=3, pal=[TOX[1], TOX[2], TOX[3]])


def bloated_corpse(I, x, y, f, flip=False, k=0):
    lying_corpse(I, x, y, bloated=True, flip=flip)
    maggots(I, x + (2 if flip else -2), y - 1, f, n=4, k=k)
    flies(I, x, y - 4, (f + k) % FR, n=3, r=4)


def bile_pool(I, x, y, w=4, seed=0):
    for i in range(-w, w + 1):
        I.px(x + i, y, TOX[1] if abs(i) < w else TOX[0])
        if abs(i) < w - 1 and hsh(i, seed) > 0.3: I.px(x + i, y - 1, TOX[0] if abs(i) > w - 3 else TOX[1])
    I.px(x - 1, y, TOX[2])


def plague_bell(I, x, y, f):
    """Sino de bronze azinhavrado balançando; (x, y) = ponto onde ele pendura."""
    sw = [0, 1, 1, 0, 0, -1, -1, 0][f % FR]
    I.px(x, y, RUST[2]); I.px(x, y + 1, RUST[2])
    widths = [1, 2, 3, 3, 3, 3, 4, 4, 5]
    for j, hw in enumerate(widths):
        d = int(round(sw * j / 8))
        for i in range(-hw, hw + 1):
            c = BRASS[3] if i < -hw / 2 else BRASS[2] if i < hw / 3 else BRASS[1]
            if j == len(widths) - 1: c = BRASS[3] if i < 0 else BRASS[1]
            if hsh(i, j + 3) > 0.8 and j > 1: c = VERD[3] if i < 0 else VERD[2]          # azinhavre
            I.px(x + i + d, y + 2 + j, c)
    I.px(x - sw * 2, y + 12, RUST[3]); I.px(x - sw * 2, y + 11, RUST[2])            # badalo


# ----------------------------------------------------------------------------- centro
def centro(f):
    """Grande salão podre: telhado de palha mofada cedendo com rombo, crânio de musgo na fachada com a
    bocarra verde como porta, torre do sino da praga, tumores e bolsas de pus nas paredes, caldeirões de bile,
    forcas com corpos podres, corpos inchados, moscas e miasma."""
    I = Iso(3, 112)
    x0, y0, x1, y1 = 0.45, 0.55, 2.55, 2.1
    I.box(x0 - 0.08, y0 - 0.08, x1 + 0.08, y1 + 0.08, 0, 6, mossy_stones(True), mossy_stones(False))
    L = (x1 - x0) * 16 * 1.118
    Lr = (y1 - y0) * 16 * 1.118
    zw = 28
    I.box(x0, y0, x1, y1, 6, zw, rot_planks(True), rot_planks(False))
    box = (x0, y0, x1, y1, 6, zw)
    g = gtick(f)
    I.wall_paint(*box, 'left', L * 0.5 - 10, L * 0.5 + 10, 0, 21, moss_skull_wall(g))
    I.wall_paint(*box, 'left', L * 0.5 - 5.5, L * 0.5 + 5.5, 0, 10, maw_door(f, glow_pal=[TOX[0], TOX[1], TOX[2], TOX[3]]))
    for fp in (0.1, 0.83):
        I.wall_paint(*box, 'left', L * fp, L * fp + 4, 9, 16, green_slit(f))
    I.wall_paint(*box, 'left', 0, L, 0, 20, wall_sores([(L * 0.27, 6), (L * 0.72, 14)]))
    I.wall_paint(*box, 'right', 0, Lr, 0, 20, wall_sores([(4, 5), (Lr * 0.55, 12), (Lr - 5, 4)]))
    zr = 48
    ym = (y0 + y1) / 2
    # telhado: água de trás, a torre, depois a água da frente (a torre sai do telhado)
    sag_roof_x(I, x0, y0, x1, y1, zw, zr, sag=5, over=0.14, back_fn=moldy_thatch(False),
               gable_fn=lambda x, y: ROTW[1] if x % 2 else ROTW[0])
    tx0, ty0, tx1, ty1 = 1.15, 0.95, 1.85, 1.65
    TL = (tx1 - tx0) * 16 * 1.118
    zt = 60
    I.box(tx0, ty0, tx1, ty1, zw, zt, rot_planks(True), rot_planks(False))
    tbox = (tx0, ty0, tx1, ty1, zw, zt)
    I.wall_paint(*tbox, 'right', TL * 0.5 - 2, TL * 0.5 + 2, 20, 28, green_slit(f))
    def tower_rag(u, v, w, h):                                            # trapo comprido do time descendo a torre
        if v < 3 and hsh(int(u), 5) > 0.5: return None
        if hsh(int(u) * 3, int(v)) > 0.93: return None
        if u < 0.8 or u >= w - 0.8: return TEAM[1]
        return TEAM[2] if u < w / 2 else TEAM[1]
    I.wall_paint(*tbox, 'left', TL * 0.5 - 4, TL * 0.5 + 4, 12, 30, tower_rag)
    # campanário: piso, postes de trás, sino, postes da frente, telhado em pirâmide mofado
    I.box(tx0 - 0.05, ty0 - 0.05, tx1 + 0.05, ty1 + 0.05, zt, zt + 2, mossy_stones(True), mossy_stones(False),
          top=lambda x, y: ROTW[1])
    zb = zt + 15
    I.box(tx0 + 0.04, ty0 + 0.04, tx1 - 0.04, ty1 - 0.04, zt + 2, zb, lambda u, v, x, y: (16, 18, 12),
          lambda u, v, x, y: (10, 12, 8))                                       # vão escuro do campanário
    for (qx, qy) in ((tx0, ty0), (tx1, ty0), (tx0, ty1)):
        rot_post(I, qx, qy, zt + 2, zb, lit=qx < tx1)
    Bx, By = I.P(0.5 * (tx0 + tx1), ty1 - 0.02, zb)
    plague_bell(I, Bx, By, f)
    rot_post(I, tx1, ty1, zt + 2, zb, lit=True)
    apex = pyramid_roof(I, tx0 - 0.02, ty0 - 0.02, tx1 + 0.02, ty1 + 0.02, zb, zb + 14, over=0.12,
                        lit_fn=moldy_thatch(True), shade_fn=moldy_thatch(False))
    sag_roof_x(I, x0, y0, x1, y1, zw, zr, sag=5, over=0.14, front_fn=plague_thatch(True))
    R0, R1 = I.P(x0 - 0.14, ym, zr), I.P(x1 + 0.14, ym, zr)
    I.outline()
    horn(I, R0[0] + 1, R0[1], -1, L=15, pal=MOSSBONE)
    horn(I, R1[0] - 1, R1[1], +1, L=15, pal=MOSSBONE)
    A, B = I.P(tx0 - 0.14, ty1 + 0.14, zb), I.P(tx1 + 0.14, ty0 - 0.14, zb)
    horn(I, A[0] + 1, A[1] + 1, -1, L=11, pal=MOSSBONE)
    horn(I, B[0] - 1, B[1] + 1, +1, L=11, pal=MOSSBONE)
    horned_skull(I, apex[0], apex[1] + 2, g, pal=MOSSBONE, horn=MOSSBONE)
    # tumores estourando entre as tábuas, bolsa de pus pulsando
    for (tx, ty, z, r, k) in ((x1, y0 + 0.5, 12, 4, 4),):
        X, Y = I.P(tx, ty, z)
        veins(I, X, Y, k=k)
        tumor(I, X, Y, r=r, f=f, k=k)
    X, Y = I.P(x1 + 0.03, y1 - 0.45, 17)
    veins(I, X, Y, k=3)
    pus_sac(I, X, Y, f, r=4.2)
    sx, sy = I.P(x0 + (x1 - x0) * 0.5, y1, 6 + 21 * 0.78)
    for sd in (-1, 1):
        horn(I, sx + sd * 10, sy + sd * 5 - 2, sd, L=8, pal=MOSSBONE)
    # trapos do time, caldeirões de bile ao lado da porta, forcas, corpos inchados
    rag_banner(I, *I.P(0.2, 2.7, 0), f, h=30, w=7)
    rag_banner(I, *I.P(2.85, 0.55, 0), f, h=30, w=7, k=3)
    k1 = bile_cauldron(I, 0.55, 2.55, f)
    k2 = bile_cauldron(I, 2.62, 2.42, (f + 3) % FR)
    gx, gy = I.P(2.95, 0.95, 0)
    gibbet(I, gx, gy, f, rot=True, H=26, arm=6)
    I.outline()
    bloated_corpse(I, *I.P(0.25, 2.3, 0), f, k=1)
    bloated_corpse(I, *I.P(1.6, 2.85, 0), f, k=3)
    eave_rot(I, I.P(x0 - 0.14, y1 + 0.14, zw), I.P(x1 + 0.14, y1 + 0.14, zw), f, at=(0.08, 0.2, 0.86))
    dx_, dy_ = I.P(x0 + (x1 - x0) * 0.5, y1 + 0.35, 0)
    bile_pool(I, dx_, dy_, w=5, seed=2)
    miasma(I, k1[0] - 2, k1[1] - 1, f, n=3, rise=16, drift=-5)
    miasma(I, k2[0] + 1, k2[1] - 1, (f + 4) % FR, n=3, rise=16, drift=5)
    hx, hy = I.P(x0 + 0.75, ym + 0.3, zr - 4)
    miasma(I, hx, hy, (f + 2) % FR, n=3, rise=16, drift=5)                        # vapor saindo do rombo
    flies(I, Bx, By - 4, f, n=6, r=10)
    flies(I, gx + 6, gy - 18, (f + 3) % FR, n=4, r=5)
    sx_, sy_ = I.P(1.6, 1.5)
    I.shadow(sx_, sy_, 44, 18, 0.4)
    return I


# ----------------------------------------------------------------------------- serraria
def rotten_logs(I, bx, by, f):
    """Pilha de toras podres: musgo por cima, orelhas-de-pau nas pontas, larvas."""
    r = 3
    ends = []
    for k, (n, off) in enumerate([(4, 0), (3, 1), (2, 2)]):
        for i in range(n):
            cx = bx - 12 + i * 7 + off * 3.5
            cy = by - 3 - k * 6
            for t in range(1, 9):
                I.px(cx + t, cy - t * 0.5 - r, MOLD[2] if hsh(t, i + k * 5) > 0.4 else ROTW[4])
                I.px(cx + t, cy - t * 0.5 - r + 1, ROTW[2])
            for dy in range(-r, r + 1):
                for dx in range(-r, r + 1):
                    d = dx * dx + dy * dy
                    if d <= r * r + 1:
                        c = WOOD[1] if d > (r - 0.5) ** 2 else (WOOD[4] if d > 2 else WOOD[3])
                        if d in (4, 5): c = WOOD[3]
                        if d == 0: c = WOOD[2]
                        if d <= 2 and hsh(i + dx, k + dy) > 0.6: c = MOLD[2]                    # mofo no miolo
                        I.px(cx + dx, cy + dy, c)
            ends.append((cx, cy))
    for n_, (ex_, ey_) in enumerate(ends[1::4]):
        bracket_fungus(I, ex_ + 3, ey_ - 1, 3, pal=MOSSBONE)
    maggots(I, ends[1][0], ends[1][1] + 1, f, n=4)
    return ends


def serraria(f):
    """Serraria podre: galpão de toras com musgo e telhado de palha mofada cedendo, pilha de toras podres
    com orelhas-de-pau e larvas, carcaça inchada pendurada, toco com machado enferrujado, moscas."""
    I = Iso(2, 56)
    x0, y0, x1, y1 = 0.3, 0.25, 1.2, 1.15
    I.box(x0, y0, x0 + 0.1, y1, 0, 18, rot_planks(True), rot_planks(False))
    I.box(x0, y0, x1, y0 + 0.1, 0, 18, rot_planks(True), rot_planks(False))
    for (tx, ty) in ((x1, y0), (x1, y1), (x0, y1)):
        rot_post(I, tx, ty, 0, 18, lit=tx < 1)
    ridge = sag_roof_x(I, x0, y0, x1, y1, 18, 29, sag=3, over=0.16, front_fn=moldy_thatch(True),
                       back_fn=moldy_thatch(False), gable_fn=lambda x, y: ROTW[1] if x % 2 else ROTW[0])
    rotten_logs(I, *I.P(1.05, 1.95, 0), f)
    I.outline()
    horn(I, ridge[0][0] + 1, ridge[0][1], -1, L=10, pal=MOSSBONE)
    horn(I, ridge[-1][0] - 1, ridge[-1][1], +1, L=10, pal=MOSSBONE)
    # carcaça inchada pendurada no beiral, com moscas
    hx_, hy_ = I.P(x1 + 0.12, y1 + 0.16, 18)
    gibbet_free = hanging_body(I, hx_ - 1, hy_, f, k=2, chain_len=2)
    # toco com machado enferrujado e limo
    cx, cy = I.P(1.85, 1.55, 0)
    for j in range(4):
        for i in range(-3, 4): I.px(cx + i, cy - j, ROTW[4] if i < 1 else ROTW[3])
    for i in range(-3, 4): I.px(cx + i, cy - 4, TOX[1] if abs(i) < 2 else MOLD[2])
    I.line((cx + 1, cy - 5), (cx + 3, cy - 10), ROTW[3]); I.px(cx + 3, cy - 11, RUST[3]); I.px(cx + 4, cy - 11, RUST[3]); I.px(cx + 4, cy - 10, RUST[2])
    rot_barrel(I, *I.P(1.9, 0.35, 0), f, k=2)
    I.outline()
    plague_sign(I, 2.0, 1.05, 'axe', z=13, f=f)
    I.outline()
    eave_rot(I, I.P(x0 - 0.16, y1 + 0.16, 18), I.P(x1 + 0.16, y1 + 0.16, 18), f, drips=2)
    bile_pool(I, cx, cy + 2, w=2, seed=1)
    flies(I, hx_, hy_ + 8, f, n=5, r=5)
    flies(I, *I.P(1.05, 1.95, 16), (f + 4) % FR, n=4, r=7)
    sx_, sy_ = I.P(1.1, 1.1)
    I.shadow(sx_, sy_, 30, 12, 0.4)
    return I


# ----------------------------------------------------------------------------- mineracao
def mineracao(f):
    """Mina da praga: poço de pedra com musgo brilhando verde lá do fundo, torre de vigas podres com aros
    enferrujados, roda de osso com musgo, balde de minério verde subindo, miasma saindo do poço,
    trilho com carrinho, escória, cabeça inchada na estaca, barril vazando, moscas."""
    I = Iso(2, 76)
    M = {
        'collar': (mossy_stones(True), mossy_stones(False)),
        'rim': (ROTW[3], ROTW[2]), 'wall': (ROTW[2], ROTW[1]),
        'glow': [TOX[0], TOX[1], TOX[2], TOX[3]],
        'leg': (ROTW[3], ROTW[1], RUST[3]), 'brace': RUST[2], 'iron': RUST[3],
        'plat': (lambda u, v, x, y: ROTW[3], lambda u, v, x, y: ROTW[2], ROTW[1]),
        'wheel': (MOSSBONE[3], MOSSBONE[1], RUST[3]), 'rope': (96, 90, 60),
        'bucket': (RUST[2], RUST[1]), 'ore': (TOX[2], TOX[3]), 'tie': ROTW[2],
        'slag': (ROTW[1], ROTW[2], ROTW[4]),
    }
    pts = HH.shaft_mine(I, f, M, behind=lambda L: rot_barrel(L, *L.P(1.25, 0.12, 0), f, k=3))
    A, B = pts['corners']['D'][1], pts['corners']['B'][1]
    tx, ty = pts['top']
    def top(L):
        horn(L, A[0] - 1, A[1] + 1, -1, L=11, pal=MOSSBONE)
        horn(L, B[0] + 1, B[1] + 1, +1, L=11, pal=MOSSBONE)
        horned_skull(L, tx - 7, ty + 2, gtick(f), pal=MOSSBONE, horn=MOSSBONE)
    HH.overlay(I, top)
    def front(L):
        HH.rails_cart(L, f, M)
        HH.slag_heap(L, *L.P(1.4, 1.72, 0), M, seed=3)
        rot_stake(L, *L.P(0.2, 1.3, 0), h=14, f=f, k=1)
        lying_corpse(L, *L.P(1.05, 1.95, 0), bloated=True)
        plague_sign(L, 2.0, 1.3, 'pick', z=12, f=f)
    HH.overlay(I, front)
    px, py = pts['pit']
    miasma(I, px - 2, py - 3, f, n=3, rise=18, drift=-6)
    X, Y = I.P(1.05, 1.95, 0)
    maggots(I, X - 2, Y - 1, f, n=4)
    flies(I, X, Y - 5, f, n=3, r=4)
    flies(I, *pts['wheel'], (f + 3) % FR, n=4, r=7)
    sx, sy = I.P(0.2, 1.3, 0)
    flies(I, sx, sy - 14, (f + 5) % FR, n=3, r=3)
    wx, wy = pts['top']
    drip(I, wx + 4, wy + 2, f, 2, n=6, pal=[TOX[1], TOX[2], TOX[3]])
    sx_, sy_ = I.P(1.0, 1.0)
    I.shadow(sx_, sy_, 30, 12, 0.4)
    return I


# ----------------------------------------------------------------------------- moinho
def moinho(f):
    """Moinho podre: torre de tábuas sobre pedra com musgo, telhado mofado cedendo, velas de pele
    apodrecida cheias de furos em costelas com musgo, cubo de crânio de olhos verdes; sacos mofados."""
    I = Iso(2, 80)
    I.box(0.6, 0.6, 1.4, 1.4, 0, 5, mossy_stones(True), mossy_stones(False))
    x0, y0, x1, y1 = 0.66, 0.66, 1.34, 1.34
    L = (x1 - x0) * 16 * 1.118
    I.box(x0, y0, x1, y1, 5, 34, rot_planks(True), rot_planks(False))
    box = (x0, y0, x1, y1, 5, 34)
    def door(u, v, w, h):
        if u < 1 or u >= w - 1 or v >= h - 1 - (u > w / 2): return ROTW[0]
        if v < 1 + 2 * hsh(int(u), 2): return (16, 18, 12)
        return (TEAM[2] if int(v) % 4 else TEAM[1]) if u < w / 2 else (TEAM[1] if int(v) % 4 else TEAM[0])
    I.wall_paint(*box, 'left', L * 0.5 - 3.5, L * 0.5 + 3.5, 0, 10, door)
    I.wall_paint(*box, 'right', 0, L, 0, 25, wall_sores([(3, 6), (L - 4, 18)]))
    ridge = sag_roof_x(I, x0, y0, x1, y1, 34, 46, sag=2.5, over=0.16, front_fn=moldy_thatch(True),
                       back_fn=moldy_thatch(False), gable_fn=lambda x, y: ROTW[1] if x % 2 else ROTW[0])
    tumor(I, *I.P(x0 + 0.15, y1, 22), r=3, f=f)
    I.outline()
    horn(I, ridge[0][0] + 1, ridge[0][1], -1, L=8, pal=MOSSBONE)
    horn(I, ridge[-1][0] - 1, ridge[-1][1], +1, L=8, pal=MOSSBONE)
    # sacos mofados e carroça de grãos podres
    for (tx, ty) in ((1.55, 1.9), (1.8, 1.7)):
        sack(I, tx, ty)
        X, Y = I.P(tx, ty, 0)
        I.px(X - 1, Y - 4, MOLD[2]); I.px(X + 1, Y - 2, MOLD[3]); I.px(X, Y - 3, MOLD[1])
    rot_barrel(I, *I.P(1.92, 1.25, 0), f, k=1)
    I.outline()
    # velas: costelas com musgo e pele podre com furos, girando
    hx, hy = I.P((x0 + x1) / 2, y1 + 0.12, 28)
    rot = f * (90 / FR)
    for k in range(4):
        a = math.radians(45 + rot + k * 90); ux, uy = math.cos(a), math.sin(a); px, py = -uy, ux
        for t in range(2, 28):
            I.px(hx + ux * t, hy + uy * t, MOSSBONE[1])
            if t > 6:
                for s in range(1, 6):
                    if t > 24 - 3 * hsh(s, k) : continue                                  # ponta esfarrapada
                    if hsh(t + k * 31, s + 9) > 0.84 and s < 5 and t % 5: continue        # furos
                    c = SICK[3] if s < 3 else SICK[2]
                    if t % 5 == 0 or s == 5: c = MOSSBONE[2]
                    elif hsh(t + k * 31, s) > 0.86: c = MOLD[2]
                    elif hsh(t + k * 17, s + 3) > 0.9: c = PUS[1]
                    I.px(hx + ux * t + px * s, hy + uy * t + py * s, c)
        I.px(hx + ux * 28, hy + uy * 28, MOSSBONE[3])
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            d = dx * dx + dy * dy
            if d <= 9: I.px(hx + dx, hy + dy, MOSSBONE[1] if d > 4 else (MOSSBONE[3] if d > 1 else ROTW[0]))
    I.px(hx - 1, hy - 1, gtick(f)); I.px(hx + 1, hy - 1, gtick(f))                    # cubo = crânio, olhos verdes
    I.outline()
    plague_sign(I, 2.0, 1.0, 'wheat', z=12, f=f)                                         # longe do giro das velas
    I.outline()
    eave_rot(I, I.P(x0 - 0.16, y1 + 0.16, 34), I.P(x1 + 0.16, y1 + 0.16, 34), f, drips=1)
    flies(I, *I.P(1.7, 1.8, 6), f, n=4, r=5)
    sx_, sy_ = I.P(1.1, 1.1)
    I.shadow(sx_, sy_, 28, 12, 0.4)
    return I


# ----------------------------------------------------------------------------- quartel
def rot_stake(I, x, y, h=12, head=True, f=0, k=0):
    """Estaca podre com cabeça inchada espetada."""
    for j in range(h):
        I.px(x, y - j, ROTW[4] if j % 4 else ROTW[3]); I.px(x + 1, y - j, ROTW[2])
    I.px(x, y - h, ROTW[4])
    if head:
        stamp(I, x + 1, y - h + 3, [".hh.", "FFFF", "dFFd", ".mm."], {'h': HAIR, 'F': BLOAT['F'], 'd': HOLE, 'm': (100, 110, 74)})


def corpse_x_rot(I, x, y, f):
    """Corpo inchado pregado num X de tábua podre (alvo de treino)."""
    for t in range(-7, 8):
        I.px(x + t * 0.7, y - 9 + t, ROTW[4]); I.px(x - t * 0.7, y - 9 + t, ROTW[3])
    rows = ["a...a", ".aha.", "..F..", ".TTT.", "TTBTT", ".TTT.", ".L.L.", "L...L"]
    stamp(I, x, y - 4, rows, BLOAT)
    I.px(x, y, ROTW[1])


def rust_shield(f):
    def fn(u, v, w, h):
        d = ((u - w / 2) / (w / 2)) ** 2 + ((v - h / 2) / (h / 2)) ** 2
        if d > 1: return None
        if d > 0.6: return RUST[2] if u < w / 2 else RUST[1]
        if hsh(int(u), int(v) + 7) > 0.88: return None if d > 0.3 else RUST[0]
        return TEAM[2] if u < w / 2 else TEAM[1]
    return fn


def quartel(f):
    """Casa de guerra podre: salão comprido de tábuas com telhado mofado cedendo, escudos enferrujados,
    pátio de estacas com cabeças inchadas, alvo de corpo inchado, poça de bile, armas enferrujadas."""
    I = Iso(3, 78)
    x0, y0, x1, y1 = 0.3, 0.3, 2.65, 1.2
    I.box(x0 - 0.06, y0 - 0.06, x1 + 0.06, y1 + 0.06, 0, 5, mossy_stones(True), mossy_stones(False))
    L = (x1 - x0) * 16 * 1.118
    Lr = (y1 - y0) * 16 * 1.118
    I.box(x0, y0, x1, y1, 5, 22, rot_planks(True), rot_planks(False))
    box = (x0, y0, x1, y1, 5, 22)
    I.wall_paint(*box, 'left', L * 0.5 - 5, L * 0.5 + 5, 0, 13, maw_door(f, glow_pal=[TOX[0], TOX[1], TOX[2], TOX[3]]))
    for fx_ in (0.12, 0.27, 0.73, 0.88):
        I.wall_paint(*box, 'left', L * fx_, L * fx_ + 7, 7, 14, rust_shield(f))
    I.wall_paint(*box, 'left', 0, L, 0, 16, wall_sores([(L * 0.2, 3), (L * 0.62, 4)]))
    ridge = sag_roof_x(I, x0, y0, x1, y1, 22, 38, sag=4, over=0.2, front_fn=plague_thatch(True),
                       back_fn=moldy_thatch(False), gable_fn=lambda x, y: ROTW[1] if x % 2 else ROTW[0])
    N = len(ridge) - 1
    for q in (3, 6, 10, 13):
        x, y = ridge[q]; spike(I, x, y - 1, L=5, pal=RUST + [RUST[3]])
    tumor(I, *I.P(x1, y0 + 0.45, 12), r=4, f=f, k=1)
    pus_sac(I, *I.P(x0 + 0.08, y1, 16), f, r=3.2, k=2)
    I.outline()
    horn(I, ridge[0][0] + 1, ridge[0][1], -1, L=13, pal=MOSSBONE)
    horn(I, ridge[-1][0] - 1, ridge[-1][1], +1, L=13, pal=MOSSBONE)
    # pátio de treino
    pcx, pcy = 1.75, 2.2
    pts = [(pcx + math.cos(a) * 0.68, pcy + math.sin(a) * 0.68, a) for a in [2 * math.pi * k / 8 + 0.39 for k in range(8)] if not (0.9 < a < 2.3)]
    for n_, (tx, ty, a) in enumerate(pts):
        if math.sin(a) <= 0: rot_stake(I, *I.P(tx, ty, 0), h=8, head=n_ % 2 == 0)
    corpse_x_rot(I, *I.P(pcx, pcy, 0), f)
    spiked_club_rack(I, 0.55, 1.75)
    for n_, (tx, ty, a) in enumerate(pts):
        if math.sin(a) > 0: rot_stake(I, *I.P(tx, ty, 0), h=8, head=n_ % 2 == 1)
    I.outline()
    X, Y = I.P(pcx, pcy, 0)
    for i in range(-8, 9):
        for j in range(-3, 4):
            yy, xx = int(Y + j), int(X + i)
            if (i / 8.5) ** 2 + (j / 3.6) ** 2 < 1 and hsh(i, j) > 0.4 and 0 <= yy < I.H and I.img[yy, xx, 3] == 0:
                I.px(xx, yy, TOX[1] if hsh(i, j + 5) > 0.5 else TOX[0])
    rag_banner(I, *I.P(0.12, 2.2, 0), f, h=26, w=7)
    rag_banner(I, *I.P(2.95, 1.6, 0), f, h=26, w=7, k=3)
    plague_sign(I, 0.62, 2.62, 'war', z=13, f=f)
    I.outline()
    eave_rot(I, I.P(x0 - 0.2, y1 + 0.2, 22), I.P(x1 + 0.2, y1 + 0.2, 22), f, drips=4)
    flies(I, X, Y - 12, f, n=5, r=6)
    sx_, sy_ = I.P(1.5, 1.0)
    I.shadow(sx_, sy_, 44, 16, 0.4)
    return I


TRIBAL = {'centro': (centro, 3), 'casa': (casa_arnylke, 2), 'serraria': (serraria, 2),
          'mineracao': (mineracao, 2), 'moinho': (moinho, 2), 'quartel': (quartel, 3)}
# ============================================================================= Chefatura
import bld_demonios_horda_chef as CH
from bld_chefatura2 import gable_roof_y

GPAL = [GFIRE[1], GFIRE[2], GFIRE[3], GFIRE[4]]
GSMOKE = [(120, 130, 90), (90, 100, 66), (64, 72, 46)]
HOUNDP = [(54, 60, 42), (90, 98, 68), (128, 134, 96), (166, 170, 126)]


def green_smoke(I, x, y, f, **kw):
    old = V2.SMOKE
    V2.SMOKE = GSMOKE
    smoke(I, x, y, f, **kw)
    V2.SMOKE = old


def moss_stone(lit):
    """Pedra velha esverdeada em fiadas, com musgo subindo do chão e placas de mofo."""
    def fn(u, v, x, y):
        row = int(v) // 3
        if int(v) % 3 == 0 or (int(u) + row * 3) % 6 == 0: return ROTW[1] if lit else ROTW[0]
        uu = int((u + row * 3) / 6)
        c = (ROTW[4] if hsh(uu, row) > 0.4 else ROTW[3]) if lit else (ROTW[3] if hsh(uu, row) > 0.4 else ROTW[2])
        m = math.sin(u * 0.45 + 1.3) + math.sin(v * 0.5 + u * 0.15)
        if m > 1.25 or v < 1.5 + 2.5 * hsh(int(u / 2), 3): c = MOLD[2 if lit else 1] if hsh(int(u), int(v)) > 0.3 else MOLD[1]
        return c
    return fn


def lean_roof(I, x0, y0, x1, y1, z_hi, z_lo, fn, over=0.15):
    """Telhado de uma água (alto atrás, baixo na frente) com a textura fn(x, y, (u, v))."""
    xa, xb, ya, yb = x0 - over, x1 + over, y0 - over, y1 + over
    A, B = I.P(xa, ya, z_hi), I.P(xb, ya, z_hi)
    C, D = I.P(xb, yb, z_lo), I.P(xa, yb, z_lo)
    I.fill(I.poly([A, B, C, D]), lambda x, y: fn(x, y, I._roof_uv(x, y, A, B, D)))
    I.fill(I.poly([B, I.P(xb, ya, z_lo - 3), C]), lambda x, y: ROTW[1] if x % 2 else ROTW[0])


def bile_pot(I, x, y, f, k=0):
    """Pote de barro de bile fervendo (a munição dos lançadores)."""
    for j in range(5):
        wd = 3 if 0 < j < 4 else 2
        for i in range(-wd, wd + 1): I.px(x + i, y - j, (150, 96, 64) if i < 0 else (112, 68, 52))
    for i in range(-2, 3): I.px(x + i, y - 5, TOX[2] if (i + f + k) % 3 else TOX[3])
    if (f + k) % 4 == 0: I.px(x + (k % 3) - 1, y - 6, TOX[3])


def plague_javelin(I, x, y, ang, L=11, lit=True, f=0):
    a = math.radians(ang); ux, uy = math.cos(a), math.sin(a)
    for t in range(L): I.px(x + ux * t, y + uy * t, ROTW[4] if t % 2 else ROTW[3])
    tx, ty = x + ux * L, y + uy * L
    I.px(tx, ty, RUST[3]); I.px(tx + ux, ty + uy, RUST[2])
    if lit:
        I.px(tx - uy, ty + ux, gtick(f)); I.px(tx + uy, ty - ux, TOX[2]); I.px(tx, ty - 1, TOX[3])


def plague_rack(I, tx, ty, f, n=5):
    x, y = I.P(tx, ty, 0)
    w = n * 3
    for dx in (-w // 2 - 1, w // 2 + 1):
        for j in range(10): I.px(x + dx, y - j + dx * 0.5, ROTW[4] if dx < 0 else ROTW[3])
    I.line((x - w // 2 - 1, y - 8 + (w // 2 + 1) * 0.5 * -1), (x + w // 2 + 1, y - 8 + (w // 2 + 1) * 0.5), ROTW[4])
    for k in range(n):
        dx = -w // 2 + 1 + k * 3
        plague_javelin(I, x + dx, y + dx * 0.5, -88, L=15, f=f + k * 2)


def burning_bloat_x(I, x, y, f, seed=0):
    corpse_x_rot(I, x, y, f)
    green_fire(I, x, y - 6, f, w=2, h=7, seed=seed)


# ----------------------------------------------------------------------------- arquearia
def arquearia(f):
    """Campo dos Lançadores de Bile: galpão podre com potes de bile fervendo, suporte de dardos com
    pontas de fogo verde, braseiro de fogo verde e uma fileira de alvos (corpos inchados) queimando."""
    I = Iso(3, 64)
    x0, y0, x1, y1 = 0.3, 0.3, 1.75, 1.3
    I.box(x0, y0, x1, y0 + 0.12, 0, 24, rot_planks(True), rot_planks(False))
    I.box(x0, y0, x0 + 0.12, y1, 0, 24, rot_planks(True), rot_planks(False))
    for k in range(4):
        X, Y = I.P(x0 + 0.35 + k * 0.3, y0 + 0.35, 0)
        bile_pot(I, X, Y, f, k)
    for (tx, ty) in ((x1, y1), (x1, y0 + 0.12), (x0 + 0.12, y1), ((x0 + x1) / 2, y1)):
        rot_post(I, tx, ty, 0, 20, lit=tx < 1.2)
    lean_roof(I, x0, y0, x1, y1, 28, 20, moldy_thatch(True), over=0.15)
    R0, R1 = I.P(x0 - 0.15, y0 - 0.15, 28), I.P(x1 + 0.15, y0 - 0.15, 28)
    I.outline()
    horn(I, R0[0] + 1, R0[1], -1, L=11, pal=MOSSBONE)
    horn(I, R1[0] - 1, R1[1], +1, L=11, pal=MOSSBONE)
    plague_rack(I, 2.3, 0.75, f)
    bx, by = iron_bowl_fire(I, 2.35, 1.45, f, pal=GPAL, seed=3, legs=MOSSBONE, bowl='skull')
    targets = [(1.05, 2.7), (1.85, 2.7), (2.65, 2.7)]
    for k, (tx, ty) in enumerate(targets):
        X, Y = I.P(tx, ty, 0)
        burning_bloat_x(I, X, Y, f, seed=k * 5)
        plague_javelin(I, X + 6, Y - 6, 205, L=7, lit=False)
    hx_, hy_ = I.P((x0 + x1) / 2, y1 + 0.15, 20)
    horned_skull(I, hx_, hy_ + 5, gtick(f), pal=MOSSBONE, horn=MOSSBONE)
    rag_banner(I, *I.P(0.15, 1.75, 0), f, h=28, w=7)
    plague_sign(I, 0.3, 2.65, 'flame', z=13, f=f)
    I.outline()
    eave_rot(I, I.P(x0 - 0.15, y1 + 0.15, 20), I.P(x1 + 0.15, y1 + 0.15, 20), f, at=(0.15, 0.8))
    # pote de bile voando do braseiro até o primeiro alvo, com rastro verde
    tX, tY = I.P(1.05, 2.7, 10)
    t = f / FR
    def at(tt):
        return bx + (tX - bx) * tt, by + (tY - by) * tt - 14 * 4 * tt * (1 - tt)
    for k in range(6, -1, -1):
        tt = t - k * 0.035
        if tt < 0: continue
        qx, qy = at(tt)
        c = TOX[3] if k == 0 else TOX[2] if k < 3 else TOX[1]
        I.px(qx, qy, c)
        if k == 0: I.px(qx + 1, qy, (150, 96, 64)); I.px(qx, qy + 1, (112, 68, 52))
    for (tx, ty) in targets:                                                    # bile e chão podre sob os alvos
        X, Y = I.P(tx, ty, 0)
        for i in range(-6, 7):
            for j in range(-2, 3):
                xx, yy = int(X + i), int(Y + 1 + j)
                if (i / 6.5) ** 2 + (j / 2.6) ** 2 < 1 and 0 <= yy < I.H and I.img[yy, xx, 3] == 0 and hsh(i, j + 3) > 0.25:
                    I.px(xx, yy, TOX[0] if hsh(i, j) > 0.3 else TOX[1])
    for k, (tx, ty) in enumerate(targets):
        X, Y = I.P(tx, ty, 0)
        green_smoke(I, X, Y - 15, (f + k * 3) % FR, n=2, rise=12, drift=4, size=1.8)
    flies(I, *I.P(0.9, 0.7, 20), f, n=4, r=6)
    sx_, sy_ = I.P(1.3, 1.1)
    I.shadow(sx_, sy_, 40, 15, 0.4)
    return I


# ----------------------------------------------------------------------------- estabulo
def rot_hound(I, x, y, f, k=0, lying=False, flip=False):
    """Cão da praga: couro cinza-esverdeado podre, pústulas, espinhos de osso com musgo, olho verde, baba de limo."""
    blink = (f + k * 3) % FR == 5
    wag = (f + k) % 4 < 2
    col = {'h': MOSSBONE[2], 'H': HOUNDP[3], 'e': HOUNDP[3] if blink else TOX[3], 'B': HOUNDP[2], 'c': PUS[1],
           's': MOSSBONE[3], 't': HOUNDP[2], 'M': HOUNDP[2], 'm': GORE[0], 'T': MOSSBONE[3], 'L': HOUNDP[1], 'b': BONE[3]}
    rows = CH.HOUND_LIE if lying else CH.HOUND
    if not lying and not wag: rows = [r[:-2] + r[-1] + r[-2] for r in rows]
    stamp(I, x, y, rows, col, flip)
    if not lying:
        ph = ((f + k) % 4) / 4
        sx = x + (6 if flip else -7)
        I.px(sx, y - 3 + ph * 3, TOX[2] if ph < 0.5 else TOX[1])
    flies(I, x, y - 9, (f + k) % FR, n=2, r=3)


def rot_fence(I, a, b, z=(2, 5), k0=0):
    """Cerca de estacas podres com travessas tortas."""
    (ax, ay), (bx, by) = a, b
    L = math.hypot(bx - ax, by - ay)
    n = max(2, int(L / 0.32) + 1)
    for zz in z:
        p, q = I.P(ax, ay, zz), I.P(bx, by, zz)
        I.line(p, q, ROTW[4]); I.line((p[0], p[1] + 1), (q[0], q[1] + 1), ROTW[1])
    for k in range(n):
        t = k / (n - 1)
        X, Y = I.P(ax + (bx - ax) * t, ay + (by - ay) * t, 0)
        for j in range(z[-1] + 3): I.px(X, Y - j, ROTW[4] if j % 3 else ROTW[2])
        I.px(X, Y - z[-1] - 3, MOLD[2] if (k + k0) % 2 else ROTW[4])


def estabulo(f):
    """Canil dos Cães da Praga: canil de tábuas podres com tocas gradeadas e olhos verdes, cães podres,
    cocho de bile, carcaça inchada no gancho com moscas, cerca de estacas podres."""
    I = Iso(3, 64)
    x0, y0, x1, y1 = 0.3, 0.3, 2.65, 1.05
    I.box(x0 - 0.05, y0 - 0.05, x1 + 0.05, y1 + 0.05, 0, 4, mossy_stones(True), mossy_stones(False))
    L = (x1 - x0) * 16 * 1.118
    I.box(x0, y0, x1, y1, 4, 19, rot_planks(True), rot_planks(False))
    box = (x0, y0, x1, y1, 4, 19)
    for k, fp in enumerate((0.1, 0.4, 0.7)):
        def den(u, v, w, h, k=k):
            cx_ = w / 2 - 0.5
            if v > h - 3 and abs(u - cx_) > (w / 2) * math.sqrt(max(0, 1 - ((v - (h - 3)) / 3) ** 2)): return None
            if u < 1 or u >= w - 1 or v < 0.8: return ROTW[0]
            on = (f + k * 3) % FR not in (2, 6)
            if on and int(v) == 5 and int(u) in (int(cx_) - 2, int(cx_) + 1): return TOX[3] if k % 2 else gtick(f)
            if int(u) in (3, int(w) - 4) and v < h - 2: return RUST[3]
            return (12, 14, 8)
        I.wall_paint(*box, 'left', L * fp, L * fp + 11, 0, 11, den)
    I.wall_paint(*box, 'right', 0, 13, 0, 14, wall_sores([(4, 4), (9, 10)]))
    ridge = sag_roof_x(I, x0, y0, x1, y1, 19, 33, sag=4, over=0.2, front_fn=plague_thatch(True),
                       back_fn=moldy_thatch(False), gable_fn=lambda x, y: ROTW[1] if x % 2 else ROTW[0])
    tumor(I, *I.P(x1, y0 + 0.4, 10), r=3, f=f, k=2)
    I.outline()
    horn(I, ridge[0][0] + 1, ridge[0][1], -1, L=12, pal=MOSSBONE)
    horn(I, ridge[-1][0] - 1, ridge[-1][1], +1, L=12, pal=MOSSBONE)
    gx, gy = I.P(2.9, 0.65, 0)
    for j in range(26): I.px(gx, gy - j, ROTW[4] if j % 4 else ROTW[3])
    for i in range(7): I.px(gx - i, gy - 26, ROTW[4])
    for j in range(3): I.px(gx - 6, gy - 25 + j, RUST[3])
    stamp(I, gx - 6, gy - 12, ["..h..", ".FTF.", "FTTTF", "FTBTF", ".TTT.", ".L.L.", ".L.L.", ".l.l."], BLOAT)  # carcaça inchada
    rot_fence(I, (2.8, 1.35), (2.8, 2.8))
    cx, cy = I.P(2.3, 1.5, 0)
    for j in range(3):
        for i in range(-6, 7): I.px(cx + i, cy - j + i * 0.5, ROTW[3] if j < 2 else ROTW[4])
    for i in range(-5, 6): I.px(cx + i, cy - 3 + i * 0.5, TOX[2] if (i + f) % 5 else TOX[3])
    rot_hound(I, *I.P(1.05, 1.85, 0), f, k=0)
    rot_hound(I, *I.P(1.95, 2.2, 0), f, k=3, lying=True, flip=True)
    rot_fence(I, (0.3, 1.35), (0.3, 2.8))
    rot_fence(I, (0.3, 2.8), (2.8, 2.8), k0=1)
    plague_sign(I, 0.12, 2.98, 'paw', z=13, f=f)
    I.outline()
    eave_rot(I, I.P(x0 - 0.2, y1 + 0.2, 19), I.P(x1 + 0.2, y1 + 0.2, 19), f, at=(0.12, 0.55, 0.9))
    flies(I, gx - 6, gy - 18, f, n=5, r=5)
    X, Y = I.P(2.9, 0.65, 0)
    bile_pool(I, X - 6, Y + 2, w=3, seed=5)
    sx_, sy_ = I.P(1.5, 0.9)
    I.shadow(sx_, sy_, 42, 13, 0.4)
    return I


# ----------------------------------------------------------------------------- torre
def torre(f):
    """Torre de vigia podre: pedra com musgo afunilando em três partes, bolsa de pus, coroa de espetos
    enferrujados com fogo verde e chifres com musgo, crânio de olhos verdes, cabeça pendurada com moscas."""
    I = Iso(1, 100)
    segs = [(0.1, 0.9, 0, 5), (0.18, 0.82, 5, 30), (0.27, 0.73, 30, 50)]
    for k, (a, b, z0, z1) in enumerate(segs):
        if k == 0: lf, rf = mossy_stones(True), mossy_stones(False)
        elif k == 1: lf, rf = moss_stone(True), moss_stone(False)
        else: lf, rf = rot_planks(True), rot_planks(False)
        I.box(a, a, b, b, z0, z1, lf, rf, top=lambda x, y: ROTW[1])
    a, b, z0, z1 = segs[1]
    Ls = (b - a) * 16 * 1.118
    box1 = (a, a, b, b, z0, z1)
    I.wall_paint(*box1, 'left', Ls * 0.5 - 3, Ls * 0.5 + 3, 0, 9, maw_door(f, glow_pal=[TOX[0], TOX[1], TOX[2], TOX[3]]))
    def banner(u, v, w, h):
        if v < 3 and hsh(int(u), 9) > 0.5: return None
        if hsh(int(u) * 3, int(v)) > 0.93: return None
        if u < 0.8 or u >= w - 0.8: return TEAM[1]
        return TEAM[2] if u < w / 2 else TEAM[1]
    I.wall_paint(*box1, 'right', Ls * 0.5 - 3.5, Ls * 0.5 + 3.5, 6, 22, banner)
    a2, b2, z02, z12 = segs[2]
    Ls2 = (b2 - a2) * 16 * 1.118
    I.wall_paint(a2, a2, b2, b2, z02, z12, 'right', Ls2 * 0.5 - 1.5, Ls2 * 0.5 + 1.5, 6, 13, green_slit(f + 3))
    X, Y = I.P(0.18, 0.82, 16)
    veins(I, X + 1, Y, k=1)
    pus_sac(I, X + 1, Y, f, r=3.0)
    zc = 50
    I.box(0.12, 0.12, 0.88, 0.88, zc, zc + 5, rot_planks(True), rot_planks(False), top=lambda x, y: ROTW[1])
    for (qx, qy) in ((0.12, 0.88), (0.88, 0.88), (0.88, 0.12), (0.5, 0.88), (0.88, 0.5)):
        X, Y = I.P(qx, qy, zc + 5)
        spike(I, X, Y, L=5, pal=RUST + [RUST[3]])
    I.outline()
    A, B = I.P(0.24, 0.88, zc + 5), I.P(0.88, 0.24, zc + 5)
    horn(I, A[0], A[1] + 1, -1, L=11, pal=MOSSBONE)
    horn(I, B[0], B[1] + 1, +1, L=11, pal=MOSSBONE)
    Fx, Fy = I.P(0.5, 0.5, zc + 5)
    green_fire(I, Fx, Fy, f, w=4, h=13, seed=2)
    X, Y = I.P(0.5, 0.73, 33)
    horned_skull(I, X, Y, gtick(f), pal=MOSSBONE, horn=MOSSBONE)
    X, Y = I.P(0.88, 0.22, zc)
    hanging_head(I, X, Y + 1, f, k=1, chain_len=5)
    I.outline()
    flies(I, X, Y + 12, f, n=4, r=4)
    green_smoke(I, Fx, Fy - 13, f, n=3, rise=14, drift=4, size=2.0)
    X, Y = I.P(0.2, 1.0, 0)
    bile_pool(I, X, Y - 1, w=2, seed=4)
    sx_, sy_ = I.P(0.55, 0.55)
    I.shadow(sx_, sy_, 15, 7, 0.4)
    return I


# ----------------------------------------------------------------------------- templo
def plague_door(f):
    """Porta em arco ogival com moldura de osso com musgo e brilho verde lá dentro."""
    g = gtick(f)
    def fn(u, v, w, h):
        cx = w / 2 - 0.5
        k = h * 0.55
        hw = w / 2 if v < k else (w / 2) * max(0.0, (h - v) / (h - k)) ** 0.7
        if abs(u - cx) > hw: return None
        if abs(u - cx) > hw - 1.2: return MOSSBONE[2] if u < cx else MOSSBONE[1]
        if v < 2.5: return g if int(u) % 2 else TOX[1]
        return (12, 14, 8)
    return fn


def plague_rose(I, x, y, f, r=6):
    """Rosácea podre: anel de osso com musgo, vitral verde e na cor do time, a Marca da Praga no centro."""
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            d = math.hypot(dx, dy)
            if d > r + 0.4: continue
            ang = math.atan2(dy, dx)
            if d > r - 1.1: c = MOSSBONE[2] if dx < 0 else MOSSBONE[1]
            else:
                c = TEAM[2] if int((ang + math.pi) * 6 / math.pi + f * 0.5) % 2 else TOX[1]
                q = (ang + math.pi) * 8 / (2 * math.pi)
                if d > 1.6 and abs(q - round(q)) < 0.14: c = MOSSBONE[1]
            I.px(x + dx, y + dy, c)
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            if dx * dx + dy * dy <= 10: I.px(x + dx, y + dy, ROTW[0])
    plague_mark(I, x, y)


def rot_slate(lit, f, hole=None):
    """Ardósia velha esverdeada, costelas de osso com musgo, placas de mofo; rombo opcional (u0, u1, v0, v1)."""
    def fn(x, y, uv):
        u, v = uv
        if hole and lit:
            u0, u1, v0, v1 = hole
            e = abs(u - (u0 + u1) / 2) / ((u1 - u0) / 2) + abs(v - (v0 + v1) / 2) / ((v1 - v0) / 2)
            if e < 1:
                if int(u) % 3 == 1: return MOSSBONE[2]
                return TOX[1] if e < 0.45 else (TOX[0] if e < 0.75 else ROTW[0])
            if e < 1.25: return ROTW[0] if hsh(int(u), int(v * 20)) > 0.4 else ROTW[1]
        if int(u) % 9 == 0: return MOSSBONE[2] if lit else MOSSBONE[1]
        if int(v * 16) % 3 == 0: return ROTW[1] if lit else ROTW[0]
        c = ROTW[4 if lit else 2] if hsh(int(u / 3), int(v * 16)) > 0.35 else ROTW[3 if lit else 1]
        m = math.sin(u * 0.3 + 0.5) + math.sin(v * 6 + u * 0.1)
        if m > 1.2: c = MOLD[3 if lit else 1]
        return c
    return fn


def rot_spire(I, a0, b0, a1, b1, zt, za, f, k=0):
    """Torre fina de pedra com musgo, trapo do time, fenda verde e agulha de ardósia podre."""
    Lw = (a1 - a0) * 16 * 1.118
    box = (a0, b0, a1, b1, 0, zt)
    I.box(*box, moss_stone(True), moss_stone(False))
    def banner(u, v, w, h):
        if v < 2 and int(u) % 2 == 0: return None
        if hsh(int(u) * 5, int(v) + k) > 0.9: return None
        if u < 0.6 or u >= w - 0.6: return TEAM[1]
        return TEAM[2]
    I.wall_paint(*box, 'left', Lw * 0.5 - 2, Lw * 0.5 + 2, 8, 22, banner)
    I.wall_paint(*box, 'right', Lw * 0.5 - 1, Lw * 0.5 + 1, zt - 10, zt - 4, green_slit(f + k))
    def lit(x, y, uv):
        u, v = uv
        if abs(u - Lw * 0.5) < 0.7: return MOSSBONE[2]
        return (MOLD[2] if hsh(int(u), int(v * 12)) > 0.7 else ROTW[4]) if int(v * 12) % 2 else ROTW[3]
    def shade(x, y, uv):
        u, v = uv
        return ROTW[2] if int(v * 12) % 2 else ROTW[1]
    return pyramid_roof(I, a0, b0, a1, b1, zt, za, over=0.05, lit_fn=lit, shade_fn=shade)


def templo(f):
    """Catedral da Praga: a catedral da Horda apodrecendo - pedra com musgo, ardósia esverdeada com rombo,
    rosácea verde com a Marca da Praga, agulhas (uma quebrada), costelas com tumores, bolsa de pus,
    cabeças inchadas em estacas, braseiros de fogo verde, rastro de bile."""
    I = Iso(2, 112)
    x0, y0, x1, y1 = 0.4, 0.3, 1.6, 1.3
    I.box(x0 - 0.08, y0 - 0.08, x1 + 0.08, y1 + 0.08, 0, 4, mossy_stones(True), mossy_stones(False))
    L = (x1 - x0) * 16 * 1.118
    Lr = (y1 - y0) * 16 * 1.118
    ze, zr = 30, 62
    I.box(x0, y0, x1, y1, 4, ze, moss_stone(True), moss_stone(False))
    box = (x0, y0, x1, y1, 4, ze)
    for fp in (0.18, 0.5, 0.82):
        I.wall_paint(*box, 'right', Lr * fp - 1.5, Lr * fp + 1.5, 9, 20, plague_door(f + int(fp * 10)))
    I.wall_paint(*box, 'left', L * 0.5 - 4, L * 0.5 + 4, 0, 15, plague_door(f))
    I.wall_paint(*box, 'left', 0, L, 0, 26, wall_sores([(3.5, 9), (L - 4, 16)]))
    gfn = moss_stone(True)
    R1 = gable_roof_y(I, x0, y0, x1, y1, ze, zr, over=0.1, lit_fn=rot_slate(True, f, hole=(8, 16, 0.35, 0.65)),
                      shade_fn=rot_slate(False, f), gable_fn=lambda x, y: gfn(x * 0.7, y * 1.0, x, y))
    R0 = I.P((x0 + x1) / 2, y0 - 0.1, zr)
    for q in (0.2, 0.6, 0.8):
        X, Y = R0[0] + (R1[0] - R0[0]) * q, R0[1] + (R1[1] - R0[1]) * q
        spike(I, X, Y, L=5, pal=RUST + [RUST[3]])
    X, Y = R0[0] + (R1[0] - R0[0]) * 0.25, R0[1] + (R1[1] - R0[1]) * 0.25
    for j in range(22):
        w = int(3 * (1 - j / 22) + 0.5)
        lean = int(j * j / 160)                                                      # agulha entortando
        for i in range(-w, w + 1):
            I.px(X + i + lean, Y - j, ROTW[4] if i < 0 else ROTW[2])
        if j % 6 == 3: I.px(X + lean, Y - j, MOLD[3])
    for j in range(3): I.px(X + 3 + (j > 1), Y - 22 - j, MOSSBONE[3])
    gx, gy = I.P((x0 + x1) / 2, y1, 44)
    plague_rose(I, gx, gy, f, r=6)
    for ty in (0.45, 0.8, 1.12):
        A = I.P(x1 + 0.34, ty, 0); B = I.P(x1 + 0.02, ty, ze - 2); C = I.P(x1 + 0.42, ty, ze - 4)
        for kk in range(60):
            t = kk / 59
            X = (1 - t) ** 2 * A[0] + 2 * (1 - t) * t * C[0] + t * t * B[0]
            Y = (1 - t) ** 2 * A[1] + 2 * (1 - t) * t * C[1] + t * t * B[1]
            w = 1.6 - 0.8 * t
            for i in range(-1, 2):
                if abs(i) > w: continue
                I.px(X + i, Y, MOSSBONE[2] if i < 0 else MOSSBONE[1])
            if kk % 12 == 6: I.px(X, Y, MOLD[2])
        tumor(I, int(A[0]) + 1, int(A[1]) - 9, r=2, f=f, k=int(ty * 10))
    I.outline()
    horned_skull(I, R1[0], R1[1] + 6, gtick(f), pal=MOSSBONE, horn=MOSSBONE)
    TW = ((0.22, 1.18, 0.48, 1.44, 40, 74), (1.52, 1.18, 1.78, 1.44, 40, 60))
    apL = rot_spire(I, *TW[0], f, 0)
    apR = rot_spire(I, *TW[1], f, 3)
    I.outline()
    for (a0, b0, a1, b1, zt, za) in TW:
        A, B = I.P(a0, b1, zt), I.P(a1, b0, zt)
        horn(I, A[0] + 1, A[1], -1, L=7, pal=MOSSBONE)
        horn(I, B[0] - 1, B[1], +1, L=7, pal=MOSSBONE)
    for j in range(4): I.px(apL[0], apL[1] - 1 - j, MOSSBONE[3] if j < 3 else MOSSBONE[2])
    for (dx, dy) in ((-1, 0), (1, 1), (0, -1), (2, 0)):                                 # agulha da direita quebrada
        I.px(apR[0] + dx, apR[1] + dy, ROTW[0])
    X, Y = I.P(0.4, 1.3, 26)
    pus_sac(I, X - 1, Y, f, r=3.2, k=1)
    for (tx, ty) in ((0.65, 1.8), (1.35, 1.8)):
        X, Y = I.P(tx, ty, 0)
        rot_stake(I, X, Y, h=12, f=f, k=int(tx * 10))
    iron_bowl_fire(I, 0.2, 1.95, f, pal=GPAL, bowl='skull', legs=MOSSBONE, seed=2)
    iron_bowl_fire(I, 1.95, 1.3, f, pal=GPAL, bowl='skull', legs=MOSSBONE, seed=6)
    I.outline()
    for t in range(18):
        X, Y = I.P(1.0 + math.sin(t * 0.7) * 0.03, 1.36 + t * 0.033, 0)
        if I.img[int(Y), int(X), 3] == 0: I.px(X, Y, TOX[1] if t % 3 else TOX[0])
    X, Y = I.P(1.0, 1.98, 0)
    bile_pool(I, X, Y, w=4, seed=3)
    flies(I, apL[0], apL[1] + 6, f, n=5, r=7)
    flies(I, *I.P(0.65, 1.8, 14), (f + 3) % FR, n=3, r=3)
    sx_, sy_ = I.P(1.0, 0.95)
    I.shadow(sx_, sy_, 28, 13, 0.4)
    return I


# ----------------------------------------------------------------------------- ferraria
def bile_maw(f):
    """Fachada da forja: crânio de osso com musgo, boca aberta cuspindo fogo verde (a fornalha)."""
    g = gtick(f)
    def fn(u, v, w, h):
        cx = w / 2 - 0.5
        du, dv = (u - cx) / (w / 2), (v - h * 0.5) / (h * 0.52)
        if du * du + dv * dv > 1: return None
        mouth = abs(u - cx) < w * 0.3 and v < h * 0.42
        if mouth:
            if v > h * 0.36 and int(u) % 2 == 0: return MOSSBONE[3]
            if v < 1.2 and int(u) % 2 == 1: return MOSSBONE[2]
            fl = hsh(int(u), int(v) + f * 3)
            return GFIRE[4] if v < h * 0.12 + fl * 2 else GFIRE[3] if fl > 0.4 else GFIRE[2]
        for sx in (-1, 1):
            ex, ey = cx + sx * w * 0.24, h * 0.7
            d = math.hypot((u - ex) / 2.2, (v - ey) / 1.6)
            if d < 1: return g if d < 0.55 else TOX[0]
        lit = u < cx
        c = BONE[2] if lit else BONE[1]
        m = math.sin(u * 0.8) + math.sin(v * 0.9 + u * 0.4)
        if m > 1.3: c = MOLD[2] if lit else MOLD[1]
        if (int(u) * 3 + int(v)) % 11 == 0: c = BONE[0]
        return c
    return fn


def rust_anvil(I, x, y, f):
    for j in range(5):
        for i in range(-4, 5): I.px(x + i, y - j, ROTW[4] if i < 0 else ROTW[3])
    rows = ["..LLLLLLLL..", "HMMMMMMMMMM.", ".HMMMMMMMM..", "....DDDD...."]
    col = {'L': RUST[3], 'M': RUST[2], 'H': RUST[2], 'D': RUST[1]}
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch != '.': I.px(x - 6 + i, y - 9 + j, col[ch])
    hot = [GFIRE[4], GFIRE[3], GFIRE[3], GFIRE[2], GFIRE[1]] if f % 4 < 2 else [GFIRE[3], GFIRE[2], GFIRE[2], GFIRE[1], GFIRE[0]]
    for i, c in enumerate(hot): I.px(x - 3 + i, y - 10, c)
    I.line((x + 4, y + 1), (x + 7, y - 6), MOSSBONE[2])
    for i in range(-1, 3): I.px(x + 6 + i, y - 7, RUST[3] if i < 1 else RUST[2])
    if f % 4 == 1:
        for k in range(3): I.px(x - 2 + k * 2, y - 12 - k % 2, TOX[3])


def ferraria(f):
    """Forja da praga: oficina de pedra com musgo cuja fornalha é um crânio cuspindo fogo verde, chaminé
    soltando fumaça verde, bigorna enferrujada com lâmina verde em brasa, calha de bile, correntes."""
    I = Iso(2, 76)
    x0, y0, x1, y1 = 0.25, 0.55, 1.5, 1.5
    I.box(x0 - 0.05, y0 - 0.05, x1 + 0.05, y1 + 0.05, 0, 4, mossy_stones(True), mossy_stones(False))
    L = (x1 - x0) * 16 * 1.118
    Lr = (y1 - y0) * 16 * 1.118
    I.box(x0, y0, x1, y1, 4, 22, moss_stone(True), moss_stone(False))
    box = (x0, y0, x1, y1, 4, 22)
    I.wall_paint(*box, 'left', L * 0.5 - 9, L * 0.5 + 9, 0, 16, bile_maw(f))
    I.wall_paint(*box, 'right', Lr * 0.5 - 2, Lr * 0.5 + 2, 7, 13, green_slit(f))
    I.wall_paint(*box, 'right', 0, Lr, 0, 16, wall_sores([(3, 4), (Lr - 3, 11)]))
    sag_roof_x(I, x0, y0, x1, y1, 22, 33, sag=2.5, over=0.16, back_fn=moldy_thatch(False),
               gable_fn=lambda x, y: ROTW[1] if x % 2 else ROTW[0])
    cx0, cy0, cx1, cy1 = 1.05, 0.3, 1.5, 0.75
    I.box(cx0, cy0, cx1, cy1, 4, 50, moss_stone(True), moss_stone(False))
    Mx, My = I.P((cx0 + cx1) / 2, (cy0 + cy1) / 2, 54)
    def chim_top(x, y):
        d = ((x + 0.5 - Mx) / 7) ** 2 + ((y + 0.5 - My) / 3.5) ** 2
        return gtick(f) if d < 0.25 else TOX[1] if d < 0.6 else TOX[0] if d < 0.85 else (12, 14, 8)
    I.box(cx0 - 0.06, cy0 - 0.06, cx1 + 0.06, cy1 + 0.06, 50, 54, mossy_stones(True), mossy_stones(False), top=chim_top)
    ridge = sag_roof_x(I, x0, y0, x1, y1, 22, 33, sag=2.5, over=0.16, front_fn=moldy_thatch(True))
    I.outline()
    horn(I, ridge[0][0] + 1, ridge[0][1], -1, L=10, pal=MOSSBONE)
    A, B = I.P(cx0 - 0.06, cy1 + 0.06, 54), I.P(cx1 + 0.06, cy0 - 0.06, 54)
    horn(I, A[0] + 1, A[1], -1, L=8, pal=MOSSBONE)
    horn(I, B[0] - 1, B[1], +1, L=8, pal=MOSSBONE)
    Cx, Cy = I.P((cx0 + cx1) / 2, (cy0 + cy1) / 2, 54)
    mx, my = I.P(x0 + (x1 - x0) * 0.5, y1, 4)
    green_fire(I, mx - 2, my + 1, f, w=3, h=6, seed=4)
    rust_anvil(I, *I.P(0.5, 1.95, 0), f)
    tx_, ty_ = I.P(1.6, 1.85, 0)
    for j in range(4):
        for i in range(-7, 8): I.px(tx_ + i, ty_ - j - i * 0.5, ROTW[3] if j < 3 else ROTW[4])
    for i in range(-6, 7): I.px(tx_ + i, ty_ - 4 - i * 0.5, TOX[3] if (i + f) % 4 == 0 else TOX[2] if (i + f) % 4 < 3 else TOX[1])
    for k, tx in enumerate((0.45, 1.3)):
        X, Y = I.P(tx, y1 + 0.16, 22)
        chain(I, X, Y + 1, Y + 6 + k * 2)
        I.px(X, Y + 7 + k * 2, RUST[3])
    plague_sign(I, 1.98, 1.05, 'anvil', z=13, f=f)
    I.outline()
    green_smoke(I, Cx, Cy - 3, f, n=5, rise=22, drift=6, size=3.0)
    for k in range(4):
        ph = ((f + k * 2) % FR) / FR
        I.px(Cx - 2 + k + int(ph * 4), Cy - 3 - ph * 18, TOX[3] if ph < 0.5 else TOX[2])
    sx_, sy_ = I.P(1.0, 1.0)
    I.shadow(sx_, sy_, 30, 13, 0.4)
    return I


# ----------------------------------------------------------------------------- biblioteca
SICKP = [(110, 116, 84), (150, 152, 112), (186, 184, 140), (212, 208, 168)]                # pele doente


def sick_page(side, i, r, ph, W, f):
    """Página de pele doente: feridas abertas, pústulas, escrita em bile, rosto podre costurado."""
    sp = hsh(i * 7 + (side > 0), r)
    if i < 2: return SICKP[0]
    if side < 0:
        ic, rc = int(W * 0.6), int(ph * 0.5)
        c, rr = (ic + 4) - i, r - (rc - 5)
        if 0 <= rr < len(CH.FACE) and 0 <= c < 9 and CH.FACE[rr][c] != ' ':
            ch = CH.FACE[rr][c]
            if ch == 'c': return SICKP[0]
            if ch == 'x': return (34, 30, 20)
            if ch == 'O': return HOLE
            if ch == 'b': return SICKP[0]
            if ch == 'n': return SICKP[1]
            if ch == 'N': return HOLE
            if ch == 'm': return GORE[0]
            if ch == 'T': return MOSSBONE[3]
            if ch == 't': return PUS[1]                                                    # lágrima de pus
            return SICKP[3] if c < 5 else SICKP[2]
        if 3 <= i < ic - 5 and r % 2 == 0 and 1 < r < ph - 1 and sp > 0.28: return ROTW[1]
    else:
        for (si, sr) in ((W * 0.35, ph * 0.35), (W * 0.7, ph * 0.65)):                    # feridas
            d = abs(i - si) / 1.8 + abs(r - sr) / 1.3
            if d < 0.6: return HOLE
            if d < 1.1: return GORE[2]
            if d < 1.5: return FLESH[1]
        if hsh(i, r + 50) > 0.93: return PUS[2]                                           # pústulas
        if 3 <= i and r % 2 == 0 and 1 < r < ph - 1 and sp > 0.45: return ROTW[1]
    base = SICKP[3] if r < 3 else SICKP[2]
    if sp > 0.88: return MOLD[2]
    return base


def plague_book(I, x, y, f, W=19, H=11):
    """Livro gigante aberto de pele doente: capa mofada com chifres de musgo, larvas e moscas."""
    for side in (-1, 1):
        for i in range(0, W + 2):
            top = y - H - 0.38 * i
            bot = y - 0.12 * i
            ph = int(bot) - int(top)
            X = x + side * i if side > 0 else x - i - 1
            for yy in range(int(top), int(bot) + 3):
                if i == W + 1 or yy > bot:
                    c = ROTW[2] if yy <= bot + 1 else ROTW[1]
                    if hsh(i, yy) > 0.75: c = MOLD[2]
                    if i == W + 1 and yy in (int(top), int(bot), int(bot) + 1): c = MOSSBONE[3]
                elif yy == int(top): c = SICKP[3] if hsh(i, side) > 0.25 else SICKP[0]
                else:
                    c = sick_page(side, i, yy - int(top), ph, W, f)
                I.px(X, yy, c)
    horn(I, x - W - 2, y - H - 0.38 * (W + 1), -1, L=8, pal=MOSSBONE)
    horn(I, x + W + 1, y - H - 0.38 * (W + 1), +1, L=8, pal=MOSSBONE)
    sw = [0, 0, 1, 1, 0, 0, -1, -1][f]
    for j in range(9):
        if j > 6 and hsh(j, 3) > 0.4: continue
        I.px(x - 1 + (sw if j > 5 else 0), y + 1 + j, TEAM[2] if j < 7 else TEAM[1])
        I.px(x + (sw if j > 5 else 0), y + 1 + j, TEAM[1])
    maggots(I, x + 9, int(y - 4 - 0.38 * 9), f, n=4)
    maggots(I, x - 15, int(y - 3 - 0.38 * 15), f, n=3, k=2)
    flies(I, x, y - H - 6, f, n=6, r=12)
    for k, (side, i) in enumerate(((-1, int(W * 0.6)), (1, int(W * 0.35)), (1, int(W * 0.7)))):
        X = x + side * i if side > 0 else x - i - 1
        Y = int(y - 0.12 * i) + 3
        I.px(X, Y - 1, TOX[1] if k else PUS[1])
        drip(I, X, Y, f, k, n=5, pal=[TOX[1], TOX[2], TOX[3]] if k else [PUS[0], PUS[1], PUS[2]])


def biblioteca(f):
    """Biblioteca podre: prédio grande de pedra com musgo, janelas com estantes de livros, parapeito de
    tábuas podres, pináculos com chifres e o livro gigante de pele doente aberto em cima."""
    I = Iso(2, 104)
    x0, y0, x1, y1 = 0.18, 0.25, 1.78, 1.62
    I.box(x0 - 0.06, y0 - 0.06, x1 + 0.06, y1 + 0.06, 0, 4, mossy_stones(True), mossy_stones(False))
    L = (x1 - x0) * 16 * 1.118
    Lr = (y1 - y0) * 16 * 1.118
    zw = 34
    I.box(x0, y0, x1, y1, 4, zw, moss_stone(True), moss_stone(False))
    box = (x0, y0, x1, y1, 4, zw)
    I.wall_paint(*box, 'left', L * 0.5 - 4, L * 0.5 + 4, 0, 17, plague_door(f))
    I.wall_paint(*box, 'left', 1.5, 9.5, 3, 27, CH.shelf_window(f, 0))
    I.wall_paint(*box, 'left', L - 9.5, L - 1.5, 3, 27, CH.shelf_window(f, 3))
    I.wall_paint(*box, 'right', Lr * 0.5 - 8, Lr * 0.5 + 8, 3, 27, CH.shelf_window(f, 6))
    I.wall_paint(*box, 'right', 0, Lr, 0, 30, wall_sores([(3, 8), (Lr - 3, 20)]))
    I.box(x0 - 0.05, y0 - 0.05, x1 + 0.05, y1 + 0.05, zw, zw + 4, rot_planks(True), rot_planks(False),
          top=lambda x, y: ROTW[2])
    I.outline()
    for (qx, qy, sd) in ((x0 - 0.05, y1 + 0.05, -1), (x1 + 0.05, y1 + 0.05, 0), (x1 + 0.05, y0 - 0.05, 1)):
        X, Y = I.P(qx, qy, zw + 4)
        for j in range(11):
            ww = 1 if j < 7 else 0
            for i in range(-ww, ww + 1): I.px(X + i, Y - j, ROTW[4] if i <= 0 else ROTW[2])
        I.px(X, Y - 11, MOSSBONE[3]); I.px(X, Y - 12, MOSSBONE[3])
        if sd: horn(I, X + sd * 2, Y, sd, L=7, pal=MOSSBONE)
    bx, by = I.P((x0 + x1) / 2, (y0 + y1) / 2, zw + 4)
    bx, by = int(bx), int(by) - 3
    for dx in (-9, 9):
        I.line((bx + dx * 0.6, by + 3), (bx + dx, by - 1), MOSSBONE[2] if dx < 0 else MOSSBONE[1])
    plague_book(I, bx, by, f)
    X, Y = I.P(x1 + 0.02, y1 - 0.3, 24)
    veins(I, X, Y, k=4)
    tumor(I, X, Y, r=3, f=f, k=4)
    skin_grimoire(I, *I.P(0.1, 1.92, 0), f, glow=(TOX[2], TOX[3]))
    CH.book_stack(I, *I.P(1.88, 1.8, 0), n=5, seed=5)
    CH.book_stack(I, *I.P(1.0, 1.92, 0), n=3, seed=2)
    rot_barrel(I, *I.P(1.96, 1.42, 0), f, k=3)
    for k, (tx, ty) in enumerate(((0.5, 1.9), (1.45, 1.93), (1.95, 1.15))):
        X, Y = I.P(tx, ty, 0)
        candle(I, X, Y, f, k=k, h=3 + k % 2, wax=((120, 124, 86), (160, 162, 116)), flame=(TOX[2], TOX[3]))
    plague_sign(I, 1.95, 0.42, 'book', z=13, f=f)
    I.outline()
    eave_rot(I, I.P(x0 - 0.05, y1 + 0.05, zw), I.P(x1 + 0.05, y1 + 0.05, zw), f, at=(0.1, 0.9))
    sx_, sy_ = I.P(1.0, 1.0)
    I.shadow(sx_, sy_, 32, 14, 0.4)
    return I


# ----------------------------------------------------------------------------- altar
def altar(f):
    """Altar de Arnylke: baldaquino podre - quatro pilares de pedra com musgo sob um telhado em pirâmide de
    palha mofada; embaixo, o grande caldeirão da praga fervendo um corpo; corpos inchados em volta,
    miasma subindo, moscas, canaletas de bile."""
    I = Iso(2, 96)
    g = gtick(f)
    I.box(0.12, 0.12, 1.88, 1.88, 0, 3, mossy_stones(True), mossy_stones(False), top=lambda x, y: ROTW[2])
    def plat_top(x, y):
        tx, ty = CH.tile_at(I, x, y, 6)
        if (abs(tx - 1.02) < 0.03 and ty > 1.2) or (abs(ty - 1.02) < 0.03 and tx > 1.25): return TOX[1]
        c = ROTW[3] if (int(x / 4) + int(y / 2)) % 2 else ROTW[2]
        if hsh(int(x / 3), int(y / 2)) > 0.8: c = MOLD[1]
        return c
    I.box(0.32, 0.32, 1.68, 1.68, 3, 6, moss_stone(True), moss_stone(False), top=plat_top)
    P0, P1, zp, zb = 0.42, 1.58, 6, 38
    w = 0.07
    def pillar(tx, ty):
        I.box(tx - w, ty - w, tx + w, ty + w, zp, zb, moss_stone(True), moss_stone(False))
    pillar(P0, P0)
    pillar(P1, P0)
    pillar(P0, P1)
    # o grande caldeirão
    cx, cy = 1.0, 1.0
    cylinder(I, cx, cy, 0.36, zp, zp + 11,
             lambda s_, v, nx, x, y: (RUST[3] if nx < -0.3 else RUST[2] if nx < 0.4 else RUST[1]) if hsh(int(s_ * 3), int(v)) < 0.82 else MOLD[2])
    disc(I, cx, cy, 0.36, zp + 11, lambda x, y: RUST[3])
    disc(I, cx, cy, 0.31, zp + 11, lambda x, y: TOX[2] if (x + y + f) % 4 else TOX[3])
    X, Y = I.P(cx, cy, zp + 11)
    stamp(I, X - 3, Y + 1, ["..a.....", "hFnTTTL.", "..a....."], BLOAT)                  # corpo fervendo
    for j in range(6):                                                                   # braço saindo do caldo
        I.px(X + 6 + (j > 3), Y - j, BLOAT['T'] if j < 5 else BLOAT['F'])
    I.px(X + 8, Y - 5, BLOAT['F']); I.px(X + 6, Y - 6, BLOAT['F'])
    for k in range(3):                                                                   # bolhas
        ph = ((f + k * 3) % FR) / FR
        I.px(X - 5 + k * 4, Y - 1 - int(ph * 3), TOX[3])
    Fx, Fy = I.P(cx, cy + 0.36, zp)
    green_fire(I, Fx - 3, Fy + 1, f, w=2, h=4, seed=1)
    green_fire(I, Fx + 3, Fy + 1, (f + 3) % FR, w=2, h=4, seed=5)
    pillar(P1, P1)
    # dossel: viga podre, telhado em pirâmide mofado
    I.box(P0 - w - 0.02, P0 - w - 0.02, P1 + w + 0.02, P1 + w + 0.02, zb, zb + 4, rot_planks(True), rot_planks(False))
    a0, a1 = P0 - w - 0.02, P1 + w + 0.02
    apex = pyramid_roof(I, a0, a0, a1, a1, zb + 4, zb + 24, over=0.1, lit_fn=moldy_thatch(True), shade_fn=moldy_thatch(False))
    X, Y = I.P(1.0, a1 + 0.1, zb + 9)
    for dy in range(-4, 5):                                                              # trapo do time com a Marca
        for dx in range(-3, 4):
            if dy == 4 and hsh(dx, 2) > 0.5: continue
            I.px(X + dx, Y + dy, TEAM[2] if dx < 1 else TEAM[1])
    plague_mark(I, X, Y)
    I.outline()
    for (qx, qy, sd) in ((a0, a1, -1), (a1, a1, 0), (a1, a0, 1)):
        X, Y = I.P(qx, qy, zb + 4)
        if sd: horn(I, X + sd * 2, Y, sd, L=8, pal=MOSSBONE)
        else: tumor(I, X, Y - 2, r=3, f=f, k=3)
    horned_skull(I, apex[0], apex[1] + 3, g, pal=MOSSBONE, horn=MOSSBONE)
    E0, E1 = I.P(a0 - 0.1, a1 + 0.1, zb + 4), I.P(a1 + 0.1, a1 + 0.1, zb + 4)
    eave_rot(I, E0, E1, f, at=(0.25, 0.75))
    E2 = I.P(a1 + 0.1, a0 - 0.1, zb + 4)
    eave_rot(I, E1, E2, f, k0=3, at=(0.5,))
    bloated_corpse(I, *I.P(0.4, 1.85, 3), f, k=1)
    bloated_corpse(I, *I.P(1.85, 0.6, 3), f, flip=True, k=4)
    for k, (tx, ty) in enumerate(((0.8, 1.82), (1.3, 1.82), (1.8, 1.35), (1.82, 0.95))):
        X, Y = I.P(tx, ty, 3)
        candle(I, X, Y, f, k=k, h=3, wax=((120, 124, 86), (160, 162, 116)), flame=(TOX[2], TOX[3]))
    rot_barrel(I, *I.P(0.08, 1.92, 0), f, k=1)
    rot_barrel(I, *I.P(1.92, 0.08, 0), f, k=5)
    I.outline()
    for k, (tx, ty) in enumerate(((1.02, 1.68), (1.68, 1.02))):
        X, Y = I.P(tx, ty, 3)
        I.px(X, Y, TOX[2]); I.px(X, Y + 1, TOX[1])
    X, Y = I.P(1.0, 1.95, 0)
    bile_pool(I, X, Y + 1, w=4, seed=2)
    X, Y = I.P(cx, cy, zp + 12)
    miasma(I, X - 2, Y - 4, f, n=3, rise=14, drift=-6)
    flies(I, X, Y - 4, (f + 2) % FR, n=5, r=8)
    sx_, sy_ = I.P(1.0, 1.0)
    I.shadow(sx_, sy_, 32, 14, 0.4)
    return I


CHEF = {'arquearia': (arquearia, 3), 'estabulo': (estabulo, 3), 'torre': (torre, 1), 'templo': (templo, 2),
        'ferraria': (ferraria, 2), 'biblioteca': (biblioteca, 2), 'altar': (altar, 2)}


ALL = dict(TRIBAL, **CHEF)

if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for k in (sys.argv[2:] or list(ALL)):
        fn, n = ALL[k]
        im = V2.strip(fn, n)
        im.save(f'{out}/bld_arnylke_{k}.png')
        print(k, im.size)
