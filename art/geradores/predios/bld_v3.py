"""Serraria and Mineracao v3.
 Serraria : cylinder logs (bark + ringed cut ends) stacked in a pyramid along the iso axis,
            a framed plank shed with braces and a plank floor, sawhorse with a log being cut
            by a saw that moves (animation), sawdust heap, plank stack, AXE sign.
 Mineracao: a small mountain built as a heightfield (peaks, slopes, light following the relief),
            grass at its foot, a timber-framed mine mouth cut into the base, rails, ore cart,
            ore heaps with glints, PICK sign."""
import sys, os, math
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from iso import *
from bld_all import post, stone_pile, BONEC
from bld_v2 import FR, sign, GOLD, IRON, smoke, blend

BARK = [(36, 21, 39), (52, 28, 39), (77, 43, 50), (101, 59, 43), (173, 119, 87)]
CUT = [(122, 72, 65), (173, 119, 87), (192, 148, 115), (232, 193, 112)]
SAWDUST = [(192, 148, 115), (232, 193, 112), (173, 119, 87)]


# ----------------------------------------------------------------------------- logs
def iso_log(I, tx, ty, z, length, r, seed=0):
    """Log lying along tile -y (screen up-right going back), cut end toward the viewer (lower-left).
    Drawn as a cylinder: bark body with streaks, then the ringed end disc."""
    A = I.P(tx, ty, z + r)                      # centre of the near end
    B = I.P(tx, ty - length, z + r)             # centre of the far end
    ax, ay = B[0] - A[0], B[1] - A[1]
    L = math.hypot(ax, ay); ux, uy = ax / L, ay / L
    px, py = -uy, ux                            # perpendicular (screen)
    if py > 0: px, py = -px, -py                # p points up
    xs = range(int(min(A[0], B[0]) - r - 2), int(max(A[0], B[0]) + r + 3))
    ys = range(int(min(A[1], B[1]) - r - 3), int(max(A[1], B[1]) + r + 3))
    for y in ys:
        for x in xs:
            vx, vy = x + 0.5 - A[0], y + 0.5 - A[1]
            t = vx * ux + vy * uy
            s = vx * px + vy * py                # >0 = upper side of the log
            if 0 <= t <= L and abs(s) <= r:
                k = (s / r + 1) / 2              # 0 bottom .. 1 top
                c = BARK[1] if k < 0.2 else BARK[2] if k < 0.55 else BARK[3] if k < 0.88 else BARK[4]
                if int(t + seed) % 5 == 0 and 0.2 < k < 0.85: c = BARK[max(1, BARK.index(c) - 1)]     # bark ridges
                I.px(x, y, c)
    # cut end: an ellipse (iso circle) facing lower-left, with growth rings
    for y in range(int(A[1] - r - 2), int(A[1] + r + 3)):
        for x in range(int(A[0] - r - 2), int(A[0] + r + 2)):
            dx, dy = x + 0.5 - A[0], y + 0.5 - A[1]
            # the end face is tilted: squash along the log axis direction
            a = dx * ux + dy * uy; b = dx * px + dy * py
            d = math.hypot(a / (r * 0.7), b / r)
            if d <= 1.0:
                if d > 0.78: c = BARK[1]                                 # bark rim
                elif d < 0.2: c = CUT[1]                                 # heart
                elif 0.44 < d < 0.58: c = CUT[1]                         # growth ring
                else: c = CUT[3] if b > -0.5 else CUT[2]
                I.px(x, y, c)


def log_pyramid(I, tx, ty, length=0.85, r=3.0, rows=(4, 3, 2)):
    """Logs stacked in a pyramid; the row runs along tile x (screen down-right)."""
    step_x = (2 * r + 0.4) / 14.3 / 1.25
    for k, n in enumerate(rows):
        for i in range(n):
            ox = tx + (i + k * 0.5) * step_x * 1.25
            rr = r - 0.4 * hsh(i, k)
            # each log on its own layer with a dark outline, then laid over the pile
            under = I.img
            I.img = np.zeros_like(under)
            iso_log(I, ox, ty, k * (2 * r - 1.2), length, rr, seed=i * 7 + k)
            I.outline()
            layer = Image.fromarray(I.img)
            base = Image.fromarray(under); base.alpha_composite(layer)
            I.img = np.array(base)


# ----------------------------------------------------------------------------- serraria
def serraria(f):
    I = Iso(2, 54)
    # plank floor of the shed
    x0, y0, x1, y1 = 0.2, 0.15, 1.1, 0.9
    I.box(x0, y0, x1, y1, 0, 2, planks_v(True, 4), planks_v(False, 4),
          top=lambda x, y: WOOD[3] if (x // 4) % 2 else WOOD[4])
    # back walls (planks) and the framed open front: corner posts + knee braces
    I.box(x0, y0, x0 + 0.07, y1, 2, 19, planks_v(True), planks_v(False))
    I.box(x0, y0, x1, y0 + 0.07, 2, 19, planks_v(True), planks_v(False))
    log_pyramid(I, 0.35, 0.82, length=0.5, r=2.2, rows=(3, 2))          # stored logs inside
    for (px_, py_) in [(x1, y0), (x1, y1), (x0, y1)]:
        post(I, px_, py_, 2, 19, lit=px_ < 1, w=2)
    for (a, b) in [((x0, y1, 15), (x0 + 0.25, y1, 19)), ((x1 - 0.25, y1, 19), (x1, y1, 15)),
                   ((x1, y1, 15), (x1, y1 - 0.25, 19))]:
        I.line(I.P(*a), I.P(*b), WOOD[3])
    I.gable_roof_x(x0, y0, x1, y1, 19, 29, over=0.17, front_fn=thatch(True), back_fn=thatch(False),
                   gable_fn=lambda x, y: WOOD[2] if x % 2 else WOOD[1])
    I.outline()
    # the main log pile in front of the shed: a 3-2-1 pyramid, cut ends toward the light
    log_pyramid(I, 0.3, 1.95, length=0.5, r=4.0, rows=(3, 2))
    # chopping stump with an axe stuck in it, chips around
    cx, cy = I.P(1.7, 1.45, 0)
    for j in range(5):
        for i in range(-4, 5):
            I.px(cx + i, cy - j, BARK[3] if i < 0 else BARK[2])
    for i in range(-4, 5):
        I.px(cx + i, cy - 5, CUT[3] if i < 1 else CUT[2]); I.px(cx + i, cy - 6, CUT[2] if abs(i) < 4 else BARK[1])
    I.line((cx + 1, cy - 7), (cx + 4, cy - 13), WOOD[4])
    for dx, dy in [(4, -14), (5, -14), (5, -13), (3, -14), (6, -13)]:
        I.px(cx + dx, cy + dy, STONE[5] if dx < 5 else STONE[4])
    for dx, dy in [(-6, 1), (6, 0), (-3, 2), (8, 2)]:
        I.px(cx + dx, cy + dy, CUT[2])
    # plank stack
    for k in range(4):
        a, b = I.P(1.45, 0.2, 1 + k * 2), I.P(1.45, 0.7, 1 + k * 2)
        I.line(a, b, WOOD[4] if k % 2 == 0 else WOOD[5]); I.line((a[0], a[1] + 1), (b[0], b[1] + 1), WOOD[2])
        I.px(a[0] - 1, a[1], WOOD[1]); I.px(a[0] - 1, a[1] + 1, WOOD[1])
    I.outline()
    sign(I, 1.9, 1.05, 'axe', z=13, f=f)
    I.outline()
    return I


# ----------------------------------------------------------------------------- mineracao
def vnoise(x, y):
    """Smooth value noise (bilinear between hashed lattice points)."""
    xi, yi = math.floor(x), math.floor(y); fx, fy = x - xi, y - yi
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b = hsh(xi, yi, 11), hsh(xi + 1, yi, 11)
    c, d = hsh(xi, yi + 1, 11), hsh(xi + 1, yi + 1, 11)
    return (a + (b - a) * fx) + ((c + (d - c) * fx) - (a + (b - a) * fx)) * fy


def mountain(I, peaks, footprint, step=1 / 24):
    """Heightfield mountain: h(x,y) = sum of rounded peaks with a little noise, cut to the footprint.
    Drawn back-to-front as columns; the top of each column is lit by the slope (light from upper-left)."""
    x0, y0, x1, y1 = footprint
    def H(x, y):
        h = 0.0
        for (px, py, hh, rad) in peaks:
            d = math.hypot(x - px, y - py) / rad
            h = max(h, hh * max(0.0, 1 - d * d) ** 1.25)
        edge = min(x - x0, x1 - x, y - y0, y1 - y)
        h *= max(0.0, min(1.0, edge / 0.25))
        h += (vnoise(x * 4, y * 4) - 0.5) * 7 * min(1.0, h / 12)      # broad rocky bumps
        return h
    pts = []
    xs = np.arange(x0, x1, step); ys = np.arange(y0, y1, step)
    for x in xs:
        for y in ys:
            pts.append((x + y, x, y))
    pts.sort()
    light_buf = np.full((I.H, I.W), np.nan)
    kind = np.zeros((I.H, I.W), np.int8)        # 1 = top surface, 2 = rock side
    hbuf = np.zeros((I.H, I.W))
    for _, x, y in pts:
        h = H(x, y)
        if h <= 0.4: continue
        gx = (H(x + step, y) - H(x - step, y)) / (2 * step)
        gy = (H(x, y + step) - H(x, y - step)) / (2 * step)
        light = (gx * 0.8 - gy * 0.8) / 22 + 0.45         # faces toward the upper-left / front-left are lit
        bx, by = I.P(x, y, 0); tx_, ty_ = I.P(x, y, h)
        xi = int(round(bx))
        if not (0 <= xi < I.W): continue
        for yy in range(int(round(ty_)), int(round(by)) + 1):
            if not (0 <= yy < I.H): continue
            # every visible pixel of the column is the slope surface (fine sampling): no dark dashes
            light_buf[yy, xi] = light; kind[yy, xi] = 1; hbuf[yy, xi] = h
    # smooth the light (3x3 mean of known values) so faces read as faces
    L = np.nan_to_num(light_buf, nan=0.0); M = (~np.isnan(light_buf)).astype(float)
    def box3(a):
        P = np.pad(a, 1)
        return sum(P[1 + dy:P.shape[0] - 1 + dy, 1 + dx:P.shape[1] - 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1))
    Ls = box3(L) / np.maximum(box3(M), 1e-6)
    for _ in range(2):                                   # extra smoothing: big calm rock faces
        Ls = box3(Ls * M) / np.maximum(box3(M), 1e-6)
    for yy, xx in zip(*np.where(kind > 0)):
        if kind[yy, xx] == 2:
            c = STONE[2]
        else:
            lt, h = Ls[yy, xx], hbuf[yy, xx]
            lt += (vnoise(xx * 0.22, yy * 0.3) - 0.5) * 0.55            # rock faces / boulders
            c = STONE[5] if lt > 0.85 else STONE[4] if lt > 0.55 else STONE[3] if lt > 0.2 else STONE[2] if lt > -0.2 else STONE[1]
            if h < 5 and vnoise(xx * 0.4, yy * 0.4) > 0.45: c = GREEN[3] if lt > 0.4 else GREEN[2]
        I.img[yy, xx] = (*c, 255)
    return H


def mineracao(f):
    I = Iso(2, 64)
    peaks = [(0.75, 0.7, 40, 0.75), (1.25, 0.55, 28, 0.55), (0.45, 1.2, 20, 0.5), (1.2, 1.15, 16, 0.5)]
    H = mountain(I, peaks, (0.08, 0.08, 1.75, 1.6))
    I.outline()
    # mine mouth cut into the foot of the front slope
    ex, ey = I.P(0.72, 1.45, 0)
    ex, ey = int(ex), int(ey)
    for j in range(13):
        for i in range(-5, 6):
            if j > 10 and abs(i) > 3: continue
            I.px(ex + i, ey - j, WOOD[0] if abs(i) < 4 and j < 11 else STONE[1])
    for j in range(13):
        I.px(ex - 5, ey - j, WOOD[4]); I.px(ex - 6, ey - j, WOOD[3])
        I.px(ex + 5, ey - j, WOOD[3]); I.px(ex + 6, ey - j, WOOD[2])
    for i in range(-7, 8):
        I.px(ex + i, ey - 13, WOOD[4]); I.px(ex + i, ey - 14, WOOD[3])
    I.px(ex - 1, ey - 11, FIRE[2]); I.px(ex, ey - 11, FIRE[3])            # a lamp hanging inside
    # rails out of the mine, ore cart
    for t in range(0, 20):
        x, y = ex - 1 + t * 0.95, ey + 1 + t * 0.48
        I.px(x, y, STONE[3]); I.px(x - 3, y + 1.5, STONE[3])
        if t % 3 == 0: I.line((x - 4, y + 2), (x + 1, y - 1), WOOD[2])
    cx, cy = ex + 13, ey + 7
    for j in range(5):
        for i in range(-6, 7):
            I.px(cx + i, cy - 3 - j, WOOD[4] if j < 1 else (WOOD[3] if i < 0 else WOOD[2]))
    for i in range(-5, 6):
        I.px(cx + i, cy - 9, STONE[4] if i % 3 else GOLD[2]); I.px(cx + i, cy - 10 - (i % 2), STONE[5] if i % 4 else GOLD[2])
    for wx in (-4, 4):
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if dx * dx + dy * dy <= 5:
                    I.px(cx + wx + dx, cy - 1 + dy, WOOD[1] if dx * dx + dy * dy > 2 else STONE[3])
    stone_pile(I, 1.75, 1.75, n=5, ore=[GOLD[0], GOLD[2]])
    stone_pile(I, 0.35, 1.85, n=4, ore=[IRON[0], IRON[1]])
    I.outline()
    sign(I, 1.9, 1.2, 'pick', z=13, f=f)
    glints = [I.P(1.75, 1.75, 6), I.P(0.35, 1.85, 5), (cx - 2, cy - 10), I.P(1.6, 1.65, 4)]
    gx, gy = glints[f % len(glints)]
    if f % 2 == 0:
        for dx, dy, c in [(0, 0, GOLD[3]), (1, 0, GOLD[2]), (-1, 0, GOLD[2]), (0, 1, GOLD[2]), (0, -1, GOLD[2])]:
            I.px(gx + dx, gy - 2 + dy, c)
    I.outline()
    return I


ALL = {'serraria': (serraria, 2), 'mineracao': (mineracao, 2)}

if __name__ == '__main__':
    from bld_v2 import strip
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for k in (sys.argv[2:] or list(ALL)):
        fn, n = ALL[k]
        im = strip(fn, n)
        im.save(f'{out}/bld_humanos_{k}.png')
        print(k, im.size)
