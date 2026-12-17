"""Peças de gore e de horror para os prédios dos Demônios, desenhadas pixel a pixel.
Todas recebem um ponto de tela (x, y) = pé da peça, no meio, e o quadro f da animação."""
import math
from iso import *
from bld_v2 import FR, blend

CORPSE = [(58, 46, 52), (100, 84, 84), (146, 128, 118), (188, 172, 154), (218, 206, 186)]
SKIN = [(92, 48, 44), (140, 84, 70), (186, 124, 100), (220, 164, 132)]
GORE = [(44, 6, 10), (92, 12, 18), (144, 22, 28), (196, 40, 40), (232, 92, 80)]
GUTS = [(96, 26, 40), (156, 56, 70), (206, 104, 112), (236, 158, 156)]
BONE = [(96, 80, 64), (150, 128, 98), (200, 180, 140), (236, 222, 186)]
IRONG = [(12, 10, 14), (24, 22, 28), (40, 36, 44), (62, 56, 66), (90, 82, 92)]
HAIR = (74, 40, 36)
HOLE = (18, 8, 10)


def stamp(I, x, y, rows, col, flip=False):
    """Mapa de caracteres com o pé (última linha) em y e centrado em x. '.' e ' ' são vazios."""
    h = len(rows)
    w = max(len(r) for r in rows)
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            c = col.get(ch)
            if c is None: continue
            ii = (w - 1 - i) if flip else i
            I.px(x - w // 2 + ii, y - h + 1 + j, c)


def wall_stamp(I, box, side, u0, v0, rows, col):
    """O mesmo, mas pintado numa parede (fica na perspectiva dela). box = (x0, y0, x1, y1, z0, z1);
    u0 = coluna da esquerda, v0 = altura do pé, em px da parede."""
    x0, y0, x1, y1, z0, z1 = box
    h, w = len(rows), max(len(r) for r in rows)
    def fn(u, v, ww, hh):
        i, j = int(u), h - 1 - int(v)
        if 0 <= j < h and 0 <= i < len(rows[j]): return col.get(rows[j][i])
        return None
    I.wall_paint(x0, y0, x1, y1, z0, z1, side, u0, u0 + w, v0, v0 + h, fn)


def blood_pool(I, x, y, w=4, seed=0):
    """Poça de sangue no chão (desenhar depois do contorno: não é para ganhar borda preta)."""
    for i in range(-w, w + 1):
        I.px(x + i, y, GORE[1] if abs(i) < w else GORE[0])
        if abs(i) < w - 1: I.px(x + i + (1 if seed % 2 else 0), y + 1, GORE[0])
        if abs(i) < w - 2 and hsh(i, seed) > 0.5: I.px(x + i, y - 1, GORE[1])
    I.px(x - w // 2, y, GORE[3])


def falling_drop(I, x, y0, y1, f, k=0):
    """Gota de sangue caindo de y0 até y1 em loop."""
    ph = ((f + k * 3) % FR) / FR
    I.px(x, y0, GORE[2])
    if ph > 0.25:
        yy = y0 + (y1 - y0) * ((ph - 0.25) / 0.75) ** 1.6
        I.px(x, yy, GORE[3])


# ---------------------------------------------------------------- corpo empalado numa estaca
IMPALED = [
    ".....r.....",
    ".....r.....",
    "....hFh....",
    "....FrF....",
    ".....F.....",
    "...aTTTa...",
    "..a.TTt.a..",
    "..a.TBt.a..",
    ".a..BTt..a.",
    ".f..TTt..f.",
    "....tTt....",
    "...LL.ll...",
    "...L...l...",
    "....L.l....",
    "....f.f....",
    ".....s.....",
    ".....b.....",
    ".....s.....",
    ".....s.....",
    ".....b.....",
    ".....s.....",
    ".....s.....",
    "....sss....",
]
IMP_COL = {'r': GORE[3], 's': WOOD[3], 'h': HAIR, 'F': CORPSE[3], 'f': CORPSE[2], 'd': GORE[1], 'n': CORPSE[2],
           'a': CORPSE[2], 'T': CORPSE[3], 't': CORPSE[2], 'B': GORE[2], 'L': CORPSE[2], 'l': CORPSE[1], 'b': GORE[2]}


def impaled(I, x, y, flip=False):
    stamp(I, x, y, IMPALED, IMP_COL, flip)
    return x, y - len(IMPALED) + 9          # ponto de onde o sangue pinga (pé do tronco)


# ---------------------------------------------------------------- cabeça cortada espetada
HEAD = [
    "..s..",
    ".hsh.",
    "hFFFh",
    "FdFdF",
    "FFFFf",
    ".FmF.",
    "..b..",
]
HEAD_COL = {'s': IRONG[3], 'h': HAIR, 'F': CORPSE[3], 'f': CORPSE[2], 'd': HOLE, 'm': GORE[1], 'b': GORE[2]}


def head(I, x, y, flip=False):
    stamp(I, x, y, HEAD, HEAD_COL, flip)


def spike(I, x, y, L=8, pal=IRONG):
    """Espeto de ferro fino em pé."""
    for j in range(L): I.px(x, y - j, pal[4] if j % 3 == 1 else pal[3])
    I.px(x - 1, y, pal[2]); I.px(x + 1, y, pal[1])


def hspike(I, x, y, d, L=4, pal=IRONG):
    """Espigão saindo de lado (d = -1 esquerda, 1 direita): grosso na base, ponta fina."""
    for i in range(L):
        I.px(x + d * i, y, pal[3] if i < L - 1 else pal[4])
        if i < L // 2: I.px(x + d * i, y + 1, pal[1]); I.px(x + d * i, y - 1, pal[2])


def head_on_spike(I, x, y, L=10, f=0, k=0):
    spike(I, x, y, L)
    head(I, x, y - L + 5)
    falling_drop(I, x, y - L + 0, y, f, k)


# ---------------------------------------------------------------- corpo pendurado pelos pés
HANG = [
    "..c..",
    "..c..",
    ".fcf.",
    ".L.L.",
    ".LLl.",
    ".TTt.",
    "aTBta",
    "aTTta",
    "a.n.a",
    "..F..",
    ".hFh.",
    "..h..",
]
HANG_COL = {'c': IRONG[3], 'f': CORPSE[2], 'L': CORPSE[3], 'l': CORPSE[2], 'T': CORPSE[3], 't': CORPSE[2],
            'B': GORE[2], 'a': CORPSE[2], 'n': CORPSE[2], 'F': CORPSE[3], 'h': HAIR}


def chain(I, x, y0, y1):
    for j, yy in enumerate(range(int(y0), int(y1))):
        I.px(x, yy, IRONG[4] if j % 2 else IRONG[2])


def hanging_body(I, x, y_top, f, k=0, chain_len=3):
    """Corpo de cabeça para baixo preso por uma corrente que sai de y_top; balança devagar."""
    sw = [0, 0, 1, 1, 0, 0, -1, -1][(f + k * 2) % FR]
    chain(I, x, y_top, y_top + chain_len)
    stamp(I, x + sw, y_top + chain_len + len(HANG) - 1, HANG, HANG_COL)
    yb = y_top + chain_len + len(HANG)
    return x + sw, yb


def hanging_head(I, x, y_top, f, k=0, chain_len=4):
    sw = [0, 1, 1, 0, 0, -1, -1, 0][(f + k * 3) % FR]
    chain(I, x, y_top, y_top + chain_len)
    rows = ["..c..", ".hhh.", "hFFFh", "FdFdF", "FFFFf", ".FmF.", "..b.."]
    stamp(I, x + sw, y_top + chain_len + len(rows) - 2, rows, dict(HEAD_COL, c=IRONG[3]))


# ---------------------------------------------------------------- pele esfolada com rosto
FLAYED = [
    "...hhh...",
    "..SSSSS..",
    "..SdSdS..",
    "...SmS...",
    "....S....",
    "kSSSSSSSk",
    "...SSS...",
    "...SsS...",
    "...SSS...",
    "..SS.SS..",
    ".SS...SS.",
    ".k.....k.",
]


def flayed_col(lit=True):
    return {'h': HAIR, 'S': SKIN[2] if lit else SKIN[1], 's': SKIN[0], 'd': HOLE, 'm': GORE[0], 'k': IRONG[4]}


# ---------------------------------------------------------------- boca com dentes (porta)
def maw_door(f, glow_pal=None):
    """Porta em forma de bocarra: dentes de osso em cima e embaixo, goela em brasa, língua."""
    gp = glow_pal or [GORE[0], GORE[2], (226, 96, 40), (250, 170, 70)]
    def fn(u, v, w, h):
        cx = w / 2 - 0.5
        top = h - 1 - (abs(u - cx) / (w / 2)) ** 2 * 3                  # arco
        if v > top + 1: return None
        if v > top or u < 0.8 or u >= w - 0.8: return BONE[1] if u < cx else BONE[0]   # lábio/arco de osso
        k = int(u)
        tl = (0, 3.2, 1.6)[k % 3]
        bl = (2.4, 0, 1.2)[k % 3]
        if v > top - tl: return BONE[3] if u < cx else BONE[2]                    # presas de cima
        if v < bl: return BONE[3] if u < cx else BONE[2]                           # presas de baixo
        if abs(u - cx) < 1.6 and v < 3: return GUTS[2] if u < cx else GUTS[1]                    # língua
        d = abs(u - cx) / (w / 2) + abs(v - h * 0.45) / (h * 0.6)
        pulse = [0, 1, 1, 2, 1, 1, 0, 0][f % FR]
        i = 3 if d < 0.25 + 0.05 * pulse else (2 if d < 0.55 else (1 if d < 0.85 else 0))
        return gp[i]
    return fn


# ---------------------------------------------------------------- olho (parede ou solto)
def eye(I, x, y, f, k=0, big=True, iris=None):
    """Olho amendoado que pisca de vez em quando; (x, y) = centro."""
    ir = iris or [(40, 120, 150), (80, 190, 210)]
    closed = ((f + k * 5) % FR) == 7
    lid = [(70, 40, 60), (110, 64, 84)]
    W = 3 if big else 2
    for i in range(-W, W + 1):
        top = -1 if abs(i) < W else 0
        if closed:
            I.px(x + i, y, lid[0]); I.px(x + i, y - 1, lid[1])
            continue
        I.px(x + i, y + 1 if abs(i) < W else y, lid[0])
        I.px(x + i, y - 1 + (0 if abs(i) < W else 1), lid[1])
        if abs(i) < W:
            c = (236, 228, 214)
            look = [0, 0, 1, 1, 0, -1, -1, 0][(f + k * 3) % FR]
            if abs(i - look) <= 1: c = ir[1] if i - look < 1 else ir[0]
            if i == look: c = HOLE
            I.px(x + i, y, c)


def floating_eye(I, x, y, f, r=3):
    """Olho grande flutuando (sem pálpebra de pele): branco, íris e veias."""
    look = [0, 0, 1, 1, 0, -1, -1, 0][f]
    for j in range(-r, r + 1):
        for i in range(-r, r + 1):
            d = math.hypot(i, j)
            if d > r + 0.3: continue
            c = (236, 228, 214) if i + j < 1 else (200, 190, 180)
            if d > r - 0.7: c = (150, 60, 70)
            if math.hypot(i - look, j) < 1.7: c = (80, 190, 210)
            if math.hypot(i - look, j) < 0.8: c = HOLE
            I.px(x + i, y + j, c)
    I.px(x - r + 1, y - 1, (190, 70, 80)); I.px(x + r - 1, y + 1, (190, 70, 80))


# ---------------------------------------------------------------- jarra com cérebro
JAR = [
    ".kkk.",
    "g...g",
    "gbBbg",
    "gBbBg",
    "glbBg",
    "gllLg",
    ".ggg.",
]


def brain_jar(I, x, y, f, k=0):
    glow = [(80, 190, 210), (120, 220, 236)][((f + k) // 2) % 2]
    stamp(I, x, y, JAR, {'k': WOOD[3], 'g': (150, 180, 196), '.': None, 'b': GUTS[2], 'B': GUTS[1],
                         'l': (40, 120, 150), 'L': glow})
    I.px(x - 1, y - 5, (90, 150, 170))                                    # líquido em volta do cérebro
    I.px(x - 2 + 1, y - 2, (200, 236, 244))                                # reflexo no vidro


# ---------------------------------------------------------------- mesa de dissecação
TABLE = [
    ".hFnTTGGBTLLf.",
    ".FFnTGgGTTLLf.",
    "WWWWWWWWWWWWWW",
    "wwwwwwwwwwwwww",
    ".k..........k.",
    ".k..........k.",
]


def dissection_table(I, x, y, f, slab=None):
    W_, w_, k_ = slab or (WOOD[3], WOOD[1], WOOD[1])
    stamp(I, x, y, TABLE, {'h': HAIR, 'F': CORPSE[3], 'n': CORPSE[2], 'T': CORPSE[3], 'G': GUTS[2], 'g': GUTS[3],
                           'B': GORE[2], 'L': CORPSE[2], 'f': CORPSE[2], 'W': W_, 'w': w_, 'k': k_})
    I.px(x - 2, y - 4, GORE[3])                                            # corte aberto
    I.px(x + 5, y - 6, IRONG[4]); I.px(x + 6, y - 6, IRONG[3])              # bisturi
    falling_drop(I, x - 1, y - 3, y, f, 1)
    falling_drop(I, x + 3, y - 3, y, f, 5)


# ---------------------------------------------------------------- cadáver no chão
LYING = [
    "..a.......",
    "hFnTTTLLLf",
    "hFnTBTLLlf",
    "..a.......",
]


def lying_corpse(I, x, y, bloated=False, flip=False):
    col = {'h': HAIR, 'F': CORPSE[3], 'n': CORPSE[2], 'T': CORPSE[3], 'B': GORE[2], 'L': CORPSE[2], 'l': CORPSE[1],
           'f': CORPSE[2], 'a': CORPSE[2]}
    if bloated:
        col.update({'T': (150, 160, 110), 'B': (120, 150, 60), 'F': (170, 176, 130)})
    stamp(I, x, y, LYING, col, flip)


# ---------------------------------------------------------------- tripas penduradas
def entrails(I, pts, f, sag=3.0):
    """Guirlanda de tripas entre pontos de tela, caindo em barriga entre eles; pinga sangue."""
    for a, b in zip(pts, pts[1:]):
        n = int(abs(b[0] - a[0])) + 1
        low = None
        for k in range(n + 1):
            t = k / n
            x = a[0] + (b[0] - a[0]) * t
            y = a[1] + (b[1] - a[1]) * t + sag * 4 * t * (1 - t)
            seg = int(x) % 3
            I.px(x, y - 1, GUTS[2] if seg else GUTS[1])
            I.px(x, y, GUTS[3] if seg == 0 else GUTS[2])
            I.px(x, y + 1, GUTS[1] if seg else GUTS[0])
            I.px(x, y + 2, GUTS[0])
            if low is None or y > low[1]: low = (x, y)
        falling_drop(I, int(low[0]), int(low[1]) + 2, int(low[1]) + 6, f, int(low[0]))


# ---------------------------------------------------------------- lira de ossos e tendões
LYRE = [
    "B.......B",
    "B.......B",
    ".B.....B.",
    ".BBBBBBB.",
    ".B.s.s.B.",
    ".B.s.s.B.",
    ".B.s.s.B.",
    "..BsssB..",
    "...BBB...",
    "....b....",
    "..PPPPP..",
]


def bone_lyre(I, x, y):
    stamp(I, x, y, LYRE, {'B': BONE[3], 'b': BONE[2], 's': (214, 150, 140), 'P': (120, 56, 90)})


# ---------------------------------------------------------------- cadáver retorcido como estátua
STATUE = [
    "a.....a",
    ".a...a.",
    "..aha..",
    "..TTT..",
    "...TB..",
    "..TT...",
    "..tTT..",
    "..L.L..",
    ".L...L.",
    ".L..L..",
    "PPPPPPP",
    "ppppppp",
    ".ppppp.",
]


# ---------------------------------------------------------------- forca com gaiola (corpo apodrecendo)
CAGE_BODY = [
    "dddddd.",
    "dhhhdd.",
    "dFFFdd.",
    "ddFdddd",
    "daTTTad",
    "daTTTad",
    "daTBTad",
    "ddLLLdd",
    "ddLdLdd",
]


def gibbet(I, x, y, f, rot=True, H=22, arm=6):
    """Poste com braço, corrente e gaiola de ferro com um corpo dentro; a gaiola balança."""
    for j in range(H): I.px(x, y - j, WOOD[3] if j % 4 else WOOD[2])
    for i in range(arm + 1): I.px(x + i, y - H, WOOD[3])
    for i in range(3): I.px(x + i + 1, y - H + 3 - i, WOOD[2])                     # mão-francesa
    sw = [0, 0, 1, 1, 0, 0, -1, -1][f]
    cx, top = x + arm, y - H + 1
    chain(I, cx, top, top + 2)
    body = {'d': (64, 56, 52), 'h': HAIR, 'F': (186, 194, 138) if rot else CORPSE[3], 'T': (170, 180, 120) if rot else CORPSE[3],
            'a': (138, 148, 100) if rot else CORPSE[2], 'L': (138, 148, 100) if rot else CORPSE[2], 'B': GORE[2]}
    stamp(I, cx + sw, top + 2 + len(CAGE_BODY) - 1, CAGE_BODY, body)
    for j in range(len(CAGE_BODY)):
        for i in range(7):
            if i in (0, 6) or j in (0, len(CAGE_BODY) - 1) or (i == 3 and j < 2):
                I.px(cx + sw - 3 + i, top + 2 + j, (150, 142, 150) if i < 3 else (110, 102, 112))
    return cx + sw, top + 2 + len(CAGE_BODY)


# ---------------------------------------------------------------- crânio de demônio com chifres
HSKULL = [
    "h.........h",
    "hh.......hh",
    ".hh.BBB.hh.",
    "..hBBBBBh..",
    "...BeBeB...",
    "...BBBBb...",
    "....BtB....",
    "....ttt....",
]


def horned_skull(I, x, y, eye, pal=BONE, horn=None):
    """Crânio de demônio com chifres curvos; olhos acesos na cor eye."""
    hp = horn or pal
    stamp(I, x, y, HSKULL, {'h': hp[1], 'B': pal[3], 'b': pal[2], 'e': eye, 't': pal[0]})
    I.px(x - 5, y - 7, hp[2]); I.px(x + 5, y - 7, hp[2])


# ---------------------------------------------------------------- tumor de carne estourando
def tumor(I, x, y, r=3, f=0, k=0, pal=((62, 32, 40), (112, 66, 70), (160, 108, 100), (198, 148, 126))):
    pulse = [0, 0.25, 0.45, 0.25, 0, 0, 0, 0][(f + k * 3) % FR]
    rr = r + pulse
    for j in range(-r - 1, r + 2):
        for i in range(-r - 1, r + 2):
            d = (i / rr) ** 2 + (j / (rr * 0.85)) ** 2
            if d > 1: continue
            c = pal[2] if i + j < 0 else pal[1]
            if d > 0.72: c = pal[0]
            elif i + j < -r * 0.7: c = pal[3]
            I.px(x + i, y + j, c)
    for dx, dy in ((r // 2, 0), (-1, r // 2)):                                  # veias e pústulas
        I.px(x + dx, y + dy, (128, 46, 70))
    I.px(x - 1, y - 1, (220, 206, 110)); I.px(x - 1, y - 2, (246, 238, 170))


def maggots(I, x, y, f, n=5, k=0):
    """Larvas brancas se mexendo."""
    for m in range(n):
        a = m * 2.1 + k
        dx = int(round(math.cos(a) * 2 + math.sin((f + m) * 0.8) * 0.6))
        dy = int(round(math.sin(a) * 1.2))
        I.px(x + dx, y + dy, (236, 228, 196) if (f + m) % 3 else (200, 190, 160))


# ---------------------------------------------------------------- vela preta
def candle(I, x, y, f, k=0, h=3, wax=((30, 24, 34), (58, 48, 64)), flame=((240, 120, 60), (255, 220, 140))):
    for j in range(h): I.px(x, y - j, wax[1] if j == h - 1 else wax[0])
    fl = ((f + k * 3) % FR) % 3
    I.px(x, y - h, flame[0])
    if fl != 2: I.px(x, y - h - 1, flame[1])
    if fl == 1: I.px(x + (1 if k % 2 else -1), y - h - 1, flame[0])


# ---------------------------------------------------------------- amuleto pendurado (ossos e crânio)
def talisman(I, x, y, f, k=0, L=4):
    sw = [0, 0, 1, 1, 0, 0, -1, -1][(f + k * 2) % FR]
    for j in range(L): I.px(x + (sw if j > L // 2 else 0), y + j, (120, 96, 80))
    bx, by = x + sw, y + L
    I.px(bx, by, BONE[3]); I.px(bx - 1, by, BONE[2]); I.px(bx + 1, by, BONE[2])
    I.px(bx, by + 1, BONE[2]); I.px(bx - 1, by + 1, HOLE); I.px(bx + 1, by + 1, HOLE)
    I.px(bx, by + 2, BONE[1])


# ---------------------------------------------------------------- livro de pele com rosto, num atril
def skin_grimoire(I, x, y, f, glow=((160, 70, 220), (220, 170, 255))):
    for j in range(6): I.px(x, y - j, WOOD[3] if j % 2 else WOOD[2])                 # atril
    I.px(x - 1, y, WOOD[2]); I.px(x + 1, y, WOOD[1])
    rows = ["SSSpppp", "SdSpRpp", "SmSpppp"]
    stamp(I, x, y - 6, rows, {'S': SKIN[2], 'd': HOLE, 'm': GORE[1], 'p': (226, 214, 186), 'R': GORE[2]})
    for m in range(3):                                                              # runas subindo do livro
        ph = ((f + m * 3) % FR) / FR
        I.px(x + 1 + m - 1, y - 10 - int(ph * 6), glow[1] if ph < 0.5 else glow[0])
