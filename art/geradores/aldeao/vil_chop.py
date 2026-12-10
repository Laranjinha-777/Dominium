"""Villager tree-chopping animation, built from the villager's own axe-attack frames.
The game plays work animations at a fixed 10 fps, so timing is done by holding frames.
Cycle (12 frames = 1.2 s): ready -> wind-up -> hold (anticipation) -> fast swing ->
IMPACT (flash + wood chips) -> recoil -> chips fall -> pull axe back -> ready."""
import sys, os, math
import numpy as np
from PIL import Image

SRC, OUT, PREV = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
DIRS = ['North', 'North-East', 'East', 'South-East', 'South']
LW, MW, DW, OUTL = (192, 148, 115), (173, 119, 87), (122, 72, 65), (32, 32, 32)
FLASH = (255, 246, 228)

#           attack frame, dx (recoil), event
# follows the order the attack was drawn in (wind-up -> strike), then holds the strike
SEQ = [(1, 0, None), (3, 0, None), (4, 0, None), (5, 0, None), (6, 0, None),
       (7, 0, None), (8, 0, None), (9, 0, 'impact'), (9, -1, None), (9, 0, None),
       (9, 0, None), (2, 0, None)]


def load(d, i):
    return np.array(Image.open(f'{SRC}/{d}_{i:04d}.png').convert('RGBA'))


def over(dst, src):
    a = Image.fromarray(dst); a.alpha_composite(Image.fromarray(src)); return np.array(a)


def shift(img, dx, dy=0):
    out = np.zeros_like(img); h, w = img.shape[:2]
    out[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)] = img[max(0, -dy):h - max(0, dy), max(0, -dx):w - max(0, dx)]
    return out


def put(img, x, y, rgb, a=255):
    x, y = int(round(x)), int(round(y)); h, w = img.shape[:2]
    if 0 <= x < w and 0 <= y < h:
        p = np.zeros_like(img); p[y, x] = (*rgb, a); img[:] = over(img, p)


def contact(f9):
    """Tip of the axe blade in the strike frame: right-most opaque pixels in the torso band."""
    op = f9[..., 3] > 0
    band = op.copy(); band[:17] = False; band[31:] = False
    xs = np.where(band.any(0))[0]; xm = xs.max()
    ys = np.where(band[:, xm - 1:xm + 1].any(1))[0]
    return xm + 1, ys.mean()


strips = {}
for d in DIRS:
    raw = {i: load(d, i) for i in range(1, 10)}
    H, W = raw[1].shape[:2]
    cx, cy = contact(raw[9])
    rng = np.random.default_rng(len(d) * 7 + 3)
    # chips: burst outwards from the blade (up/right/away), fall with gravity, bounce once
    ground = min(H - 5, cy + 7)
    chips = [dict(x=cx, y=cy + rng.uniform(-1, 1), vx=rng.uniform(0.3, 1.3) * (1 if k % 3 else -0.6),
                  vy=-rng.uniform(1.8, 3.2), c=[LW, MW, LW, DW, MW][k % 5], big=k < 2) for k in range(6)]
    frames = []
    age = None
    for i, (src, dx, ev) in enumerate(SEQ):
        f = shift(raw[src], dx)
        if ev == 'hold':      # anticipation: lift 1px at the top of the wind-up
            f = shift(f, 0, -1)
        if ev == 'impact':
            age = 0
            for ox, oy in [(0, 0), (1, 0), (0, -1), (0, 1), (2, 0), (1, -1), (1, 1)]:
                put(f, cx + ox, cy + oy, FLASH, 255 if abs(ox) + abs(oy) < 2 else 170)
        if age is not None and age > 0:
            for c in chips:
                t = age
                x = c['x'] + c['vx'] * t
                y = c['y'] + c['vy'] * t + 0.55 * t * t
                if y >= ground:
                    y = ground
                a = 255 if t < 3 else (170 if t < 4 else 100)
                put(f, x, y, c['c'], a)
                if c['big'] and t < 3:
                    put(f, x + 1, y, MW, a); put(f, x, y + 1, OUTL, int(a * 0.6))
        if age is not None:
            age += 1
            if age > 5: age = None
        frames.append(f)
    for k, f in enumerate(frames):
        Image.fromarray(f).save(f'{OUT}/{d}_{k + 1:04d}.png')
    strips[d] = frames

# previews (scratch only): all five directions side by side, at game speed (10 fps)
S = 5; pv = []
side = 44
for k in range(len(SEQ)):
    c = Image.new('RGBA', (side * 5, side), (236, 232, 220, 255))
    for j, d in enumerate(DIRS):
        f = Image.fromarray(strips[d][k]); w, h = f.size
        c.alpha_composite(f, (j * side + (side - w) // 2, side - h))
    pv.append(c.convert('RGB').resize((c.width * S, c.height * S), Image.NEAREST))
pv[0].save(PREV + '.gif', save_all=True, append_images=pv[1:], duration=100, loop=0)
sheet = Image.new('RGBA', (side * len(SEQ), side * 5), (236, 232, 220, 255))
for j, d in enumerate(DIRS):
    for k, f in enumerate(strips[d]):
        f = Image.fromarray(f); w, h = f.size
        sheet.alpha_composite(f, (k * side + (side - w) // 2, j * side + side - h))
sheet.resize((sheet.width * 4, sheet.height * 4), Image.NEAREST).save(PREV + '_sheet.png')
print('frames per direction', len(SEQ))
