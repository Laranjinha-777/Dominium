"""Chefatura buildings, part 2 - each with a silhouette and colours no other building has:
  Torre      : tall narrow stone tower, overhanging wooden fighting platform with team shields,
               pointed thatch roof, waving pennant, torch flickering in the arrow slit.
  Templo     : sandstone temple on steps, front row of columns, RED TILE gable roof turned to the
               viewer, pediment with the tribe's sun disc, sacred fire in a brazier (+ smoke).
  Ferraria   : low workshop dwarfed by a TALL STONE CHIMNEY with dark smoke, glowing forge mouth,
               anvil with a red-hot bar throwing sparks, quench barrel, weapon rack, ANVIL sign.
  Biblioteca : ROUND whitewashed rotunda with a blue-grey SLATE CONE roof and a golden finial,
               candle-lit windows, sundial and scroll rack in front, SCROLL sign."""
import sys, os, math
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from iso import *
from bld_all import post, barrel, sack, BONEC
import bld_v2 as V2
from bld_v2 import FR, wave_banner, sign, smoke, blend, ICONS, ICOL, GOLD, IRON
from bld_chefatura import HAY, IRONC
from bld_chefatura2 import SHINGLE, gable_roof_y

INK = (52, 28, 39)
ICOL['K'] = INK
ICONS['anvil'] = [".......",
                  ".SSSSSS",
                  "SSSSSS.",
                  "..SSS..",
                  "..SSS..",
                  ".SSSSS.",
                  "SSSSSSS"]
ICONS['scroll'] = ["WBBBBBW",
                   ".BBBBB.",
                   ".BKKKB.",
                   ".BBBBB.",
                   ".BKKBB.",
                   ".BBBBB.",
                   "WBBBBBW"]
SAND = [(173, 119, 87), (192, 148, 115), (232, 193, 112), BONEC, (255, 248, 196)]
TILE = [(77, 43, 50), (122, 58, 50), (165, 48, 48), (207, 87, 60), (222, 158, 65)]
SLATE = [STONE[0], STONE[1], STONE[2], STONE[3], STONE[4]]
WASH = [STONE[3], STONE[4], STONE[5], IRONC]


# ----------------------------------------------------------------------------- primitives
def cylinder(I, cx, cy, r, z0, z1, fn):
    """Vertical cylinder; fn(s, v, nx, x, y) with s = px along the wall from the front,
    v = px up from z0, nx = -1 (left edge) .. 1 (right edge)."""
    Cx, Cy = I.P(cx, cy, z0)
    rx, ry = r * 16 * math.sqrt(2), r * 8 * math.sqrt(2)
    for x in range(int(Cx - rx) - 1, int(Cx + rx) + 2):
        nx = (x + 0.5 - Cx) / rx
        if abs(nx) > 1: continue
        yb = Cy + ry * math.sqrt(1 - nx * nx)
        for y in range(int(yb - (z1 - z0)) - 1, int(yb) + 1):
            v = yb - (y + 0.5)
            if 0 <= v <= z1 - z0:
                c = fn(math.asin(nx) * rx, v, nx, x, y)
                if c is not None: I.px(x, y, c)
    return Cx, Cy, rx, ry


def disc(I, cx, cy, r, z, fn):
    Cx, Cy = I.P(cx, cy, z)
    rx, ry = r * 16 * math.sqrt(2), r * 8 * math.sqrt(2)
    for y in range(int(Cy - ry) - 1, int(Cy + ry) + 2):
        for x in range(int(Cx - rx) - 1, int(Cx + rx) + 2):
            if ((x + 0.5 - Cx) / rx) ** 2 + ((y + 0.5 - Cy) / ry) ** 2 <= 1:
                c = fn(x, y)
                if c is not None: I.px(x, y, c)


def cone(I, cx, cy, r, z0, z1, fn):
    """Conical roof from radius r at z0 to a point at z1; fn(s, h, nx) with h = 0..1 up the cone."""
    steps = int((z1 - z0) * 2)
    for k in range(steps + 1):
        h = k / steps
        z = z0 + (z1 - z0) * h
        rr = r * (1 - h)
        if rr <= 0.01: continue
        Cx, Cy = I.P(cx, cy, z)
        rx, ry = rr * 16 * math.sqrt(2), rr * 8 * math.sqrt(2)
        for x in range(int(Cx - rx) - 1, int(Cx + rx) + 2):
            nx = (x + 0.5 - Cx) / rx
            if abs(nx) > 1: continue
            yb = Cy + ry * math.sqrt(1 - nx * nx)            # front rim of this level
            c = fn(math.asin(nx) * r * 16 * math.sqrt(2), h, nx)
            if c is not None: I.px(x, int(yb), c)
    return I.P(cx, cy, z1)


def pyramid_roof(I, x0, y0, x1, y1, ze, za, over=0.08, lit_fn=None, shade_fn=None):
    xa, xb, ya, yb = x0 - over, x1 + over, y0 - over, y1 + over
    apex = I.P((x0 + x1) / 2, (y0 + y1) / 2, za)
    def face(A, B, fn):
        m = I.poly([A, B, apex])
        e1 = (A[0] - apex[0], A[1] - apex[1]); e2 = (B[0] - apex[0], B[1] - apex[1])
        Lb = math.hypot(B[0] - A[0], B[1] - A[1])
        def g(x, y):
            s, t = I.face_uv(x, y, apex, e1, e2)
            v = max(1e-6, s + t)
            return fn(x, y, (t / v * Lb, min(1, v)))
        I.fill(m, g)
    face(I.P(xa, yb, ze), I.P(xb, yb, ze), lit_fn)
    face(I.P(xb, yb, ze), I.P(xb, ya, ze), shade_fn)
    return apex


def pennant(I, x, y, f, pole=9, L=7, h=4):
    for j in range(pole): I.px(x, y - j, WOOD[4] if j % 3 else WOOD[3])
    top = y - pole
    I.px(x, top - 1, GOLD[2])
    for i in range(1, L + 1):
        dy = int(round(math.sin(2 * math.pi * f / FR - i * 0.8) * (i / L) * 1.5))
        hh = max(1, int(round(h * (1 - (i - 1) / L))))
        for j in range(hh):
            I.px(x + i, top + j + dy, TEAM[3] if j == 0 else (TEAM[2] if i < L * 0.6 else TEAM[1]))


def flame(I, x, y, f, big=1.0):
    hgt = int(round([5, 6, 4, 6, 5, 4, 6, 5][f % FR] * big))
    for j in range(hgt):
        wdt = max(0, int(round((2 - j // 2) * big)))
        for i in range(-wdt, wdt + 1):
            k = 4 if (j < 1 and i == 0) else (3 if j < 2 else (2 if j < 4 else 1))
            I.px(x + i + (1 if (j + f) % 3 == 0 and j > 2 else 0), y - 1 - j, FIRE[k])


def dark_smoke(I, x, y, f, **kw):
    old = V2.SMOKE
    V2.SMOKE = [(87, 114, 119), (57, 74, 80), (32, 46, 55)]
    smoke(I, x, y, f, **kw)
    V2.SMOKE = old


def column(I, tx, ty, z0, z1):
    x, yb = I.P(tx, ty, z0)
    yt = yb - (z1 - z0)
    cols = [SAND[4], SAND[3], SAND[2], SAND[1]]
    for yy in range(int(yt), int(yb) + 1):
        for i in range(-2, 2):
            c = cols[i + 2]
            if (yy - int(yt)) < 2 or int(yb) - yy < 2:                # capital and base
                c = SAND[3] if i < 0 else SAND[1]
            I.px(x + i, yy, c)
        if (yy - int(yt)) < 2 or int(yb) - yy < 2:
            I.px(x - 3, yy, SAND[2]); I.px(x + 2, yy, SAND[0])
    for i in range(-3, 3): I.px(x + i, int(yt) + 2, SAND[0])           # shadow under the capital


def sandstone(lit):
    def f(u, v, x, y):
        row = int(v) // 4
        off = 4 if row % 2 else 0
        if int(v) % 4 == 0: return SAND[1] if lit else SAND[0]
        if int(u + off) % 8 == 0: return SAND[1] if lit else SAND[0]
        if lit: return SAND[3] if hsh(int((u + off) / 8), row) > 0.25 else SAND[2]
        return SAND[2] if hsh(int((u + off) / 8), row) > 0.3 else SAND[1]
    return f


def red_tiles(lit):
    def f(x, y, uv):
        u, v = uv
        r = int(v * 7); k = v * 7 - r
        if v > 0.95: return TILE[0]
        if int(u + (2 if r % 2 else 0)) % 4 == 0: return TILE[1]
        if k > 0.75: return TILE[1]
        c = TILE[3] if lit else TILE[2]
        if k < 0.3 and int(u) % 4 == 1: c = TILE[4] if lit else TILE[3]
        return c
    return f


# ----------------------------------------------------------------------------- torre
def torre(f):
    I = Iso(1, 74)
    I.box(0.1, 0.1, 0.9, 0.9, 0, 4, stone_wall(True), stone_wall(False))
    x0, y0, x1, y1 = 0.2, 0.2, 0.8, 0.8
    I.box(x0, y0, x1, y1, 4, 32, stone_wall(True), stone_wall(False))
    L = (x1 - x0) * 16 * 1.118
    def door(u, v, w, h):
        if v > h - 2 and abs(u - w / 2) > w / 2 - 1.5: return None     # rounded top
        if u < 1 or u >= w - 1 or v >= h - 1: return WOOD[0]
        return WOOD[3] if int(u) % 2 else WOOD[2]
    I.wall_paint(x0, y0, x1, y1, 4, 32, 'left', L / 2 - 3, L / 2 + 3, 0, 9, door)
    glow = FIRE[3] if f % 3 else FIRE[2]
    for side in ('left', 'right'):
        I.wall_paint(x0, y0, x1, y1, 4, 32, side, L / 2 - 1, L / 2 + 1, 13, 20,
                     lambda u, v, w, h: glow if side == 'left' and 2 < v < 5 else STONE[0])
    # brackets under the platform
    for (tx, ty) in ((x0, y1), ((x0 + x1) / 2, y1), (x1, y1), (x1, (y0 + y1) / 2), (x1, y0)):
        a = I.P(tx, ty, 28); b = I.P(tx + (0.12 if tx == x1 else 0), ty + (0.12 if ty == y1 else 0), 32)
        I.line(a, b, WOOD[2])
    # overhanging wooden fighting platform with shields
    px0, py0, px1, py1 = 0.06, 0.06, 0.94, 0.94
    I.box(px0, py0, px1, py1, 32, 41, planks_v(True), planks_v(False))
    Lp = (px1 - px0) * 16 * 1.118
    def shield(u, v, w, h):
        d = ((u - w / 2) / (w / 2)) ** 2 + ((v - h / 2) / (h / 2)) ** 2
        if d > 1: return None
        if d > 0.55: return WOOD[1]
        if d < 0.12: return BONEC
        return TEAM[2] if u < w / 2 else TEAM[1]
    for k in (0.22, 0.62):
        I.wall_paint(px0, py0, px1, py1, 32, 41, 'left', Lp * k, Lp * k + 6, 1, 8, shield)
    I.wall_paint(px0, py0, px1, py1, 32, 41, 'right', Lp * 0.4, Lp * 0.4 + 6, 1, 8, shield)
    apex = pyramid_roof(I, px0, py0, px1, py1, 41, 58, over=0.06, lit_fn=thatch(True), shade_fn=thatch(False))
    I.outline()
    pennant(I, apex[0], apex[1], f, pole=9, L=7, h=4)
    I.outline()
    return I


# ----------------------------------------------------------------------------- templo
def templo(f):
    I = Iso(2, 64)
    I.box(0.08, 0.08, 1.92, 1.92, 0, 2, sandstone(True), sandstone(False))
    I.box(0.2, 0.2, 1.8, 1.8, 2, 4, sandstone(True), sandstone(False))
    # cella
    x0, y0, x1, y1 = 0.5, 0.35, 1.5, 1.25
    I.box(x0, y0, x1, y1, 4, 22, sandstone(True), sandstone(False))
    Lg = (x1 - x0) * 16 * 1.118
    glow = FIRE[2] if f % 4 < 2 else FIRE[3]
    I.wall_paint(x0, y0, x1, y1, 4, 22, 'left', Lg / 2 - 4, Lg / 2 + 4, 0, 12,
                 lambda u, v, w, h: SAND[0] if (u < 1 or u >= w - 1 or v >= h - 1) else
                 ((16, 20, 31) if v > 4 else (glow if 1 < u < w - 2 and v < 2 else (52, 28, 39))))
    # pediment roof over the cella and the porch, turned to the viewer
    rx0, ry0, rx1, ry1 = 0.42, 0.28, 1.58, 1.72
    def pediment(x, y):
        cx, cy = I.P((rx0 + rx1) / 2, ry1, 27)
        d = math.hypot((x + 0.5 - cx) / 1.0, (y + 0.5 - cy) / 1.0)
        if d < 2.2: return TEAM[3] if d < 1.2 else TEAM[2]
        if d < 3.3: return TEAM[1] if (int(math.degrees(math.atan2(y - cy, x - cx))) // 30) % 2 else None
        return SAND[3] if (x + y) % 5 else SAND[2]
    # entablature: beam over the columns
    I.box(rx0, ry1 - 0.16, rx1, ry1, 20, 23, sandstone(True), sandstone(False))
    gable_roof_y(I, rx0, ry0, rx1, ry1, 23, 34, over=0.1, lit_fn=red_tiles(True), shade_fn=red_tiles(False),
                 gable_fn=pediment)
    I.outline()
    # columns of the porch (front) and along the right side
    for k in range(4):
        column(I, rx0 + 0.1 + k * (rx1 - rx0 - 0.2) / 3, ry1 - 0.08, 4, 20)
    for k in range(1, 3):
        column(I, rx1 - 0.06, ry0 + 0.15 + k * (ry1 - ry0 - 0.3) / 3, 4, 20)
    I.outline()
    # sacred fire in two bronze braziers flanking the porch, on the steps
    for k, (tx, ty) in enumerate(((0.3, 1.86), (1.72, 1.86))):
        bx, by = I.P(tx, ty, 2)
        for j in range(8):
            for i in range(-1, 2):
                I.px(bx + i, by - j, SAND[3] if i < 1 else SAND[1])
        for i in range(-2, 3): I.px(bx + i, by, SAND[1])
        for i in range(-4, 5):
            I.px(bx + i, by - 8, GOLD[1] if abs(i) < 4 else GOLD[0])
        for i in range(-3, 4): I.px(bx + i, by - 9, GOLD[0])
        flame(I, bx, by - 9, (f + k * 3) % FR, big=1.4)
    I.outline()
    for k, (tx, ty) in enumerate(((0.3, 1.86), (1.72, 1.86))):
        bx, by = I.P(tx, ty, 2)
        smoke(I, bx, by - 17, (f + k * 4) % FR, n=3, rise=12, drift=2, size=1.8)
    return I


# ----------------------------------------------------------------------------- ferraria
def ferraria(f):
    I = Iso(2, 70)
    # low workshop
    x0, y0, x1, y1 = 0.15, 0.2, 1.2, 1.05
    I.box(x0 - 0.04, y0 - 0.04, x1 + 0.04, y1 + 0.04, 0, 3, stone_wall(True), stone_wall(False))
    I.box(x0, y0, x1, y1, 3, 15, logs_h(True), logs_h(False))
    L = (x1 - x0) * 16 * 1.118
    I.wall_paint(x0, y0, x1, y1, 3, 15, 'left', L * 0.25, L * 0.25 + 8, 0, 10,
                 lambda u, v, w, h: WOOD[0] if (u < 1 or u >= w - 1 or v >= h - 1) else (WOOD[1] if v > 5 else WOOD[2]))
    I.gable_roof_x(x0, y0, x1, y1, 15, 26, over=0.15, front_fn=thatch(True), back_fn=thatch(False),
                   gable_fn=lambda x, y: WOOD[2] if x % 2 else WOOD[1])
    # forge block with a glowing mouth, and the tall chimney
    fx0, fy0, fx1, fy1 = 1.2, 0.25, 1.75, 1.0
    I.box(fx0, fy0, fx1, fy1, 0, 18, stone_wall(True), stone_wall(False))
    Lf = (fx1 - fx0) * 16 * 1.118
    heat = [FIRE[4], FIRE[3], FIRE[2]]
    def mouth(u, v, w, h):
        if v > h - 2 and abs(u - w / 2) > w / 2 - 2: return None
        if u < 1 or u >= w - 1 or v >= h - 1: return STONE[0]
        k = (int(u) + int(v) + f) % 5
        return heat[0] if v < 2 and 2 < u < w - 3 else (heat[1] if k else heat[2])
    I.wall_paint(fx0, fy0, fx1, fy1, 0, 18, 'left', Lf / 2 - 4, Lf / 2 + 4, 3, 10, mouth)
    cx0, cy0, cx1, cy1 = 1.33, 0.38, 1.62, 0.72
    I.box(cx0, cy0, cx1, cy1, 18, 46, stone_wall(True), stone_wall(False))
    I.box(cx0 - 0.04, cy0 - 0.04, cx1 + 0.04, cy1 + 0.04, 44, 47, stone_wall(True), stone_wall(False),
          top=lambda x, y: STONE[0])
    I.outline()
    tx_, ty_ = I.P((cx0 + cx1) / 2, (cy0 + cy1) / 2, 47)
    # yard: anvil on a stump with a red-hot bar and sparks, quench barrel, weapon rack, coal
    ax, ay = I.P(1.3, 1.8, 0)
    for j in range(5):
        for i in range(-2, 3):
            I.px(ax + i, ay - j, WOOD[4] if i < 0 else WOOD[3])
    anvil = ["SSSSSSS.",
             ".SSSSSSS",
             "..SSSS..",
             "..SSSS..",
             ".SSSSSS."]
    for j, row in enumerate(anvil):
        for i, ch in enumerate(row):
            if ch == 'S': I.px(ax - 4 + i, ay - 10 + j, IRON[1] if j < 2 and i < 5 else IRON[0])
    for i in range(-1, 3): I.px(ax + i, ay - 11, [FIRE[3], FIRE[4], FIRE[3], FIRE[2]][i + 1] if f % 2 == 0 else FIRE[2])
    barrel(I, 1.9, 1.15)
    bx, by = I.P(1.9, 1.15, 7)
    for i in range(-2, 3): I.px(bx + i, by, (90, 140, 170) if i < 1 else (57, 90, 120))
    # weapon rack against the workshop: swords and an axe
    ra, rb = I.P(0.22, 1.25, 9), I.P(0.62, 1.25, 9)
    post(I, 0.22, 1.25, 0, 10, w=1); post(I, 0.62, 1.25, 0, 10, w=1)
    I.line(ra, rb, WOOD[3])
    for k in range(4):
        t = (k + 0.6) / 4.2
        x = ra[0] + (rb[0] - ra[0]) * t; y = ra[1] + (rb[1] - ra[1]) * t
        gy = I.P(0.22 + 0.4 * t, 1.25, 0)[1]
        for yy in range(int(y) - 3, int(gy)):
            I.px(x, yy, IRON[2] if yy < y + 4 else IRON[1])
        I.px(x - 1, int(y) + 4, WOOD[2]); I.px(x + 1, int(y) + 4, WOOD[2])        # cross-guard
    # coal heap
    cxh, cyh = I.P(0.75, 1.7, 0)
    for j in range(4):
        for i in range(-4 + j, 5 - j):
            I.px(cxh + i, cyh - j, STONE[0] if (i + j) % 3 else STONE[1])
    I.outline()
    # sparks off the anvil on the first frames (hammer blows), smoke from the chimney
    if f in (0, 1, 4, 5):
        rng = [(-3, -3), (2, -4), (4, -2), (-1, -5), (3, -6), (-4, -1)]
        for k, (dx, dy) in enumerate(rng):
            sc = 1 + (f % 2)
            I.px(ax + 1 + dx * sc, ay - 12 + dy * sc * 0.7, FIRE[4] if k % 2 else FIRE[3])
            if sc == 1: I.px(ax + 1 + dx * 2, ay - 12 + dy * 1.4, FIRE[2])
    dark_smoke(I, tx_, ty_ - 2, f, n=4, rise=24, drift=6, size=3.4)
    sign(I, 0.2, 1.8, 'anvil', z=13, f=f)
    return I


# ----------------------------------------------------------------------------- biblioteca
def biblioteca(f):
    I = Iso(2, 70)
    cx, cy, r = 0.95, 0.95, 0.62
    disc(I, cx, cy, r + 0.08, 0, lambda x, y: STONE[3])
    cylinder(I, cx, cy, r + 0.08, 0, 4,
             lambda s, v, nx, x, y: STONE[1] if int(v) == 0 else (STONE[4] if nx < 0 else STONE[3]) if int(s) % 5 else STONE[2])
    candle = [FIRE[3], FIRE[2], FIRE[3], FIRE[4], FIRE[3], FIRE[2], FIRE[3], FIRE[3]]

    def wall(s, v, nx, x, y):
        v -= 4
        # door, front-left
        if abs(s + 6) < 3 and v < 10:
            if abs(s + 6) > 2.2 or v > 9: return WOOD[0]
            return WOOD[3] if int(s) % 2 else WOOD[2]
        # windows with candle light
        for k, wc in enumerate((-15, 3, 12)):
            if abs(s - wc) < 1.8 and 6 < v < 13:
                if abs(s - wc) > 1.0 or v > 12.2: return WOOD[1]
                return candle[(f + k * 3) % FR] if v < 10 else FIRE[2]
        if int(v) == 15: return WOOD[2]                                       # timber band under the eaves
        c = WASH[3] if nx < 0.15 else (WASH[2] if nx < 0.6 else WASH[1])
        if hsh(int(s / 3), int(v / 3)) > 0.88: c = WASH[1] if nx < 0.45 else WASH[0]
        return c
    cylinder(I, cx, cy, r, 4, 22, wall)
    # slate cone roof
    def slate(s, h, nx):
        band = int(h * 9)
        if (h * 9 - band) > 0.8: return SLATE[1]
        c = SLATE[4] if nx < -0.3 else (SLATE[3] if nx < 0.4 else SLATE[2])
        if int(s / 3 + band * 1.5) % 3 == 0: c = SLATE[2] if nx < 0.4 else SLATE[1]
        return c
    apex = cone(I, cx, cy, r + 0.14, 22, 44, slate)
    I.outline()
    # golden finial and pennant
    pennant(I, apex[0], apex[1] + 1, f, pole=7, L=6, h=3)
    for dx, dy in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)):
        I.px(apex[0] + dx, apex[1] - 3 + dy, GOLD[2] if dx + dy < 0 else GOLD[1])
    # sundial
    sx, sy = I.P(1.75, 1.45, 0)
    for j in range(6):
        for i in range(-1, 2): I.px(sx + i, sy - j, STONE[4] if i < 1 else STONE[3])
    for i in range(-4, 5):
        for j in range(-2, 2):
            if (i / 4.5) ** 2 + (j / 2) ** 2 <= 1: I.px(sx + i, sy - 7 + j, STONE[5] if j < 0 else STONE[4])
    I.line((sx, sy - 7), (sx + 2, sy - 11), INK)
    I.line((sx, sy - 7), (sx - 4 + (f // 2) % 3, sy - 6), STONE[2])                 # shadow line
    # scroll rack: shelves of rolled scrolls
    rx, ry = I.P(0.4, 1.75, 0)
    for j in range(10):
        I.px(rx - 5, ry - j, WOOD[3]); I.px(rx + 5, ry - j, WOOD[2])
    for shelf in (0, 4, 8):
        for i in range(-5, 6): I.px(rx + i, ry - shelf, WOOD[2])
        if shelf < 8:
            for i in range(-4, 5, 2):
                I.px(rx + i, ry - shelf - 1, BONEC); I.px(rx + i, ry - shelf - 2, SAND[2])
                I.px(rx + i + 1, ry - shelf - 1, SAND[2])
    I.outline()
    sign(I, 1.35, 1.95, 'scroll', z=13, f=f)
    return I


ALL = {'torre': (torre, 1), 'templo': (templo, 2), 'ferraria': (ferraria, 2), 'biblioteca': (biblioteca, 2)}

if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for k in (sys.argv[2:] or list(ALL)):
        fn, n = ALL[k]
        im = V2.strip(fn, n)
        im.save(f'{out}/bld_humanos_{k}.png')
        print(k, im.size)
