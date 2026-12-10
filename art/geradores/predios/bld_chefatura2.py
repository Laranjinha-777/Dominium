"""Chefatura buildings v2 - each one with a silhouette and a key prop of its own, so they are
told apart from the other human buildings at a glance (all the tribal ones are closed thatch
halls with a gable along x):
  Arquearia : OPEN shooting shed, single-slope (lean-to) roof of reddish wooden shingles,
              bows hung inside on the back wall; in the yard a row of three big targets with
              the tribe's rings; an arrow flies into the middle one.
  Estabulo  : a BARN turned with its gable to the viewer (ridge along y), big barn double
              door and hay loft hatch; a fenced corral with two horses; a tall conical haystack."""
import sys, os, math
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from iso import *
from bld_all import post, barrel, sack, BONEC
import bld_v2 as V2
from bld_v2 import FR, wave_banner, sign, blend
from bld_chefatura import (bow_on_wall, quiver_barrel, target, arrow, hay_bale, rail_fence,
                           horse_frames, paste_sprite, trough, HAY, IRONC)

SHINGLE = [WOOD[0], WOOD[1], WOOD[2], THATCH[1], WOOD[3], (173, 119, 87)]


# ----------------------------------------------------------------------------- geometry
def lean_roof(I, x0, y0, x1, y1, z_hi, z_lo, over=0.15):
    """Single-slope roof, high at the back (y0) and low at the front (y1), wooden shingles."""
    s = (z_hi - z_lo) / (y1 - y0)
    xa, xb, ya, yb = x0 - over, x1 + over, y0 - over, y1 + over
    zA, zB = z_hi + s * over, z_lo - s * over
    A, B, C, D = I.P(xa, ya, zA), I.P(xb, ya, zA), I.P(xb, yb, zB), I.P(xa, yb, zB)
    m = I.poly([A, B, C, D])
    eu = (B[0] - A[0], B[1] - A[1]); ev = (D[0] - A[0], D[1] - A[1])
    rows = 4

    def fn(x, y):
        u, v = I.face_uv(x, y, A, eu, ev)
        u *= math.hypot(*eu)
        r = int(v * rows)
        k = v * rows - r
        off = 3 if r % 2 else 0
        if k > 0.78: return SHINGLE[1]                                # shadow under each row
        if int(u + off) % 6 == 0: return SHINGLE[2]                    # gaps between shingles
        c = SHINGLE[4] if hsh(int((u + off) / 6), r) > 0.35 else SHINGLE[3]
        if k < 0.25: c = SHINGLE[5] if c == SHINGLE[4] else SHINGLE[4]  # light on the top edge
        if v > 0.96: c = SHINGLE[1]
        return c
    I.fill(m, fn)
    # roof thickness: the fascia board along the right edge and the eave
    for t in range(0, 101):
        q = t / 100
        p = (B[0] + (C[0] - B[0]) * q, B[1] + (C[1] - B[1]) * q)
        I.px(p[0], p[1] + 1, WOOD[2]); I.px(p[0], p[1] + 2, WOOD[1])
        e = (D[0] + (C[0] - D[0]) * q, D[1] + (C[1] - D[1]) * q)
        I.px(e[0], e[1] + 1, WOOD[1])
    return A, B, C, D


def gable_roof_y(I, x0, y0, x1, y1, z_eave, z_ridge, over=0.18, lit_fn=None, shade_fn=None, gable_fn=None):
    """Gable roof with the ridge along tile-y, so the gable end faces the viewer (front-left)."""
    xm = (x0 + x1) / 2
    xa, xb, ya, yb = x0 - over, x1 + over, y0 - over, y1 + over
    gable = I.poly([I.P(x0, y1, z_eave), I.P(xm, y1, z_ridge), I.P(x1, y1, z_eave)])
    left = I.poly([I.P(xa, ya, z_eave), I.P(xm, ya, z_ridge), I.P(xm, yb, z_ridge), I.P(xa, yb, z_eave)])
    right = I.poly([I.P(xm, ya, z_ridge), I.P(xb, ya, z_eave), I.P(xb, yb, z_eave), I.P(xm, yb, z_ridge)])
    R0, R1 = I.P(xm, ya, z_ridge), I.P(xm, yb, z_ridge)
    if gable_fn: I.fill(gable, gable_fn)
    if lit_fn: I.fill(left, lambda x, y: lit_fn(x, y, I._roof_uv(x, y, R0, R1, I.P(xa, ya, z_eave))))
    if shade_fn: I.fill(right, lambda x, y: shade_fn(x, y, I._roof_uv(x, y, R0, R1, I.P(xb, ya, z_eave))))
    # the roof's front edge (bargeboards) over the gable
    for a, b in ((I.P(xa, yb, z_eave), R1), (R1, I.P(xb, yb, z_eave))):
        I.line((a[0], a[1] + 1), (b[0], b[1] + 1), WOOD[3])
    return R1


# ----------------------------------------------------------------------------- arquearia
def bow_rack(I, tx, ty, n=3):
    """Two posts and a bar with strung bows hanging from it, out in the yard."""
    L = 0.55
    post(I, tx, ty, 0, 14, w=2); post(I, tx + L, ty, 0, 14, w=2)
    a, b = I.P(tx, ty, 13), I.P(tx + L, ty, 13)
    I.line(a, b, WOOD[4]); I.line((a[0], a[1] + 1), (b[0], b[1] + 1), WOOD[2])
    for k in range(n):
        t = (k + 0.7) / (n + 0.4)
        x = a[0] + (b[0] - a[0]) * t; y = a[1] + (b[1] - a[1]) * t + 1
        for j in range(11):
            bulge = 2.4 * (1 - ((j - 5) / 5) ** 2)
            I.px(x + bulge, y + j, THATCH[4] if j < 5 else THATCH[3])
            if 0 < j < 10: I.px(x, y + j, BONEC)


def arquearia(f):
    I = Iso(3, 66)
    x0, y0, x1, y1 = 0.2, 0.2, 2.15, 0.8                 # open shed along the back
    zh, zl = 28, 23
    s = (zh - zl) / (y1 - y0)
    # dirt floor
    I.fill(I.poly([I.P(x0, y0), I.P(x1, y0), I.P(x1, y1), I.P(x0, y1)]),
           lambda x, y: DIRT[1] if (x * 3 + y * 7) % 11 else DIRT[0])
    # back wall, seen from inside (in the roof's shade), with bows and quivers hung on it
    bx0, by0 = I.P(x0, y0, 0)
    back = I.poly([I.P(x0, y0, 0), I.P(x1, y0, 0), I.P(x1, y0, zh), I.P(x0, y0, zh)])

    def back_fn(x, y):
        tx = x0 + (x + 0.5 - bx0) / 16
        z = I.P(tx, y0, 0)[1] - (y + 0.5)
        u = (tx - x0) * 16                                            # px along the wall
        if int(u) % 4 == 0: return WOOD[0]
        c = WOOD[2] if int(u / 4) % 2 else WOOD[1]
        # bows: one every 7 px, from z 3 to 14
        k = u % 7
        if 2 <= z <= 13 and 1 <= u <= (x1 - x0) * 16 - 3:
            zc, hh = 7.5, 5.5
            bulge = 2.3 * (1 - ((z - zc) / hh) ** 2)
            if abs(k - 1 - bulge) < 0.7: return THATCH[4] if z < zc else THATCH[3]
            if abs(k - 1) < 0.5 and 2.5 < z < 12.5: return BONEC
        return c
    I.fill(back, back_fn)
    # left side wall, inner face
    I.fill(I.poly([I.P(x0, y0, 0), I.P(x0, y1, 0), I.P(x0, y1, zl), I.P(x0, y0, zh)]),
           lambda x, y: WOOD[1] if x % 3 else WOOD[0])
    # things inside: arrow barrels and a bench
    quiver_barrel(I, 1.85, 0.5)
    # right side wall (outer face, front-right) - closed, trapezoid under the slope
    rw = I.poly([I.P(x1, y1, 0), I.P(x1, y0, 0), I.P(x1, y0, zh), I.P(x1, y1, zl)])
    I.fill(rw, lambda x, y: WOOD[1] if x % 3 == 0 else (WOOD[3] if (x // 3) % 2 else WOOD[2]))
    # stone footing under the right wall
    I.box(x1 - 0.02, y0, x1 + 0.04, y1, 0, 3, stone_wall(True), stone_wall(False))
    # front posts holding the roof
    for px_ in (x0 + 0.03, (x0 + x1) / 2, x1 - 0.02):
        post(I, px_, y1, 0, zl, lit=True, w=2)
    lean_roof(I, x0, y0, x1, y1, zh, zl, over=0.1)
    I.outline()
    # the range: three big targets in a row on the right, facing the shooting line
    tgts = [(2.55, 1.2), (2.5, 1.85), (2.45, 2.5)]
    centers = []
    for tx, ty in tgts:
        cx, cy = target(I, tx, ty, z=11, r=7)
        centers.append((cx, cy))
        I.outline()
    for (cx, cy), offs in zip(centers, (((-2, -2), (2, 1)), ((1, -3),), ((-2, 2), (2, -1)))):
        for dx, dy in offs:
            arrow(I, cx + dx, cy + dy, math.radians(-12), L=6, stuck=True)
    # shooting line: a quiver stuck in the ground and a straw mark, sign and banner
    mx, my = I.P(0.55, 2.2, 0)
    for i in range(-6, 7):
        I.px(mx + i, my + i * 0.5, THATCH[3] if i % 2 else THATCH[2])
    bow_rack(I, 0.3, 1.45)
    I.outline()
    # an arrow flying from the shooting line into the middle target, then quivering in it
    sx, sy = I.P(0.7, 2.25, 12)
    ex, ey = centers[1]
    if f < 4:
        t = (f + 1) / 4
        ax = sx + (ex - sx) * t
        ay = sy + (ey - sy) * t - math.sin(math.pi * t) * 7
        dydt = (ey - sy) - math.cos(math.pi * t) * math.pi * 7
        arrow(I, ax, ay, math.atan2(dydt, ex - sx), L=7)
    else:
        wob = [2, -1, 1, 0][f - 4]
        arrow(I, ex, ey, math.radians(-10 + wob * 8), L=6, stuck=True)
    wave_banner(I, x1 + 0.05, y0 + 0.05, 40, f, h=10, w=7)
    sign(I, 1.05, 2.75, 'bow', z=13, f=f)
    I.outline()
    return I


# ----------------------------------------------------------------------------- estabulo
def haystack(I, tx, ty, r=8, h=20):
    """Tall conical haystack on a pole, tied with two ropes."""
    x, y = I.P(tx, ty, 0)
    for j in range(h + 1):
        hw = r * (1 - j / h) ** 0.75 + (0.6 if j < 3 else 0)
        for i in range(-int(math.ceil(hw)), int(math.ceil(hw)) + 1):
            if abs(i) > hw: continue
            c = HAY[3] if i < -hw * 0.25 else HAY[2]
            if i > hw * 0.45: c = HAY[1]
            if hsh(i, j) > 0.82: c = HAY[4] if i < 0 else HAY[2]
            if j in (6, 13) : c = WOOD[2] if i > 0 else WOOD[3]           # ropes
            if j < 1: c = HAY[1]
            I.px(x + i, y - j, c)
    I.line((x, y - h), (x, y - h - 4), WOOD[3])
    for k in range(5):                                                  # loose straws at its foot
        I.px(x - r - 1 + k * 4, y + 1, HAY[3])


def estabulo(f):
    I = Iso(3, 66)
    # barn: gable to the viewer
    x0, y0, x1, y1 = 0.15, 0.25, 1.5, 1.95
    I.box(x0 - 0.05, y0 - 0.05, x1 + 0.05, y1 + 0.05, 0, 3, stone_wall(True), stone_wall(False))
    I.box(x0, y0, x1, y1, 3, 17, planks_v(True, w=3), planks_v(False, w=3))
    Lg = (x1 - x0) * 16 * 1.118                                          # gable wall length
    Lr = (y1 - y0) * 16 * 1.118

    def barn_door(u, v, w, h):
        if u < 1 or u >= w - 1 or v >= h - 1: return WOOD[0]
        if abs(u - w / 2) < 0.6: return WOOD[0]                          # two leaves
        half = (u - 1) % (w / 2 - 1) / (w / 2 - 1)
        if abs(half * (h - 2) - v) < 0.9 or abs((1 - half) * (h - 2) - v) < 0.9: return WOOD[5]
        if int(v) in (1, h - 3): return WOOD[5]
        return TEAM[2] if u < w / 2 else TEAM[1]                         # painted in the tribe's colour
    I.wall_paint(x0, y0, x1, y1, 3, 17, 'left', Lg / 2 - 7, Lg / 2 + 7, 0, 13, barn_door)
    # small windows on the long right wall
    def win(u, v, w, h):
        if u < 1 or u >= w - 1 or v < 1 or v >= h - 1: return WOOD[1]
        return (16, 20, 31)
    for k in (0.2, 0.55):
        I.wall_paint(x0, y0, x1, y1, 3, 17, 'right', Lr * k, Lr * k + 6, 7, 12, win)

    def gable_planks(x, y):
        return WOOD[4] if x % 3 else WOOD[3]
    R1 = gable_roof_y(I, x0, y0, x1, y1, 17, 34, over=0.18, lit_fn=thatch(True), shade_fn=thatch(False),
                      gable_fn=gable_planks)
    # hay loft hatch in the gable, hay sticking out
    hx, hy = I.P((x0 + x1) / 2, y1, 24)
    for j in range(-3, 4):
        for i in range(-3, 4):
            edge = abs(i) == 3 or abs(j) == 3
            I.px(hx + i, hy + j, WOOD[0] if edge else (HAY[3] if (i + j) % 2 else HAY[2]))
    for i in range(-2, 3): I.px(hx + i, hy + 4, HAY[3] if i % 2 else HAY[4])
    I.outline()
    # corral on the right with two horses: back rails, horses, front rails
    cx0, cy0, cx1, cy1 = 1.8, 0.2, 2.9, 2.45
    rail_fence(I, (cx0, cy0), (cx1, cy0), lit=False)
    rail_fence(I, (cx0, cy0), (cx0, cy1), lit=True)
    trough(I, 2.15, 0.45, L=0.55)
    I.outline()
    h1 = horse_frames('alazao', 'sw'); h2 = horse_frames('tordilho', 'se')
    p1 = I.P(2.4, 0.75, 0); p2 = I.P(2.45, 1.8, 0)
    paste_sprite(I, h1[f], p1[0], p1[1])                                # standing, tail and head move a little
    paste_sprite(I, h2[(f + 4) % 10], p2[0], p2[1])                     # standing, out of step
    rail_fence(I, (cx0, cy1), (cx1, cy1), lit=True)
    rail_fence(I, (cx1, cy0), (cx1, cy1), lit=False)
    I.outline()
    # haystack in front of the barn
    haystack(I, 0.65, 2.55, r=8, h=20)
    I.outline()
    sign(I, 1.55, 2.6, 'shoe', z=13, f=f)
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
