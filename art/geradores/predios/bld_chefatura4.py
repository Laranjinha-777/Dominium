"""Chefatura buildings, polished (v4): same silhouettes as v3, with more care and detail.
  Torre      : quoins and moss on the stone shaft, arched studded door with steps and a burning
               torch, cross-shaped arrow slit, thick corbels, hoarding with beams, a window with
               an archer's helmet peeking out, bigger shields, team banner on the right face.
  Templo     : three steps, slim fluted columns with capitals, frieze with triglyphs, centred sun
               disc with golden rays on the pediment, golden acroteria, ridge tiles, glowing
               doorway, bronze tripod braziers, cypress, laurel bush and amphorae.
  Ferraria   : quoins, ledge and crown on the chimney, brick-lined forge mouth with live fire,
               pumping bellows, big anvil with horn + red-hot bar + sparks + hammer, quench barrel
               with steam, sword rack with a team shield, iron ingots, coal with a shovel,
               lit window and door on the workshop.
  Biblioteca : timber-framed whitewashed rotunda on a stone plinth, arched windows with team
               shutters and candle light, arched double door with a lantern, team frieze under
               the eaves, slate cone with a dark rim and a golden finial, lectern with an open
               book (page turns), scroll cabinet with pigeonholes, sundial on a column, flowers."""
import sys, os, math
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from iso import *
from bld_all import post, barrel, BONEC
import bld_v2 as V2
from bld_v2 import FR, sign, smoke, blend, GOLD, IRON
from bld_chefatura import HAY, IRONC
from bld_chefatura2 import gable_roof_y
from bld_chefatura3 import (cylinder, disc, cone, pyramid_roof, pennant, flame, dark_smoke, sandstone,
                            red_tiles, SAND, TILE, SLATE, WASH, INK)

SKIN = (192, 148, 115)
FLOWERS = [(255, 248, 196), GOLD[2], (222, 158, 65)]


# ----------------------------------------------------------------------------- shared bits
def stone_quoins(lit, Lw, moss=True):
    base = stone_wall(lit)
    def f(u, v, x, y):
        row = int(v) // 3
        long_ = row % 2 == 0
        if u < (2.2 if long_ else 1.1) or u > Lw - (1.1 if long_ else 2.2):
            if int(v) % 3 == 0: return STONE[1]
            return STONE[4] if lit else STONE[3]
        c = base(u, v, x, y)
        if moss and v < 6 and hsh(int(u / 2), int(v)) > 0.72 - 0.05 * (6 - v):
            return GREEN[2] if lit else GREEN[1]
        return c
    return f


def wall_pt(I, x0, y0, x1, y1, side, u, z):
    """Screen point of a wall coordinate (u px along the wall, z height)."""
    if side == 'left':
        L = (x1 - x0) * 16 * 1.118
        return I.P(x0 + (x1 - x0) * u / L, y1, z)
    L = (y1 - y0) * 16 * 1.118
    return I.P(x1, y1 - (y1 - y0) * u / L, z)


def tuft(I, x, y, n=3):
    for k in range(n):
        dx = k * 2 - n + 1
        I.px(x + dx, y, GREEN[2]); I.px(x + dx, y - 1, GREEN[3] if k % 2 else GREEN[2])
        if k % 2 == 0: I.px(x + dx, y - 2, GREEN[3])


def pebble(I, x, y):
    I.px(x, y, STONE[4]); I.px(x + 1, y, STONE[3]); I.px(x, y - 1, STONE[5])


def bush(I, x, y, r=3, flowers=True, seed=0):
    for j in range(-r, r + 1):
        for i in range(-r - 1, r + 2):
            if (i / (r + 1)) ** 2 + (j / r) ** 2 > 1: continue
            c = GREEN[2] if i + j < 0 else GREEN[1]
            if i + j < -r: c = GREEN[3]
            I.px(x + i, y - r + j, c)
    if flowers:
        for k in range(4):
            a = hsh(seed, k) * 6.28
            I.px(x + math.cos(a) * r * 0.8, y - r + math.sin(a) * r * 0.6, FLOWERS[k % 3])


def fire2(I, x, y, f, w=3, h=9, seed=0):
    """Tongued flame standing on (x, y): red edge, orange body, yellow-white core; flickers per frame."""
    for i in range(-w, w + 1):
        base = h * (1 - (abs(i) / (w + 0.8)) ** 2)
        tip = base * (0.7 + 0.45 * hsh(i * 7 + seed, f))
        for j in range(int(tip + 0.5)):
            sway = int(round(math.sin(f * 0.8 + j * 0.6 + seed) * j / h * 1.3))
            r = max(abs(i) / (w + 0.5), j / max(tip, 1))
            c = FIRE[1] if r > 0.78 else (FIRE[2] if r > 0.52 else (FIRE[3] if r > 0.28 else FIRE[4]))
            if j >= tip - 1.2 and j > 2: c = FIRE[0] if r > 0.9 else c
            I.px(x + i + sway, y - j, c)


def flagstones(I, pts):
    """Irregular paving stones centred on screen points."""
    for k, (x, y) in enumerate(pts):
        w = 2 + (k % 2)
        for i in range(-w, w + 1):
            I.px(x + i, y, STONE[3] if i < w else STONE[2])
            if abs(i) < w: I.px(x + i, y - 1, STONE[5] if i < 0 else STONE[4])
        I.px(x + w + 1, y, GREEN[2])


# ----------------------------------------------------------------------------- torre
def torre(f):
    I = Iso(1, 82)
    # rubble plinth
    I.box(0.08, 0.08, 0.92, 0.92, 0, 5, stone_quoins(True, 15, moss=True), stone_quoins(False, 15, moss=True))
    x0, y0, x1, y1 = 0.2, 0.2, 0.8, 0.8
    L = (x1 - x0) * 16 * 1.118
    I.box(x0, y0, x1, y1, 5, 32, stone_quoins(True, L, moss=False), stone_quoins(False, L, moss=False))
    band = lambda lit: (lambda u, v, x, y: (STONE[5] if lit else STONE[4]) if v > 0.8 else (STONE[3] if lit else STONE[2]))
    I.box(x0 - 0.03, y0 - 0.03, x1 + 0.03, y1 + 0.03, 25, 27, band(True), band(False), top=lambda x, y: STONE[5])

    def door(u, v, w, h):
        r = w / 2
        if v > h - r:                                                   # round arch
            d = math.hypot(u - w / 2 + 0.5, v - (h - r))
            if d > r: return None
            if d > r - 1.2: return STONE[5]
        elif u < 1 or u >= w - 1: return STONE[5]
        if int(u) == int(w / 2) and v < h - 2: return WOOD[1]
        if int(v) in (2, 6): return WOOD[1]                             # iron bands
        if int(u) % 2 == 1 and int(v) in (2, 6): return STONE[3]
        return WOOD[4] if u < w / 2 else WOOD[3]
    I.wall_paint(x0, y0, x1, y1, 5, 32, 'left', L / 2 - 4, L / 2 + 4, 0, 11, door)
    # cross arrow slit with a light stone frame, both faces
    def slit(u, v, w, h):
        cx, cy = w / 2 - 0.5, h / 2
        if abs(u - cx) < 0.6 or (abs(v - cy) < 0.6 and abs(u - cx) < 2): return STONE[0]
        if abs(u - cx) < 1.6 or (abs(v - cy) < 1.6 and abs(u - cx) < 3): return STONE[5]
        return None
    I.wall_paint(x0, y0, x1, y1, 5, 32, 'left', L / 2 - 3, L / 2 + 3, 11.5, 19.5, slit)
    # team banner hanging on the right face
    def banner(u, v, w, h):
        if v < 3 and abs(u - w / 2 + 0.5) < 3 - v: return None             # swallowtail
        if v >= h - 1: return WOOD[3]
        cx_, cy_ = w / 2 - 0.5, h / 2 + 1
        if (abs(u - cx_) < 0.6 and abs(v - cy_) < 2.6) or (abs(v - cy_ - 0.5) < 0.6 and abs(u - cx_) < 1.6):
            return GOLD[2]
        if u < 1: return TEAM[3]
        return TEAM[2] if u < w / 2 else TEAM[1]
    I.wall_paint(x0, y0, x1, y1, 5, 32, 'right', L / 2 - 3, L / 2 + 3, 12, 28, banner)
    # steps and torch
    sx, sy = wall_pt(I, x0, y0, x1, y1, 'left', L / 2, 5)
    for i in range(-4, 4):
        I.px(sx + i, sy + 1, STONE[5]); I.px(sx + i, sy + 2, STONE[4])
    tx, ty = wall_pt(I, x0, y0, x1, y1, 'left', L / 2 + 6.5, 13)
    I.px(tx, ty, STONE[1]); I.px(tx, ty - 1, WOOD[2]); I.px(tx, ty - 2, WOOD[3])
    flame(I, tx, ty - 2, f, big=0.6)
    # corbels under the platform
    for (cx_, cy_, dx, dy) in ((x0 + 0.05, y1, 0, 0.14), (0.5, y1, 0, 0.14), (x1 - 0.02, y1, 0, 0.14),
                               (x1, 0.5, 0.14, 0), (x1, y0 + 0.05, 0.14, 0)):
        for t in range(6):
            p = I.P(cx_ + dx * t / 5, cy_ + dy * t / 5, 26 + t)
            I.px(p[0], p[1], WOOD[3]); I.px(p[0], p[1] + 1, WOOD[1])
    # hoarding: planks with a bottom beam, corner posts and a top rail
    px0, py0, px1, py1 = 0.05, 0.05, 0.95, 0.95
    Lp = (px1 - px0) * 16 * 1.118
    def hoard(lit):
        pl = planks_v(lit)
        def fn(u, v, x, y):
            if v < 1.5: return WOOD[1]
            if v > 9.5: return WOOD[5] if lit else WOOD[4]
            if u < 1.5 or u > Lp - 1.5: return WOOD[2]
            return pl(u, v, x, y)
        return fn
    I.box(px0, py0, px1, py1, 32, 43, hoard(True), hoard(False))
    peek = [0, 0, 1, 1, 1, 0, -1, -1][f]
    def window(u, v, w, h):
        if u < 1 or u >= w - 1 or v < 1: return WOOD[1]
        hx = w / 2 - 0.5 + peek
        if abs(u - hx) < 1.6 and v > h - 2.2: return STONE[5] if u < hx else STONE[4]   # helmet
        if abs(u - hx) < 1.1 and h - 3.2 < v <= h - 2.2: return SKIN                     # face
        return (16, 20, 31)
    I.wall_paint(px0, py0, px1, py1, 32, 43, 'left', Lp / 2 - 2.5, Lp / 2 + 2.5, 2, 8.5, window)
    def shield(u, v, w, h):
        d = ((u - w / 2) / (w / 2)) ** 2 + ((v - h / 2) / (h / 2)) ** 2
        if d > 1: return None
        if d > 0.6: return WOOD[4] if u < w / 2 else WOOD[2]
        if d < 0.1: return GOLD[2]
        if abs(u - w / 2) < 0.6: return BONEC
        return TEAM[2] if u < w / 2 else TEAM[1]
    for k in (0.4, Lp - 5.9):
        I.wall_paint(px0, py0, px1, py1, 32, 43, 'left', k, k + 5.5, 2, 9.5, shield)
    for k in (Lp * 0.25 - 2.75, Lp * 0.75 - 2.75):
        I.wall_paint(px0, py0, px1, py1, 32, 43, 'right', k, k + 5.5, 2, 9.5, shield)
    def thatch_fringe(lit):
        t = thatch(lit)
        def fn(x, y, uv):
            u, v = uv
            if v > 0.9: return THATCH[1] if int(u) % 2 else THATCH[2]
            if abs(v - 0.42) < 0.035 or abs(v - 0.7) < 0.03: return THATCH[1] if lit else THATCH[0]   # rope bands
            return t(x, y, uv)
        return fn
    apex = pyramid_roof(I, px0, py0, px1, py1, 43, 61, over=0.05, lit_fn=thatch_fringe(True), shade_fn=thatch_fringe(False))
    fc = I.P(px1 + 0.05, py1 + 0.05, 43)                                   # front hip: bound ridge
    for t in range(1, 30):
        q = t / 30
        x, y = apex[0] + (fc[0] - apex[0]) * q, apex[1] + (fc[1] - apex[1]) * q
        I.px(x, y, THATCH[4] if t % 4 else THATCH[1]); I.px(x + 1, y, THATCH[2])
    for i in range(-1, 2): I.px(apex[0] + i, apex[1] + 1, WOOD[2])
    I.outline()
    pennant(I, apex[0], apex[1], f, pole=9, L=7, h=4)
    # grass and pebbles at the foot
    bx, by = I.P(0.08, 0.92, 0); tuft(I, bx + 1, by + 1)
    bx, by = I.P(0.92, 0.92, 0); tuft(I, bx + 2, by - 1, 2); pebble(I, bx - 4, by + 1)
    dx_, dy_ = I.P(0.5, 0.97, 0)
    flagstones(I, [(dx_ - 1, dy_ + 1)])
    I.outline()
    return I


# ----------------------------------------------------------------------------- templo
def column2(I, tx, ty, z0, z1):
    x, yb = I.P(tx, ty, z0)
    yb = int(round(yb)); yt = int(round(yb - (z1 - z0)))
    shaft = [SAND[4], SAND[3], SAND[2], SAND[1]]
    for yy in range(yt + 2, yb - 1):
        for i in range(-2, 2):
            c = shaft[i + 2]
            if i == 0 and (yy % 2 == 0): c = SAND[3]                        # fluting
            I.px(x + i, yy, c)
    for i in range(-3, 3):                                               # capital (2 rows) and base
        I.px(x + i, yt, SAND[4] if i < 1 else SAND[2]); I.px(x + i, yt + 1, SAND[2] if i < 1 else SAND[1])
        I.px(x + i, yb - 1, SAND[3] if i < 1 else SAND[1]); I.px(x + i, yb, SAND[1] if i < 1 else SAND[0])


def cypress(I, tx, ty, h=24, r=3.2):
    x, y = I.P(tx, ty, 0)
    I.px(x, y, WOOD[2]); I.px(x, y - 1, WOOD[2])
    for j in range(2, h):
        t = (j - 2) / (h - 2)
        hw = r * (math.sin(math.pi * min(1, t * 1.25 + 0.08)) ** 0.8) * (1 - t * 0.5)
        for i in range(-int(math.ceil(hw)), int(math.ceil(hw)) + 1):
            if abs(i) > hw: continue
            c = GREEN[2] if i < 0 else GREEN[1]
            if i < -hw * 0.4 and hsh(i, j) > 0.5: c = GREEN[3]
            if hsh(i * 3, j) > 0.9: c = GREEN[0]
            I.px(x + i, y - j, c)


def amphora(I, tx, ty):
    x, y = I.P(tx, ty, 0)
    rows = [(0, 1), (-1, 2), (-2, 2), (-2, 2), (-1, 1), (0, 0), (-1, 1)]
    for j, (a, b) in enumerate(rows):
        for i in range(a, b + 1):
            I.px(x + i, y - j, TILE[3] if i <= 0 else TILE[2])
    I.px(x - 2, y - 5, TILE[2]); I.px(x + 2, y - 5, TILE[1])


def tripod(I, tx, ty, z, f, seed=0):
    bx, by = I.P(tx, ty, z)
    for dx in (-3, 0, 3):
        I.line((bx + dx * 0.3, by - 6), (bx + dx, by), GOLD[0] if dx >= 0 else GOLD[1])
    for i in range(-3, 4):                                               # bowl
        I.px(bx + i, by - 7, GOLD[1] if i < 0 else GOLD[0])
        if abs(i) < 3: I.px(bx + i, by - 6, GOLD[0])
    I.px(bx - 4, by - 8, GOLD[2]); I.px(bx + 4, by - 8, GOLD[1])
    for i in range(-3, 4): I.px(bx + i, by - 8, FIRE[0] if i % 2 else FIRE[1])   # embers
    fire2(I, bx, by - 9, f, w=3, h=10, seed=seed)
    return bx, by - 9


def templo(f):
    I = Iso(2, 66)
    I.box(0.05, 0.05, 1.95, 1.95, 0, 2, sandstone(True), sandstone(False))
    I.box(0.15, 0.15, 1.85, 1.85, 2, 4, sandstone(True), sandstone(False))
    I.box(0.25, 0.25, 1.75, 1.75, 4, 5, sandstone(True), sandstone(False))
    cypress(I, 1.88, 0.18, h=30, r=4.6)
    x0, y0, x1, y1 = 0.5, 0.35, 1.5, 1.25
    I.box(x0, y0, x1, y1, 5, 23, sandstone(True), sandstone(False))
    Lg = (x1 - x0) * 16 * 1.118
    def doorway(u, v, w, h):
        r = w / 2
        if v > h - r:
            d = math.hypot(u - w / 2 + 0.5, v - (h - r))
            if d > r: return None
            if d > r - 1: return SAND[4]
        elif u < 1 or u >= w - 1: return SAND[4]
        g = [FIRE[3], FIRE[2], FIRE[3], FIRE[4], FIRE[3], FIRE[2], FIRE[2], FIRE[3]][f]
        if v < 3 and 1.5 < u < w - 2.5: return g                         # glow of the inner fire
        if 3 <= v < 5 and 2.5 < u < w - 3.5: return FIRE[1]
        return (52, 28, 39) if v < h - 3 else (16, 20, 31)
    I.wall_paint(x0, y0, x1, y1, 5, 23, 'left', Lg * 0.2 - 4, Lg * 0.2 + 4, 0, 13, doorway)
    # pilasters on the right wall
    Lr = (y1 - y0) * 16 * 1.118
    for k in (0.25, 0.75):
        I.wall_paint(x0, y0, x1, y1, 5, 23, 'right', Lr * k - 1, Lr * k + 1, 0, 18,
                     lambda u, v, w, h: SAND[2] if u < 1 else SAND[1])
    def tbanner(u, v, w, h):
        if v < 2.5 and abs(u - w / 2 + 0.5) < 2.5 - v: return None           # pointed tail
        if v >= h - 1: return GOLD[1]
        if abs(u - w / 2 + 0.5) < 0.6 and 4 < v < h - 3: return GOLD[2]
        if u < 0.9 or u >= w - 0.9: return GOLD[0]
        return TEAM[1] if u < w / 2 else TEAM[0]
    I.wall_paint(x0, y0, x1, y1, 5, 23, 'right', Lr * 0.77 - 2.5, Lr * 0.77 + 2.5, 2, 13, tbanner)
    rx0, ry0, rx1, ry1 = 0.4, 0.28, 1.6, 1.72
    # entablature with a frieze of triglyphs
    bz0, bz1 = 20, 25
    I.box(rx0, ry1 - 0.18, rx1, ry1, bz0, bz1, sandstone(True), sandstone(False))
    def frieze(lit):
        def fn(u, v, w, h):
            if v < 2: return SAND[3] if lit else SAND[2]
            if v >= h - 1: return SAND[4] if lit else SAND[3]
            if int(u) % 5 in (0, 1): return SAND[1] if lit else SAND[0]
            return SAND[4] if lit else SAND[2]
        return fn
    Lb = (rx1 - rx0) * 16 * 1.118
    I.wall_paint(rx0, ry1 - 0.18, rx1, ry1, bz0, bz1, 'left', 0, Lb, 0, bz1 - bz0, frieze(True))
    I.wall_paint(rx0, ry1 - 0.18, rx1, ry1, bz0, bz1, 'right', 0, 0.18 * 16 * 1.118, 0, bz1 - bz0, frieze(False))
    zr = 36
    A, B, C = I.P(rx0, ry1, bz1), I.P(rx1, ry1, bz1), I.P((rx0 + rx1) / 2, ry1, zr)
    gc = ((A[0] + B[0] + C[0]) / 3, (A[1] + B[1] + C[1]) / 3 + 1)
    def pediment(x, y):
        dx, dy = x + 0.5 - gc[0], y + 0.5 - gc[1]
        d = math.hypot(dx, dy)
        if d < 1.3: return GOLD[3] if dx + dy < -0.5 else GOLD[2]
        if d < 2.6: return TEAM[2] if dx < 0 else TEAM[1]
        if d < 3.4: return GOLD[1] if dx + dy < 0 else GOLD[0]
        if (int(x) + 1) % 4 == 0 and dy > 2: return SAND[2]                 # carved dentils
        return SAND[3]
    gable_roof_y(I, rx0, ry0, rx1, ry1, bz1, zr, over=0.1, lit_fn=red_tiles(True), shade_fn=red_tiles(False),
                 gable_fn=pediment)
    # ridge tiles and antefixes along the right eave
    R0, R1 = I.P((rx0 + rx1) / 2, ry0 - 0.1, zr), I.P((rx0 + rx1) / 2, ry1 + 0.1, zr)
    for t in range(0, 41):
        q = t / 40
        x, y = R0[0] + (R1[0] - R0[0]) * q, R0[1] + (R1[1] - R0[1]) * q
        I.px(x, y, TILE[4] if t % 3 else TILE[3]); I.px(x + 1, y, TILE[2])
    for t in range(1, 9):
        q = t / 9
        e = I.P(rx1 + 0.1, ry0 - 0.1 + (ry1 - ry0 + 0.2) * q, bz1)
        I.px(e[0], e[1] + 1, TILE[3]); I.px(e[0], e[1] + 2, TILE[1])
    # golden acroteria at the apex and the two corners of the pediment
    for (px_, py_) in (I.P((rx0 + rx1) / 2, ry1 + 0.1, zr),):
        I.px(px_, py_ - 1, GOLD[2]); I.px(px_ - 1, py_ - 2, GOLD[1]); I.px(px_ + 1, py_ - 2, GOLD[1]); I.px(px_, py_ - 3, GOLD[3])
    I.outline()
    # porch columns: wide middle gap shows the doorway; two more along the right side
    for t in (0.03, 0.25, 0.75, 0.97):
        column2(I, rx0 + 0.04 + (rx1 - rx0 - 0.08) * t, ry1 - 0.09, 5, bz0)
    for t in (0.35, 0.68):
        column2(I, rx1 - 0.07, ry0 + (ry1 - ry0) * t, 5, bz0)
    I.outline()
    # offerings and plants
    bx, by = I.P(1.88, 1.25, 4); bush(I, bx, by, r=3, seed=2)
    I.outline()
    fl = []
    for k, (tx, ty) in enumerate(((0.3, 1.88), (1.75, 1.9))):
        fl.append(tripod(I, tx, ty, 2, (f + k * 3) % FR, seed=k * 5))
    I.outline()
    for k, (x, y) in enumerate(fl):
        smoke(I, x, y - 11, (f + k * 4) % FR, n=3, rise=12, drift=2, size=1.8)
    return I


# ----------------------------------------------------------------------------- ferraria
def anvil_big(I, x, y, f):
    # stump
    for j in range(4):
        for i in range(-3, 4):
            c = WOOD[4] if i < 0 else WOOD[3]
            if i == 3: c = WOOD[2]
            I.px(x + i, y - j, c)
    for i in range(-3, 4): I.px(x + i, y - 4, WOOD[5] if i < 1 else WOOD[4])
    y += 2
    rows = ["..LLLLLLLL..",
            "HMMMMMMMMMM.",
            ".HMMMMMMMM..",
            "....DDDD....",
            "....DDDD....",
            "..DDDDDDDD.."]
    col = {'L': IRON[2], 'M': IRON[1], 'H': IRON[1], 'D': IRON[0]}
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch != '.': I.px(x - 6 + i, y - 12 + j, col[ch])
    hot = [FIRE[4], FIRE[3], FIRE[3], FIRE[2]] if f % 4 < 2 else [FIRE[3], FIRE[2], FIRE[2], FIRE[1]]
    for i, c in enumerate(hot): I.px(x - 1 + i, y - 13, c)
    I.px(x + 3, y - 13, IRON[0]); I.px(x + 4, y - 13, IRON[0])           # tongs
    # hammer leaning on the stump
    I.line((x + 4, y), (x + 6, y - 6), WOOD[4])
    I.px(x + 5, y - 7, IRON[1]); I.px(x + 6, y - 7, IRON[1]); I.px(x + 7, y - 6, IRON[0])
    return x + 1, y - 13


def bellows(I, x, y, f):
    pump = [0, 1, 2, 2, 1, 0, 0, 0][f]
    for dx in (-3, 3):
        for j in range(3): I.px(x + dx, y - j, WOOD[2])
    base = y - 3
    for i in range(-4, 5): I.px(x + i, base, WOOD[3])
    h = 2 + pump
    for j in range(1, h + 1):
        w = 4 - (j * 3) // (h + 1)
        for i in range(-w, w + 1):
            I.px(x + i, base - j, DIRT[2] if (j + (i > 0)) % 2 else DIRT[1])
    for i in range(-4, 5): I.px(x + i, base - h - 1, WOOD[4])
    I.line((x - 4, base - h - 1), (x - 7, base - h - 4), WOOD[4])        # handle
    I.px(x + 5, base - 1, IRON[0]); I.px(x + 6, base - 1, IRON[0])       # nozzle


def ferraria(f):
    I = Iso(2, 76)
    x0, y0, x1, y1 = 0.12, 0.2, 1.15, 1.05
    I.box(x0 - 0.04, y0 - 0.04, x1 + 0.04, y1 + 0.04, 0, 3, stone_wall(True), stone_wall(False))
    I.box(x0, y0, x1, y1, 3, 16, logs_h(True), logs_h(False))
    L = (x1 - x0) * 16 * 1.118
    def door(u, v, w, h):
        if u < 1 or u >= w - 1 or v >= h - 1: return WOOD[0]
        if int(v) in (2, 6): return WOOD[1]
        return WOOD[3] if int(u) % 2 else WOOD[2]
    I.wall_paint(x0, y0, x1, y1, 3, 16, 'left', L - 7, L - 1, 0, 10, door)
    def display(u, v, w, h):
        for su in (1.5, w - 2.5):                                        # swords, point down
            if abs(u - su) < 0.6:
                if v < 7.5: return IRON[2] if v > 1 else IRON[1]
                if v < 8.5: return None
                if v < 10.5: return WOOD[2]
                return GOLD[2]
            if abs(v - 8) < 0.6 and abs(u - su) < 1.7: return GOLD[1]
        cx_, cy_ = w / 2 - 0.5, 5.5
        d = ((u - cx_) / 3.2) ** 2 + ((v - cy_) / 4.2) ** 2
        if d <= 1:
            if d > 0.62: return WOOD[4] if u < cx_ else WOOD[3]
            if d < 0.09: return GOLD[2]
            if abs(u - cx_) < 0.6: return BONEC
            return TEAM[2] if u < cx_ else TEAM[1]
        return None
    I.wall_paint(x0, y0, x1, y1, 3, 16, 'left', 1, 13, 1, 12, display)
    def thatch_ridge(lit):
        t = thatch(lit)
        def fn(x, y, uv):
            u, v = uv
            if v < 0.12: return THATCH[1] if int(u) % 4 == 0 else (THATCH[2] if lit else THATCH[1])
            if lit and 0.45 < v < 0.68 and 6 < u < 12: return THATCH[2] if int(u + v * 20) % 3 else THATCH[1]  # patch
            return t(x, y, uv)
        return fn
    I.gable_roof_x(x0, y0, x1, y1, 16, 27, over=0.15, front_fn=thatch_ridge(True), back_fn=thatch_ridge(False),
                   gable_fn=lambda x, y: WOOD[2] if x % 2 else WOOD[1])
    # forge block with a brick-lined mouth
    fx0, fy0, fx1, fy1 = 1.15, 0.25, 1.8, 1.0
    Lf = (fx1 - fx0) * 16 * 1.118
    I.box(fx0, fy0, fx1, fy1, 0, 17, stone_quoins(True, Lf, moss=False), stone_quoins(False, (fy1 - fy0) * 17.9, moss=False))
    def mouth(u, v, w, h):
        r = w / 2
        dd = math.hypot(u - w / 2 + 0.5, max(0, v - (h - r)))
        if v > h - r and dd > r: return None
        edge = (u < 1.5 or u >= w - 1.5) if v <= h - r else dd > r - 1.5
        if edge or v < 1: return TILE[2] if (int(u) + int(v)) % 2 else TILE[1]
        k = (int(u) * 3 + int(v) * 5 + f * 7) % 9
        if v < 3: return FIRE[1] if k < 3 else FIRE[2]                      # coals
        if v < 5: return FIRE[3] if k < 5 else FIRE[2]
        return FIRE[4] if k < 2 else ((52, 28, 39) if v > h - 3 else FIRE[2])
    I.wall_paint(fx0, fy0, fx1, fy1, 0, 17, 'left', Lf / 2 - 5, Lf / 2 + 5, 2, 12, mouth)
    # chimney with quoins, a ledge and a crown
    cx0, cy0, cx1, cy1 = 1.3, 0.38, 1.65, 0.75
    Lc = (cx1 - cx0) * 16 * 1.118
    I.box(cx0, cy0, cx1, cy1, 17, 47, stone_quoins(True, Lc, moss=False), stone_quoins(False, (cy1 - cy0) * 17.9, moss=False))
    I.box(cx0 - 0.04, cy0 - 0.04, cx1 + 0.04, cy1 + 0.04, 31, 33, stone_wall(True), stone_wall(False))
    I.box(cx0 - 0.05, cy0 - 0.05, cx1 + 0.05, cy1 + 0.05, 46, 49, stone_wall(True), stone_wall(False),
          top=lambda x, y: STONE[0])
    I.outline()
    tx_, ty_ = I.P((cx0 + cx1) / 2, (cy0 + cy1) / 2, 49)
    # horseshoes hung on the forge's right face
    def shoes(u, v, w, h):
        for k in range(3):
            cu = 2 + k * 3.5
            du, dv = u - cu, v - 4
            if dv > 0 and 0.6 < abs(du) < 1.6 and dv < 2.5: return IRON[1] if du < 0 else IRON[0]
            if dv <= 0 and 0.6 < math.hypot(du, dv * 1.4) < 1.7: return IRON[1] if du < 0 else IRON[0]
            if abs(du) < 0.5 and abs(v - 7) < 0.6: return WOOD[1]
        return None
    I.wall_paint(fx0, fy0, fx1, fy1, 0, 17, 'right', 0.5, 12, 4, 13, shoes)
    # grindstone on a trestle at the right corner
    gx, gy = I.P(1.9, 0.62, 0)
    for dx in (-3, 3):
        I.line((gx + dx, gy), (gx + dx * 0.4, gy - 7), WOOD[3] if dx < 0 else WOOD[2])
    rot = f % 4
    for j in range(-5, 6):
        for i in range(-2, 3):
            d = (i / 2.6) ** 2 + (j / 5.4) ** 2
            if d > 1: continue
            c = STONE[5] if i < 0 else STONE[4]
            if d > 0.7: c = STONE[3] if i < 1 else STONE[2]
            if (j + rot) % 4 == 0 and abs(i) < 2: c = STONE[2]
            I.px(gx + i, gy - 7 + j, c)
    I.px(gx, gy - 7, WOOD[1]); I.line((gx + 1, gy - 7), (gx + 4, gy - 7 + [-2, 0, 2, 0][rot]), WOOD[4])
    cxh, cyh = I.P(0.62, 1.9, 0)
    for j in range(5):
        for i in range(-5 + j, 6 - j):
            I.px(cxh + i, cyh - j, STONE[0] if (i * 2 + j) % 3 else STONE[2])
    I.line((cxh + 3, cyh - 1), (cxh + 6, cyh - 9), WOOD[4]); I.px(cxh + 2, cyh, IRON[1]); I.px(cxh + 3, cyh, IRON[1])
    I.outline()
    ax, ay = I.P(1.45, 1.82, 0)
    hx, hy = anvil_big(I, ax, ay, f)
    barrel(I, 1.98, 1.32)
    bx, by = I.P(1.98, 1.32, 7)
    for i in range(-2, 3): I.px(bx + i, by, (90, 140, 170) if i < 1 else (57, 90, 120))
    I.outline()
    # sparks on the hammer blows, steam from the barrel, smoke from the chimney
    if f in (0, 1, 4, 5):
        sc = 1 + (f % 2) * 0.8
        for k, (dx, dy) in enumerate(((-3, -3), (2, -4), (4, -2), (-1, -5), (3, -6), (-4, -1), (5, -4), (-2, -6))):
            I.px(hx + dx * sc, hy + dy * sc * 0.8, FIRE[4] if k % 2 else FIRE[3])
    if f in (2, 3, 6):
        for k in range(3):
            blend(I, bx - 1 + k, by - 2 - (f % 2) * 2 - k, (234, 240, 248), 0.7)
            blend(I, bx + k % 2, by - 4 - (f % 2) * 2 - k, (234, 240, 248), 0.5)
    dark_smoke(I, tx_, ty_ - 2, f, n=4, rise=24, drift=6, size=3.4)
    sign(I, 0.1, 1.95, 'anvil', z=13, f=f)
    return I


# ----------------------------------------------------------------------------- biblioteca
def lectern(I, tx, ty, f):
    x, y = I.P(tx, ty, 0)
    for j in range(7): I.px(x, y - j, WOOD[3]); I.px(x + 1, y - j, WOOD[2])
    for i in range(-2, 4): I.px(x + i, y, WOOD[2])
    # slanted board with an open book
    for i in range(-4, 6):
        yy = y - 8 - (i + 4) * 0.25
        I.px(x + i, yy + 1, WOOD[2])
        I.px(x + i, yy, (255, 248, 196) if i < 1 else BONEC)
        I.px(x + i, yy - 1, (255, 248, 196) if i < 1 else BONEC)
    I.px(x + 1, y - 9.5, INK); I.px(x + 1, y - 10.5, INK)                 # spine
    for i in (-3, -2, 3, 4): I.px(x + i, y - 9 - (i + 4) * 0.25, STONE[3])   # lines of text
    if f in (4, 5):                                                      # a page turning
        for j in range(3): I.px(x + 1 - (f - 3) + (1 if f == 5 else 0), y - 11 - j, (255, 248, 196))


def scroll_cabinet(I, tx, ty):
    def front(u, v, w, h):
        if u < 1 or u >= w - 1 or v < 1 or v >= h - 1 or int(v) % 4 == 0: return WOOD[2]
        if int(u) % 3 == 0: return WOOD[1]
        return BONEC if (int(u) + int(v)) % 2 else SAND[2]                 # scroll ends
    I.box(tx, ty, tx + 0.45, ty + 0.18, 0, 12, lambda u, v, x, y: WOOD[3], lambda u, v, x, y: WOOD[2],
          top=lambda x, y: WOOD[4])
    I.wall_paint(tx, ty, tx + 0.45, ty + 0.18, 0, 12, 'left', 0, 0.45 * 17.9, 0, 12, front)


def sundial(I, tx, ty, f):
    x, y = I.P(tx, ty, 0)
    for i in range(-2, 3): I.px(x + i, y, STONE[3])
    for j in range(1, 7):
        for i in range(-1, 2): I.px(x + i, y - j, STONE[5] if i < 0 else (STONE[4] if i == 0 else STONE[3]))
    for i in range(-5, 6):
        for j in range(-2, 3):
            if (i / 5.5) ** 2 + (j / 2.5) ** 2 <= 1:
                I.px(x + i, y - 8 + j, STONE[5] if j < 0 else STONE[4])
    for a in range(0, 360, 45):                                          # hour marks
        r = math.radians(a)
        I.px(x + math.cos(r) * 4, y - 8 + math.sin(r) * 1.8, STONE[2])
    I.line((x, y - 8), (x + 2, y - 12), INK); I.px(x + 1, y - 11, INK)
    sh = [(-4, 0), (-4, 1), (-3, 1), (-2, 2)][(f // 2) % 4]
    I.line((x, y - 8), (x + sh[0], y - 8 + sh[1]), STONE[2])


def biblioteca(f):
    I = Iso(2, 80)
    cx, cy, r = 0.95, 0.9, 0.62
    disc(I, cx, cy, r + 0.1, 0, lambda x, y: STONE[3])
    cylinder(I, cx, cy, r + 0.1, 0, 5,
             lambda s, v, nx, x, y: STONE[2] if int(v) in (0, 2) or int(s + (3 if v > 2 else 0)) % 6 == 0 else (STONE[5] if nx < -0.2 else (STONE[4] if nx < 0.5 else STONE[3])))
    disc(I, cx, cy, r + 0.1, 5, lambda x, y: STONE[4])
    candle = [FIRE[3], FIRE[2], FIRE[3], FIRE[4], FIRE[3], FIRE[2], FIRE[3], FIRE[3]]
    wins = (-16, 3, 13)

    def wall(s, v, nx, x, y):
        pass
        if v < 0: return None
        # arched double door with a stone frame
        ds = s + 6
        if abs(ds) < 3.6 and v < 13:
            top = 10 + math.sqrt(max(0, 3.6 ** 2 - ds ** 2)) * 0.8
            if v < top:
                if abs(ds) > 2.6 or v > top - 1: return STONE[4]
                if abs(ds) < 0.5: return WOOD[0]
                if abs(ds) < 1.5 and 4 < v < 6: return GOLD[2]             # handles
                return WOOD[4] if ds < 0 else WOOD[3]
        # arched windows with team shutters and candle light
        for k, wc in enumerate(wins):
            dw = s - wc
            if 6 <= v < 16 and abs(dw) < 3.4:
                top = 13 + math.sqrt(max(0, 1.6 ** 2 - min(dw * dw, 2.56))) * 0.9
                if abs(dw) >= 2.4: break
                if v >= top + 1: break
                if abs(dw) > 1.5 or v < 7 or v >= top: return STONE[4] if nx < 0.3 else STONE[3]
                return candle[(f + k * 3) % FR] if v < 11 else FIRE[2]
        if int(v) == 6 and any(abs(s - wc) < 2.4 for wc in wins): return STONE[5]  # sills
        # team frieze under the eaves
        if 17 <= v < 21:
            if int(v) == 18 and int(s) % 4 == 0: return GOLD[2] if nx < 0.3 else GOLD[1]
            return TEAM[2] if nx < 0.3 else TEAM[1]
        if v >= 21: return WOOD[2] if nx < 0.3 else WOOD[1]
        # timber posts on the whitewash
        if int(s + 40) % 8 == 0: return WOOD[2] if nx < 0.3 else WOOD[1]
        c = WASH[3] if nx < 0.15 else (WASH[2] if nx < 0.6 else WASH[1])
        if hsh(int(s / 3), int(v / 3)) > 0.9: c = WASH[2] if nx < 0.15 else WASH[1]
        return c
    Cx, Cy, rx, ry = cylinder(I, cx, cy, r, 5, 27, wall)
    # lantern above the door
    lx = Cx + rx * math.sin(-6 / rx); ly = Cy + ry * math.cos(-6 / rx) - 5 - 14
    I.px(lx, ly - 1, IRON[0]); I.px(lx, ly, candle[(f + 5) % FR]); I.px(lx, ly + 1, IRON[0])
    # slate cone with a dark rim
    def slate(s, h, nx):
        if h < 0.05: return SLATE[1]
        band = int(h * 10)
        if (h * 10 - band) > 0.78: return SLATE[1]
        c = SLATE[4] if nx < -0.3 else (SLATE[3] if nx < 0.4 else SLATE[2])
        if int(s / 3 + band * 1.5) % 3 == 0: c = SLATE[2] if nx < 0.4 else SLATE[1]
        if nx < -0.5 and band % 3 == 1 and int(s) % 5 == 2: c = STONE[5]
        return c
    apex = cone(I, cx, cy, r + 0.14, 27, 50, slate)
    # dormer window on the front of the cone
    hz = 0.3
    Dx, Dy = I.P(cx, cy, 27 + 23 * hz)
    rr = (r + 0.14) * (1 - hz)
    nx_ = -0.28
    dx_ = Dx + nx_ * rr * 16 * math.sqrt(2); dy_ = Dy + rr * 8 * math.sqrt(2) * math.sqrt(1 - nx_ * nx_)
    dx_, dy_ = int(round(dx_)), int(round(dy_))
    for j in range(0, 5):
        for i in range(-3, 4):
            I.px(dx_ + i, dy_ - j, WASH[3] if i < 2 else WASH[2])
    for j in range(1, 4):
        for i in range(-1, 2):
            I.px(dx_ + i, dy_ - j, candle[(f + 2) % FR] if j < 3 else FIRE[2])
    for i in range(-1, 2): I.px(dx_ + i, dy_, STONE[4])
    for j in range(0, 4):
        for i in range(-4 + j, 5 - j):
            I.px(dx_ + i, dy_ - 5 - j, SLATE[1] if abs(i) == 4 - j else (SLATE[3] if i < 0 else SLATE[2]))
    I.outline()
    # flowers at the foot of the wall, scroll cabinet, lectern, sundial
    for k, (tx, ty) in enumerate(((0.62, 1.62), (1.55, 1.5))):
        bx, by = I.P(tx, ty, 0); bush(I, bx, by, r=2, seed=k)
    scroll_cabinet(I, 0.18, 1.4)
    I.outline()
    Dc = I.P(cx, cy, 5)
    ddx = Dc[0] + rx * math.sin(-6 / rx); ddy = Dc[1] + ry * math.cos(-6 / rx)
    flagstones(I, [(ddx, ddy + 2), (ddx - 1, ddy + 5), (ddx + 1, ddy + 8)])
    lectern(I, 1.05, 1.9, f)
    sundial(I, 1.85, 0.62, f)
    I.outline()
    sign(I, 1.92, 1.6, 'scroll', z=13, f=f)
    pennant(I, apex[0], apex[1] + 1, f, pole=10, L=7, h=4)
    for dx, dy in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)):
        I.px(apex[0] + dx, apex[1] - 3 + dy, GOLD[3] if (dx, dy) == (-1, 0) else (GOLD[2] if dx + dy < 0 else GOLD[1]))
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
