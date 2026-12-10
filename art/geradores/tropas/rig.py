"""Pixel rig for the troops, drawn from scratch in the style of the villager:
~28px tall chibi, 1px dark outline around every part, light from the top-left, 4-tone ramps.
Every part is drawn in every frame from joint positions, so nothing can vanish."""
import math
import numpy as np

OUTL = (32, 32, 32)
SKIN = [(197, 115, 102), (232, 153, 120), (238, 172, 138), (242, 189, 155)]
EYEW, PUPIL, MOUTH, BLUSH = (252, 254, 254), (20, 42, 26), (133, 65, 71), (207, 123, 105)
HAIR = [(36, 21, 39), (52, 28, 39), (77, 43, 50), (101, 59, 43)]
BRONZE = [(96, 44, 44), (136, 75, 43), (190, 119, 43), (232, 193, 112)]
GLINT = (255, 240, 200)
TEAM = [(96, 0, 96), (176, 0, 176), (255, 0, 255), (255, 128, 255)]          # dark .. light
LINEN = [(122, 72, 65), (173, 119, 87), (192, 148, 115), (242, 220, 159)]
LEATHER = [(52, 28, 39), (77, 43, 50), (122, 72, 65), (173, 119, 87)]
BOOT = [(36, 21, 39), (52, 28, 39), (77, 43, 50), (101, 59, 43)]
WOOD = [(77, 43, 50), (101, 59, 43), (126, 74, 48), (178, 116, 57)]
L = (-0.62, -0.78)


def tone(nx, ny, base=0.0):
    lit = L[0] * nx + L[1] * ny + base
    return 3 if lit > 0.55 else 2 if lit > 0.0 else 1 if lit > -0.55 else 0


class Fig:
    """Layered pixel drawing: each part is a dict of pixels; parts are composited in order and
    each gets its own outline (so overlapping parts stay readable, like hand-drawn sprites)."""
    def __init__(self, W, H):
        self.W, self.H = W, H
        self.parts = []

    def part(self):
        p = {}; self.parts.append(p); return p

    def render(self):
        img = np.zeros((self.H, self.W, 4), np.uint8)
        for p in self.parts:
            keys = set(p)
            # outline first (only around this part), then the part on top
            for (x, y), c in p.items():
                if c is None: continue
                for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    X, Y = x + ex, y + ey
                    if (X, Y) not in keys and 0 <= X < self.W and 0 <= Y < self.H:
                        img[Y, X] = (*OUTL, 255)
            for (x, y), c in p.items():
                if 0 <= x < self.W and 0 <= y < self.H:
                    img[y, x] = (*(c if c is not None else OUTL), 255)
        return img


def ellipse(p, cx, cy, rx, ry, ramp, base=0.0, clip=None):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx, dy = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            d = dx * dx + dy * dy
            if d <= 1 and (clip is None or clip(x, y)):
                p[(x, y)] = ramp[tone(dx, dy, base + 0.3 * (1 - d))]


def rect(p, x0, y0, x1, y1, ramp, round_=1):
    w = x1 - x0 + 1; h = y1 - y0 + 1
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if round_ and ((x in (x0, x1)) and (y in (y0, y1))): continue
            nx = (x - (x0 + x1) / 2) / max(1, w / 2); ny = (y - (y0 + y1) / 2) / max(1, h / 2)
            p[(x, y)] = ramp[tone(nx, ny * 0.6, 0.15)]


def limb(p, pts, r, ramp, base=0.0):
    """Thick stroke through joints (radius r ~ 1.0 -> 2px wide), shaded across the stroke."""
    segs = list(zip(pts[:-1], pts[1:]))
    xs = [q[0] for q in pts]; ys = [q[1] for q in pts]; R = r + 1
    for y in range(int(min(ys) - R), int(max(ys) + R + 1)):
        for x in range(int(min(xs) - R), int(max(xs) + R + 1)):
            px, py = x + 0.5, y + 0.5; best = None
            for a, b in segs:
                vx, vy = b[0] - a[0], b[1] - a[1]; l2 = vx * vx + vy * vy or 1
                t = max(0, min(1, ((px - a[0]) * vx + (py - a[1]) * vy) / l2))
                cx, cy = a[0] + vx * t, a[1] + vy * t
                d = math.hypot(px - cx, py - cy)
                if d <= r and (best is None or d < best[0]):
                    best = (d, (px - cx) / max(r, 1e-3), (py - cy) / max(r, 1e-3))
            if best:
                p[(x, y)] = ramp[tone(best[1], best[2], base)]


def put(p, x, y, c):
    p[(int(math.floor(x)), int(math.floor(y)))] = c


def line(p, a, b, c):
    n = max(1, int(math.ceil(max(abs(b[0] - a[0]), abs(b[1] - a[1])))))
    for k in range(n + 1):
        t = k / n
        put(p, a[0] + (b[0] - a[0]) * t + 0.5 - 0.5, a[1] + (b[1] - a[1]) * t, c)
