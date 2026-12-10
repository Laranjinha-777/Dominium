"""Carvalho (oak) for Dominium - a new tree type in the same style as the existing tree:
64x64 frames, trunk base at (36, 55), soft ground shadow, the same greens/browns.
Broad clumped canopy on a stout trunk with roots - a different silhouette from the conifer.
One parametric generator draws it at any growth g (0 = sprout ... 1 = adult), so every stage is
real pixel art (not a scaled copy).
Outputs (arvores/):
  arvore_carvalho_balanco.png  8 frames  adult swaying in the wind (+ leaf shimmer)
  arvore_carvalho_crescer.png 12 frames  sprout -> sapling -> young tree -> adult
  arvore_muda_00/01/02.png      1 frame   saplings at three sizes"""
import sys, os, math
import numpy as np
from PIL import Image

F = 64
AX, AY = 36, 55
OUT = (21, 29, 40)
LEAF = [(25, 51, 45), (37, 86, 46), (70, 130, 50), (117, 167, 67), (168, 202, 88)]
BARK = [(52, 28, 39), (77, 43, 50), (122, 72, 65), (173, 119, 87), (192, 148, 115)]
SH = (21, 29, 40)


def hsh(*a):
    v = math.sin(sum(x * (12.9898 + 7.1 * i) for i, x in enumerate(a)) + 0.37) * 43758.5453
    return v - math.floor(v)


def vnoise(x, y, s=0):
    xi, yi = math.floor(x), math.floor(y); fx, fy = x - xi, y - yi
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b, c, d = hsh(xi, yi, s), hsh(xi + 1, yi, s), hsh(xi, yi + 1, s), hsh(xi + 1, yi + 1, s)
    return (a + (b - a) * fx) + ((c + (d - c) * fx) - (a + (b - a) * fx)) * fy


def blobs_for(g):
    """Canopy clumps (cx, cy, r) relative to the trunk top, scaled by growth."""
    R = 2.5 + 9.5 * g
    base = [(0.0, -0.55, 1.0), (-0.85, -0.15, 0.72), (0.85, -0.1, 0.7), (-0.45, -1.05, 0.62),
            (0.5, -1.0, 0.6), (-1.25, 0.25, 0.48), (1.25, 0.3, 0.46), (0.0, 0.2, 0.62)]
    n = 2 if g < 0.25 else 4 if g < 0.5 else 6 if g < 0.75 else 8
    bl = base[:n]
    if g < 0.5: bl = [(bx, by - 0.25, br) for bx, by, br in bl]          # crown sits above the stem
    return [(bx * R, by * R, br * R) for bx, by, br in bl], R


def draw(g, phase=None, amp=0.0, shimmer_t=None):
    img = np.zeros((F, F, 4), np.uint8)
    col = {}                                         # (x,y) -> colour, then outline + shadow

    def P(x, y, c):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < F and 0 <= y < F: col[(x, y)] = c

    if g < 0.12:                                     # ---- sprout: a stem with pairs of leaves
        t = g / 0.12
        h = 3 + int(5 * t)
        for j in range(h): P(AX, AY - 1 - j, LEAF[2] if j < h - 2 else LEAF[3])
        pairs = 1 + int(2 * t)
        for k in range(pairs):
            y = AY - h + 1 + k * 2
            ln = 2 if k == 0 else 3
            for side in (-1, 1):
                for i in range(1, ln + 1):
                    P(AX + side * i, y - (1 if i == ln else 0), LEAF[4] if side < 0 else LEAF[3])
        for i in range(-3, 4):                       # little mound of turned earth
            P(AX + i, AY, BARK[2] if i < 0 else BARK[1])
        for i in range(-2, 3): P(AX + i, AY - 1 if abs(i) < 2 and False else AY, BARK[2] if i < 1 else BARK[1])
        img = paint(col, img, shadow_r=4)
        return img
    # ---- trunk with roots
    th = 6 + 12 * g                                   # trunk height (px): saplings have a real stem
    tw = 0.5 + 3.1 * g ** 1.5                         # half-width at the base (thin when young)
    top = AY - th
    for j in range(int(th) + 1):
        y = AY - j
        half = tw * (1 - 0.45 * j / th)
        hi = int(math.floor(half)) if half >= 1 else 0
        for x in range(AX - hi, AX + hi + 1):
            u = (x - (AX - half)) / max(2 * half, 1)
            c = BARK[3] if u < 0.35 else (BARK[2] if u < 0.75 else BARK[1])
            if (x * 3 + y) % 7 == 0 and 0.2 < u < 0.8: c = BARK[1]          # bark furrows
            P(x, y, c)
    if g > 0.45:                                      # roots flaring out
        r = int(2 + 3 * g)
        for side in (-1, 1):
            for k in range(r):
                P(AX + side * (tw + k), AY - (1 if k < r - 1 else 0), BARK[3] if side < 0 else BARK[1])
                P(AX + side * (tw + k * 0.7), AY, BARK[2])
    if g > 0.3:                                       # two limbs into the crown
        for side in (-1, 1):
            for k in range(int(2 + 4 * g)):
                P(AX + side * (1 + k * 0.8), top + 2 - k, BARK[2] if side < 0 else BARK[1])
    # ---- canopy
    blobs, R = blobs_for(g)
    cy0 = top
    for yy in range(F):
        # wind: the crown bends, more at the top (travelling wave)
        off = 0
        if phase is not None:
            hgt = max(0.0, (cy0 + R * 0.3 - yy) / (R * 2.2))
            off = int(round(amp * hgt ** 1.2 * math.sin(phase - 0.35 * (cy0 - yy))))
        for xx in range(F):
            best = None
            for bx, by, br in blobs:
                dx, dy = xx - (AX + bx), yy - (cy0 + by)
                d = (dx * dx + dy * dy) / (br * br)
                if d <= 1 and (best is None or d < best[0]):
                    best = (d, dx / br, dy / br)
            if best is None: continue
            d, nx, ny = best
            lit = -0.62 * nx - 0.78 * ny + 0.25 * (1 - d)
            lit += (vnoise(xx * 0.45, yy * 0.45, 3) - 0.5) * 0.7           # leaf clusters
            i = 4 if lit > 0.75 else 3 if lit > 0.35 else 2 if lit > -0.05 else 1 if lit > -0.45 else 0
            if shimmer_t is not None and i in (2, 3) and math.sin(shimmer_t + xx * 1.7 + yy * 2.3) > 0.93:
                i += 1                                                   # leaves catching the light
            P(xx + off, yy, LEAF[i])
    if g < 0.45:  # drawn last so it stays in front                                      # young tree tied to a wooden stake
        sx = AX - 3
        for j in range(int(th * 0.8) + 2): P(sx, AY - j, BARK[3] if j % 4 else BARK[2])
        P(sx, AY - int(th * 0.8) - 2, BARK[4])
        ty = AY - int(th * 0.5)
        for x in range(sx, AX + 1): P(x, ty, (192, 148, 115))          # rope
    return paint(col, img, shadow_r=4 + 11 * g)


def paint(col, img, shadow_r):
    # soft ground shadow (lower-right, like the other tree)
    ys, xs = np.mgrid[0:F, 0:F] + 0.5
    d = ((xs - (AX + 2)) / shadow_r) ** 2 + ((ys - (AY + 1)) / (shadow_r * 0.32)) ** 2
    al = np.clip(1 - d, 0, 1) ** 0.8 * 0.45
    img[..., :3] = SH; img[..., 3] = (al * 255).astype(np.uint8)
    keys = set(col)
    for (x, y), c in col.items():
        img[y, x] = (*c, 255)
    for (x, y) in keys:
        for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            X, Y = x + ex, y + ey
            if (X, Y) not in keys and 0 <= X < F and 0 <= Y < F:
                img[Y, X] = (*OUT, 255)
    return img


def strip(frames):
    out = Image.new('RGBA', (F * len(frames), F))
    for k, f in enumerate(frames): out.paste(Image.fromarray(f), (k * F, 0))
    return out


if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    sway = [draw(1.0, phase=2 * math.pi * k / 8, amp=1.2, shimmer_t=2 * math.pi * k / 8) for k in range(8)]
    strip(sway).save(f'{out}/arvore_carvalho_balanco.png')
    G = [0.0, 0.05, 0.1, 0.16, 0.24, 0.33, 0.43, 0.54, 0.66, 0.78, 0.9, 1.0]
    strip([draw(g) for g in G]).save(f'{out}/arvore_carvalho_crescer.png')
    for k, g in enumerate((0.06, 0.18, 0.32)):
        strip([draw(g)]).save(f'{out}/arvore_muda_{k:02d}.png')
    print('ok')
