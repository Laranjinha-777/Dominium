"""Material item sprites (32x32) in the style of assets/recursos: 3/4 view, light from the
upper-left, dark outline per object, colours from the game's palette."""
import sys, os, math
import numpy as np
from PIL import Image

W = H = 32
# ramps (dark -> light), last-but-one used for outline darkest
WOOD_BARK = [(36, 21, 39), (52, 28, 39), (77, 43, 50), (122, 72, 65), (173, 119, 87)]
WOOD_CUT = [(122, 72, 65), (173, 119, 87), (192, 148, 115)]
STONE = [(21, 29, 40), (32, 46, 55), (57, 74, 80), (87, 114, 119), (129, 151, 150), (168, 181, 178)]
IRON = [(23, 32, 56), (27, 32, 48), (66, 80, 102), (66, 98, 135), (143, 162, 186), (234, 240, 248)]
GOLD = [(77, 43, 50), (122, 62, 6), (190, 119, 43), (217, 148, 20), (255, 202, 40), (255, 248, 196)]
WHEAT = [(77, 43, 50), (136, 75, 43), (190, 119, 43), (218, 134, 62), (232, 193, 112), (255, 248, 196)]
CRYST = [(23, 32, 56), (37, 58, 94), (79, 143, 186), (115, 190, 211), (164, 221, 219), (234, 240, 248)]
OBSID = [(16, 20, 31), (30, 29, 57), (64, 39, 81), (122, 54, 123), (162, 62, 140), (223, 132, 165)]
ESS = [(36, 21, 39), (122, 54, 123), (198, 81, 151), (223, 132, 165), (255, 214, 240)]
GLASS = [(23, 32, 56), (87, 114, 119), (168, 181, 178), (234, 240, 248)]
CORK = [(52, 28, 39), (122, 72, 65), (173, 119, 87)]


class Canvas:
    def __init__(self):
        self.img = np.zeros((H, W, 4), np.uint8)

    def obj(self, mask, color_fn, outline, inner=None):
        """Paint one object: fill pixels from color_fn(x, y), then its outline ring on top of
        whatever is behind it (so stacked objects stay readable)."""
        ys, xs = np.where(mask)
        for y, x in zip(ys, xs):
            self.img[y, x] = (*color_fn(x, y), 255)
        pm = np.pad(mask, 1)
        ring = pm[:-2, 1:-1] | pm[2:, 1:-1] | pm[1:-1, :-2] | pm[1:-1, 2:]
        ring &= ~mask
        for y, x in zip(*np.where(ring)):
            self.img[y, x] = (*outline, 255)
        if inner is not None:
            for y, x in zip(*np.where(inner & mask)):
                self.img[y, x] = (*outline, 255)

    def save(self, p):
        Image.fromarray(self.img).save(p)


YY, XX = np.mgrid[0:H, 0:W] + 0.5


def poly(pts):
    """Even-odd polygon fill on pixel centres."""
    m = np.zeros((H, W), bool)
    n = len(pts)
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
        cond = ((y0 > YY) != (y1 > YY))
        xint = (x1 - x0) * (YY - y0) / ((y1 - y0) if y1 != y0 else 1e-9) + x0
        m ^= cond & (XX < xint)
    return m


def ellipse(cx, cy, rx, ry):
    return ((XX - cx) / rx) ** 2 + ((YY - cy) / ry) ** 2 <= 1


def hashn(x, y, s=0):
    v = math.sin(x * 12.9898 + y * 78.233 + s * 37.719) * 43758.5453
    return v - math.floor(v)


# ------------------------------------------------------------------ madeira: pile of logs
def log(cv, sx, sy, length, R, ax=(1.0, -0.5)):
    n = math.hypot(*ax); ux, uy = ax[0] / n, ax[1] / n
    px, py = uy, -ux                      # perpendicular pointing "up"
    if py > 0: px, py = -px, -py
    t = (XX - sx) * ux + (YY - sy) * uy
    r = (XX - sx) * px + (YY - sy) * py   # >0 = upper side
    body = (t >= 0) & (t <= length) & (np.abs(r) <= R)
    cap = ((t / (R * 0.55)) ** 2 + (r / R) ** 2 <= 1)
    far = (((t - length) / (R * 0.55)) ** 2 + (r / R) ** 2 <= 1)
    mask = body | cap | far

    def col(x, y):
        tt = (x + 0.5 - sx) * ux + (y + 0.5 - sy) * uy
        rr = (x + 0.5 - sx) * px + (y + 0.5 - sy) * py
        k = (rr / R + 1) / 2                 # 0 bottom .. 1 top
        idx = 1 + int(k * 3.2)
        if hashn(x, y, 3) < 0.18 and idx > 1: idx -= 1        # bark grain
        if abs(rr - R * 0.35) < 0.5 and hashn(int(tt), 0, 1) < 0.6: idx = min(4, idx + 1)
        return WOOD_BARK[min(idx, 4)]
    cv.obj(mask, col, WOOD_BARK[0])
    # cut face (end toward the viewer, lower-left)
    fr = R * 0.8
    face = (((XX - sx) / fr) ** 2 + ((YY - sy) / R) ** 2 <= 1)
    cv.obj(face, lambda x, y: WOOD_CUT[2], WOOD_BARK[0])

    def cut(x, y):
        d = math.hypot((x + 0.5 - sx) / fr, (y + 0.5 - sy) / R)
        if d > 0.86: return WOOD_CUT[0]
        if 0.42 < d < 0.64: return WOOD_CUT[1]
        if d < 0.22: return WOOD_CUT[1]
        return WOOD_CUT[2]
    ys, xs = np.where(face)
    for y, x in zip(ys, xs):
        cv.img[y, x] = (*cut(x, y), 255)


def madeira():
    cv = Canvas()
    log(cv, 7.5, 24.5, 15, 3.6)
    log(cv, 12.5, 27.5, 15, 3.6)
    log(cv, 9.5, 19.5, 14, 3.4)
    return cv


# ------------------------------------------------------------------ iso boxes (stone blocks, ingots)
def iso_box(cv, cx, top_y, w, d, h, ramp, taper=0.0, chip=0):
    """Box seen from above-right: top rhombus + left and right faces. (cx, top_y) = top corner."""
    a = (cx, top_y)                       # back corner
    b = (cx + w, top_y + w * 0.5)         # right corner
    c = (cx + w - d, top_y + w * 0.5 + d * 0.5)  # front corner
    e = (cx - d, top_y + d * 0.5)         # left corner
    t = taper
    top = poly([(a[0] + t, a[1] + t * 0.5), (b[0] - t, b[1]), (c[0], c[1] - t * 0.5), (e[0] + t, e[1])])
    left = poly([e, c, (c[0], c[1] + h), (e[0], e[1] + h)])
    right = poly([c, b, (b[0], b[1] + h), (c[0], c[1] + h)])
    mask = top | left | right
    # small chips on the edge for stone
    if chip:
        for k in range(chip):
            x = int(e[0] + hashn(k, cx, 5) * (b[0] - e[0])); y = int(top_y + hashn(cx, k, 6) * 3)
            if 0 <= x < W and 0 <= y < H and hashn(x, y) < 0.5:
                mask[y, x] = False
    n = len(ramp)

    def col(x, y):
        if top[y, x]:
            base = n - 2
            # lit edge along the back-left rim
            if not top[y - 1, x] or not top[y, x - 1]:
                return ramp[n - 1]
            if hashn(x, y, 9) < 0.12: return ramp[base - 1]
            return ramp[base]
        if left[y, x]:
            return ramp[n - 3] if hashn(x, y, 2) > 0.1 else ramp[n - 4]
        return ramp[2] if n > 5 else ramp[1]
    cv.obj(mask, col, ramp[0])


def pedra():
    cv = Canvas()
    iso_box(cv, 9, 14, 9, 7, 5, STONE, taper=0.6, chip=3)
    iso_box(cv, 19, 15, 8, 6, 5, STONE, taper=0.6, chip=3)
    iso_box(cv, 13, 19, 9, 7, 5, STONE, taper=0.6, chip=3)
    iso_box(cv, 14, 9, 8, 6, 5, STONE, taper=0.6, chip=2)
    return cv


def ingots(ramp, glint):
    cv = Canvas()
    iso_box(cv, 11, 16, 10, 5, 3, ramp, taper=1.2)
    iso_box(cv, 17, 19, 10, 5, 3, ramp, taper=1.2)
    iso_box(cv, 7, 20, 10, 5, 3, ramp, taper=1.2)
    iso_box(cv, 13, 12, 10, 5, 3, ramp, taper=1.2)
    for x, y in glint:
        cv.img[y, x] = (*ramp[-1], 255)
    return cv


def ferro():
    return ingots(IRON, [(16, 14), (17, 14), (22, 21)])


# ------------------------------------------------------------------ ouro: coin stacks
def coin_stack(cv, cx, by, n, rx=4.2, ry=2.0):
    for k in range(n):
        cy = by - k * 1.6
        side = ellipse(cx, cy + 0.9, rx, ry)
        face = ellipse(cx, cy, rx, ry)
        mask = side | face

        def col(x, y, cy=cy):
            if face[y, x]:
                d = ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2
                if d > 0.55: return GOLD[3]
                if (x + 0.5 - cx) < -0.5 and (y + 0.5 - cy) < 0.2: return GOLD[5] if d < 0.2 else GOLD[4]
                return GOLD[4]
            return GOLD[2] if (x + y) % 2 else GOLD[1]
        cv.obj(mask, col, GOLD[0])


def ouro():
    cv = Canvas()
    coin_stack(cv, 20, 24, 4)
    coin_stack(cv, 12, 25, 6)
    coin_stack(cv, 17, 28, 2)
    # loose coins
    for cx, cy in [(7, 28), (25, 28)]:
        f = ellipse(cx, cy, 3.0, 1.5)
        cv.obj(f, lambda x, y: GOLD[4] if x < cx else GOLD[3], GOLD[0])
    for x, y in [(10, 15), (11, 15), (18, 18)]:
        cv.img[y, x] = (*GOLD[5], 255)
    return cv


# ------------------------------------------------------------------ comida: wheat sheaf
def comida():
    """Wheat sheaf: fan of ears on top, tied bundle of straw below."""
    cv = Canvas()
    # straw bundle (behind the ears)
    straw = poly([(12.5, 20), (19.5, 20), (21.5, 29), (10.5, 29)])
    def scol(x, y):
        if y >= 28: return WHEAT[2] if x % 2 else WHEAT[1]     # cut ends
        return [WHEAT[3], WHEAT[4], WHEAT[2]][x % 3]
    cv.obj(straw, scol, WHEAT[0])
    # ears: back row first, then front
    ears = [(-58, 10), (58, 10), (-38, 12), (38, 12), (-18, 13), (18, 13), (0, 14)]
    for ang, ln in ears:
        ux, uy = math.sin(math.radians(ang)), -math.cos(math.radians(ang))
        bx, by = 16 + ux * 4, 20 + uy * 4
        stem = np.zeros((H, W), bool)
        for k in range(int(ln * 0.45) + 1):
            xi, yi = int(16 + ux * k * 1.0), int(20 + uy * k * 1.0)
            if 0 <= xi < W and 0 <= yi < H: stem[yi, xi] = True
        cx, cy = 16 + ux * (ln * 0.45 + 2.6), 20 + uy * (ln * 0.45 + 2.6)
        # ear = rotated ellipse along the stalk
        t = (XX - cx) * ux + (YY - cy) * uy
        r = (XX - cx) * -uy + (YY - cy) * ux
        ear = (t / 3.8) ** 2 + (r / 1.6) ** 2 <= 1
        def ecol(x, y, cx=cx, cy=cy, ux=ux, uy=uy):
            rr = (x + 0.5 - cx) * -uy + (y + 0.5 - cy) * ux
            tt = (x + 0.5 - cx) * ux + (y + 0.5 - cy) * uy
            if rr < -0.3: return WHEAT[4] if int(tt + 9) % 2 else WHEAT[5]
            return WHEAT[3] if int(tt + 9) % 2 else WHEAT[2]
        cv.obj(stem & ~ear, lambda x, y: WHEAT[2], WHEAT[0])
        cv.obj(ear, ecol, WHEAT[0])
    tie = (np.abs(YY - 21.5) < 1.1) & (np.abs(XX - 16) < 4.6)
    cv.obj(tie, lambda x, y: (207, 87, 60) if x < 16 else (165, 48, 48), WHEAT[0])
    return cv


# ------------------------------------------------------------------ crystal-like clusters
def shard(cv, bx, by, ang, length, width, ramp, glint=True):
    ux, uy = math.sin(math.radians(ang)), -math.cos(math.radians(ang))
    px, py = -uy, ux
    tip = (bx + ux * length, by + uy * length)
    sh = (bx + ux * length * 0.72, by + uy * length * 0.72)
    l = (bx - px * width, by - py * width)
    r = (bx + px * width, by + py * width)
    l2 = (sh[0] - px * width, sh[1] - py * width)
    r2 = (sh[0] + px * width, sh[1] + py * width)
    left = poly([l, l2, tip, (bx + ux * 0.0, by)]) | poly([l, l2, (sh[0], sh[1]), (bx, by)])
    right = poly([r, r2, tip, (bx, by)]) | poly([r, r2, (sh[0], sh[1]), (bx, by)])
    mask = left | right
    n = len(ramp)

    def col(x, y):
        if left[y, x] and not right[y, x]:
            return ramp[n - 2]
        return ramp[n - 4]
    cv.obj(mask, col, ramp[0])
    # central ridge highlight
    for s in range(int(length)):
        x = int(bx + ux * s * 0.98 - px * 0.6); y = int(by + uy * s * 0.98 - py * 0.6)
        if 0 <= x < W and 0 <= y < H and mask[y, x] and s > 1:
            cv.img[y, x] = (*ramp[n - 1 if glint and s > length * 0.5 else n - 3], 255)


def cluster(ramp, base_ramp=STONE):
    cv = Canvas()
    rock = ellipse(16, 26.5, 10, 3.6)
    cv.obj(rock, lambda x, y: base_ramp[3] if y < 26 else base_ramp[2], base_ramp[0])
    shard(cv, 10, 26, -38, 10, 2.2, ramp)
    shard(cv, 22, 26, 34, 11, 2.3, ramp)
    shard(cv, 16, 27, 6, 18, 3.0, ramp)
    shard(cv, 12.5, 28, -14, 8, 1.8, ramp)
    shard(cv, 20, 28.5, 18, 7, 1.7, ramp)
    return cv


def cristal():
    cv = cluster(CRYST)
    for x, y in [(22, 8), (21, 9), (23, 9), (22, 10)]:
        cv.img[y, x] = (*CRYST[-1], 255)
    return cv


def obsidiana():
    cv = Canvas()
    rock = ellipse(16, 26.5, 10, 3.6)
    cv.obj(rock, lambda x, y: STONE[2] if y < 26 else STONE[1], STONE[0])
    # sharper, lower, glassy blades
    shard(cv, 9, 26, -55, 10, 2.6, OBSID)
    shard(cv, 23, 26, 50, 10, 2.6, OBSID)
    shard(cv, 15, 27, -8, 15, 3.2, OBSID)
    shard(cv, 19, 28, 22, 10, 2.4, OBSID)
    return cv


# ------------------------------------------------------------------ essencia: glowing flask
def essencia():
    cv = Canvas()
    body = ellipse(16, 21.5, 7.2, 6.6)
    neck = (np.abs(XX - 16) <= 2.2) & (YY >= 9) & (YY <= 16)
    glass = body | neck
    liquid = ellipse(16, 22.5, 6.2, 5.6) & (YY > 18.5)

    def gcol(x, y):
        if liquid[y, x]:
            d = math.hypot(x + 0.5 - 14.5, y + 0.5 - 21.5)
            return ESS[4] if d < 1.6 else (ESS[3] if d < 3.6 else ESS[2])
        if neck[y, x] and x < 16: return GLASS[2]
        return GLASS[1] if hashn(x, y, 7) > 0.2 else GLASS[2]
    cv.obj(glass, gcol, ESS[0])
    # glass shine
    for x, y in [(11, 18), (11, 19), (12, 17), (12, 20), (15, 11)]:
        cv.img[y, x] = (*GLASS[3], 255)
    cork = (np.abs(XX - 16) <= 2.6) & (YY >= 6) & (YY < 9.5)
    cv.obj(cork, lambda x, y: CORK[2] if y == 6 else (CORK[1] if x < 17 else CORK[0]), ESS[0])
    # sparkles of the veil around it
    for x, y, c in [(6, 12, ESS[3]), (5, 13, ESS[2]), (7, 13, ESS[2]), (6, 14, ESS[2]), (25, 9, ESS[3]), (26, 15, ESS[4]), (8, 25, ESS[3])]:
        cv.img[y, x] = (*c, 255)
    return cv


SPRITES = dict(madeira=madeira, pedra=pedra, ferro=ferro, ouro=ouro, comida=comida,
               cristal=cristal, obsidiana=obsidiana, essencia=essencia)

if __name__ == '__main__':
    out, prev = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    ims = []
    for k, fn in SPRITES.items():
        cv = fn(); p = f'{out}/mat_{k}.png'; cv.save(p); ims.append(Image.open(p))
    sheet = Image.new('RGBA', (36 * len(ims), 36), (236, 232, 220, 255))
    for i, im in enumerate(ims): sheet.alpha_composite(im, (i * 36 + 2, 2))
    sheet.resize((sheet.width * 6, sheet.height * 6), Image.NEAREST).save(prev)
    print('ok', list(SPRITES))
