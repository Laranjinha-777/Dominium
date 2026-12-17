"""Prédios da Horda na Era Chefatura, no mesmo estilo dos da Era Tribal (bld_demonios_horda.py).
Uso: python bld_demonios_horda_chef.py SAIDA [arquearia estabulo ...]  -> SAIDA/bld_demonios_<tipo>.png"""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from bld_demonios_horda import *
from bld_chefatura2 import gable_roof_y
import bld_demonios_horda as HH
import bld_v2 as V2

# desenhos novos das placas (pintados em sangue na pele)
V2.ICONS['flame'] = ["...R...",
                     "..RSR..",
                     ".RSSSR.",
                     ".RSSSR.",
                     "..RSR..",
                     "...W...",
                     "...W..."]
V2.ICONS['paw'] = ["S..S..S",
                   "SS.S.SS",
                   ".S...S.",
                   "..SSS..",
                   ".SSSSS.",
                   ".SSSSS.",
                   "..SSS.."]
V2.ICONS['book'] = ["BB...BB",
                    "BBB.BBB",
                    "BKKWKKB",
                    "BBBWBBB",
                    "BKKWKKB",
                    "BBBWBBB",
                    ".WWWWW."]
HH.SIGNCOL.update({'K': GORE[0]})


def glow_of(f):
    return [EMBER[3], EMBER[2], EMBER[3], EMBER[3], EMBER[2], EMBER[1], EMBER[2], EMBER[3]][f % FR]


def slit_fn(f):
    g = glow_of(f)
    def slit(u, v, w, h):
        if u < 0.8 or u >= w - 0.8 or v < 0.8 or v >= h - 0.8: return BASALT[0]
        return g if v > 2 else EMBER[1]
    return slit


def bone_fence(I, a, b, z=(3, 6), skulls=True, k0=0):
    """Cerca de postes de osso com travessas de costela; crânio em alguns postes."""
    (ax, ay), (bx, by) = a, b
    L = math.hypot(bx - ax, by - ay)
    n = max(2, int(L / 0.32) + 1)
    for zz in z:
        p, q = I.P(ax, ay, zz), I.P(bx, by, zz)
        I.line(p, q, BONE[2]); I.line((p[0], p[1] + 1), (q[0], q[1] + 1), BONE[0])
    for k in range(n):
        t = k / (n - 1)
        X, Y = I.P(ax + (bx - ax) * t, ay + (by - ay) * t, 0)
        for j in range(z[-1] + 3): I.px(X, Y - j, BONE[3] if j % 3 else BONE[1])
        if skulls and (k + k0) % 3 == 0: skull(I, X, Y - z[-1] - 3, 4)
        else: I.px(X, Y - z[-1] - 3, BONE[3])


def flame_javelin(I, x, y, ang, L=11, lit=True, f=0):
    """Dardo com ponta de ferro em brasa (deitado em ângulo ang, graus de tela)."""
    a = math.radians(ang); ux, uy = math.cos(a), math.sin(a)
    for t in range(L): I.px(x + ux * t, y + uy * t, WOOD[4] if t % 2 else WOOD[3])
    tx, ty = x + ux * L, y + uy * L
    I.px(tx, ty, IRONG[4]); I.px(tx + ux, ty + uy, IRONG[3])
    if lit:
        g = glow_of(f)
        I.px(tx - uy, ty + ux, g); I.px(tx + uy, ty - ux, EMBER[2]); I.px(tx, ty - 1, EMBER[3])


def burning_corpse_x(I, x, y, f, seed=0, charred=True):
    """Alvo: corpo pregado num X, queimando."""
    for t in range(-7, 8):
        I.px(x + t * 0.7, y - 9 + t, WOOD[3]); I.px(x - t * 0.7, y - 9 + t, WOOD[2])
    rows = ["a...a", ".aha.", "..F..", ".TTT.", ".TBT.", "..T..", ".L.L.", "L...L"]
    col = {'a': CORPSE[1], 'h': HAIR, 'F': CORPSE[2], 'T': CORPSE[2], 'B': GORE[1], 'L': CORPSE[1]}
    if charred: col.update({'a': (50, 36, 36), 'F': (70, 50, 48), 'T': (64, 44, 44), 'L': (50, 36, 36)})
    stamp(I, x, y - 4, rows, col)
    fire2(I, x, y - 6, f, w=2, h=7, seed=seed)


def javelin_rack(I, tx, ty, f, n=5):
    """Suporte de ossos com dardos de pé, pontas em brasa."""
    x, y = I.P(tx, ty, 0)
    w = n * 3
    for dx in (-w // 2 - 1, w // 2 + 1):
        for j in range(10): I.px(x + dx, y - j + dx * 0.5, BONE[2] if dx < 0 else BONE[1])
    I.line((x - w // 2 - 1, y - 8 - (w // 2 + 1) * 0.5 * -1), (x + w // 2 + 1, y - 8 + (w // 2 + 1) * 0.5), BONE[3])
    for k in range(n):
        dx = -w // 2 + 1 + k * 3
        flame_javelin(I, x + dx, y + dx * 0.5, -88, L=15, f=f + k * 2)


def pitch_pot(I, x, y, f, k=0):
    """Pote de piche fervendo (combustível dos dardos)."""
    for j in range(5):
        wd = 3 if 0 < j < 4 else 2
        for i in range(-wd, wd + 1): I.px(x + i, y - j, RUST[2] if i < 0 else RUST[1])
    for i in range(-2, 3): I.px(x + i, y - 5, (20, 14, 16) if (i + f + k) % 3 else EMBER[1])


# ----------------------------------------------------------------------------- arquearia
def arquearia(f):
    """Campo dos Lançadores de Chamas: galpão com potes de piche, suporte de dardos em brasa,
    braseiro para acendê-los e uma fileira de alvos (corpos pregados em X) pegando fogo."""
    I = Iso(3, 64)
    x0, y0, x1, y1 = 0.3, 0.3, 1.75, 1.3
    I.box(x0, y0, x1, y0 + 0.12, 0, 24, basalt_wall(True, [[(6, 0), (7, 7), (5, 14)]], f), basalt_wall(False, [], f))
    I.box(x0, y0, x0 + 0.12, y1, 0, 24, basalt_wall(True, [], f), basalt_wall(False, [], f))
    for k in range(4):
        X, Y = I.P(x0 + 0.35 + k * 0.3, y0 + 0.35, 0)
        pitch_pot(I, X, Y, f, k)
    for (tx, ty) in ((x1, y1), (x1, y0 + 0.12), (x0 + 0.12, y1), ((x0 + x1) / 2, y1)):
        bone_post(I, tx, ty, 0, 20, lit=tx < 1.2)
    lean_skin_roof(I, x0, y0, x1, y1, 28, 20, over=0.15)
    R0, R1 = I.P(x0 - 0.15, y0 - 0.15, 28), I.P(x1 + 0.15, y0 - 0.15, 28)
    I.outline()
    horn(I, R0[0] + 1, R0[1], -1, L=11)
    horn(I, R1[0] - 1, R1[1], +1, L=11)
    # suporte de dardos e braseiro ao lado do galpão
    javelin_rack(I, 2.3, 0.75, f)
    bx, by = iron_bowl_fire(I, 2.35, 1.45, f, bowl='skull', seed=3)
    # fileira de alvos: corpos em X queimando, dardos cravados
    targets = [(1.05, 2.7), (1.85, 2.7), (2.65, 2.7)]
    for k, (tx, ty) in enumerate(targets):
        X, Y = I.P(tx, ty, 0)
        burning_corpse_x(I, X, Y, f, seed=k * 5)
        flame_javelin(I, X + 6, Y - 6, 205, L=7, lit=False)
        flame_javelin(I, X - 6, Y - 11, 170 - 180, L=6, lit=False) if k == 1 else None
    hx_, hy_ = I.P((x0 + x1) / 2, y1 + 0.15, 20)
    horned_skull(I, hx_, hy_ + 5, glow_of(f))
    skin_banner(I, *I.P(0.15, 1.75, 0), f, h=28, w=7)
    skin_sign(I, 0.3, 2.65, 'flame', z=13, f=f)
    I.outline()
    # dardo em chamas voando do braseiro até o primeiro alvo (cometa com rastro)
    tX, tY = I.P(1.05, 2.7, 10)
    t = f / FR
    def at(tt):
        return bx + (tX - bx) * tt, by + (tY - by) * tt - 14 * 4 * tt * (1 - tt)
    for k in range(6, -1, -1):
        tt = t - k * 0.035
        if tt < 0: continue
        qx, qy = at(tt)
        c = (255, 236, 160) if k == 0 else EMBER[3] if k < 2 else EMBER[2] if k < 4 else EMBER[1]
        I.px(qx, qy, c)
        if k < 2: I.px(qx, qy - 1, EMBER[2]); I.px(qx + 1, qy, EMBER[2])
    for (tx, ty) in targets:                                                    # chão queimado sob os alvos
        X, Y = I.P(tx, ty, 0)
        for i in range(-6, 7):
            for j in range(-2, 3):
                xx, yy = int(X + i), int(Y + 1 + j)
                if (i / 6.5) ** 2 + (j / 2.6) ** 2 < 1 and 0 <= yy < I.H and I.img[yy, xx, 3] == 0 and hsh(i, j + 3) > 0.25:
                    I.px(xx, yy, BASALT[1] if hsh(i, j) > 0.3 else EMBER[0])
    old = V2.SMOKE
    V2.SMOKE = [(110, 80, 80), (82, 58, 62), (58, 40, 48)]
    for k, (tx, ty) in enumerate(targets):
        X, Y = I.P(tx, ty, 0)
        smoke(I, X, Y - 15, (f + k * 3) % FR, n=2, rise=12, drift=4, size=1.8)
    V2.SMOKE = old
    sx_, sy_ = I.P(1.3, 1.1)
    I.shadow(sx_, sy_, 40, 15, 0.4)
    return I


# ----------------------------------------------------------------------------- estabulo
HOUND = [
    ".h...........",
    "hHh..........",
    "HHHH...s.s...",
    "eHHHHsBsBs..t",
    "MMHHHBBBBBBtt",
    "TmM.HBBcBBBt.",
    "....HBBBBcB..",
    "....BB...BB..",
    "....L.L..L.L.",
    "....L.L..L.L.",
    "...LL.L.LL.L.",
]
HOUND_LIE = [
    "..h............",
    ".hh...s.s.s....",
    "HHHH.sBsBsBs...",
    "HeHHBBBBcBBBB..",
    "MMHHBBBBBBBcBt.",
    "bbbbLLBBBBBBBtt",
    "..LL..LLL.LL...",
]


def hound(I, x, y, f, k=0, lying=False, flip=False):
    """Cão infernal: couro vermelho-escuro com rachaduras em brasa, espinhos de osso no dorso, olho aceso."""
    g = glow_of(f + k)
    blink = (f + k * 3) % FR == 5
    wag = (f + k) % 4 < 2
    col = {'h': BONE[2], 'H': CRIM[3], 'e': CRIM[3] if blink else (255, 236, 160), 'B': CRIM[2], 'c': g,
           's': BONE[3], 't': CRIM[2], 'M': CRIM[2], 'm': GORE[0], 'T': BONE[3], 'L': CRIM[1], 'b': BONE[3]}
    rows = HOUND_LIE if lying else HOUND
    if not lying and not wag: rows = [r[:-2] + r[-1] + r[-2] for r in rows]
    stamp(I, x, y, rows, col, flip)
    if not lying:                                                                    # baba de fogo
        ph = ((f + k) % 4) / 4
        sx = x + (6 if flip else -7)
        I.px(sx, y - 3 + ph * 3, EMBER[3] if ph < 0.5 else EMBER[2])


def estabulo(f):
    """Canil dos Cães Infernais: canil de basalto com tocas gradeadas e olhos acesos, cercado de ossos,
    dois cães, cocho de sangue e uma carcaça pendurada no gancho."""
    I = Iso(3, 64)
    x0, y0, x1, y1 = 0.3, 0.3, 2.65, 1.05
    I.box(x0 - 0.05, y0 - 0.05, x1 + 0.05, y1 + 0.05, 0, 4, skull_band(True, (2,)), skull_band(False, (2,)))
    L = (x1 - x0) * 16 * 1.118
    cl = [[(5, 0), (6, 6), (4, 11)], [(L - 6, 2), (L - 5, 9)]]
    I.box(x0, y0, x1, y1, 4, 19, basalt_wall(True, cl, f), basalt_wall(False, [[(4, 2), (5, 9)]], f))
    box = (x0, y0, x1, y1, 4, 19)
    for k, fp in enumerate((0.1, 0.4, 0.7)):                                    # tocas gradeadas com olhos
        def den(u, v, w, h, k=k):
            cx_ = w / 2 - 0.5
            if v > h - 3 and abs(u - cx_) > (w / 2) * math.sqrt(max(0, 1 - ((v - (h - 3)) / 3) ** 2)): return None
            if u < 1 or u >= w - 1 or v < 0.8: return BASALT[0]
            on = (f + k * 3) % FR not in (2, 6)
            if on and int(v) == 5 and int(u) in (int(cx_) - 2, int(cx_) + 1): return (255, 236, 160) if k % 2 else glow_of(f)
            if int(u) in (3, int(w) - 4) and v < h - 2: return IRONG[4]
            return (10, 6, 8)
        I.wall_paint(*box, 'left', L * fp, L * fp + 11, 0, 11, den)
    wall_stamp(I, box, 'right', 3, 2, FLAYED, flayed_col(False))
    I.gable_roof_x(x0, y0, x1, y1, 19, 33, over=0.2, front_fn=skin_roof(True), back_fn=skin_roof(False),
                   gable_fn=lambda x, y: SKIN[1] if x % 3 else SKIN[0])
    ym = (y0 + y1) / 2
    R0, R1 = I.P(x0 - 0.2, ym, 33), I.P(x1 + 0.2, ym, 33)
    rp = lambda q: (R0[0] + (R1[0] - R0[0]) * q, R0[1] + (R1[1] - R0[1]) * q)
    for q in (0.2, 0.4, 0.6, 0.8):
        x, y = rp(q); spike(I, x, y - 1, L=4)
    I.outline()
    horn(I, R0[0] + 1, R0[1], -1, L=12)
    horn(I, R1[0] - 1, R1[1], +1, L=12)
    # gancho de carne com carcaça (atrás, à direita)
    gx, gy = I.P(2.9, 0.65, 0)
    for j in range(26): I.px(gx, gy - j, WOOD[3] if j % 4 else WOOD[2])
    for i in range(7): I.px(gx - i, gy - 26, WOOD[3])
    hanging_body(I, gx - 6, gy - 25, f, k=1, chain_len=2)
    # cocho de sangue, cães, cerca baixa de ossos só na frente e dos lados
    bone_fence(I, (2.8, 1.35), (2.8, 2.8), z=(2, 5), skulls=False)
    cx, cy = I.P(2.3, 1.5, 0)
    for j in range(3):
        for i in range(-6, 7): I.px(cx + i, cy - j + i * 0.5, BASALT[3] if j < 2 else BASALT[4])
    for i in range(-5, 6): I.px(cx + i, cy - 3 + i * 0.5, GORE[2] if (i + f) % 5 else GORE[3])
    hound(I, *I.P(1.05, 1.85, 0), f, k=0)
    hound(I, *I.P(1.95, 2.2, 0), f, k=3, lying=True, flip=True)
    bone_fence(I, (0.3, 1.35), (0.3, 2.8), z=(2, 5), skulls=False)
    bone_fence(I, (0.3, 2.8), (2.8, 2.8), z=(2, 5), k0=1)
    skin_sign(I, 0.12, 2.98, 'paw', z=13, f=f)
    I.outline()
    for (tx, ty, s) in ((1.55, 2.45, 1), (2.45, 2.5, 4), (0.75, 2.35, 7)):
        bone_pile(I, *I.P(tx, ty, 0), n=3, seed=s)
    X, Y = I.P(2.9, 0.65, 0)
    blood_pool(I, X - 6, Y + 2, w=3, seed=5)
    sx_, sy_ = I.P(1.5, 0.9)
    I.shadow(sx_, sy_, 42, 13, 0.4)
    return I


# ----------------------------------------------------------------------------- torre
def rim_glow(fn, h, f):
    """Parede com a fiada de cima virando uma linha de brasa (separa os degraus/segmentos)."""
    g = glow_of(f)
    def w(u, v, x, y):
        if v > h - 1.3: return g if int(u) % 3 else EMBER[1]
        return fn(u, v, x, y)
    return w


def torre(f):
    """Torre de vigia: espigão de basalto afunilado em três partes com costuras em brasa, coroa de espetos
    com fogo e chifres, crânio de demônio vigiando na quina, corpo e cabeça pendurados em correntes."""
    I = Iso(1, 100)
    segs = [(0.1, 0.9, 0, 5), (0.18, 0.82, 5, 30), (0.27, 0.73, 30, 50)]
    for k, (a, b, z0, z1) in enumerate(segs):
        Ls = (b - a) * 16 * 1.118
        h = z1 - z0
        if k == 0:
            lf, rf = skull_band(True, (2,)), skull_band(False, (2,))
        else:
            lf = rim_glow(basalt_wall(True, [[(2, 0), (3, h * 0.4), (1.5, h * 0.8)]], f), h, f)
            rf = rim_glow(basalt_wall(False, [[(Ls - 3, 2), (Ls - 4, h * 0.6)]], f), h, f)
        I.box(a, a, b, b, z0, z1, lf, rf, top=lambda x, y: BASALT[2])
    a, b, z0, z1 = segs[1]
    Ls = (b - a) * 16 * 1.118
    box1 = (a, a, b, b, z0, z1)
    I.wall_paint(*box1, 'left', Ls * 0.5 - 3, Ls * 0.5 + 3, 0, 9, maw_door(f))
    def banner(u, v, w, h):
        if v < 2 and int(u) % 2 == 0: return None
        if u < 0.8 or u >= w - 0.8: return TEAM[1]
        if abs(u - w / 2 + 0.5) < 1 and 6 < v < 12: return glow_of(f) if 8 < v < 10 else EMBER[1]
        return TEAM[2] if u < w / 2 else TEAM[1]
    I.wall_paint(*box1, 'right', Ls * 0.5 - 3.5, Ls * 0.5 + 3.5, 6, 22, banner)
    a, b, z0, z1 = segs[2]
    Ls = (b - a) * 16 * 1.118
    box2 = (a, a, b, b, z0, z1)
    I.wall_paint(*box2, 'right', Ls * 0.5 - 1.5, Ls * 0.5 + 1.5, 6, 13, slit_fn(f + 3))
    # coroa de espetos
    zc = 50
    I.box(0.12, 0.12, 0.88, 0.88, zc, zc + 5, skull_band(True, (1,)), skull_band(False, (1,)), top=lambda x, y: BASALT[1])
    for (qx, qy) in ((0.12, 0.88), (0.88, 0.88), (0.88, 0.12), (0.5, 0.88), (0.88, 0.5)):
        X, Y = I.P(qx, qy, zc + 5)
        spike(I, X, Y, L=5)
    I.outline()
    A, B = I.P(0.24, 0.88, zc + 5), I.P(0.88, 0.24, zc + 5)
    horn(I, A[0], A[1] + 1, -1, L=11)
    horn(I, B[0], B[1] + 1, +1, L=11)
    Fx, Fy = I.P(0.5, 0.5, zc + 5)
    fire2(I, Fx, Fy, f, w=4, h=13, seed=2)
    # crânio de demônio vigiando, pregado na face da frente
    X, Y = I.P(0.5, 0.73, 33)
    horned_skull(I, X, Y, (255, 236, 160) if f % 4 else glow_of(f))
    # cabeças penduradas da coroa
    X, Y = I.P(0.22, 0.88, zc)
    hanging_head(I, X, Y + 1, f, k=1, chain_len=6)
    X, Y = I.P(0.88, 0.22, zc)
    hanging_head(I, X, Y + 1, f, k=2, chain_len=4)
    I.outline()
    X, Y = I.P(0.22, 0.88, zc)
    falling_drop(I, X, Y + 14, I.P(0.1, 1.0, 0)[1], f, 3)
    old = V2.SMOKE
    V2.SMOKE = [(110, 80, 80), (82, 58, 62), (58, 40, 48)]
    smoke(I, Fx, Fy - 13, f, n=3, rise=14, drift=4, size=2.0)
    V2.SMOKE = old
    X, Y = I.P(0.2, 1.0, 0)
    blood_pool(I, X, Y - 1, w=2, seed=4)
    sx_, sy_ = I.P(0.55, 0.55)
    I.shadow(sx_, sy_, 15, 7, 0.4)
    return I


# ----------------------------------------------------------------------------- templo
def rift(I, x, y, f, h=22, w=4):
    """O Véu Rasgado aberto: fenda vertical irregular, por dentro o vazio (preto-violeta com estrelas),
    a borda queimando na cor do time; faíscas saindo."""
    pulse = [0, 1, 1, 0, 0, -1, 0, 1][f % FR]
    for j in range(h):
        t = j / (h - 1)
        half = w * math.sin(math.pi * t) ** 0.8 + (0.6 if j % 5 == 2 else 0) - (0.5 if j % 7 == 4 else 0) + pulse * 0.3
        off = int(round(math.sin(t * 7.0) * 1.2))
        hw = int(round(half))
        for i in range(-hw - 1, hw + 2):
            X, Y = x + i + off, y - j
            if abs(i) == hw + 1: c = TEAM[1] if i < 0 else TEAM[0]
            elif abs(i) == hw: c = TEAM[3] if (j + f) % 3 else TEAM[2]
            else:
                c = (16, 4, 24) if (i + j) % 2 else (30, 8, 44)
                if hsh(i, j + f // 2) > 0.93: c = (230, 200, 255)                       # estrelas do vazio
            I.px(X, Y, c)
    for k in range(4):                                                                   # faíscas
        ph = ((f + k * 2) % FR) / FR
        sx = x + (k - 1.5) * 3 * ph * 2
        I.px(sx, y - h * (0.3 + 0.2 * k) - ph * 6, TEAM[3] if ph < 0.5 else TEAM[2])


def obelisk(I, tx, ty, z0, H, f, k=0):
    """Pilar de basalto fino com runas em brasa e chifres no topo."""
    I.box(tx - 0.07, ty - 0.07, tx + 0.07, ty + 0.07, z0, z0 + H,
          lambda u, v, x, y: (glow_of(f + k) if (int(v) % 5 == 2 and 0.8 < u < 2.5) else BASALT[4] if u < 2 else BASALT[3]),
          lambda u, v, x, y: BASALT[2] if int(v) % 5 else BASALT[1])
    X, Y = I.P(tx + 0.07, ty + 0.07, z0 + H)
    horn(I, X - 2, Y, -1, L=6); horn(I, X + 1, Y, +1, L=6)


def horn_arch(I, x, y, f, half=11, H=34):
    """Portal: dois chifres gigantes saindo do chão e se curvando até quase se tocar no alto."""
    for side in (-1, 1):
        N = H * 3
        for k in range(N):
            t = k / (N - 1)
            cx = x + side * (half * (1 - t ** 2.2) + 1.5)
            cy = y - H * t
            w = 2.8 * (1 - t) + 0.6
            for i in range(-3, 4):
                if abs(i) > w: continue
                c = BONE[2] if i < 0 else BONE[1]
                if t > 0.8: c = BONE[3] if i <= 0 else BONE[2]
                if int(t * 14) % 3 == 0 and t < 0.8: c = BONE[0] if i > 0 else BONE[1]          # anéis
                I.px(cx + i, cy, c)


def tile_at(I, x, y, z):
    """Pixel de tela -> coordenada de chão (tx, ty) no plano de altura z."""
    d1 = (x + 0.5 - I.ox) / 16; d2 = (y + 0.5 - I.oy + z) / 8
    return (d1 + d2) / 2, (d2 - d1) / 2


def basalt_tex(x, y):
    row = int(y) // 3
    if int(y) % 3 == 0: return BASALT[1]
    return BASALT[3] if hsh(int((x + row * 3) / 5), row) > 0.4 else BASALT[2]


def gothic_door(f):
    """Porta em arco ogival com moldura de osso e presas, brasa lá dentro."""
    g = glow_of(f)
    def fn(u, v, w, h):
        cx = w / 2 - 0.5
        k = h * 0.55
        hw = w / 2 if v < k else (w / 2) * max(0.0, (h - v) / (h - k)) ** 0.7
        if abs(u - cx) > hw: return None
        if abs(u - cx) > hw - 1.2: return BONE[2] if u < cx else BONE[1]
        if k - 2 < v < k and int(u) % 2 == 0: return BONE[3]                          # presas
        if v < 2.5: return g if int(u) % 2 else EMBER[1]
        return (10, 6, 8)
    return fn


def veil_window(I, x, y, f, r=6):
    """Rosácea: anel de osso, vitral na cor do time e o Véu Rasgado em brasa no centro."""
    g = glow_of(f)
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            d = math.hypot(dx, dy)
            if d > r + 0.4: continue
            ang = math.atan2(dy, dx)
            if d > r - 1.1: c = BONE[2] if dx < 0 else BONE[1]
            else:
                c = TEAM[2] if int((ang + math.pi) * 6 / math.pi + f * 0.5) % 2 else TEAM[1]
                q = (ang + math.pi) * 8 / (2 * math.pi)
                if d > 1.6 and abs(q - round(q)) < 0.14: c = BONE[1]                     # raios de osso
            I.px(x + dx, y + dy, c)
    for j in range(-r + 2, r - 1):
        I.px(x, y + j, g if abs(j) < r - 3 else EMBER[1])
        if abs(j) < 2: I.px(x - 1, y + j, EMBER[2]); I.px(x + 1, y + j, EMBER[2])


def spire_tower(I, a0, b0, a1, b1, zt, za, f, k=0):
    """Torre fina de basalto com costura em brasa, janela em fenda, estandarte do time e agulha pontuda."""
    Lw = (a1 - a0) * 16 * 1.118
    box = (a0, b0, a1, b1, 0, zt)
    I.box(*box, rim_glow(basalt_wall(True, [[(1.5, 3), (2.2, zt * 0.45)]], f), zt, f),
          rim_glow(basalt_wall(False, [], f), zt, f))
    def banner(u, v, w, h):
        if v < 2 and int(u) % 2 == 0: return None
        if u < 0.6 or u >= w - 0.6: return TEAM[1]
        if abs(v - h * 0.6) < 1: return glow_of(f + k)
        return TEAM[2]
    I.wall_paint(*box, 'left', Lw * 0.5 - 2, Lw * 0.5 + 2, 8, 22, banner)
    I.wall_paint(*box, 'right', Lw * 0.5 - 1, Lw * 0.5 + 1, zt - 10, zt - 4, slit_fn(f + k))
    def lit(x, y, uv):
        u, v = uv
        if abs(u - Lw * 0.5) < 0.7: return BONE[2]                                      # aresta de osso
        return BASALT[4] if int(v * 12) % 2 else BASALT[3]
    def shade(x, y, uv):
        u, v = uv
        return BASALT[2] if int(v * 12) % 2 else BASALT[1]
    apex = pyramid_roof(I, a0, b0, a1, b1, zt, za, over=0.05, lit_fn=lit, shade_fn=shade)
    return apex


def templo(f):
    """Catedral do Véu: nave de basalto com telhado de pele bem íngreme, rosácea com o Véu Rasgado,
    porta ogival com presas, duas agulhas na fachada e contrafortes de costelas gigantes."""
    I = Iso(2, 112)
    x0, y0, x1, y1 = 0.4, 0.3, 1.6, 1.3
    I.box(x0 - 0.08, y0 - 0.08, x1 + 0.08, y1 + 0.08, 0, 4, skull_band(True, (2,)), skull_band(False, (2,)))
    L = (x1 - x0) * 16 * 1.118
    Lr = (y1 - y0) * 16 * 1.118
    ze, zr = 30, 62
    I.box(x0, y0, x1, y1, 4, ze, basalt_wall(True, [[(3, 0), (4, 9), (2.5, 18)]], f),
          basalt_wall(False, [[(Lr * 0.3, 2), (Lr * 0.3 + 1, 12)], [(Lr * 0.75, 4), (Lr * 0.75 - 1, 16)]], f))
    box = (x0, y0, x1, y1, 4, ze)
    for fp in (0.18, 0.5, 0.82):                                                       # janelas ogivais na lateral
        I.wall_paint(*box, 'right', Lr * fp - 1.5, Lr * fp + 1.5, 9, 20, gothic_door(f + int(fp * 10)))
    I.wall_paint(*box, 'left', L * 0.5 - 4, L * 0.5 + 4, 0, 15, gothic_door(f))
    def slate(lit):
        def fn(x, y, uv):
            u, v = uv
            if int(u) % 9 == 0: return BONE[2] if lit else BONE[1]                          # costelas de osso
            if int(v * 16) % 3 == 0: return (glow_of(f) if lit and int(u) % 9 == 4 else BASALT[1])
            return BASALT[4 if lit else 2] if hsh(int(u / 3), int(v * 16)) > 0.35 else BASALT[3 if lit else 1]
        return fn
    R1 = gable_roof_y(I, x0, y0, x1, y1, ze, zr, over=0.1, lit_fn=slate(True), shade_fn=slate(False),
                      gable_fn=basalt_tex)
    R0 = I.P((x0 + x1) / 2, y0 - 0.1, zr)
    for q in (0.2, 0.4, 0.6, 0.8):
        X, Y = R0[0] + (R1[0] - R0[0]) * q, R0[1] + (R1[1] - R0[1]) * q
        spike(I, X, Y, L=5)
    # agulha central saindo da cumeeira, atrás
    X, Y = R0[0] + (R1[0] - R0[0]) * 0.25, R0[1] + (R1[1] - R0[1]) * 0.25
    for j in range(22):
        w = int(3 * (1 - j / 22) + 0.5)
        for i in range(-w, w + 1):
            I.px(X + i, Y - j, BASALT[4] if i < 0 else BASALT[2])
        if j % 6 == 3: I.px(X, Y - j, glow_of(f))
    for j in range(4): I.px(X, Y - 22 - j, BONE[3])
    gx, gy = I.P((x0 + x1) / 2, y1, 44)
    veil_window(I, gx, gy, f, r=6)
    # contrafortes: costelas gigantes saindo do chão e encostando no alto da parede da direita
    for ty in (0.45, 0.8, 1.12):
        A = I.P(x1 + 0.34, ty, 0); B = I.P(x1 + 0.02, ty, ze - 2); C = I.P(x1 + 0.42, ty, ze - 4)
        for kk in range(60):
            t = kk / 59
            X = (1 - t) ** 2 * A[0] + 2 * (1 - t) * t * C[0] + t * t * B[0]
            Y = (1 - t) ** 2 * A[1] + 2 * (1 - t) * t * C[1] + t * t * B[1]
            w = 1.6 - 0.8 * t
            for i in range(-1, 2):
                if abs(i) > w: continue
                I.px(X + i, Y, BONE[2] if i < 0 else BONE[1])
            if kk % 12 == 6: I.px(X, Y, BONE[0])
        skull(I, A[0], A[1], 4, lit=False)
    I.outline()
    horned_skull(I, R1[0], R1[1] + 6, glow_of(f))
    # agulhas da fachada
    TW = ((0.22, 1.18, 0.48, 1.44, 40, 74), (1.52, 1.18, 1.78, 1.44, 40, 74))
    apL = spire_tower(I, *TW[0], f, 0)
    apR = spire_tower(I, *TW[1], f, 3)
    I.outline()
    for (a0, b0, a1, b1, zt, za) in TW:
        A, B = I.P(a0, b1, zt), I.P(a1, b0, zt)
        horn(I, A[0] + 1, A[1], -1, L=7)
        horn(I, B[0] - 1, B[1], +1, L=7)
    for ap in (apL, apR):
        for j in range(4): I.px(ap[0], ap[1] - 1 - j, BONE[3] if j < 3 else BONE[2])
    # caminho de sangue saindo da porta, cabeças em espetos, braseiros
    for (tx, ty) in ((0.65, 1.8), (1.35, 1.8)):
        X, Y = I.P(tx, ty, 0)
        head_on_spike(I, X, Y, L=13, f=f, k=int(tx * 10))
    iron_bowl_fire(I, 0.2, 1.95, f, bowl='skull', seed=2)
    iron_bowl_fire(I, 1.95, 1.3, f, bowl='skull', seed=6)
    I.outline()
    for t in range(18):
        X, Y = I.P(1.0 + math.sin(t * 0.7) * 0.03, 1.36 + t * 0.033, 0)
        if I.img[int(Y), int(X), 3] == 0: I.px(X, Y, GORE[2] if t % 3 else GORE[1])
    X, Y = I.P(1.0, 1.98, 0)
    blood_pool(I, X, Y, w=4, seed=3)
    sx_, sy_ = I.P(1.0, 0.95)
    I.shadow(sx_, sy_, 28, 13, 0.4)
    return I


# ----------------------------------------------------------------------------- ferraria
def fire_maw(f):
    """Fachada da forja: crânio de demônio com a boca aberta cuspindo fogo (a fornalha)."""
    g = glow_of(f)
    def fn(u, v, w, h):
        cx = w / 2 - 0.5
        du, dv = (u - cx) / (w / 2), (v - h * 0.5) / (h * 0.52)
        if du * du + dv * dv > 1: return None
        mouth = abs(u - cx) < w * 0.3 and v < h * 0.42
        if mouth:
            if v > h * 0.36 and int(u) % 2 == 0: return BONE[3]                       # presas de cima
            if v < 1.2 and int(u) % 2 == 1: return BONE[2]                            # presas de baixo
            fl = hsh(int(u), int(v) + f * 3)
            return (255, 236, 160) if v < h * 0.12 + fl * 2 else EMBER[3] if fl > 0.4 else EMBER[2]
        for sx in (-1, 1):
            ex, ey = cx + sx * w * 0.24, h * 0.7
            d = math.hypot((u - ex) / 2.2, (v - ey) / 1.6)
            if d < 1: return g if d < 0.55 else EMBER[1]
        lit = u < cx
        c = BONE[2] if lit else BONE[1]
        if (int(u) * 3 + int(v)) % 11 == 0: c = BONE[0]
        return c
    return fn


def hell_anvil(I, x, y, f):
    """Bigorna de ferro negro num bloco de basalto, com uma lâmina em brasa e martelo de osso."""
    for j in range(5):
        for i in range(-4, 5): I.px(x + i, y - j, BASALT[4] if i < 0 else BASALT[3])
    rows = ["..LLLLLLLL..", "HMMMMMMMMMM.", ".HMMMMMMMM..", "....DDDD...."]
    col = {'L': IRONG[4], 'M': IRONG[3], 'H': IRONG[3], 'D': IRONG[2]}
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch != '.': I.px(x - 6 + i, y - 9 + j, col[ch])
    hot = [(255, 236, 160), EMBER[3], EMBER[3], EMBER[2], EMBER[1]] if f % 4 < 2 else [EMBER[3], EMBER[2], EMBER[2], EMBER[1], EMBER[0]]
    for i, c in enumerate(hot): I.px(x - 3 + i, y - 10, c)
    I.line((x + 4, y + 1), (x + 7, y - 6), BONE[2])                                # martelo de osso
    for i in range(-1, 3): I.px(x + 6 + i, y - 7, IRONG[4] if i < 1 else IRONG[3])
    if f % 4 == 1:                                                                  # faíscas
        for k in range(3): I.px(x - 2 + k * 2, y - 12 - k % 2, EMBER[3])


def ferraria(f):
    """Forja infernal: oficina de basalto cuja fornalha é um crânio cuspindo fogo, chaminé de basalto
    com chifres soltando fumaça e brasas, bigorna com lâmina em brasa, calha de lava e correntes."""
    I = Iso(2, 76)
    x0, y0, x1, y1 = 0.25, 0.55, 1.5, 1.5
    I.box(x0 - 0.05, y0 - 0.05, x1 + 0.05, y1 + 0.05, 0, 4, skull_band(True, (2,)), skull_band(False, (2,)))
    L = (x1 - x0) * 16 * 1.118
    Lr = (y1 - y0) * 16 * 1.118
    I.box(x0, y0, x1, y1, 4, 22, basalt_wall(True, [[(3, 0), (4, 6), (2, 12)]], f), basalt_wall(False, [[(Lr - 4, 2), (Lr - 3, 9)]], f))
    box = (x0, y0, x1, y1, 4, 22)
    I.wall_paint(*box, 'left', L * 0.5 - 9, L * 0.5 + 9, 0, 16, fire_maw(f))
    I.wall_paint(*box, 'right', Lr * 0.5 - 2, Lr * 0.5 + 2, 7, 13, slit_fn(f))
    wall_stamp(I, box, 'right', 2, 2, FLAYED, flayed_col(False))
    I.gable_roof_x(x0, y0, x1, y1, 22, 33, over=0.16, back_fn=skin_roof(False),
                   gable_fn=lambda x, y: SKIN[1] if x % 3 else SKIN[0])
    cx0, cy0, cx1, cy1 = 1.05, 0.3, 1.5, 0.75
    CL = (cx1 - cx0) * 16 * 1.118
    I.box(cx0, cy0, cx1, cy1, 4, 50, basalt_wall(True, [[(2, 10), (3, 22), (1.5, 34)]], f),
          basalt_wall(False, [[(CL - 2, 14), (CL - 3, 30)]], f))
    Mx, My = I.P((cx0 + cx1) / 2, (cy0 + cy1) / 2, 54)
    def chim_top(x, y):
        d = ((x + 0.5 - Mx) / 7) ** 2 + ((y + 0.5 - My) / 3.5) ** 2
        return glow_of(f) if d < 0.25 else EMBER[1] if d < 0.6 else EMBER[0] if d < 0.85 else (10, 6, 8)
    I.box(cx0 - 0.06, cy0 - 0.06, cx1 + 0.06, cy1 + 0.06, 50, 54, skull_band(True, (1,)), skull_band(False, (1,)),
          top=chim_top)
    I.gable_roof_x(x0, y0, x1, y1, 22, 33, over=0.16, front_fn=skin_roof(True))
    ym = (y0 + y1) / 2
    R0 = I.P(x0 - 0.16, ym, 33)
    I.outline()
    horn(I, R0[0] + 1, R0[1], -1, L=10)
    A, B = I.P(cx0 - 0.06, cy1 + 0.06, 54), I.P(cx1 + 0.06, cy0 - 0.06, 54)
    horn(I, A[0] + 1, A[1], -1, L=8)
    horn(I, B[0] - 1, B[1], +1, L=8)
    Cx, Cy = I.P((cx0 + cx1) / 2, (cy0 + cy1) / 2, 54)
    # fogo saindo da boca da fornalha
    mx, my = I.P(x0 + (x1 - x0) * 0.5, y1, 4)
    fire2(I, mx - 2, my + 1, f, w=3, h=6, seed=4)
    # bigorna à esquerda, calha de lava na frente, correntes no beiral
    hell_anvil(I, *I.P(0.5, 1.95, 0), f)
    tx_, ty_ = I.P(1.6, 1.85, 0)
    for j in range(4):
        for i in range(-7, 8): I.px(tx_ + i, ty_ - j - i * 0.5, BASALT[3] if j < 3 else BASALT[4])
    for i in range(-6, 7): I.px(tx_ + i, ty_ - 4 - i * 0.5, EMBER[3] if (i + f) % 4 == 0 else EMBER[2] if (i + f) % 4 < 3 else EMBER[1])
    for k, tx in enumerate((0.45, 1.3)):
        X, Y = I.P(tx, y1 + 0.16, 22)
        chain(I, X, Y + 1, Y + 6 + k * 2)
        I.px(X, Y + 7 + k * 2, IRONG[4])
    skin_sign(I, 1.98, 1.05, 'anvil', z=13, f=f)
    I.outline()
    old = V2.SMOKE
    V2.SMOKE = [(96, 70, 72), (70, 50, 56), (48, 34, 42)]
    smoke(I, Cx, Cy - 3, f, n=5, rise=22, drift=6, size=3.0)
    V2.SMOKE = old
    for k in range(4):
        ph = ((f + k * 2) % FR) / FR
        I.px(Cx - 2 + k + int(ph * 4), Cy - 3 - ph * 18, EMBER[3] if ph < 0.5 else EMBER[2])
    sx_, sy_ = I.P(1.0, 1.0)
    I.shadow(sx_, sy_, 30, 13, 0.4)
    return I


# ----------------------------------------------------------------------------- biblioteca
def shelves(f, k=0):
    """Janela arqueada mostrando estantes de livros encadernados em pele, com runas acesas."""
    def fn(u, v, w, h):
        cx_ = w / 2 - 0.5
        if v > h - 3 and abs(u - cx_) > (w / 2) * math.sqrt(max(0, 1 - ((v - (h - 3)) / 3) ** 2)): return None
        if u < 1 or u >= w - 1 or v < 1: return BASALT[0]
        if int(v) % 4 == 0: return WOOD[2]                                             # prateleira
        spine = hsh(int(u), int(v) // 4 + k)
        c = SKIN[2] if spine > 0.66 else SKIN[1] if spine > 0.33 else GORE[1]
        if spine > 0.9: c = BONE[2]
        if int(v) % 4 == 2 and hsh(int(u), int(v) + (f // 2)) > 0.86: c = glow_of(f + k)  # runa acesa
        return c
    return fn


def skin_rack(I, x, y, f):
    """Armação de osso com uma pele esticada secando (vira pergaminho)."""
    for dx in (-6, 6):
        for j in range(16): I.px(x + dx, y - j, BONE[2] if dx < 0 else BONE[1])
    for i in range(-6, 7): I.px(x + i, y - 16, BONE[3]); I.px(x + i, y - 2, BONE[1])
    stamp(I, x, y - 3, FLAYED, flayed_col(True))
    for i in range(-5, 6, 3):
        I.px(x + i, y - 15, IRONG[3])


def book_stack(I, x, y, n=4, seed=0):
    """Pilha de livros encadernados em pele/couro, com as páginas aparecendo de lado."""
    covers = [SKIN[2], GORE[1], CRIM[2], BONE[1], SKIN[1]]
    for k in range(n):
        w = 6 + int(hsh(k, seed) * 3)
        off = int((hsh(k, seed + 1) - 0.5) * 3)
        c = covers[int(hsh(k, seed + 2) * len(covers)) % len(covers)]
        for i in range(w):
            I.px(x - w // 2 + i + off, y - k * 2, c)
            I.px(x - w // 2 + i + off, y - k * 2 - 1, (226, 214, 186) if 0 < i < w - 1 else c)
        I.px(x - w // 2 + off, y - k * 2 - 1, c)


def eye_window(I, x, y, f, k=0, w=8, h=6):
    """Órbita do crânio servindo de janela: buraco escuro e, no fundo, estantes de livros com luz de vela."""
    lt = [EMBER[2], EMBER[3], EMBER[2], EMBER[1]][(f + k) % 4]
    for j in range(h):
        for i in range(w):
            ex, ey = (i - (w - 1) / 2) / (w / 2), (j - (h - 1) / 2) / (h / 2)
            d = ex * ex + ey * ey + (0.25 * ex if j < h / 2 else 0) * (1 if k == 0 else -1)
            if d > 1.05: continue
            if d > 0.42 or j < h * 0.3: c = (14, 8, 10)
            elif j % 3 == 2: c = WOOD[2]                                                    # prateleira
            else:
                sp = hsh(i, j // 3 + k)
                c = SKIN[2] if sp > 0.6 else GORE[1] if sp > 0.3 else BONE[2]
                if j % 3 == 1 and i == int(w / 2) + (k % 2) - 1: c = lt                    # vela
            I.px(x - w // 2 + i, y - h // 2 + j, c)


def skull_wall(lit, u_off=0):
    """Parede de crânios empilhados (catacumba): cada crânio 5x4 bem nítido, juntas escuras entre eles,
    fileiras desencontradas."""
    hi, mid, lo = (BONE[3], BONE[2], BONE[1]) if lit else (BONE[2], BONE[1], BONE[0])
    GLYPH = [".BBB.", "BdBdB", "BBnBB", ".tTt."]
    def fn(u, v, x, y):
        row = int(v) // 5
        uu = int(u + u_off + (3 if row % 2 else 0))
        cu, cv = uu % 6, 4 - int(v) % 5                                                   # cv 0 = topo da célula
        if cu == 5 or cv == 4: return BASALT[0]
        ch = GLYPH[cv][cu]
        if ch == '.': return BASALT[0]
        if ch in 'dn': return HOLE
        if ch == 't': return lo
        if ch == 'T': return mid
        return hi if cu < 3 else mid
    return fn


def niche(f, k=0, kind='scrolls'):
    """Nicho em arco com moldura escura: em cima livros de pele (lombadas coloridas), embaixo um
    escaninho de pergaminhos enrolados (pontas redondas), vela acesa na prateleira."""
    lt = [EMBER[3], EMBER[2], EMBER[3], EMBER[1]][(f + k) % 4]
    def fn(u, v, w, h):
        cx_ = w / 2 - 0.5
        if v > h - 3 and abs(u - cx_) > (w / 2) * math.sqrt(max(0, 1 - ((v - (h - 3)) / 3) ** 2)): return None
        if u < 1 or u >= w - 1 or v < 1 or v >= h - 0.6: return BASALT[0]
        mid = int(h * 0.5)
        if int(v) == mid: return WOOD[2]                                                   # prateleira
        if v > mid:
            if int(u) == int(cx_) + 2 and int(v) == mid + 1: return lt                     # vela
            if int(u) == int(cx_) + 2 and int(v) == mid + 2: return EMBER[3]
            sp = hsh(int(u), k)
            if int(v) > h - 4: return (20, 12, 14)
            return SKIN[2] if sp > 0.6 else GORE[1] if sp > 0.3 else BONE[2]                # lombadas
        if int(u) % 2 == 1 and int(v) % 2 == 1: return (226, 214, 186)                     # pontas dos rolos
        return (40, 26, 26)
    return fn


def femur_door(f):
    """Porta em arco com moldura de fêmures e um crânio no fecho; luz de vela lá dentro."""
    g = glow_of(f)
    def fn(u, v, w, h):
        cx_ = w / 2 - 0.5
        if v > h - 4 and abs(u - cx_) > (w / 2) * math.sqrt(max(0, 1 - ((v - (h - 4)) / 4) ** 2)): return None
        r = abs(u - cx_)
        if v > h - 4: edge = (w / 2) * math.sqrt(max(0, 1 - ((v - (h - 4)) / 4) ** 2)) - r < 1.3
        else: edge = r > w / 2 - 1.3
        if edge: return BONE[3] if u < cx_ else BONE[2]
        if v > h - 3 and r < 1.5: return BONE[3]                                           # crânio do fecho
        if v < 2: return g if int(u) % 2 else EMBER[1]
        return (14, 8, 10)
    return fn


def scroll_pile(I, x, y, n=5, seed=0):
    for k in range(n):
        dx = int((hsh(k, seed) - 0.5) * 8); dy = -int(k / 2) * 2
        for i in range(5):
            I.px(x + dx + i - 2, y + dy, (226, 214, 186) if 0 < i < 4 else (150, 120, 90))
        I.px(x + dx - 2, y + dy - 1, (190, 176, 150))


def shelf_window(f, k=0):
    """Janela ogival com moldura de osso mostrando uma estante cheia de livros (lombadas coloridas),
    um crânio na prateleira e uma vela."""
    lt = [EMBER[3], EMBER[2], EMBER[3], EMBER[1]][(f + k) % 4]
    pal = [SKIN[2], GORE[2], CRIM[3], BONE[2], (96, 64, 128), SKIN[1], (70, 96, 64), GORE[3]]
    def fn(u, v, w, h):
        cx_ = w / 2 - 0.5
        kk = h * 0.72
        hw = w / 2 if v < kk else (w / 2) * max(0.0, (h - v) / (h - kk)) ** 0.7
        if abs(u - cx_) > hw: return None
        if abs(u - cx_) > hw - 1.1 or v < 1: return BONE[2] if u < cx_ else BONE[1]
        if int(v) % 4 == 0: return WOOD[3]                                               # prateleira
        col, shelf = int(u), int(v) // 4
        if hsh(col, shelf * 5 + k) > 0.9 and int(v) % 4 == 1: return lt                    # vela
        hb = 2 + int(hsh(col, shelf + k) * 1.99)
        if int(v) % 4 > hb: return (24, 14, 16)
        if hsh(col + 1, shelf * 3 + k) > 0.94: return BONE[3]                              # crânio na prateleira
        return pal[int(hsh(col * 3 + 1, shelf + k * 7) * len(pal)) % len(pal)]
    return fn


FLESH = [(150, 92, 80), (196, 136, 112), (222, 170, 138), (240, 198, 168)]
DEAD = [(150, 134, 126), (190, 172, 160), (218, 204, 190)]
FACE = ["  ccxcc  ",
        " c.....c ",
        "c.bb.bb.c",
        "x.OO.OO.x",
        "c.OO.OO.c",
        "c.t.n...c",
        "c..NnN..c",
        "x.mTTTm.x",
        " c.mmm.c ",
        "  ccxcc  "]


def skin_page(side, i, r, ph, W, f):
    """Pixel de uma página feita de pele humana costurada: retalhos de tons diferentes, pontos de costura,
    rosto esfolado costurado na página da esquerda e escrita em sangue."""
    sp = hsh(i * 7 + (side > 0), r)
    if i < 2: return FLESH[1]                                                              # dobra da lombada
    if side < 0:
        ic, rc = int(W * 0.6), int(ph * 0.5)
        c, rr = (ic + 4) - i, r - (rc - 5)
        if 0 <= rr < len(FACE) and 0 <= c < 9 and FACE[rr][c] != ' ':
            ch = FACE[rr][c]
            if ch == 'c': return FLESH[0]                                                   # borda do rosto esfolado
            if ch == 'x': return (34, 20, 24)                                               # pontos que prendem o rosto
            if ch == 'O': return HOLE                                                       # órbitas vazias
            if ch == 'b': return FLESH[0]                                                   # sobrancelhas
            if ch == 'n': return FLESH[1]
            if ch == 'N': return HOLE                                                       # narinas
            if ch == 'm': return GORE[0]                                                    # boca aberta
            if ch == 'T': return BONE[3]                                                    # dentes
            if ch == 't': return GORE[2]                                                    # lágrima de sangue
            return FLESH[3] if c < 5 else FLESH[2]
        if 3 <= i < ic - 5 and r % 2 == 0 and 1 < r < ph - 1 and sp > 0.28: return GORE[2]  # escrita em sangue
        base = FLESH[3] if r < 3 else FLESH[2]
    else:
        s_i = W * 0.5 - 0.3 * r + 2
        d = i - s_i
        if abs(d) < 0.55: return (34, 20, 24)                                              # costura
        if abs(d) < 1.6 and r % 2 == 0: return (34, 20, 24)                                 # pontos
        if d < 0:
            if 3 <= i and r % 2 == 0 and 1 < r < ph - 1 and d < -2 and sp > 0.3: return GORE[2]
            base = FLESH[2] if r > 2 else FLESH[3]
        else:
            base = DEAD[2] if r < 3 else DEAD[1]
            if r > ph - 4 and sp > 0.55: return GORE[1]                                     # mancha de sangue
    if sp > 0.9: return FLESH[1] if base in FLESH else DEAD[0]                            # poros, marcas
    return base


def giant_book(I, x, y, f, W=19, H=11):
    """Livro gigante aberto (a placa da biblioteca): capa de couro escuro com chifres e cantos de osso,
    páginas de pele humana costurada (rosto esfolado, escrita em sangue, runa acesa), sangue pingando,
    marcador na cor do time, runas subindo."""
    g = glow_of(f)
    for side in (-1, 1):
        for i in range(0, W + 2):
            top = y - H - 0.38 * i
            bot = y - 0.12 * i
            ph = int(bot) - int(top)
            X = x + side * i if side > 0 else x - i - 1
            for yy in range(int(top), int(bot) + 3):
                if i == W + 1 or yy > bot:                                                 # capa de couro escuro
                    c = SKIN[0] if yy <= bot + 1 else CRIM[1]
                    if i == W + 1 and yy in (int(top), int(bot), int(bot) + 1): c = BONE[3]   # cantos de osso
                elif yy == int(top): c = FLESH[3] if hsh(i, side) > 0.2 else FLESH[1]       # borda irregular
                else:
                    c = skin_page(side, i, yy - int(top), ph, W, f)
                I.px(X, yy, c)
    # runa acesa na pele pálida da página direita
    ri = int(W * 0.78)
    rx, ry = x + ri, int(y - H - 0.38 * ri + (H + 0.26 * ri) * 0.45)
    for (dx, dy) in ((0, -2), (0, -1), (0, 0), (0, 1), (-1, -1), (1, 0), (-1, 1), (0, 2)):
        I.px(rx + dx, ry + dy, g if (dx, dy) != (0, 0) else (255, 236, 160))
    # pregos de ferro prendendo os cantos de cima da pele
    for side in (-1, 1):
        i = W - 1
        X = x + side * i if side > 0 else x - i - 1
        I.px(X, int(y - H - 0.38 * i) + 1, IRONG[4])
    # chifres saindo dos cantos de cima da capa
    horn(I, x - W - 2, y - H - 0.38 * (W + 1), -1, L=8)
    horn(I, x + W + 1, y - H - 0.38 * (W + 1), +1, L=8)
    # marcador do time pendurado da lombada
    sw = [0, 0, 1, 1, 0, 0, -1, -1][f]
    for j in range(9):
        I.px(x - 1 + (sw if j > 5 else 0), y + 1 + j, TEAM[2] if j < 7 else TEAM[1])
        I.px(x + (sw if j > 5 else 0), y + 1 + j, TEAM[1])
    # runas subindo das páginas
    for kk in range(4):
        ph = ((f + kk * 2) % FR) / FR
        sx = x + (-12, -5, 5, 12)[kk]
        I.px(sx + int(math.sin(ph * 6 + kk) * 1.5), y - H - 6 - ph * 12, EMBER[3] if ph < 0.5 else EMBER[2])


def book_drips(I, x, y, f, W=19):
    """Sangue pingando da borda de baixo das páginas de pele."""
    for k, (side, i) in enumerate(((-1, int(W * 0.6)), (1, int(W * 0.45)), (1, int(W * 0.85)))):
        X = x + side * i if side > 0 else x - i - 1
        Y = int(y - 0.12 * i) + 3
        I.px(X, Y - 1, GORE[2])
        falling_drop(I, X, Y, Y + 7, f, k)


def biblioteca(f):
    """Biblioteca: prédio gótico grande de basalto com janelas ogivais mostrando estantes cheias de livros
    e um livro gigante aberto na cobertura (páginas de pele humana costurada); pináculos com chifres,
    grimório no atril, pilhas de livros e pergaminhos, velas."""
    I = Iso(2, 104)
    x0, y0, x1, y1 = 0.18, 0.25, 1.78, 1.62
    I.box(x0 - 0.06, y0 - 0.06, x1 + 0.06, y1 + 0.06, 0, 4, skull_band(True, (2,)), skull_band(False, (2,)))
    L = (x1 - x0) * 16 * 1.118
    Lr = (y1 - y0) * 16 * 1.118
    zw = 34
    I.box(x0, y0, x1, y1, 4, zw, basalt_wall(True, [[(10.0, 0), (9.8, 9)]], f),
          basalt_wall(False, [[(Lr - 3, 2), (Lr - 4, 14)]], f))
    box = (x0, y0, x1, y1, 4, zw)
    I.wall_paint(*box, 'left', L * 0.5 - 4, L * 0.5 + 4, 0, 17, femur_door(f))
    I.wall_paint(*box, 'left', 1.5, 9.5, 3, 27, shelf_window(f, 0))
    I.wall_paint(*box, 'left', L - 9.5, L - 1.5, 3, 27, shelf_window(f, 3))
    I.wall_paint(*box, 'right', Lr * 0.5 - 8, Lr * 0.5 + 8, 3, 27, shelf_window(f, 6))
    # parapeito de crânios e cobertura plana
    I.box(x0 - 0.05, y0 - 0.05, x1 + 0.05, y1 + 0.05, zw, zw + 4, skull_band(True, (1,)), skull_band(False, (1,)),
          top=lambda x, y: BASALT[2])
    I.outline()
    # pináculos nos cantos
    for (qx, qy, sd) in ((x0 - 0.05, y1 + 0.05, -1), (x1 + 0.05, y1 + 0.05, 0), (x1 + 0.05, y0 - 0.05, 1)):
        X, Y = I.P(qx, qy, zw + 4)
        for j in range(11):
            ww = 1 if j < 7 else 0
            for i in range(-ww, ww + 1): I.px(X + i, Y - j, BASALT[4] if i <= 0 else BASALT[2])
        I.px(X, Y - 11, BONE[3]); I.px(X, Y - 12, BONE[3])
        if sd: horn(I, X + sd * 2, Y, sd, L=7)
    # o livro gigante num suporte de ossos em cima da cobertura
    bx, by = I.P((x0 + x1) / 2, (y0 + y1) / 2, zw + 4)
    bx, by = int(bx), int(by) - 3
    for dx in (-9, 9):
        I.line((bx + dx * 0.6, by + 3), (bx + dx, by - 1), BONE[2] if dx < 0 else BONE[1])
    giant_book(I, bx, by, f)
    # chão: grimório no atril, pilhas de livros, pergaminhos, velas, placa
    skin_grimoire(I, *I.P(0.1, 1.92, 0), f, glow=(EMBER[2], EMBER[3]))
    book_stack(I, *I.P(1.88, 1.8, 0), n=5, seed=5)
    book_stack(I, *I.P(1.0, 1.92, 0), n=3, seed=2)
    scroll_pile(I, *I.P(1.96, 1.45, 0), n=4, seed=3)
    for k, (tx, ty) in enumerate(((0.5, 1.9), (1.45, 1.93), (1.95, 1.15))):
        X, Y = I.P(tx, ty, 0)
        candle(I, X, Y, f, k=k, h=3 + k % 2, wax=((200, 190, 160), (236, 226, 196)))
    skin_sign(I, 1.95, 0.42, 'book', z=13, f=f)
    I.outline()
    book_drips(I, bx, by, f)
    sx_, sy_ = I.P(1.0, 1.0)
    I.shadow(sx_, sy_, 32, 14, 0.4)
    return I


# ----------------------------------------------------------------------------- altar profano
def menhir(I, tx, ty, f, H=20, k=0):
    """Pedra em pé com runas em brasa e chifres no topo."""
    g = glow_of(f + k)
    I.box(tx - 0.09, ty - 0.09, tx + 0.09, ty + 0.09, 5, 5 + H,
          lambda u, v, x, y: g if (abs(u - 1.8) < 0.7 and int(v) % 4 == 1 and v < H - 4) else (BASALT[4] if (int(v) + int(u)) % 7 else BASALT[3]),
          lambda u, v, x, y: BASALT[2] if (int(v) + int(u)) % 7 else BASALT[1])
    X, Y = I.P(tx, ty + 0.09, 5 + H)
    horn(I, X - 1, Y + 1, -1, L=6); horn(I, X + 2, Y, +1, L=6)


def idol_face(f):
    """Rosto de demônio talhado em basalto: sobrancelha pesada, olhos em brasa, boca com presas e sangue."""
    g = glow_of(f)
    def fn(u, v, w, h):
        cx = w / 2 - 0.5
        if abs(v - h * 0.74) < 0.6 and 0.5 < u < w - 0.5: return BASALT[0]               # sobrancelha
        for sx in (-1, 1):
            ex, ey = cx + sx * w * 0.24, h * 0.6
            if abs(u - ex) < 1.6 and abs(v - ey) < 1.1:
                return (255, 236, 160) if abs(u - ex) < 0.7 else g
        if abs(u - cx) < 0.8 and h * 0.42 < v < h * 0.54: return BASALT[0]               # nariz
        if v < h * 0.36 and abs(u - cx) < w * 0.38 and v > 0.8:                            # bocarra
            if v > h * 0.29 and int(u) % 2 == 0: return BONE[3]
            if v < 2.2 and int(u) % 2 == 1: return BONE[2]
            return GORE[2] if v < h * 0.14 else (10, 6, 8)
        return BASALT[5] if u < cx else BASALT[4]
    return fn


def demon_idol(I, tx, ty, f, z0=5):
    """Ídolo: pilar de basalto com uma cabeça de demônio gigante, chifres, olhos em brasa e
    o Véu Rasgado pintado na testa na cor do time."""
    pb = (tx - 0.13, ty - 0.13, tx + 0.13, ty + 0.13, z0, z0 + 16)
    I.box(*pb, lambda u, v, x, y: BASALT[4] if int(v) % 4 else BASALT[2], lambda u, v, x, y: BASALT[3] if int(v) % 4 else BASALT[1])
    Lp = 0.26 * 16 * 1.118
    def banner(u, v, w, h):                                                          # estandarte do time no pilar
        if v < 2 and int(u) % 2 == 0: return None
        if u < 0.8 or u >= w - 0.8: return TEAM[1]
        if abs(u - w / 2 + 0.5) < 1 and 4 < v < 10: return glow_of(f) if 6 < v < 8 else EMBER[1]
        return TEAM[2] if u < w / 2 else TEAM[1]
    I.wall_paint(*pb, 'left', 0, Lp, 2, 16, banner)
    hb = (tx - 0.3, ty - 0.3, tx + 0.3, ty + 0.3, z0 + 16, z0 + 34)
    Lh = 0.6 * 16 * 1.118
    I.box(*hb, lambda u, v, x, y: BASALT[4], lambda u, v, x, y: BASALT[2] if int(v) % 5 else BASALT[1],
          top=lambda x, y: BASALT[3])
    I.wall_paint(*hb, 'left', 0, Lh, 0, 18, idol_face(f))
    I.wall_paint(*hb, 'right', Lh * 0.45, Lh * 0.45 + 3, 9, 12,
                 lambda u, v, w, h: glow_of(f) if 0.5 < u < 2.5 else BASALT[0])               # olho de lado
    I.outline()
    A = I.P(tx - 0.3, ty + 0.3, z0 + 34)
    B = I.P(tx + 0.3, ty - 0.3, z0 + 34)
    horn(I, A[0] + 2, A[1] + 1, -1, L=13)
    horn(I, B[0] - 2, B[1] + 1, +1, L=13)
    X, Y = I.P(tx, ty + 0.3, z0 + 16)
    for k, dx in enumerate((-3, 1)):
        falling_drop(I, X - 4 + dx, Y + 1, Y + 9, f, k)


def claw_finger(I, bx, by, H, lean, f, k=0, w0=2.4):
    """Dedo de demônio aberto em leque: sobe inclinado para fora, juntas escuras, veia em brasa,
    e uma garra de osso comprida curvando para dentro."""
    g = glow_of(f + k)
    N = int(H * 3)
    tip = (bx, by)
    sg = 1 if lean > 0 else -1
    for i in range(N):
        t = i / (N - 1)
        x = bx + lean * (6 * t + 2 * t * t)
        y = by - H * (t - 0.12 * t * t)
        w = w0 * (1 - 0.4 * t)
        for d in range(-3, 4):
            if abs(d) > w: continue
            c = CRIM[3] if d < 0 else CRIM[2]
            if abs(t - 0.4) < 0.035 or abs(t - 0.72) < 0.035: c = CRIM[0]                   # juntas
            elif d == 0 and t < 0.36 and (i // 2) % 3 == 0: c = g                            # veia em brasa
            I.px(x + d, y, c)
        tip = (x, y)
    for i in range(1, 6):                                                                  # garra
        I.px(tip[0] - sg * i * 0.7, tip[1] - 1 + i * 0.45, BONE[3] if i < 3 else BONE[2])
        if i < 3: I.px(tip[0] - sg * i * 0.7 + sg, tip[1] - 1 + i * 0.45, BONE[2])


def slate_fn(lit, f):
    """Ardósia negra com costelas de osso e costuras em brasa (mesmo telhado da catedral)."""
    def fn(x, y, uv):
        u, v = uv
        if int(u) % 9 == 0: return BONE[2] if lit else BONE[1]
        if int(v * 16) % 3 == 0: return (glow_of(f) if lit and int(u) % 9 == 4 else BASALT[1])
        return BASALT[4 if lit else 2] if hsh(int(u / 3), int(v * 16)) > 0.35 else BASALT[3 if lit else 1]
    return fn


def spandrel(I, plane, a, b, zs, zt, f, fixed):
    """Preenche o tímpano acima de um arco ogival entre a e b (ao longo do plano), de zs até zt."""
    N = int(abs(b - a) * 120) + 2
    for i in range(N + 1):
        t = i / N
        s = a + (b - a) * t
        zarch = zs + (zt - zs) * (1 - abs(2 * t - 1)) ** 0.5
        z = zarch
        while z <= zt:
            X, Y = I.P(s, fixed, z) if plane == 'y' else I.P(fixed, s, z)
            if z - zarch < 1.1: c = BONE[2] if plane == 'y' else BONE[1]
            else: c = BASALT[4] if plane == 'y' else BASALT[2]
            I.px(X, Y, c)
            z += 0.5


def altar(f):
    """Altar Profano: baldaquino gótico - laje de sacrifício elevada sob um dossel de quatro pilares
    com arcos ogivais e telhado pontudo de ardósia negra (como a catedral), pináculos, crânio de chifres
    no alto, canaletas de sangue, velas e braseiros."""
    I = Iso(2, 80)
    g = glow_of(f)
    I.box(0.12, 0.12, 1.88, 1.88, 0, 3, skull_band(True, (1,)), skull_band(False, (1,)), top=lambda x, y: BASALT[2])
    def plat_top(x, y):
        tx, ty = tile_at(I, x, y, 6)
        if (abs(tx - 1.02) < 0.03 and ty > 1.2) or (abs(ty - 1.02) < 0.03 and tx > 1.25): return GORE[2]   # canaletas
        return BASALT[3] if (int(x / 4) + int(y / 2)) % 2 else BASALT[2]
    I.box(0.32, 0.32, 1.68, 1.68, 3, 6, lambda u, v, x, y: BASALT[4] if int(v) % 3 else BASALT[2],
          lambda u, v, x, y: BASALT[3] if int(v) % 3 else BASALT[1], top=plat_top)
    P0, P1, zp, zs, zb = 0.45, 1.55, 6, 20, 28
    w = 0.07
    def pillar(tx, ty, k):
        I.box(tx - w, ty - w, tx + w, ty + w, zp, zb,
              lambda u, v, x, y: glow_of(f + k) if (int(v) % 6 == 3 and 0.7 < u < 1.7) else (BASALT[4] if int(v) % 6 else BASALT[2]),
              lambda u, v, x, y: BASALT[2] if int(v) % 6 else BASALT[1])
    # fundo: tímpanos de trás, pilar de trás, pilares dos lados
    spandrel(I, 'y', P0 + w, P1 - w, zs, zb, f, P0)
    spandrel(I, 'x', P0 + w, P1 - w, zs, zb, f, P0)
    pillar(P0, P0, 0)
    pillar(P1, P0, 2)
    pillar(P0, P1, 4)
    # laje com o corpo, sangue escorrendo
    I.box(0.78, 0.8, 1.28, 1.25, zp, zp + 5,
          lambda u, v, x, y: GORE[2] if (int(u) % 5 == 2 and v < 4) else (BONE[2] if int(v) % 3 else BONE[1]),
          lambda u, v, x, y: BONE[1] if int(v) % 3 else BONE[0],
          top=lambda x, y: BONE[3] if hsh(x // 2, y) > 0.35 else GORE[2])
    X, Y = I.P(1.03, 1.02, zp + 5)
    rows = ["..a.......", "hFnTTTLLLf", "hFnGBGLLlf", "..a......."]
    stamp(I, X + 1, Y + 1, rows, {'h': HAIR, 'F': CORPSE[4], 'n': CORPSE[3], 'T': CORPSE[4], 'B': GORE[3], 'G': GUTS[2],
                                   'L': CORPSE[3], 'l': CORPSE[2], 'f': CORPSE[3], 'a': CORPSE[3]})
    for j in range(6): I.px(X + 1, Y - 1 - j, BONE[3] if j < 3 else WOOD[4])                # adaga de osso
    I.px(X, Y - 6, WOOD[3]); I.px(X + 2, Y - 6, WOOD[3])
    pillar(P1, P1, 6)
    # dossel: faixa de crânios, tímpanos da frente, telhado pontudo
    I.box(P0 - w - 0.02, P0 - w - 0.02, P1 + w + 0.02, P1 + w + 0.02, zb, zb + 4, skull_band(True, (1,)),
          skull_band(False, (1,)))
    spandrel(I, 'y', P0 + w, P1 - w, zs, zb, f, P1 + w + 0.02)
    spandrel(I, 'x', P0 + w, P1 - w, zs, zb, f, P1 + w + 0.02)
    a0, a1 = P0 - w - 0.02, P1 + w + 0.02
    apex = pyramid_roof(I, a0, a0, a1, a1, zb + 4, zb + 26, over=0.06, lit_fn=slate_fn(True, f), shade_fn=slate_fn(False, f))
    X, Y = I.P(1.0, a1 + 0.06, zb + 11)
    veil_tear(I, X, Y, f, big=True)
    I.outline()
    # pináculos nos cantos, chifres e crânio no topo
    for (qx, qy, sd) in ((a0, a1, -1), (a1, a1, 0), (a1, a0, 1)):
        X, Y = I.P(qx, qy, zb + 4)
        for j in range(11):
            ww = 1 if j < 7 else 0
            for i in range(-ww, ww + 1): I.px(X + i, Y - j, BASALT[4] if i <= 0 else BASALT[2])
        I.px(X, Y - 11, BONE[3]); I.px(X, Y - 12, BONE[3])
        if sd: horn(I, X + sd * 2, Y, sd, L=7)
    horned_skull(I, apex[0], apex[1] + 3, g)
    for j in range(4): I.px(apex[0], apex[1] - 6 - j, BONE[3])
    # correntes com crânios penduradas nos arcos da frente
    for (s_, plane) in ((0.75, 'y'), (1.25, 'y'), (0.75, 'x'), (1.25, 'x')):
        X, Y = I.P(s_, a1, zs + 2) if plane == 'y' else I.P(a1, s_, zs + 2)
        talisman(I, X, Y, f, k=int(s_ * 10), L=3)
    # velas, braseiros
    for k, (tx, ty) in enumerate(((0.35, 1.8), (0.8, 1.82), (1.3, 1.82), (1.8, 1.35), (1.82, 0.8))):
        X, Y = I.P(tx, ty, 3)
        candle(I, X, Y, f, k=k, h=3)
    iron_bowl_fire(I, 0.05, 1.95, f, bowl='skull', seed=1)
    iron_bowl_fire(I, 1.95, 0.05, f, bowl='skull', seed=5)
    I.outline()
    for k, (tx, ty) in enumerate(((1.02, 1.68), (1.68, 1.02))):                            # sangue caindo dos degraus
        X, Y = I.P(tx, ty, 3)
        falling_drop(I, X, Y, Y + 5, f, k)
    X, Y = I.P(1.0, 1.95, 0)
    blood_pool(I, X, Y + 1, w=4, seed=2)
    sx_, sy_ = I.P(1.0, 1.0)
    I.shadow(sx_, sy_, 32, 14, 0.4)
    return I


ALL = {'arquearia': (arquearia, 3), 'estabulo': (estabulo, 3), 'torre': (torre, 1), 'templo': (templo, 2),
       'ferraria': (ferraria, 2), 'biblioteca': (biblioteca, 2), 'altar': (altar, 2)}

if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for k in (sys.argv[2:] or list(ALL)):
        fn, n = ALL[k]
        im = V2.strip(fn, n)
        im.save(f'{out}/bld_demonios_{k}.png')
        print(k, im.size)
