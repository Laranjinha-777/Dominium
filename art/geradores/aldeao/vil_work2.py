"""Villager 'construir' (hammer) and 'coletar' (gather fruit/meat) animations, built from the
villager's own frames like cortar/minerar/cultivar.
  construir: the axe swing with a hammer instead of the axe; on impact a spark, wood splinters
             and a puff of dust (10 fps, 12 frames, 5 directions)
  coletar  : idle pose crouches (legs only), picks a morsel off the ground in front, rises and
             drops it into a woven basket beside him; the basket bumps (10 fps, 10 frames)"""
import sys, os, math
import numpy as np
from PIL import Image

OLD = r'C:/Users/Usuario/Dominium/art/geradores/aldeao'
sys.path.insert(0, OLD)
import tools
from tools import find_tool, erase_head, drop_specks, clean_hanging, restore_body, raster, OUTL, ATK, COVER
from vil_work import SEQ, load, over, shift, put, strike_tip
from human_death5 import kneel

BASE = sys.argv[1]
DIRS = ['North', 'North-East', 'East', 'South-East', 'South']
D2 = {'North': 'n', 'North-East': 'ne', 'East': 'e', 'South-East': 'se', 'South': 's'}
IRON = [(32, 46, 55), (66, 80, 102), (143, 162, 186), (234, 240, 248)]
WOOD = [(36, 21, 39), (77, 43, 50), (122, 72, 65), (173, 119, 87), (192, 148, 115)]
DUST = [(192, 148, 115), (168, 181, 178)]
SPARK = [(255, 246, 228), (255, 214, 120)]


# ----------------------------------------------------------------------------- hammer
def draw_hammer(a, info):
    h, w = a.shape[:2]
    (Hx, Hy), (ux, uy) = info['H'], info['u']
    px, py = -uy, ux
    fill = {}
    for k in np.arange(0.0, 2.51, 0.25):          # head thickness along the handle (dense: no gaps)
        for t in np.arange(-2.5, 2.51, 0.25):
            x = int(math.floor(Hx + ux * k + px * t + 0.5)); y = int(math.floor(Hy + uy * k + py * t + 0.5))
            lit = (px * t) * -0.7 + (py * t) * -0.7 > 0
            c = IRON[2] if k < 1.6 else IRON[1]
            if lit and k < 0.5: c = IRON[3]
            fill[(x, y)] = c
    tip = info.get('tip')
    if tip is not None:
        for (x, y) in raster([tip, (Hx, Hy)]):
            fill.setdefault((x, y), tools.W_MID)
        for k in range(1, 8):
            x, y = int(round(Hx - ux * k)), int(round(Hy - uy * k))
            if not (0 <= x < w and 0 <= y < h): break
            if a[y, x, 3] and tuple(int(v) for v in a[y, x, :3]) in tools.SKIN: break
            if not a[y, x, 3]: fill.setdefault((x, y), tools.W_MID if k % 2 else tools.W_HI)
    outline = set()
    for (x, y) in fill:
        for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + ex, y + ey) not in fill: outline.add((x + ex, y + ey))
    out = a.copy(); drawn = np.zeros((h, w), bool)
    for (x, y) in outline:
        if 0 <= x < w and 0 <= y < h: out[y, x] = (*OUTL, 255); drawn[y, x] = True
    for (x, y), c in fill.items():
        if 0 <= x < w and 0 <= y < h: out[y, x] = (*c, 255); drawn[y, x] = True
    return out, drawn


def hammer_frame(a, d, i):
    key = (d, i)
    if key in ATK and ATK[key] is None:
        return a
    info = find_tool(a, ATK.get(key))
    if info is None:
        return a
    b = a.copy() if key in COVER else restore_body(a, clean_hanging(drop_specks(erase_head(a, info['head'])), a))
    out, drawn = draw_hammer(b, info)
    return tools.clean_floating(out, drawn)


def construir():
    out = {}
    for d in DIRS:
        raw = {i: load(d, i) for i in range(1, 10)}
        src = {i: hammer_frame(raw[i], d, i) for i in range(1, 10)}
        cx, cy = strike_tip(src[9])
        rng = np.random.default_rng(len(d) * 31 + 7)
        chips = [dict(x=cx, y=cy, vx=rng.uniform(0.3, 1.4) * (1 if k % 3 else -0.7), vy=-rng.uniform(1.4, 2.6),
                      c=[WOOD[4], WOOD[3], WOOD[4], WOOD[2]][k % 4]) for k in range(5)]
        ground = min(raw[9].shape[0] - 5, cy + 8)
        frames, age = [], None
        for s_, dx, ev in SEQ:
            f = shift(src[s_], dx)
            if ev == 'impact': age = 0
            if age is not None:
                t = age
                if t == 0:
                    for ox, oy, c in [(0, 0, SPARK[0]), (1, -1, SPARK[0]), (-1, -1, SPARK[1]), (1, 1, SPARK[1]), (2, 0, SPARK[1]), (-1, 1, SPARK[1])]:
                        put(f, cx + ox, cy + oy, c)
                if t <= 3:                                   # dust puff at the struck point
                    r = [1, 2, 2, 1][t]
                    for ox in range(-r, r + 1):
                        put(f, cx + ox + t * 0.5, cy + 2 - t * 0.5, DUST[(ox + t) % 2], [220, 170, 120, 70][t])
                for p in chips:
                    x = p['x'] + p['vx'] * t; y = min(ground, p['y'] + p['vy'] * t + 0.6 * t * t)
                    put(f, x, y, p['c'], 255 if t < 3 else 150)
                age += 1
                if age > 4: age = None
            frames.append(f)
        out[d] = frames
    return out


# ----------------------------------------------------------------------------- gather
FWD = {'North': (0.2, -1), 'North-East': (1, -0.5), 'East': (1, 0.1), 'South-East': (1, 0.5), 'South': (0.15, 1)}
BERRY = [(117, 36, 56), (165, 48, 48), (207, 87, 60), (255, 214, 240)]
MEAT = [(117, 36, 56), (165, 48, 48), (223, 132, 165), (242, 220, 159)]
BASKET = [(77, 43, 50), (136, 75, 43), (190, 119, 43), (218, 134, 62)]


def pad(img, W=40, H=40):
    """Put an idle frame into a bigger canvas (feet on the same row), room for the basket."""
    ys, xs = np.where(img[..., 3] > 0)
    out = np.zeros((H, W, 4), np.uint8)
    ox = (W - img.shape[1]) // 2; oy = H - 6 - ys.max()
    for y, x in zip(ys, xs):
        out[y + oy, x + ox] = img[y, x]
    return out


def basket(f, x, y, bump=0, items=0):
    x, y = int(round(x)), int(round(y)) - bump
    rows = [(-4, 4), (-4, 4), (-3, 3), (-3, 3)]
    for j, (a, b) in enumerate(rows):
        for i in range(a, b + 1):
            c = BASKET[2] if (i + j) % 2 else BASKET[3]
            if i in (a, b): c = BASKET[1]
            put(f, x + i, y - j, c)
    for i in range(-5, 6):
        put(f, x + i, y - 4, BASKET[1])
    for k in range(min(items, 5)):                       # what has been gathered so far
        put(f, x - 3 + k * 1.5, y - 5 - (k % 2), BERRY[2] if k % 2 else MEAT[1])
        put(f, x - 3 + k * 1.5, y - 6 - (k % 2), BERRY[3] if k % 2 else MEAT[2])
    for i in (-5, 5): put(f, x + i, y - 3, OUTL)
    for i in range(-4, 5): put(f, x + i, y + 1, OUTL)


def morsel(f, x, y, kind):
    pal = BERRY if kind == 0 else MEAT
    for dx, dy, c in [(0, 0, pal[1]), (1, 0, pal[1]), (0, -1, pal[2]), (1, -1, pal[3]), (-1, 0, pal[0]), (0, 1, pal[0])]:
        put(f, x + dx, y + dy, c)
    if kind == 0:
        put(f, x + 1, y - 2, (70, 130, 50))                # berry leaf


def coletar():
    out = {}
    for d in DIRS:
        idle = np.array(Image.open(f'{BASE}/parado/unit_aldeao_{D2[d]}.png').convert('RGBA'))
        base = pad(idle)
        ys, xs = np.where(base[..., 3] > 0)
        foot = ys.max(); cxm = (xs.min() + xs.max()) / 2
        fx, fy = FWD[d]
        pick = (cxm + fx * 7, foot - 1 + fy * 2)                         # spot on the ground in front
        side = -1 if fx >= 0 else 1
        bas = (cxm + side * 11, foot)                                     # basket beside him
        hand_low = (cxm + fx * 5, foot - 6)
        hand_mid = (cxm + fx * 3, foot - 12)
        #           crouch, morsel position (None = on the ground / in basket), basket bump
        seq = [(0.0, 'ground', 0), (0.45, 'ground', 0), (0.85, 'ground', 0), (1.0, hand_low, 0),
               (0.8, hand_low, 0), (0.45, hand_mid, 0), (0.15, 'fly', 0), (0.0, 'in', 1), (0.0, 'in', 0), (0.0, 'in', 0)]
        frames = []
        for k, (c, m, bump) in enumerate(seq):
            body = kneel(base.copy(), c * 0.8, -fx if fx else 1)          # crouch: only the legs fold
            f = np.zeros_like(base)
            basket(f, *bas, bump=bump, items=3 if m != 'in' else 4)
            f = over(f, body)
            kind = 0 if d in ('North', 'East', 'South') else 1            # fruit in some views, meat in others
            if m == 'ground':
                morsel(f, pick[0], pick[1], kind)
            elif m == 'fly':
                morsel(f, (hand_mid[0] + bas[0]) / 2, min(hand_mid[1], bas[1] - 10) - 2, kind)
            elif m != 'in':
                morsel(f, m[0], m[1] + (c * 0.8) * 4, kind)
            frames.append(f)
        out[d] = frames
    return out


def save(anim, folder):
    os.makedirs(f'{BASE}/{folder}', exist_ok=True)
    for d, frames in anim.items():
        for k, f in enumerate(frames):
            Image.fromarray(f).save(f'{BASE}/{folder}/{d}_{k + 1:04d}.png')


def preview(anim, path, side=44, S=5, ms=100):
    n = len(next(iter(anim.values())))
    pv = []
    for k in range(n):
        c = Image.new('RGBA', (side * 5, side), (236, 232, 220, 255))
        for j, d in enumerate(DIRS):
            fr = Image.fromarray(anim[d][k]); w, h = fr.size
            c.alpha_composite(fr, (j * side + (side - w) // 2, side - h))
        pv.append(c.convert('RGB').resize((c.width * S, c.height * S), Image.NEAREST))
    pv[0].save(path, save_all=True, append_images=pv[1:], duration=ms, loop=0)
    sheet = Image.new('RGBA', (side * n, side * 5), (236, 232, 220, 255))
    for j, d in enumerate(DIRS):
        for k, fr in enumerate(anim[d]):
            fr = Image.fromarray(fr); w, h = fr.size
            sheet.alpha_composite(fr, (k * side + (side - w) // 2, j * side + side - h))
    sheet.resize((sheet.width * 4, sheet.height * 4), Image.NEAREST).save(path.replace('.gif', '_sheet.png'))


if __name__ == '__main__':
    prev = sys.argv[2]
    con, col = construir(), coletar()
    preview(con, prev + '_construir.gif'); preview(col, prev + '_coletar.gif')
    if '--write' in sys.argv:
        save(con, 'construir'); save(col, 'coletar'); print('written')
    print('ok', len(con['South']), len(col['South']))
