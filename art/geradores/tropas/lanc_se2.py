"""Lanceiro SE v2: head, helmet, crest and torso hand-placed pixel by pixel (ASCII sprites);
arms/legs drawn per pose with 3-tone shading; spear with a leaf blade."""
import math
import numpy as np
from rig import Fig, put, limb, tone, OUTL

W, H = 44, 52
GROUND = 47

PAL = {
    'O': OUTL,
    # bronze (dark -> glint)
    '1': (78, 38, 38), '2': (128, 70, 40), '3': (176, 108, 46), '4': (214, 158, 74), '5': (240, 206, 128), '6': (255, 244, 206),
    # team (dark -> light)
    'a': (96, 0, 96), 'b': (176, 0, 176), 'c': (255, 0, 255), 'd': (255, 128, 255),
    # skin
    's': (242, 189, 155), 'k': (238, 172, 138), 'm': (232, 153, 120), 'n': (197, 115, 102), 'r': (214, 128, 110),
    'w': (252, 254, 254), 'p': (20, 42, 26), 'x': (133, 65, 71),
    # hair
    'h': (52, 28, 39), 'H': (77, 43, 50),
    # linen
    'L': (242, 220, 159), 'l': (192, 148, 115), 'q': (173, 119, 87),
    # leather
    'e': (52, 28, 39), 'f': (77, 43, 50), 'g': (122, 72, 65), 'G': (173, 119, 87),
}

HEAD = [
    "...OOOOOO...",
    "..O554443O..",
    ".O55444332O.",
    "O5444433321O",
    "O1122222111O",
    "OhssssskkO2O",
    "OhswpswpkO3O",
    "OHsssmskkO2O",
    ".OrskxxkrOO.",
    "..OnkkkknO..",
    "...OOOOOO...",
]
CREST = [
    "..OO..",
    ".OddO.",
    ".OdcO.",
    "OccbO.",
    "ObbaaO",
    "OaOOOO",
]
TORSO = [
    "...OOLLOO...",
    ".OOdLlLcbOO.",
    "OddcclLcbbaO",
    "OdcccccccbaO",
    "OdccccccbbaO",
    "OGGGG4GggffO",
    "OdcbcccbcbaO",
    "OcbacccbacaO",
    "OOOOOOOOOOOO",
]


def stamp(f, rows, x0, y0):
    p = f.part()
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch == '.': continue
            p[(x0 + i, y0 + j)] = PAL[ch] if ch != 'O' else None
    return p


SKIN = [PAL['n'], PAL['m'], PAL['k'], PAL['s']]
LINEN = [PAL['q'], PAL['l'], PAL['L'], PAL['L']]
WRAP = [(52, 28, 39), (77, 43, 50), (122, 72, 65), (150, 96, 74)]
BOOT = [(36, 21, 39), (52, 28, 39), (90, 52, 39), (126, 74, 48)]
WOOD = [(77, 43, 50), (101, 59, 43), (126, 74, 48), (178, 116, 57)]


def arm(f, shoulder, elbow, hand):
    a = f.part()
    limb(a, [shoulder, elbow], 1.3, LINEN, base=0.15)               # padded linen sleeve
    limb(a, [elbow, hand], 1.05, SKIN, base=0.15)                    # forearm
    hx, hy = hand
    for (dx, dy, c) in [(-1, -1, PAL['s']), (0, -1, PAL['k']), (-1, 0, PAL['k']), (0, 0, PAL['m'])]:
        put(a, hx + dx, hy + dy, c)
    ex, ey = elbow                                                   # cuff of the sleeve
    put(a, ex, ey, PAL['q'])
    return a


def leg(f, hip, foot, lift=0.0, far=False):
    p = f.part()
    knee = ((hip[0] + foot[0]) / 2 + 0.5 + lift * 0.4, (hip[1] + foot[1]) / 2 - lift * 0.2)
    ramp = WRAP if not far else [WRAP[0], WRAP[0], WRAP[1], WRAP[2]]
    limb(p, [hip, knee, (foot[0], foot[1] - 2)], 1.25, ramp, base=0.15)
    # leather wrap bands
    for t in (0.35, 0.65):
        bx = hip[0] + (foot[0] - hip[0]) * t; by = hip[1] + (foot[1] - 2 - hip[1]) * t
        if (int(bx), int(by)) in p: p[(int(bx), int(by))] = WRAP[0]
    fx, fy = foot
    for (dx, dy) in [(-1, -1), (0, -1), (1, -1), (-1, 0), (0, 0), (1, 0), (2, 0)]:
        c = BOOT[1] if far else (BOOT[3] if (dy == -1 and dx == 0) else BOOT[2] if dy == -1 else BOOT[1])
        put(p, fx + dx, fy + dy, c)
    return p


def spear(f, grip, v, back, front):
    p = f.part()
    vx, vy = v; n = math.hypot(vx, vy); vx, vy = vx / n, vy / n
    a = (grip[0] - vx * back, grip[1] - vy * back); b = (grip[0] + vx * front, grip[1] + vy * front)
    steps = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) + 1
    for k in range(steps + 1):
        t = k / steps
        put(p, a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, WOOD[2])
    px_, py_ = -vy, vx
    for k in range(6):
        half = [0.0, 1.0, 1.2, 1.0, 0.5, 0.0][k]
        for j in (-1, 0, 1):
            if abs(j) > half + 0.01: continue
            x = b[0] + vx * (k + 1) + px_ * j; y = b[1] + vy * (k + 1) + py_ * j
            put(p, x, y, PAL['6'] if (j < 0 and 1 <= k < 4) else PAL['4'] if j == 0 else PAL['3'])
    put(p, b[0], b[1], PAL['f'])
    return p


def fist(f, x, y):
    a = f.part()
    for (dx, dy, c) in [(0, 0, PAL['s']), (1, 0, PAL['k']), (0, 1, PAL['k']), (1, 1, PAL['m'])]:
        put(a, x + dx, y + dy, c)


CX = 21


def figure(bob=0, feet=((0, 0, 0), (0, 0, 0)), free_hand=(0, 0), thrust=None, lean=0):
    f = Fig(W, H)
    hip_y = GROUND - 6 + bob
    ty = hip_y - 8                                   # torso top
    tx = CX - 6 + lean
    (dxa, dya, la), (dxb, dyb, lb) = feet
    leg(f, (CX - 2.0 + lean * 0.5, hip_y), (CX - 2.5 + dxa, GROUND - 1 + dya - la), la, far=True)
    leg(f, (CX + 1.8 + lean * 0.5, hip_y), (CX + 1.8 + dxb, GROUND - 1 + dyb - lb), lb)
    stamp(f, TORSO, tx, ty)
    sL = (tx + 1.5, ty + 2.0); sR = (tx + 10.5, ty + 2.0)
    if thrust is None:
        fh = (tx + 0.5 + free_hand[0], ty + 7.5 + free_hand[1])
        arm(f, sL, (tx + 0.2 + free_hand[0] * 0.4, ty + 4.8), fh)
    hy = ty - 10
    stamp(f, HEAD, tx, hy)
    stamp(f, CREST, tx + 4, hy - 4)
    if thrust is None:
        g = (tx + 12.8, ty + 6.5)
        spear(f, g, (0.1, -1), GROUND - g[1] - 1.5, 25 - (GROUND - g[1] - 1.5))
        arm(f, sR, (tx + 12.2, ty + 4.6), (g[0] - 0.5, g[1]))
        fist(f, g[0] - 1, g[1] - 1)
    else:
        back_hand, front_hand, v = thrust
        spear(f, back_hand, v, 6, 17)
        arm(f, sL, (sL[0] + 0.5, sL[1] + 4.0), back_hand)
        arm(f, sR, ((sR[0] + front_hand[0]) / 2 + 0.5, (sR[1] + front_hand[1]) / 2 + 1.2), front_hand)
        fist(f, back_hand[0] - 1, back_hand[1] - 1); fist(f, front_hand[0] - 1, front_hand[1] - 1)
    return f.render()


def idle():
    return [figure(bob=b) for b in (0, 0, 1, 1)]


def walk():
    out = []
    for k in range(6):
        ph = k / 6 * 2 * math.pi
        s = math.sin(ph)
        la = max(0.0, math.cos(ph)) * 1.5; lb = max(0.0, -math.cos(ph)) * 1.5
        feet = ((-s * 2.2, -s * 1.1, la), (s * 2.2, s * 1.1, lb))
        bob = -1 if k in (1, 4) else 0
        out.append(figure(bob=bob, feet=feet, free_hand=(s * 1.6, -abs(s) * 0.5)))
    return out


def attack():
    v = (1.0, 0.42)
    seq = [(0, 0), (-1.5, 0), (-3, 0), (3, 1), (5, 1), (3, 1), (1, 0), (0, 0)]
    out = []
    for off, lean in seq:
        bh = (CX - 1.0 + off * 0.9, GROUND - 10.5 + off * 0.38)
        fh = (CX + 5.0 + off, GROUND - 9.0 + off * 0.42)
        out.append(figure(thrust=(bh, fh, v), lean=lean, feet=((-1.5, -0.5, 0), (1.5, 0.8, 0))))
    return out
