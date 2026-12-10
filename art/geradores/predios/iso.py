"""Tiny isometric pixel-art renderer for building sprites in the game's style.
Projection matches the 32x16 tiles: tile x -> right-down, tile y -> left-down.
Image width = size*32; the footprint's bottom tip sits on the last row (the game aligns it
to the ground diamond). Light from the upper-left: the left (front-left) faces are lit,
the right (front-right) faces are in shade."""
import math
import numpy as np
from PIL import Image

# palette (all taken from the game's assets)
OUT = (36, 21, 39)
WOOD = [(36, 21, 39), (52, 28, 39), (77, 43, 50), (122, 72, 65), (173, 119, 87), (192, 148, 115)]
THATCH = [(77, 43, 50), (136, 75, 43), (190, 119, 43), (218, 134, 62), (232, 193, 112), (255, 248, 196)]
STONE = [(21, 29, 40), (32, 46, 55), (57, 74, 80), (87, 114, 119), (129, 151, 150), (168, 181, 178)]
TEAM = [(96, 0, 96), (176, 0, 176), (255, 0, 255), (255, 128, 255)]
FIRE = [(165, 48, 48), (207, 87, 60), (222, 158, 65), (232, 193, 112), (255, 248, 196)]
DIRT = [(77, 43, 50), (122, 72, 65), (136, 75, 43), (173, 119, 87)]
GREEN = [(25, 51, 45), (37, 86, 46), (70, 130, 50), (117, 167, 67), (168, 202, 88)]
FUR = [(21, 29, 40), (32, 46, 55), (57, 74, 80), (87, 114, 119), (129, 151, 150)]


def hsh(*a):
    v = math.sin(sum(x * (12.9898 + 7.1 * i) for i, x in enumerate(a)) + 0.5) * 43758.5453
    return v - math.floor(v)


class Iso:
    def __init__(self, size, height):
        self.n = size
        self.W = size * 32
        self.H = size * 16 + height
        self.img = np.zeros((self.H, self.W, 4), np.uint8)
        self.ox = size * 16           # screen x of tile corner (0,0)
        self.oy = height              # screen y of tile corner (0,0) on the ground (z=0)
        self.YY, self.XX = np.mgrid[0:self.H, 0:self.W] + 0.5

    # projection --------------------------------------------------------------
    def P(self, tx, ty, z=0.0):
        return (self.ox + (tx - ty) * 16, self.oy + (tx + ty) * 8 - z)

    def poly(self, pts):
        m = np.zeros((self.H, self.W), bool)
        n = len(pts)
        for i in range(n):
            (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
            cond = (y0 > self.YY) != (y1 > self.YY)
            xint = (x1 - x0) * (self.YY - y0) / ((y1 - y0) if y1 != y0 else 1e-9) + x0
            m ^= cond & (self.XX < xint)
        return m

    def fill(self, mask, fn):
        ys, xs = np.where(mask)
        for y, x in zip(ys, xs):
            c = fn(x, y)
            if c is not None:
                self.img[y, x] = (*c, 255)

    def px(self, x, y, c):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < self.W and 0 <= y < self.H:
            self.img[y, x] = (*c, 255)

    def line(self, a, b, c):
        (x0, y0), (x1, y1) = a, b
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for k in range(n + 1):
            t = k / max(n, 1)
            self.px(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, c)

    # local face coordinates ----------------------------------------------------
    def face_uv(self, x, y, origin, eu, ev):
        """Solve p = origin + u*eu + v*ev for a pixel centre (affine face coords)."""
        px_, py_ = x + 0.5 - origin[0], y + 0.5 - origin[1]
        det = eu[0] * ev[1] - eu[1] * ev[0]
        u = (px_ * ev[1] - py_ * ev[0]) / det
        v = (eu[0] * py_ - eu[1] * px_) / det
        return u, v

    # primitives -------------------------------------------------------------------
    def box(self, x0, y0, x1, y1, z0, z1, left, right, top=None):
        """Walls of a block. left(u,v,x,y)/right(...) give colours: u along the wall (px),
        v up from z0 (px). The visible walls are y=y1 (front-left) and x=x1 (front-right)."""
        A, B = self.P(x0, y1, z0), self.P(x1, y1, z0)
        C = self.P(x1, y0, z0)
        lf = self.poly([A, B, self.P(x1, y1, z1), self.P(x0, y1, z1)])
        rf = self.poly([B, C, self.P(x1, y0, z1), self.P(x1, y1, z1)])
        eu_l = ((B[0] - A[0]), (B[1] - A[1])); el = math.hypot(*eu_l)
        eu_r = ((C[0] - B[0]), (C[1] - B[1])); er = math.hypot(*eu_r)
        self.fill(lf, lambda x, y: left(*self._uvw(x, y, A, eu_l, el, z1 - z0), x, y))
        self.fill(rf, lambda x, y: right(*self._uvw(x, y, B, eu_r, er, z1 - z0), x, y))
        if top is not None:
            tp = self.poly([self.P(x0, y0, z1), self.P(x1, y0, z1), self.P(x1, y1, z1), self.P(x0, y1, z1)])
            self.fill(tp, lambda x, y: top(x, y))
        return lf, rf

    def wall_paint(self, x0, y0, x1, y1, z0, z1, side, u0, u1, v0, v1, fn):
        """Paint a rectangle on a wall in wall coordinates: u = px along the wall from its
        left end, v = px up from z0. side 'left' = wall y=y1, 'right' = wall x=x1."""
        if side == 'left':
            A, B = self.P(x0, y1, z0), self.P(x1, y1, z0)
            m = self.poly([A, B, self.P(x1, y1, z1), self.P(x0, y1, z1)])
        else:
            A, B = self.P(x1, y1, z0), self.P(x1, y0, z0)
            m = self.poly([A, B, self.P(x1, y0, z1), self.P(x1, y1, z1)])
        eu = (B[0] - A[0], B[1] - A[1]); el = math.hypot(*eu)
        ys, xs = np.where(m)
        for y, x in zip(ys, xs):
            u, v = self._uvw(x, y, A, eu, el, 0)
            if u0 <= u < u1 and v0 <= v < v1:
                c = fn(u - u0, v - v0, u1 - u0, v1 - v0)
                if c is not None: self.img[y, x] = (*c, 255)

    def _uvw(self, x, y, origin, eu, elen, hgt):
        u, v = self.face_uv(x, y, origin, eu, (0, -1))
        return u * elen, v                                   # u in px along the wall, v in px up

    def gable_roof_x(self, x0, y0, x1, y1, z_eave, z_ridge, over=0.18, front_fn=None, back_fn=None, gable_fn=None):
        """Gable roof with the ridge along tile-x (from x0 to x1), at y = middle."""
        ym = (y0 + y1) / 2
        xa, xb = x0 - over, x1 + over
        ya, yb = y0 - over, y1 + over
        back = self.poly([self.P(xa, ya, z_eave), self.P(xb, ya, z_eave), self.P(xb, ym, z_ridge), self.P(xa, ym, z_ridge)])
        front = self.poly([self.P(xa, ym, z_ridge), self.P(xb, ym, z_ridge), self.P(xb, yb, z_eave), self.P(xa, yb, z_eave)])
        gable = self.poly([self.P(x1, y0, z_eave), self.P(x1, ym, z_ridge), self.P(x1, y1, z_eave)])
        R0, R1 = self.P(xa, ym, z_ridge), self.P(xb, ym, z_ridge)
        if gable_fn: self.fill(gable, lambda x, y: gable_fn(x, y))
        if back_fn: self.fill(back, lambda x, y: back_fn(x, y, self._roof_uv(x, y, R0, R1, self.P(xa, ya, z_eave))))
        if front_fn: self.fill(front, lambda x, y: front_fn(x, y, self._roof_uv(x, y, R0, R1, self.P(xa, yb, z_eave))))
        return back, front, gable, (R0, R1, self.P(xa, yb, z_eave), self.P(xb, yb, z_eave), self.P(xb, ya, z_eave))

    def _roof_uv(self, x, y, R0, R1, E0):
        """u along the ridge (px), v from ridge (0) to eave (1)."""
        eu = (R1[0] - R0[0], R1[1] - R0[1]); ev = (E0[0] - R0[0], E0[1] - R0[1])
        u, v = self.face_uv(x, y, R0, eu, ev)
        return u * math.hypot(*eu), v

    def outline(self, col=OUT):
        a = self.img[..., 3] == 255
        P = np.pad(a, 1)
        touch = P[:-2, 1:-1] | P[2:, 1:-1] | P[1:-1, :-2] | P[1:-1, 2:]
        self.img[~a & touch] = (*col, 255)

    def finish(self, sh=None):
        """Outline the silhouette, then lay the soft ground shadow under everything."""
        self.outline()
        if sh: self.shadow(*sh)

    def shadow(self, cx, cy, rx, ry, a=0.35):
        d = ((self.XX - cx) / rx) ** 2 + ((self.YY - cy) / ry) ** 2
        al = np.clip(1 - d, 0, 1) ** 0.7 * a
        sh = np.zeros_like(self.img); sh[..., :3] = (21, 29, 40); sh[..., 3] = (al * 255).astype(np.uint8)
        under = Image.fromarray(sh); under.alpha_composite(Image.fromarray(self.img))
        self.img = np.array(under)

    def save(self, path, crop_top=True):
        im = Image.fromarray(self.img)
        if crop_top:
            ys = np.where(self.img[..., 3] > 0)[0]
            if len(ys):
                im = im.crop((0, max(0, ys.min() - 1), self.W, self.H))
        im.save(path)
        return im


# ----------------------------------------------------------------- material painters
def logs_h(lit):
    """Horizontal log wall: round logs stacked, 4px each, with dark seams and end grain."""
    base = 4 if lit else 3
    def f(u, v, x, y):
        row = int(v) // 4
        k = v % 4
        if k < 0.9: c = WOOD[1]
        elif k < 1.9: c = WOOD[base]
        elif k < 3.1: c = WOOD[base - 1]
        else: c = WOOD[base - 2]
        if hsh(int(u / 5), row) < 0.12 and 1 < k < 3: c = WOOD[base - 2]      # knots / splits
        return c
    return f


def planks_v(lit, w=3):
    base = 4 if lit else 3
    def f(u, v, x, y):
        col = int(u) // w
        if int(u) % w == 0: return WOOD[1]
        c = WOOD[base - (col % 2)]
        if hsh(col, int(v / 6)) < 0.1: c = WOOD[base - 2]
        return c
    return f


def stone_wall(lit):
    base = 4 if lit else 3
    def f(u, v, x, y):
        row = int(v) // 3
        off = 3 if row % 2 else 0
        if int(v) % 3 == 0: return STONE[1]
        if int(u + off) % 6 == 0: return STONE[1]
        c = STONE[base] if hsh(int((u + off) / 6), row) > 0.3 else STONE[base - 1]
        if int(v) % 3 == 2 and lit: c = STONE[min(5, base + 1)] if hsh(int(u), row) > 0.6 else c
        return c
    return f


def thatch(lit_side):
    """Thatch: straw bundles running down the roof, ragged dark eave row."""
    def f(x, y, uv):
        u, v = uv
        if v > 0.93: return THATCH[1]
        strand = int(u) % 3
        band = int(v * 5)
        base = 4 if lit_side else 3
        if strand == 0: c = THATCH[base - 1]
        else: c = THATCH[base]
        if hsh(int(u / 2), band) < 0.18: c = THATCH[base - 2]
        if v < 0.08: c = THATCH[2]                       # ridge binding
        if lit_side and strand == 1 and hsh(int(u), int(v * 9)) > 0.8: c = THATCH[5]
        return c
    return f


def gable_wood():
    def f(x, y):
        return WOOD[2] if x % 3 else WOOD[1]
    return f
