"""Mineracao v4 - a proper little mountain with a worked mine.
 * mountain: wide base, three peaks and a shoulder; light follows the relief (upper-left);
   layered rock strata along the height contours, dark crevices where faces meet, a light rim on
   the ridges, grass, bushes and loose stones at the foot
 * mine: a big timber-framed adit cut into the slope (posts, lintel, braces, plank roof),
   a lantern whose glow flickers, rails with sleepers coming out, a cart full of ore,
   a rubble heap with ore, the PICK sign."""
import sys, os, math
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from iso import *
from bld_all import post, stone_pile
from bld_v2 import FR, sign, GOLD, IRON, blend
from bld_v3 import vnoise

DARK = (16, 20, 31)


def mountain(I, peaks, footprint, step=1 / 28):
    x0, y0, x1, y1 = footprint
    def H(x, y):
        h = 0.0
        for (px, py, hh, rad) in peaks:
            d = math.hypot(x - px, y - py) / rad
            h = max(h, hh * max(0.0, 1 - d * d) ** 0.7)
        edge = min(x - x0, x1 - x, y - y0, y1 - y)
        h *= max(0.0, min(1.0, edge / 0.22))
        h += (vnoise(x * 4, y * 4) - 0.5) * 6 * min(1.0, h / 10)
        return h
    pts = sorted(((x + y, x, y) for x in np.arange(x0, x1, step) for y in np.arange(y0, y1, step)))
    light = np.full((I.H, I.W), np.nan); hb = np.zeros((I.H, I.W)); on = np.zeros((I.H, I.W), bool)
    for _, x, y in pts:
        h = H(x, y)
        if h <= 0.5: continue
        gx = (H(x + step, y) - H(x - step, y)) / (2 * step)
        gy = (H(x, y + step) - H(x, y - step)) / (2 * step)
        lt = (gx * 0.8 - gy * 0.8) / 26 + 0.62
        bx, by = I.P(x, y, 0); tx_, ty_ = I.P(x, y, h)
        xi = int(round(bx))
        if not (0 <= xi < I.W): continue
        for yy in range(max(0, int(round(ty_))), min(I.H, int(round(by)) + 1)):
            light[yy, xi] = lt; on[yy, xi] = True
            hb[yy, xi] = h - (yy - ty_) * 0.0 if yy - ty_ < 1.5 else max(0.0, h - (yy - ty_))
    M = on.astype(float); L = np.nan_to_num(light)
    def box3(a):
        P = np.pad(a, 1)
        return sum(P[1 + dy:P.shape[0] - 1 + dy, 1 + dx:P.shape[1] - 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1))
    Ls = box3(L * M) / np.maximum(box3(M), 1e-6)
    for _ in range(2):
        Ls = box3(Ls * M) / np.maximum(box3(M), 1e-6)
    # texture: big rounded boulders like the game's own rock art (lit upper-left edge, dark seams),
    # with a broad light gradient from the relief so the shaded side stays darker
    ys_, xs_ = np.where(on)
    rng = np.random.default_rng(5)
    seeds = []
    for k in range(400):
        i = rng.integers(len(ys_)); sy, sx = ys_[i], xs_[i]
        if all((sx - a_) ** 2 + (sy - b_) ** 2 > 36 for a_, b_ in seeds):
            seeds.append((sx, sy))
    S_ = np.array(seeds, float)
    for yy, xx in zip(ys_, xs_):
        d = (S_[:, 0] - xx) ** 2 + (S_[:, 1] - yy) ** 2
        o = np.argsort(d)[:2]
        d1, d2 = math.sqrt(d[o[0]]), math.sqrt(d[o[1]])
        if d2 - d1 < 1.0:
            c = STONE[1]                                           # seam between boulders
        else:
            sx, sy = S_[o[0]]
            local = ((sx - xx) * 0.6 + (sy - yy) * 0.8) / 4.0      # toward the boulder's upper-left = lit
            g = Ls[yy, xx] - 0.55                                  # broad relief light
            v = 3.0 + local * 1.3 + g * 2.2
            i = int(max(2, min(5, round(v))))
            c = STONE[i]
            if hb[yy, xx] < 4.5 and vnoise(xx * 0.35, yy * 0.5) > 0.45: c = GREEN[3] if v > 3 else GREEN[2]
        I.img[yy, xx] = (*c, 255)
    return H


def mineracao(f):
    I = Iso(2, 60)
    peaks = [(0.8, 0.55, 19, 0.75), (0.3, 0.7, 16, 0.55), (1.35, 0.5, 17, 0.6), (1.05, 1.0, 13, 0.6), (0.5, 1.1, 10, 0.5), (1.55, 0.95, 9, 0.45)]
    mountain(I, peaks, (0.05, 0.05, 1.8, 1.55))
    # a few bushes and loose stones at the foot
    for (bxp, byp) in [(0.15, 1.35), (1.65, 1.05), (1.75, 0.5)]:
        bx, by = I.P(bxp, byp, 0)
        for dy in range(-3, 1):
            for dx in range(-3, 4):
                if dx * dx + (dy * 1.4) ** 2 <= 9:
                    I.px(bx + dx, by + dy, GREEN[3] if dx + dy < -1 else GREEN[2])
    I.outline()

    # ---- the adit: dark opening cut into the slope, timber frame, plank roof
    ex, ey = I.P(0.62, 1.42, 0); ex, ey = int(ex), int(ey)
    W2, Hh = 6, 15
    for j in range(Hh):
        for i in range(-W2 + 1, W2):
            depth = min(abs(i) / W2, j / Hh)
            I.px(ex + i, ey - j, DARK if abs(i) < W2 - 2 and j < Hh - 2 else STONE[1])
    for j in range(Hh + 1):                                  # posts (2px, lit/shaded)
        I.px(ex - W2, ey - j, WOOD[4]); I.px(ex - W2 - 1, ey - j, WOOD[3])
        I.px(ex + W2, ey - j, WOOD[3]); I.px(ex + W2 + 1, ey - j, WOOD[2])
    for i in range(-W2 - 2, W2 + 3):                         # lintel
        I.px(ex + i, ey - Hh - 1, WOOD[4]); I.px(ex + i, ey - Hh - 2, WOOD[3]); I.px(ex + i, ey - Hh, WOOD[2])
    for k in range(4):                                       # knee braces
        I.px(ex - W2 + 1 + k, ey - Hh + 3 - k, WOOD[3]); I.px(ex + W2 - 1 - k, ey - Hh + 3 - k, WOOD[2])
    for i in range(-W2 - 3, W2 + 4):                         # little plank roof over the entrance
        I.px(ex + i, ey - Hh - 3 - (1 if i < 0 else 0) * 0, WOOD[1]); I.px(ex + i + 1, ey - Hh - 4, WOOD[3] if i % 3 else WOOD[2])
    # timber props deeper inside (perspective)
    for i in (-3, 3):
        for j in range(Hh - 6):
            I.px(ex + i, ey - 2 - j, (52, 28, 39))
    for i in range(-3, 4): I.px(ex + i, ey - Hh + 4, (52, 28, 39))
    # lantern hanging from the lintel, with a flickering glow
    lx, ly = ex + W2 - 2, ey - Hh + 1
    I.px(lx, ly - 1, STONE[2]); I.px(lx, ly, FIRE[3]); I.px(lx, ly + 1, FIRE[2]); I.px(lx - 1, ly, STONE[2]); I.px(lx + 1, ly, STONE[2])
    glow = [0.35, 0.5, 0.4, 0.55, 0.3, 0.45, 0.5, 0.38][f % FR]
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            d = math.hypot(dx, dy)
            if 1.2 < d <= 4.2:
                blend(I, lx + dx, ly + dy, FIRE[3], glow * (1 - d / 4.2))

    # ---- rails with sleepers out of the mine, ore cart, rubble
    for t in range(0, 22):
        x, y = ex - 1 + t * 0.92, ey + 1 + t * 0.46
        if t % 3 == 0:
            I.line((x - 4, y + 2), (x + 1, y - 1), WOOD[2])
        I.px(x, y, STONE[4]); I.px(x - 3, y + 1.5, STONE[4])
    cx, cy = ex + 14, ey + 7
    for j in range(6):
        for i in range(-7, 8):
            c = WOOD[4] if j == 0 else (WOOD[3] if i < 0 else WOOD[2])
            if i in (-7, 7) or j == 5: c = WOOD[1]
            if j in (2,) and i % 4 == 0: c = STONE[3]                     # iron straps
            I.px(cx + i, cy - 3 - j, c)
    ore = [STONE[4], GOLD[2], STONE[5], IRON[1], STONE[3], GOLD[3], STONE[4]]
    for i in range(-6, 7):                                                  # heaped ore
        hgt = 2 + (1 if abs(i) < 4 else 0) + (1 if abs(i) < 2 else 0)
        for j in range(hgt):
            I.px(cx + i, cy - 9 - j, ore[(i + j * 3) % len(ore)])
    for wx in (-5, 5):
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if dx * dx + dy * dy <= 5:
                    I.px(cx + wx + dx, cy - 1 + dy, WOOD[1] if dx * dx + dy * dy > 2 else STONE[3])
    stone_pile(I, 1.75, 1.8, n=6, ore=[GOLD[0], GOLD[2]])
    stone_pile(I, 0.25, 1.85, n=4, ore=[IRON[0], IRON[1]])
    # pickaxe leaning on the frame
    I.line((ex - W2 - 3, ey), (ex - W2 - 1, ey - 9), WOOD[4])
    for dx, dy in [(-4, -9), (-3, -10), (-2, -10), (-1, -10), (0, -9)]:
        I.px(ex - W2 + dx, ey + dy, STONE[5])
    I.outline()
    sign(I, 1.9, 1.25, 'pick', z=13, f=f)
    # ore glints
    glints = [I.P(1.75, 1.8, 6), (cx - 3, cy - 12), I.P(0.25, 1.85, 5), (cx + 2, cy - 11)]
    gx, gy = glints[f % len(glints)]
    if f % 2 == 0:
        for dx, dy, c in [(0, 0, GOLD[3]), (1, 0, GOLD[2]), (-1, 0, GOLD[2]), (0, 1, GOLD[2]), (0, -1, GOLD[2])]:
            I.px(gx + dx, gy - 2 + dy, c)
    I.outline()
    return I


if __name__ == '__main__':
    from bld_v2 import strip
    out = sys.argv[1]
    im = strip(mineracao, 2)
    im.save(f'{out}/bld_humanos_mineracao.png')
    print(im.size)
