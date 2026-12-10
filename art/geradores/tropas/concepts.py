"""Two look options for the human spearman (one still frame each, facing SE), hand-placed pixels."""
import math
import numpy as np
from rig import Fig, put, limb, ellipse, tone, OUTL
import lanc_se2 as B

P = dict(B.PAL)
P.update({
    'u': (110, 74, 44), 'v': (150, 104, 60), 'y': (196, 148, 88),          # wicker / wood
    'z': (90, 82, 70), 'Z': (140, 128, 110), 'Y': (190, 180, 160),         # fur
    'i': (60, 48, 40),
})

# ---------------------------------------------------------------- A: hoplita
HEAD_A = [
    "...OOOOOO...",
    "..O556544O..",
    ".O55444432O.",
    "O5444443321O",
    "O1222222221O",
    "O2Osss4ssO3O",
    "O2Owps4wpO3O",
    "O2Ossk4skO2O",
    "O1OrsxxsrO1O",
    ".O1OnkknO1O.",
    "..OOOOOOOO..",
]
CREST_A = [
    "..OO..",
    ".OddO.",
    ".OdcO.",
    "OccbO.",
    "ObbaaO",
    "OaOOOO",
]
TORSO_A = [
    "...OOLLOO...",
    ".OOLLLLlqOO.",
    "OLLLLLLllqqO",
    "OLL4LLLl4lqO",
    "OlLLLLLllqqO",
    "OGGG4GGggffO",
    "OdcOdcOcbObO",
    "OdcOdcOcbObO",
    "OOOOOOOOOOOO",
]

# ---------------------------------------------------------------- B: guerreiro de chefatura
HEAD_B = [
    ".....OO.....",
    "....O54O....",
    "...O5443O...",
    "..O554432O..",
    ".O54444321O.",
    "O1122422211O",
    "OhOss4sskOhO",
    "OhOwp4swpOhO",
    "OHOssmsskOHO",
    ".OOrsxxsrOO.",
    "..OOnkknOO..",
    "....OOOO....",
]
TORSO_B = [
    "..OYZZZYOO..",
    ".OYZzzzZYZO.",
    "OdcGGGGGgbaO",
    "OdcffffffbaO",
    "OdcGGGGGgbaO",
    "OdcffffffbaO",
    "OdciiiiiiiaO",
    "OdcffgffgbaO",
    "OOOOOOOOOOOO",
]


def stamp(f, rows, x0, y0, pal=P):
    p = f.part()
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch == '.': continue
            p[(x0 + i, y0 + j)] = pal[ch] if ch != 'O' else None
    return p


def shield_round(f, cx, cy):
    """Round wooden shield seen at an angle: bronze rim, team emblem."""
    p = f.part()
    for y in range(int(cy - 5), int(cy + 6)):
        for x in range(int(cx - 4), int(cx + 4)):
            dx, dy = (x + 0.5 - cx) / 3.6, (y + 0.5 - cy) / 5.2
            d = dx * dx + dy * dy
            if d > 1: continue
            if d > 0.62: c = P['4'] if dx < 0 and dy < 0.3 else P['3'] if dx < 0.3 else P['2']
            else: c = P['y'] if dx < -0.2 else P['v'] if dx < 0.35 else P['u']
            p[(x, y)] = c
    for (dx, dy) in [(-1, -2), (0, -2), (-2, -1), (1, -1), (-2, 0), (1, 0), (-1, 1), (0, 1)]:   # emblem: team ring
        put(p, cx - 0.5 + dx, cy + dy, P['c'] if dy < 0 else P['b'])
    put(p, cx - 1.0, cy - 0.5, P['d'])
    put(p, cx - 0.5, cy - 4, P['6'])


def shield_wicker(f, x0, y0):
    p = f.part()
    for y in range(y0, y0 + 10):
        for x in range(x0, x0 + 6):
            if (x in (x0, x0 + 5)) and y in (y0, y0 + 9): continue
            c = P['y'] if (x + y) % 2 == 0 else P['v']
            if x == x0 + 5: c = P['u']
            p[(x, y)] = c
    for x in range(x0, x0 + 6):
        put(p, x, y0 + 4, P['c'] if x < x0 + 3 else P['b']); put(p, x, y0 + 5, P['b'] if x < x0 + 3 else P['a'])


def still(kind):
    f = Fig(44, 52)
    G = 47; CX = 21
    hip_y = G - 6; ty = hip_y - 8; tx = CX - 6
    B.leg(f, (CX - 2.0, hip_y), (CX - 2.5, G - 1), 0, far=True)
    B.leg(f, (CX + 1.8, hip_y), (CX + 1.8, G - 1), 0)
    if kind == 'B':                                    # cape behind the body
        cape = f.part()
        for y in range(ty + 1, ty + 11):
            for x in range(tx - 1, tx + 3):
                cape[(x, y)] = P['b'] if x < tx + 1 else P['a']
    stamp(f, TORSO_A if kind == 'A' else TORSO_B, tx, ty)
    hy = ty - (10 if kind == 'A' else 11)
    stamp(f, HEAD_A if kind == 'A' else HEAD_B, tx, hy)
    if kind == 'A':
        stamp(f, CREST_A, tx + 4, hy - 4)
    # free arm with the shield in front of it
    B.arm(f, (tx + 1.5, ty + 2.0), (tx + 0.4, ty + 4.8), (tx + 0.8, ty + 7.0))
    if kind == 'A': shield_round(f, tx - 0.5, ty + 5.5)
    else: shield_wicker(f, tx - 3, ty + 1)
    g = (tx + 12.8, ty + 6.5)
    B.spear(f, g, (0.1, -1), G - g[1] - 1.5, 25 - (G - g[1] - 1.5))
    B.arm(f, (tx + 10.5, ty + 2.0), (tx + 12.2, ty + 4.6), (g[0] - 0.5, g[1]))
    B.fist(f, g[0] - 1, g[1] - 1)
    return f.render()
