"""Chefatura (age 1) human buildings, same iso renderer and style as the tribal set (bld_v2).
  Arquearia : bowyer's hall with bows hung on the wall and a porch, straw target in the yard,
              an arrow flying into the target (animation), quiver barrel, BOW sign, banner.
  Estabulo  : long low stable with stall half-doors (a horse looks out and nods), a rail
              paddock with a horse inside (the user's horse art), hay bales, water trough,
              HORSESHOE sign, banner.
Output: horizontal strip of 8 frames, each size*32 px wide."""
import sys, os, math
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from iso import *
from bld_all import post, barrel, sack, palisade, BONEC
import bld_v2 as V2
from bld_v2 import FR, wave_banner, sign, smoke, blend, ICONS, ICOL

IRONC = (234, 240, 248)
HAY = [(136, 75, 43), (190, 119, 43), (218, 134, 62), (232, 193, 112), (255, 248, 196)]
WATER = [(32, 46, 55), (57, 90, 120), (90, 140, 170), (168, 210, 230)]

ICONS['bow'] = ["..W....",
                ".W.B...",
                "W..B...",
                "WTWWWWS",
                "W..B...",
                ".W.B...",
                "..W...."]
ICONS['shoe'] = ["SS...SS",
                 "S.....S",
                 "S.....S",
                 "S.....S",
                 "SS...SS",
                 ".SS.SS.",
                 "..SSS.."]


# ----------------------------------------------------------------------------- props
def bow_on_wall(u, v, w, h):
    """A strung bow hung upright on a wall (wall-paint callback)."""
    c = (h - 1) / 2
    bulge = (w - 1.6) * (1 - ((v - c) / c) ** 2)
    if abs(u - 0.6 - bulge) < 0.8: return THATCH[4] if v > c else THATCH[3]
    if u < 0.9 and 0.5 < v < h - 0.5: return BONEC                    # string
    return None


def quiver_barrel(I, tx, ty):
    barrel(I, tx, ty)
    x, y = I.P(tx, ty, 7)
    for k, dx in enumerate((-2, -1, 0, 1, 2)):
        top = 4 + (k * 3) % 3
        for j in range(1, top):
            I.px(x + dx - j * 0.2 * (dx / 2 if dx else 0.5), y - j, WOOD[4])
        I.px(x + dx - top * 0.2 * (dx / 2 if dx else 0.5), y - top, TEAM[2] if k % 2 else BONEC)


def target(I, tx, ty, z=9, r=6):
    """Straw archery target on an A-frame, its face turned toward the shooting line (left)."""
    x, y = I.P(tx, ty, z)
    # two short posts under the straw disc
    g = I.P(tx, ty, 0)[1]
    for dx in (-3, 2):
        for yy in range(int(y), int(g) + 1):
            I.px(x + dx, yy, WOOD[4]); I.px(x + dx + 1, yy, WOOD[2])
    rings = [THATCH[2], THATCH[4], BONEC, TEAM[2], BONEC, FIRE[0]]
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            d = math.hypot(dx / 0.8, dy) / r
            if d > 1: continue
            k = min(len(rings) - 1, int((1 - d) * len(rings)))
            c = rings[k]
            if k == 0 and dx > 0: c = THATCH[1]
            I.px(x + dx, y + dy, c)
    return x, y


def arrow(I, x, y, ang, L=7, stuck=False):
    ux, uy = math.cos(ang), math.sin(ang)
    for t in range(L):
        I.px(x - ux * t, y - uy * t, WOOD[4] if t else IRONC)
    for t in (L - 2, L - 1):
        I.px(x - ux * t - uy, y - uy * t + ux, TEAM[3])
        I.px(x - ux * t + uy, y - uy * t - ux, TEAM[2])


def hay_bale(I, tx, ty, z=0, lit=True):
    """Square straw bale (0.35 tiles) with twine."""
    s = 0.32
    def side(l):
        def f(u, v, x, y):
            c = HAY[3] if l else HAY[2]
            if int(u) % 3 == 0: c = HAY[2] if l else HAY[1]
            if hsh(int(u), int(v)) > 0.85: c = HAY[4] if l else HAY[3]
            if abs(u - 4) < 0.6 or abs(u - 10) < 0.6: c = WOOD[2]
            return c
        return f
    I.box(tx, ty, tx + s, ty + s, z, z + 5, side(True), side(False),
          top=lambda x, y: HAY[4] if (x + y) % 3 else HAY[3])


def trough(I, tx, ty, L=0.6):
    def side(l):
        return lambda u, v, x, y: WOOD[3 if l else 2] if v > 1 else WOOD[1]
    I.box(tx, ty, tx + L, ty + 0.22, 0, 4, side(True), side(False),
          top=lambda x, y: None)
    a, b, c, d = I.P(tx + 0.05, ty + 0.05, 4), I.P(tx + L - 0.05, ty + 0.05, 4), I.P(tx + L - 0.05, ty + 0.17, 4), I.P(tx + 0.05, ty + 0.17, 4)
    m = I.poly([a, b, c, d])
    I.fill(m, lambda x, y: WATER[2] if (x + y) % 5 else WATER[3])
    I.line(a, b, WOOD[4]); I.line(d, c, WOOD[3])


def rail_fence(I, a, b, lit=True, z=(4, 8)):
    """Post-and-rail fence from footprint point a to b."""
    (ax, ay), (bx, by) = a, b
    L = math.hypot(bx - ax, by - ay)
    n = max(2, int(L / 0.45) + 1)
    pts = [(ax + (bx - ax) * k / (n - 1), ay + (by - ay) * k / (n - 1)) for k in range(n)]
    for zz in z:
        p, q = I.P(ax, ay, zz), I.P(bx, by, zz)
        I.line(p, q, WOOD[4] if lit else WOOD[3])
        I.line((p[0], p[1] + 1), (q[0], q[1] + 1), WOOD[2])
    for (px_, py_) in pts:
        post(I, px_, py_, 0, z[-1] + 2, lit=lit, w=2)


HORSES = {}


def horse_frames(coat='alazao', d='sw'):
    key = (coat, d)
    if key not in HORSES:
        p = os.path.join(r'C:/Users/Usuario/Dominium/art/fontes/cavalo', f'unit_cavalo_{coat}_parado_{d}.png')
        a = np.asarray(Image.open(p).convert('RGBA'))
        fw = a.shape[0]
        HORSES[key] = [a[:, i * fw:(i + 1) * fw] for i in range(a.shape[1] // fw)]
    return HORSES[key]


def paste_sprite(I, spr, x, y, no_shadow=False):
    """Paste a sprite with its lowest non-shadow row at screen (x, y)."""
    h, w = spr.shape[:2]
    solid = spr[..., 3] == 255
    foot = np.nonzero(solid.any(1))[0].max()
    ox, oy = int(round(x - w / 2)), int(round(y - foot))
    for j in range(h):
        for i in range(w):
            a = spr[j, i, 3]
            if a == 0: continue
            if no_shadow and a < 255: continue
            X, Y = ox + i, oy + j
            if 0 <= X < I.W and 0 <= Y < I.H:
                if a == 255: I.img[Y, X] = spr[j, i]
                else: blend(I, X, Y, tuple(int(c) for c in spr[j, i, :3]), a / 255)


# ----------------------------------------------------------------------------- arquearia
def arquearia(f):
    I = Iso(3, 66)
    x0, y0, x1, y1 = 0.3, 0.3, 2.0, 1.35
    I.box(x0 - 0.05, y0 - 0.05, x1 + 0.05, y1 + 0.05, 0, 4, stone_wall(True), stone_wall(False))
    I.box(x0, y0, x1, y1, 4, 20, planks_v(True), planks_v(False))
    L = (x1 - x0) * 16 * 1.118
    Lr = (y1 - y0) * 16 * 1.118
    # door in the middle of the front-left wall
    I.wall_paint(x0, y0, x1, y1, 4, 20, 'left', L * 0.44, L * 0.44 + 9, 0, 12,
                 lambda u, v, w, h: WOOD[0] if (u < 1 or u >= w - 1 or v >= h - 1) else (WOOD[1] if v > 6 else WOOD[2]))
    # bows hung on the wall on both sides of the door
    for fx_ in (0.08, 0.22, 0.68, 0.82):
        I.wall_paint(x0, y0, x1, y1, 4, 20, 'left', L * fx_, L * fx_ + 6, 2, 15, bow_on_wall)
    # window with the team cloth on the right wall
    def win(u, v, w, h):
        if u < 1 or u >= w - 1 or v < 1 or v >= h - 1: return WOOD[1]
        return TEAM[1] if v > h / 2 else TEAM[2]
    I.wall_paint(x0, y0, x1, y1, 4, 20, 'right', Lr * 0.35, Lr * 0.35 + 6, 7, 13, win)
    I.gable_roof_x(x0, y0, x1, y1, 20, 34, over=0.2, front_fn=thatch(True), back_fn=thatch(False),
                   gable_fn=lambda x, y: WOOD[2] if x % 2 else WOOD[1])
    # crossed bows over the gable end
    gx, gy = I.P(x1 + 0.2, (y0 + y1) / 2, 34)
    for k in range(5):
        I.px(gx - k, gy - 1 - k, WOOD[4]); I.px(gx + k, gy - 1 - k, WOOD[3])
    I.outline()
    # yard: backstop bales, the target, missed arrows in the ground, the shooting line on the left
    hay_bale(I, 2.62, 1.6); hay_bale(I, 2.62, 1.95); hay_bale(I, 2.62, 1.78, z=5)
    I.outline()
    tx_, ty_ = target(I, 2.45, 2.35, z=11, r=7)
    arrow(I, tx_ - 1, ty_ - 2, math.radians(-12), L=6, stuck=True)
    arrow(I, tx_ + 2, ty_ + 1, math.radians(-8), L=6, stuck=True)
    for gx_, gy_ in ((2.05, 2.7), (2.2, 2.05)):
        ax_, ay_ = I.P(gx_, gy_, 0)
        for t in range(5): I.px(ax_ - math.cos(-0.6) * t, ay_ - math.sin(-0.6) * t, WOOD[4] if t else STONE[4])
        I.px(ax_ - math.cos(-0.6) * 4, ay_ - math.sin(-0.6) * 4 - 1, BONEC)
    quiver_barrel(I, 0.5, 1.75)
    sack(I, 0.85, 1.7)
    I.outline()
    # an arrow flying from the shooting line into the target (frames 0-3), then quivering in it
    sx, sy = I.P(0.75, 2.55, 12)
    ex, ey = tx_ + 0, ty_ - 0
    if f < 4:
        t = (f + 1) / 4
        ax = sx + (ex - sx) * t
        ay = sy + (ey - sy) * t - math.sin(math.pi * t) * 6
        dydt = (ey - sy) - math.cos(math.pi * t) * math.pi * 6
        ang = math.atan2(dydt, ex - sx)
        arrow(I, ax, ay, ang, L=7)
    else:
        wob = [2, -1, 1, 0][f - 4]
        arrow(I, ex, ey, math.radians(-10 + wob * 8), L=6, stuck=True)
    wave_banner(I, 0.3, 2.55, 26, f, h=10, w=7)
    sign(I, 1.2, 2.8, 'bow', z=13, f=f)
    I.outline()
    return I


# ----------------------------------------------------------------------------- estabulo
def horse_head(I, hx, hy, coat, nod=0, flip=False):
    """Horse head and neck looking out over a stall half-door (faces down-left)."""
    head = [
        ".EE.....",
        "MMHH....",
        "MHHHH...",
        "MHHHHH..",
        ".HHHHHH.",
        "..HHhhhh",
        "..HHhhnn",
        "...H.nn.",
    ]
    for j, row in enumerate(head):
        for i, ch in enumerate(row):
            if ch == '.': continue
            X = hx + (3 - i if flip else i - 4)
            I.px(X, hy - 8 + j + nod, coat[ch])
    I.px(hx + (-1 if flip else 1), hy - 5 + nod, (21, 29, 40))                # eye


COATS = {
    'alazao': {'H': (192, 101, 54), 'h': (150, 72, 40), 'M': (77, 43, 50), 'E': (150, 72, 40), 'n': (52, 28, 39)},
    'tordilho': {'H': (200, 205, 205), 'h': (150, 160, 165), 'M': (87, 100, 110), 'E': (150, 160, 165), 'n': (57, 74, 80)},
    'baio': {'H': (110, 66, 46), 'h': (82, 48, 38), 'M': (36, 21, 39), 'E': (82, 48, 38), 'n': (36, 21, 39)},
}


def hay_pile(I, tx, ty, r=7):
    x, y = I.P(tx, ty, 0)
    for dy in range(-r, 2):
        for dx in range(-r - 2, r + 3):
            if (dx / (r + 2)) ** 2 + (dy / r) ** 2 > 1: continue
            c = HAY[3] if dx + dy < -2 else HAY[2]
            if hsh(dx, dy) > 0.8: c = HAY[4] if dx < 0 else HAY[1]
            if dy > -1: c = HAY[1]
            I.px(x + dx, y + dy, c)
    for k in range(6):                                              # loose straws
        a = hsh(k, 3) * 6.28
        I.px(x + math.cos(a) * (r + 3), y + math.sin(a) * 2, HAY[3])


def estabulo(f):
    I = Iso(3, 66)
    x0, y0, x1, y1 = 0.2, 0.2, 2.05, 1.05
    I.box(x0 - 0.05, y0 - 0.05, x1 + 0.05, y1 + 0.05, 0, 3, stone_wall(True), stone_wall(False))
    I.box(x0, y0, x1, y1, 3, 20, planks_v(True, w=4), planks_v(False, w=4))
    L = (x1 - x0) * 16 * 1.118
    Lr = (y1 - y0) * 16 * 1.118

    def stall(u, v, w, h):
        if u < 1 or u >= w - 1 or v >= h - 1: return WOOD[0]
        if v < 7:                                                     # lower door: planks + X brace
            if abs((u - 1) / (w - 2) * 6 - v) < 0.8 or abs((w - 2 - u + 1) / (w - 2) * 6 - v) < 0.8:
                return WOOD[2]
            return WOOD[5] if int(u) % 3 == 0 else WOOD[4]
        if int(v) == 7: return WOOD[1]
        return WOOD[1] if int(u + v) % 4 else WOOD[0]                  # stall inside, in shadow
    stalls = (0.06, 0.37, 0.68)
    for fx_ in stalls:
        I.wall_paint(x0, y0, x1, y1, 3, 20, 'left', L * fx_, L * fx_ + 11, 0, 14, stall)
    I.wall_paint(x0, y0, x1, y1, 3, 20, 'right', Lr * 0.3, Lr * 0.3 + 9, 0, 12,
                 lambda u, v, w, h: WOOD[0] if (u < 1 or u >= w - 1 or v >= h - 1) else (WOOD[1] if v > 6 else WOOD[2]))
    I.gable_roof_x(x0, y0, x1, y1, 20, 33, over=0.2, front_fn=thatch(True), back_fn=thatch(False),
                   gable_fn=lambda x, y: WOOD[2] if x % 2 else WOOD[1])
    gx, gy = I.P(x1, (y0 + y1) / 2, 24)                               # hay loft door on the gable
    for j in range(5):
        for i in range(-2, 2):
            I.px(gx + i, gy - j, HAY[3] if (i + j) % 2 else HAY[2])
    I.outline()
    # horses looking out of the first two stalls, nodding out of step
    for k, (fx_, coat, ph) in enumerate(((0.06, 'tordilho', 0),)):
        u = L * fx_ + 5.5
        hx, hy = I.P(x0 + (x1 - x0) * u / L, y1, 3 + 7)
        nod = [0, 0, 1, 1, 2, 2, 1, 0][(f + ph) % FR]
        horse_head(I, hx, hy, COATS[coat], nod, flip=True)
    I.outline()
    # hitching rail on the right with a saddled-up horse tied to it, trough behind
    post(I, 2.25, 1.25, 0, 9, w=2); post(I, 2.85, 1.25, 0, 9, w=2)
    p, q = I.P(2.25, 1.25, 8), I.P(2.85, 1.25, 8)
    I.line(p, q, WOOD[4]); I.line((p[0], p[1] + 1), (q[0], q[1] + 1), WOOD[2])
    I.outline()
    fr = horse_frames('alazao', 'sw')
    hxp, hyp = I.P(2.6, 1.7, 0)
    paste_sprite(I, fr[(f * 3) % len(fr)], hxp, hyp)
    # front yard: trough, hay pile with a pitchfork, bales, sign and banner
    hay_pile(I, 0.55, 1.75, r=5)
    hay_bale(I, 0.25, 2.25); hay_bale(I, 0.62, 2.35)
    I.outline()
    fx, fy = I.P(0.7, 1.62, 0)
    I.line((fx, fy - 2), (fx + 3, fy - 15), WOOD[4])
    for dx in (0, 1, 2):
        I.line((fx + 2 + dx, fy - 15), (fx + 2 + dx, fy - 18), STONE[5])
    wave_banner(I, 2.85, 0.3, 28, f, h=10, w=6, side=-1)
    sign(I, 1.35, 2.55, 'shoe', z=13, f=f)
    I.outline()
    return I


ALL = {'arquearia': (arquearia, 3), 'estabulo': (estabulo, 3)}

if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for k in (sys.argv[2:] or list(ALL)):
        fn, n = ALL[k]
        im = V2.strip(fn, n)
        im.save(f'{out}/bld_humanos_{k}.png')
        print(k, im.size)
