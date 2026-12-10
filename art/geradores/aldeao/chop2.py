import sys, os, math
import numpy as np
from PIL import Image
src, outdir = sys.argv[1], sys.argv[2]
os.makedirs(outdir + '/frames', exist_ok=True)
TREE = np.array(Image.open(src).convert('RGBA'))
W = H = 64
OX, OY = 22, 24                     # tree 32x32 placed so its base sits at y=55
CUT = 26                            # local row where the trunk is cut
PIV = (13 + OX, 26 + OY)            # hinge: left edge of trunk (notch side)
GROUND = 55
LW, MW, DW, VD = (192, 148, 115), (173, 119, 87), (122, 72, 65), (36, 21, 39)
LEAF1, LEAF2, LEAF3 = (168, 202, 88), (117, 167, 67), (70, 130, 50)
DUST1, DUST2, DUST3 = (168, 181, 178), (129, 151, 150), (192, 148, 115)
FLASH = (232, 193, 112)
SH = (21, 29, 40)
rng = np.random.default_rng(7)


def place(local):
    c = np.zeros((H, W, 4), np.uint8)
    c[OY:OY + 32, OX:OX + 32] = local
    return c


top_l = TREE.copy(); top_l[CUT:] = 0
stump_l = TREE.copy(); stump_l[:CUT] = 0
TOP, STUMP, FULL = place(top_l), place(stump_l), place(TREE)

# cut face on the stump (wood rings), shown once the tree has fallen
STUMPCUT = STUMP.copy()
yc = CUT + OY
for x in range(13 + OX, 19 + OX):
    STUMPCUT[yc, x] = (*LW, 255)
STUMPCUT[yc, 13 + OX] = STUMPCUT[yc, 18 + OX] = (*MW, 255)
STUMPCUT[yc, 15 + OX] = (*MW, 255)
for x in range(14 + OX, 18 + OX):
    if STUMPCUT[yc + 1, x, 3]:
        STUMPCUT[yc + 1, x] = (*MW, 255)


def notch(img, depth):
    """Wedge cut on the left side of the trunk (local rows 25-26)."""
    if depth <= 0:
        return img
    img = img.copy(); y0 = 25 + OY; x0 = 13 + OX
    for i in range(depth):
        img[y0, x0 + i] = (*VD, 255)
        img[y0 + 1, x0 + i] = (*VD, 255) if i == depth - 1 else (*DW, 255)
    img[y0, x0 + depth] = (*LW, 255)
    img[y0 + 1, x0 + depth] = (*MW, 255)
    return img


def shear(img, amount, top_row=OY, bottom_row=OY + 24):
    """Bend the canopy: top rows move most, trunk stays put (wind / hit wobble)."""
    out = np.zeros_like(img)
    out[bottom_row:] = img[bottom_row:]
    for y in range(top_row - 2, bottom_row):
        w = ((bottom_row - y) / (bottom_row - top_row)) ** 1.6
        dx = int(round(amount * w))
        row = img[y]
        if dx > 0:
            out[y, dx:] = row[:-dx]
        elif dx < 0:
            out[y, :dx] = row[-dx:]
        else:
            out[y] = row
    return out


def rotsprite(img, deg, piv, s=8):
    big = np.kron(img, np.ones((s, s, 1), np.uint8))
    th = math.radians(deg); c, sn = math.cos(th), math.sin(th)
    ys, xs = np.mgrid[0:H * s, 0:W * s]
    cx, cy = piv[0] * s, piv[1] * s
    rx = c * (xs - cx) - sn * (ys - cy) + cx
    ry = sn * (xs - cx) + c * (ys - cy) + cy
    ix, iy = np.floor(rx).astype(int), np.floor(ry).astype(int)
    ok = (ix >= 0) & (ix < W * s) & (iy >= 0) & (iy < H * s)
    out = np.zeros_like(big); out[ok] = big[iy[ok], ix[ok]]
    small = np.zeros((H, W, 4), np.uint8)
    blocks = out.reshape(H, s, W, s, 4).transpose(0, 2, 1, 3, 4).reshape(H, W, s * s, 4)
    for yy in range(H):
        for xx in range(W):
            b = blocks[yy, xx]; op = b[b[:, 3] > 0]
            if len(op) >= s * s // 2:
                v, n = np.unique(op, axis=0, return_counts=True)
                small[yy, xx] = v[n.argmax()]
    a = small[..., 3] > 0   # remove orphan pixels left by rotation
    nb = sum(np.roll(np.roll(a, dy, 0), dx, 1) for dy in (-1, 0, 1) for dx in (-1, 0, 1)) - a
    small[a & (nb <= 1)] = 0
    return small


def shadow(ellipses):
    """Soft blob shadow like the wolf sheets (dark navy, alpha gradient)."""
    al = np.zeros((H, W))
    ys, xs = np.mgrid[0:H, 0:W] + 0.5
    for cx, cy, rx, ry, a in ellipses:
        d = ((xs - cx) / rx) ** 2 + ((ys - cy) / ry) ** 2
        al = np.maximum(al, np.clip(1 - d, 0, 1) ** 0.8 * a)
    sh = np.zeros((H, W, 4), np.uint8); sh[..., :3] = SH
    sh[..., 3] = np.round(al * 255).astype(np.uint8)
    return sh


def over(dst, src):
    a = Image.fromarray(dst); a.alpha_composite(Image.fromarray(src)); return np.array(a)


def put(img, x, y, rgb, a=255):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < W and 0 <= y < H and a > 0:
        p = np.zeros((H, W, 4), np.uint8); p[y, x] = (*rgb, a)
        img[:] = over(img, p)


STAND_SH = [(39.5, 55.5, 11, 3.2, 0.55), (42, 55, 6, 2.2, 0.35)]  # offset lower-right like the refs


def fall_shadow(t, k=1.0):  # t: 0 standing -> 1 lying
    cx = 39.5 - 13 * t; rx = 11 + 7 * t; ry = 3.2 + 1.3 * t
    return [(cx, 55.5, rx, ry, 0.55 * k), (41, 56, 5, 2, 0.4)]


class P:
    def __init__(s, x, y, vx, vy, col, kind, life):
        s.x, s.y, s.vx, s.vy, s.col, s.kind, s.life, s.age = x, y, vx, vy, col, kind, life, 0
        s.ground = GROUND - int(rng.integers(0, 3)); s.phase = rng.random() * 6


def step(ps):
    for p in ps:
        p.age += 1
        if p.kind == 'chip':
            p.vy += 0.9; p.x += p.vx; p.y += p.vy
            if p.y >= p.ground:
                p.y = p.ground; p.vx *= 0.3; p.vy = 0
        elif p.kind == 'leaf':
            p.vy = min(p.vy + 0.35, 1.6); p.y += p.vy
            p.x += math.sin(p.age * 1.3 + p.phase) * 0.9 + p.vx
            if p.y >= p.ground:
                p.y = p.ground; p.vx = 0
        elif p.kind == 'dust':
            p.x += p.vx; p.y += p.vy; p.vx *= 0.7; p.vy *= 0.7


def draw(img, ps):
    for p in ps:
        if p.age >= p.life:
            continue
        fade = 1 - max(0, p.age - p.life * 0.6) / (p.life * 0.4)
        a = 255 if fade > 0.8 else (160 if fade > 0.4 else 90)   # stepped alpha, pixel-art style
        if p.kind == 'dust':
            r = [1, 2, 2, 2, 1, 1][min(p.age, 5)]
            for dy in range(-r, 1):
                for dx in range(-r, r + 1):
                    if (dx / (r + 0.5)) ** 2 + (dy / (r + 0.3)) ** 2 <= 1:
                        put(img, p.x + dx, p.y + dy, p.col if dy < 0 else DUST2, a)
        else:
            put(img, p.x, p.y, p.col, a)
            if p.kind == 'chip' and p.age < 3:
                put(img, p.x + 1, p.y, MW, a)


def burst_hit():
    hx, hy = 13 + OX - 1, 25 + OY
    ps = [P(hx, hy + rng.random(), -rng.uniform(0.8, 2.2), -rng.uniform(1.5, 3.5),
            [LW, MW, LW, DW][i % 4], 'chip', int(rng.integers(6, 9))) for i in range(7)]
    for i in range(4):
        ps.append(P(rng.uniform(26, 52), rng.uniform(26, 40), rng.uniform(-0.3, 0.3), 0,
                    [LEAF1, LEAF2, LEAF3][i % 3], 'leaf', 8))
    return ps


def frame(sh, layers, ps=None):
    f = shadow(sh)
    for l in layers:
        f = over(f, l)
    if ps is not None:
        draw(f, ps)
    return f


rows, delays, names = [], [], []

# Row 0: idle - gentle wind sway (loops)
r = [frame(STAND_SH, [shear(FULL, 1.4 * math.sin(i / 8 * 2 * math.pi))]) for i in range(8)]
rows.append(r); delays.append([140] * 8); names.append('idle')

# Rows 1-3: three axe hits; notch deepens, damped wobble, chips + leaves
wob = [2.6, -1.8, 1.2, -0.7, 0.4, -0.2, 0, 0]
for depth in (1, 2, 3):
    ps = burst_hit(); r = []
    for i in range(8):
        img = shear(notch(FULL, depth), wob[i])
        if i == 0:  # impact flash at the notch
            for dx, dy in [(-1, 0), (-2, -1), (-2, 1), (-3, 0)]:
                put(img, 13 + OX + dx, 25 + OY + dy, FLASH if dx > -3 else LW)
        r.append(frame(STAND_SH, [img], ps)); step(ps)
    rows.append(r); delays.append([60, 60, 70, 80, 90, 100, 110, 140]); names.append(f'hit{depth}')

# Row 4: fall - ease-in rotation, impact overshoot + bounce
TOPN = notch(TOP, 3)
angles = [2, 6, 13, 25, 42, 66, 93, 88]
ps = []; r = []
for i, ang in enumerate(angles):
    t = min(ang, 90) / 90
    rot = rotsprite(TOPN, ang, PIV)
    if i == 6:  # impact: dust puffs + leaves bursting off the canopy
        for k, x in enumerate([9, 15, 22, 29, 34]):
            side = -1 if k < 2 else 1
            ps.append(P(x, GROUND - 1, side * rng.uniform(0.8, 1.6),
                        -rng.uniform(0.2, 0.5), [DUST1, DUST3][k % 2], 'dust', 6))
        for k in range(8):
            ps.append(P(rng.uniform(8, 34), rng.uniform(42, 50), rng.uniform(-0.5, 0.5), -rng.uniform(0.8, 1.6),
                        [LEAF1, LEAF2, LEAF3][k % 3], 'leaf', 11))
    if i in (0, 2):
        ps.append(P(13 + OX, 26 + OY, -1, -1.5, LW, 'chip', 6))
    base = STUMPCUT if i >= 1 else notch(STUMP, 3)
    r.append(frame(fall_shadow(t), [base, rot], ps)); step(ps)
rows.append(r); delays.append([180, 140, 110, 85, 70, 60, 90, 90]); names.append('fall')

# Row 5: aftermath - dust settles, the log fades, the stump remains
lying = rotsprite(TOPN, 90, PIV)
fade = [1, 1, 1, 1, 0.75, 0.5, 0.25, 0]
r = []
for i in range(8):
    log = lying.copy(); log[..., 3] = (log[..., 3] * fade[i]).astype(np.uint8)
    r.append(frame(fall_shadow(1, fade[i]), [STUMPCUT, log], ps if i < 6 else None)); step(ps)
rows.append(r); delays.append([90, 100, 110, 120, 110, 110, 110, 900]); names.append('aftermath')

# ---------- export ----------
sheet = Image.new('RGBA', (W * 8, H * len(rows)))
seq, seqd = [], []
for ri, (r, ds, n) in enumerate(zip(rows, delays, names)):
    for ci, (f, d) in enumerate(zip(r, ds)):
        im = Image.fromarray(f); sheet.paste(im, (ci * W, ri * H))
        im.save(f'{outdir}/frames/{ri}_{n}_{ci}.png'); seq.append(im); seqd.append(d)
sheet.save(f'{outdir}/arvore_corte_spritesheet.png')
S = 5; pv = []
order = list(range(8)) * 2 + list(range(8, len(seq)))   # idle twice, then the full chop
for k in order:
    bg = Image.new('RGBA', (W, H), (236, 232, 220, 255)); bg.alpha_composite(seq[k])
    pv.append(bg.convert('RGB').resize((W * S, H * S), Image.NEAREST))
pv[0].save(f'{outdir}/arvore_corte_preview.gif', save_all=True, append_images=pv[1:],
           duration=[seqd[k] for k in order], loop=0)
v = Image.new('RGBA', sheet.size, (236, 232, 220, 255)); v.alpha_composite(sheet)
v.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(sys.argv[3])
print('rows', names, 'sheet', sheet.size)
