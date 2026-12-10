"""Villager 'carnear' - butchering a carcass: crouched (legs folded) chopping with his axe close
to the ground; on each blow dark blood spatters and a piece of meat comes loose and is pulled
back toward him. Built from the villager's attack frames (same body, same axe), 12 frames, 10 fps."""
import sys, os, math
import numpy as np
from PIL import Image
OLD = r'C:/Users/Usuario/Dominium/art/geradores/aldeao'
sys.path.insert(0, OLD)
from vil_work import SEQ, load, over, shift, put, strike_tip
from human_death5 import kneel

BASE = sys.argv[1]
DIRS = ['North', 'North-East', 'East', 'South-East', 'South']
BLOOD = [(52, 28, 39), (117, 36, 56), (165, 48, 48)]
MEAT = [(117, 36, 56), (165, 48, 48), (223, 132, 165), (242, 220, 159)]
CROUCH = 0.7


def crouch(img, facing):
    return kneel(img, CROUCH, -facing if facing else 1)


def meat_piece(f, x, y):
    for dx, dy, c in [(0, 0, MEAT[1]), (1, 0, MEAT[1]), (2, 0, MEAT[1]), (0, -1, MEAT[2]), (1, -1, MEAT[2]), (2, -1, MEAT[3]),
                      (1, -2, MEAT[3]), (-1, 0, MEAT[0]), (3, 0, MEAT[0]), (0, 1, MEAT[0]), (1, 1, MEAT[0]), (2, 1, MEAT[0])]:
        put(f, x + dx, y + dy, c)


def build():
    out = {}
    for d in DIRS:
        raw = {i: load(d, i) for i in range(1, 10)}
        facing = 1 if d in ('North-East', 'East', 'South-East') else 0
        src = {i: crouch(raw[i], facing) for i in range(1, 10)}
        cx, cy = strike_tip(src[9])
        foot = np.where(src[9][..., 3] > 0)[0].max()
        cy = min(cy, foot - 2)
        rng = np.random.default_rng(len(d) * 17 + 3)
        drops = [dict(vx=rng.uniform(-0.6, 1.6), vy=-rng.uniform(1.2, 2.6)) for _ in range(6)]
        frames, age = [], None
        for s_, dx, ev in SEQ:
            f = shift(src[s_], dx)
            if ev == 'impact': age = 0
            if age is not None:
                t = age
                if t == 0:                                       # splash where the blade bites
                    for ox, oy in [(0, 0), (1, -1), (-1, -1), (2, 0), (-1, 1), (1, 1), (0, -2)]:
                        put(f, cx + ox, cy + oy, BLOOD[2] if abs(ox) + abs(oy) < 2 else BLOOD[1])
                for k, p in enumerate(drops):                   # blood spatter (2px drops)
                    x = cx + p['vx'] * t; y = min(foot, cy + p['vy'] * t + 0.6 * t * t)
                    if t < 4:
                        put(f, x, y, BLOOD[2 if k % 2 else 1], 255 if t < 2 else 190)
                        put(f, x, y + 1, BLOOD[1], 255 if t < 2 else 190)
                    else: put(f, x, foot, BLOOD[0], 150); put(f, x + 1, foot, BLOOD[0], 120)
                if t <= 3:                                       # a piece of meat pulled loose, back toward him
                    mx = cx - (cx - (f.shape[1] / 2)) * (t / 3.5)
                    my = cy - 3 - math.sin(t / 3 * math.pi) * 4
                    meat_piece(f, mx, my)
                age += 1
                if age > 5: age = None
            frames.append(f)
        out[d] = frames
    return out


if __name__ == '__main__':
    anim = build()
    prev = sys.argv[2]
    side = 44; S = 5; n = len(anim['South']); pv = []
    for k in range(n):
        c = Image.new('RGBA', (side * 5, side), (236, 232, 220, 255))
        for j, d in enumerate(DIRS):
            fr = Image.fromarray(anim[d][k]); w, h = fr.size
            c.alpha_composite(fr, (j * side + (side - w) // 2, side - h))
        pv.append(c.convert('RGB').resize((c.width * S, c.height * S), Image.NEAREST))
    pv[0].save(prev + '.gif', save_all=True, append_images=pv[1:], duration=100, loop=0)
    sheet = Image.new('RGBA', (side * n, side * 5), (236, 232, 220, 255))
    for j, d in enumerate(DIRS):
        for k, fr in enumerate(anim[d]):
            fr = Image.fromarray(fr); w, h = fr.size
            sheet.alpha_composite(fr, (k * side + (side - w) // 2, j * side + side - h))
    sheet.resize((sheet.width * 4, sheet.height * 4), Image.NEAREST).save(prev + '_sheet.png')
    if '--write' in sys.argv:
        os.makedirs(f'{BASE}/carnear', exist_ok=True)
        for d, frames in anim.items():
            for k, f in enumerate(frames):
                Image.fromarray(f).save(f'{BASE}/carnear/{d}_{k + 1:04d}.png')
        print('written')
    print('ok', n)
