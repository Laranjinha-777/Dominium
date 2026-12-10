"""Villager work animations built from the axe attack frames:
  minerar  - pickaxe swing into rock: sparks + stone chips + grit
  cultivar - hoe swing into the ground: clods of soil + dust
plus the walk strips re-drawn with a pickaxe instead of the axe.
Game plays work animations at 10 fps (100 ms per frame), timing comes from held frames."""
import sys, os, math
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
from tools import swap_atk, swap_walk, hoe_down, drop_specks, walk_strip

BASE = sys.argv[1]          # .../aldeao
PREV = sys.argv[2]          # preview prefix (scratch)
DIRS = ['North', 'North-East', 'East', 'South-East', 'South']
OUTL = (32, 32, 32)
SPARK1, SPARK2 = (255, 246, 228), (255, 214, 120)
STONE = [(168, 175, 189), (140, 135, 133), (116, 112, 111), (93, 92, 92)]
SOIL = [(173, 119, 87), (136, 75, 43), (192, 148, 115), (122, 72, 65)]
DUSTS = (192, 148, 115)
GRIT = (168, 181, 178)

#        attack frame, dx, event   (windup in the order it was drawn, strike, hold, back)
SEQ = [(1, 0, None), (3, 0, None), (4, 0, None), (5, 0, None), (6, 0, None), (7, 0, None),
       (8, 0, None), (9, 0, 'impact'), (9, -1, None), (9, 0, None), (9, 0, None), (2, 0, None)]


def load(d, i):
    return np.array(Image.open(f'{BASE}/atacar/{d}_{i:04d}.png').convert('RGBA'))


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


def strike_tip(f9):
    """Right-most metal pixel of the tool in the strike frame (all swings end to the right)."""
    h, w = f9.shape[:2]
    best = None
    for y in range(14, h - 4):
        for x in range(w - 1, -1, -1):
            if f9[y, x, 3] and tuple(f9[y, x, :3]) != OUTL:
                if best is None or x > best[0]:
                    best = (x, y)
                break
    return best[0] + 1, best[1]


def effects(f, kind, age, cx, cy, ground, rng_parts):
    if kind == 'mine':
        if age == 0:   # bright spark star on the rock
            for ox, oy, c in [(0, 0, SPARK1), (1, -1, SPARK1), (2, -2, SPARK2), (1, 1, SPARK2), (-1, -1, SPARK2), (2, 0, SPARK2)]:
                put(f, cx + ox, cy + oy, c)
        for p in rng_parts:
            t = age
            if p['k'] == 'spark':
                if t > 2: continue
                x0, y0 = p['x'] + p['vx'] * t, p['y'] + p['vy'] * t
                put(f, x0, y0, SPARK1 if t == 0 else SPARK2)
                put(f, x0 - p['vx'] * 0.5, y0 - p['vy'] * 0.5, SPARK2, 200 if t < 2 else 120)
            else:
                x = p['x'] + p['vx'] * t
                y = min(ground, p['y'] + p['vy'] * t + 0.6 * t * t)
                put(f, x, y, p['c'], 255 if t < 3 else 150)
    else:  # hoe: soil clods + dust ring at the blade tip
        for p in rng_parts:
            t = age
            if p['k'] == 'dust':
                if t > 3: continue
                r = [2, 3, 3, 2][t]
                a = [235, 200, 150, 90][t]
                for ox in range(-r, r + 1):
                    put(f, p['x'] + ox, p['y'], DUSTS, a)
                    if abs(ox) < r: put(f, p['x'] + ox, p['y'] - 1, DUSTS if (ox + t) % 2 else GRIT, a)
                    if abs(ox) < r - 1 and t > 0: put(f, p['x'] + ox, p['y'] - 2, GRIT, int(a * 0.7))
            else:
                x = p['x'] + p['vx'] * t
                y = min(ground, p['y'] + p['vy'] * t + 0.6 * t * t)
                put(f, x, y, p['c'], 255 if t < 3 else 160)
                if p.get('big') and t < 4:
                    put(f, x + 1, y, p['c'], 255); put(f, x, y - 1, p['c'], 255); put(f, x + 1, y + 1, (77, 43, 50), 255)


def build(kind):
    out = {}
    for d in DIRS:
        raw = {i: load(d, i) for i in range(1, 10)}
        tool = 'pick' if kind == 'mine' else 'hoe'
        frames_src = {i: swap_atk(raw[i], d, i, tool)[0] for i in range(1, 10)}
        if kind == 'farm':
            f9, info = hoe_down(raw[9], d, 9, tilt=0.8 if d == 'South' else 1.7)
            frames_src[9] = f9
            cx, cy = info['contact']; ground = info['foot']
        else:
            cx, cy = strike_tip(frames_src[9])
            ground = min(raw[9].shape[0] - 5, cy + 7)
        rng = np.random.default_rng(len(d) * 13 + (1 if kind == 'mine' else 2))
        if kind == 'mine':
            parts = [dict(k='spark', x=cx, y=cy, vx=rng.uniform(1.0, 2.6) * (1 if k % 3 else -1), vy=-rng.uniform(0.6, 2.4)) for k in range(4)]
            parts += [dict(k='chip', x=cx, y=cy + rng.uniform(-1, 1), vx=rng.uniform(0.2, 1.3) * (1 if k % 3 else -0.7),
                           vy=-rng.uniform(1.5, 2.8), c=STONE[k % 4]) for k in range(5)]
        else:
            parts = [dict(k='dust', x=cx, y=cy, vx=0)]
            parts += [dict(k='clod', x=cx + rng.uniform(-1, 1), y=cy - 2, vx=rng.uniform(0.7, 1.8) * (1 if k % 2 else -1),
                           vy=-rng.uniform(2.2, 3.4), c=SOIL[k % 4], big=k < 3) for k in range(6)]
        frames, age = [], None
        for src, dx, ev in SEQ:
            f = shift(frames_src[src], dx)
            if ev == 'impact':
                age = 0
            if age is not None:
                effects(f, kind, age, cx + (dx if age else 0), cy, ground, parts)
                age += 1
                if age > 4: age = None
            frames.append(f)
        out[d] = frames
    return out


def save(anim, folder):
    os.makedirs(f'{BASE}/{folder}', exist_ok=True)
    for d, frames in anim.items():
        for k, f in enumerate(frames):
            Image.fromarray(f).save(f'{BASE}/{folder}/{d}_{k + 1:04d}.png')


def preview(anim, name):
    S, side = 5, 44; pv = []
    n = len(next(iter(anim.values())))
    for k in range(n):
        c = Image.new('RGBA', (side * 5, side), (236, 232, 220, 255))
        for j, d in enumerate(DIRS):
            f = Image.fromarray(anim[d][k]); w, h = f.size
            c.alpha_composite(f, (j * side + (side - w) // 2, side - h))
        pv.append(c.convert('RGB').resize((c.width * S, c.height * S), Image.NEAREST))
    pv[0].save(f'{PREV}_{name}.gif', save_all=True, append_images=pv[1:], duration=100, loop=0)
    sheet = Image.new('RGBA', (side * n, side * 5), (236, 232, 220, 255))
    for j, d in enumerate(DIRS):
        for k, f in enumerate(anim[d]):
            f = Image.fromarray(f); w, h = f.size
            sheet.alpha_composite(f, (k * side + (side - w) // 2, j * side + side - h))
    sheet.resize((sheet.width * 4, sheet.height * 4), Image.NEAREST).save(f'{PREV}_{name}_sheet.png')


def walk():
    out = {}
    for d in ['n', 'ne', 'e', 'se', 's']:
        p = f'{BASE}/andar/unit_aldeao_andar_{d}.png'
        import subprocess, io   # always start from the original axe strips in git
        raw = subprocess.run(['git', 'show', f'HEAD:public/assets/unidades/aldeao/andar/unit_aldeao_andar_{d}.png'],
                             capture_output=True, cwd=BASE).stdout
        st = np.array(Image.open(io.BytesIO(raw)).convert('RGBA'))
        fw = st.shape[0]; n = st.shape[1] // fw
        new = walk_strip(st, d, 'pick')
        out[d] = (p, st, new)
    return out


if __name__ == '__main__':
    write = '--write' in sys.argv
    mine, farm = build('mine'), build('farm')
    preview(mine, 'minerar'); preview(farm, 'cultivar')
    wk = walk()
    S, side = 5, 48
    frames = []
    for i in range(6):
        c = Image.new('RGBA', (side * 5, side * 2), (236, 232, 220, 255))
        for j, d in enumerate(['n', 'ne', 'e', 'se', 's']):
            _, st, new = wk[d]
            c.alpha_composite(Image.fromarray(st[:, i * side:(i + 1) * side]), (j * side, 0))
            c.alpha_composite(Image.fromarray(new[:, i * side:(i + 1) * side]), (j * side, side))
        frames.append(c.convert('RGB').resize((c.width * S, c.height * S), Image.NEAREST))
    frames[0].save(f'{PREV}_andar.gif', save_all=True, append_images=frames[1:], duration=100, loop=0)
    if write:
        save(mine, 'minerar'); save(farm, 'cultivar')
        for d, (p, st, new) in wk.items():
            Image.fromarray(new).save(p)
        print('written')
    print('ok')
