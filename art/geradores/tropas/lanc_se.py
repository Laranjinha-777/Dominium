"""Lanceiro (human, Chefatura), facing south-east, drawn from scratch on the rig.
Bronze helmet with team horsehair crest, team tunic, quilted linen sleeves, leather belt with a
bronze buckle, leather leg wraps and boots, a bronze-tipped spear."""
import math
import numpy as np
from rig import *

W, H = 44, 50
GROUND = 46


def head(f, cx, cy):
    p = f.part()
    ellipse(p, cx, cy, 5.3, 5.2, SKIN, base=0.1)                   # skull / face
    # hair at the back of the head (left side for SE), under the helmet
    for y in range(int(cy) - 1, int(cy) + 3):
        put(p, cx - 5, y, HAIR[1]); put(p, cx - 4, y, HAIR[2] if y % 2 else HAIR[1])
    # face: eyes (white + pupil), brows, nose, mouth, blush
    ey = cy + 0.5
    for ex in (cx - 1.0, cx + 2.6):
        put(p, ex, ey, PUPIL); put(p, ex, ey + 1, PUPIL); put(p, ex - 1, ey + 1, EYEW)
        put(p, ex, ey - 1, HAIR[2]); put(p, ex - 1, ey - 1, HAIR[2])
    put(p, cx + 1.4, ey + 2, SKIN[1])                               # nose shadow
    put(p, cx + 0.6, cy + 4.1, MOUTH); put(p, cx + 1.6, cy + 4.1, MOUTH)
    put(p, cx - 2.6, ey + 2, BLUSH); put(p, cx + 4.2, ey + 2, BLUSH)
    # helmet (own part, so it gets its own outline over the head)
    h = f.part()
    ellipse(h, cx - 0.2, cy - 1.4, 5.8, 5.0, BRONZE, base=0.1, clip=lambda x, y: y < cy - 1.5)
    for x in range(int(cx - 6), int(cx + 6)):                       # brow band
        if (x, int(cy - 2)) in h: h[(x, int(cy - 2))] = BRONZE[1] if x > cx else BRONZE[2]
    put(h, cx - 2.8, cy - 5.0, GLINT)
    for y in range(int(cy) - 1, int(cy) + 2):                       # cheek guard (near side)
        put(h, cx + 4.6, y, BRONZE[2] if y < cy + 1 else BRONZE[1])
    for y in range(int(cy) - 1, int(cy) + 1):                       # neck guard (back)
        put(h, cx - 5.6, y, BRONZE[1])
    # crest of dyed horsehair: a thin ridge front to back, the tail falling behind
    c = f.part()
    top = cy - 6.6
    for k, (dx, dy) in enumerate([(1.5, 0.8), (0.5, 0.0), (-0.5, -0.3), (-1.5, -0.2), (-2.5, 0.3), (-3.4, 1.2), (-4.1, 2.2)]):
        put(c, cx + dx, top + dy, TEAM[3] if k < 2 else TEAM[2] if k < 5 else TEAM[1])


def torso(f, cx, top, lean=0):
    p = f.part()
    for y in range(top, top + 11):
        t = (y - top) / 10
        half = 4.9 - 0.7 * t if y < top + 8 else 4.4 + (y - top - 8) * 0.5     # flares into a skirt
        x0, x1 = cx - half + lean * t, cx + half + lean * t
        for x in range(int(math.floor(x0)), int(math.ceil(x1))):
            nx = (x + 0.5 - (x0 + x1) / 2) / max(half, 1)
            c = TEAM[tone(nx * 1.3, -0.2 + t * 0.5, 0.2)]
            p[(x, y)] = c
        # folds: a darker crease down the chest and in the skirt
        xc = int(math.floor(cx - 0.5 + lean * t))
        if top + 3 <= y < top + 7 and (xc, y) in p: p[(xc, y)] = TEAM[1]
        if y >= top + 9:
            for xf in (int(cx - 2 + lean), int(cx + 2 + lean)):
                if (xf, y) in p: p[(xf, y)] = TEAM[0]
    # collar (linen) and belt
    for x in range(int(cx - 1.5), int(cx + 2.5)): put(p, x, top, LINEN[3] if x < cx + 1 else LINEN[2])
    put(p, cx - 0.5, top + 1, LINEN[2]); put(p, cx + 0.5, top + 1, LINEN[1]); put(p, cx, top + 2, LINEN[1])
    by = top + 7
    for x in range(int(cx - 5), int(cx + 5)):
        if (x, by) in p:
            p[(x, by)] = LEATHER[2] if x < cx else LEATHER[1]
            if (x, by + 1) in p: p[(x, by + 1)] = LEATHER[1] if x < cx else LEATHER[0]
    put(p, cx + 0.6, by, BRONZE[3]); put(p, cx + 0.6, by + 1, BRONZE[2])
    return p


def arm(f, shoulder, elbow, hand, sleeve=True):
    a = f.part()
    limb(a, [shoulder, elbow], 1.2, LINEN, base=0.1)                # quilted sleeve
    limb(a, [elbow, hand], 1.0, SKIN, base=0.1)                     # forearm
    hx, hy = hand
    for (dx, dy, c) in [(-0.5, -0.5, SKIN[3]), (0.5, -0.5, SKIN[2]), (-0.5, 0.5, SKIN[2]), (0.5, 0.5, SKIN[1])]:
        put(a, hx + dx, hy + dy, c)
    # quilting line on the sleeve
    mx, my = (shoulder[0] + elbow[0]) / 2, (shoulder[1] + elbow[1]) / 2
    if (int(mx), int(my)) in a: a[(int(mx), int(my))] = LINEN[1]
    return a


def leg(f, hip, foot, lift=0.0, dark=False):
    p = f.part()
    knee = ((hip[0] + foot[0]) / 2 + 0.4 + lift * 0.5, (hip[1] + foot[1]) / 2 - lift * 0.3)
    ramp = LEATHER if not dark else [LEATHER[0], LEATHER[0], LEATHER[1], LEATHER[2]]
    limb(p, [hip, knee, (foot[0], foot[1] - 2)], 1.15, ramp, base=0.1)
    fx, fy = foot
    for (dx, dy) in [(-1, -1), (0, -1), (1, -1), (-1, 0), (0, 0), (1, 0), (2, 0)]:
        put(p, fx + dx, fy + dy, BOOT[2] if dy < 0 and dx < 1 and not dark else BOOT[1] if not dark else BOOT[0])
    return p


def spear(f, grip, v, back, front):
    """Shaft through the grip along v; leaf blade of bronze at the front end."""
    p = f.part()
    vx, vy = v; n = math.hypot(vx, vy); vx, vy = vx / n, vy / n
    a = (grip[0] - vx * back, grip[1] - vy * back); b = (grip[0] + vx * front, grip[1] + vy * front)
    steps = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) + 1
    for k in range(steps + 1):
        t = k / steps
        put(p, a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, WOOD[2] if k % 4 else WOOD[3])
    px_, py_ = -vy, vx
    for k in range(5):                                             # blade
        half = [0.0, 1.0, 1.0, 0.6, 0.0][k]
        for j in (-1, 0, 1):
            if abs(j) > half + 0.01: continue
            x = b[0] + vx * (k + 1) + px_ * j; y = b[1] + vy * (k + 1) + py_ * j
            put(p, x, y, GLINT if (j < 0 and k < 3) else BRONZE[3] if j == 0 else BRONZE[2])
    put(p, b[0], b[1], LEATHER[1])                                 # binding
    return p


def fist(f, x, y):
    a = f.part()
    for (dx, dy, c) in [(0, 0, SKIN[3]), (1, 0, SKIN[2]), (0, 1, SKIN[2]), (1, 1, SKIN[1])]:
        put(a, x + dx, y + dy, c)


# ------------------------------------------------------------------ poses
CX = 21.0


def figure(bob=0, feet=((0, 0, 0), (0, 0, 0)), free_hand=(0, 0), spear_grip=None, spear_v=(0.12, -1),
           thrust=None, lean=0):
    """feet: ((dx, dy, lift) back-left leg, (dx, dy, lift) front-right leg)."""
    f = Fig(W, H)
    hip_y = GROUND - 7 + bob
    torso_top = hip_y - 10
    head_cy = torso_top - 4.6
    sL = (CX - 5.0 + lean * 0.3, torso_top + 1.8); sR = (CX + 4.9 + lean * 0.3, torso_top + 1.8)
    # legs
    (dxa, dya, la), (dxb, dyb, lb) = feet
    leg(f, (CX - 2.3, hip_y), (CX - 2.6 + dxa, GROUND - 1 + dya - la), la, dark=True)
    leg(f, (CX + 1.8, hip_y), (CX + 2.2 + dxb, GROUND - 1 + dyb - lb), lb)
    torso(f, CX, torso_top, lean)
    if thrust is None:                                  # free arm hangs beside the body
        fh = (CX - 6.2 + free_hand[0], torso_top + 8.2 + free_hand[1])
        arm(f, (CX - 5.4, torso_top + 1.8), (CX - 6.6 + free_hand[0] * 0.5, torso_top + 4.8), fh)
    head(f, CX + lean * 0.5, head_cy)
    if thrust is None:
        g = spear_grip or (CX + 6.6, torso_top + 6.5)
        spear(f, g, spear_v, GROUND - g[1] - 1.5, 26 - (GROUND - g[1] - 1.5))
        arm(f, sR, (CX + 6.6, torso_top + 4.6), (g[0] - 0.5, g[1]))
        fist(f, g[0] - 1, g[1] - 1)
    else:
        back_hand, front_hand, v = thrust                           # two hands on the spear
        spear(f, back_hand, v, 6, 17)
        arm(f, sL, (sL[0] + 0.5, sL[1] + 4.5), back_hand)
        arm(f, sR, ((sR[0] + front_hand[0]) / 2 + 0.3, (sR[1] + front_hand[1]) / 2 + 1.2), front_hand)
        fist(f, back_hand[0] - 1, back_hand[1] - 1); fist(f, front_hand[0] - 1, front_hand[1] - 1)
    return f.render()


def idle():
    return [figure(bob=b) for b in (0, 0, 1, 1)]


def walk():
    out = []
    for k in range(6):
        ph = k / 6 * 2 * math.pi
        s = math.sin(ph)
        la = max(0.0, math.cos(ph)) * 1.4; lb = max(0.0, -math.cos(ph)) * 1.4
        feet = ((-s * 2.0, -s * 1.0, la), (s * 2.0, s * 1.0, lb))
        bob = 0 if k % 3 == 0 else -1 if k % 3 == 1 else 0
        out.append(figure(bob=bob, feet=feet, free_hand=(s * 1.6, -abs(s) * 0.4), spear_v=(0.12, -1)))
    return out


def attack():
    """Ready -> draw back -> thrust -> hold -> recover. The spear points along the facing."""
    v = (1.0, 0.42)
    seq = [(0, 0), (-1.5, 0), (-3, 0), (3, 1), (5, 1), (3, 1), (1, 0), (0, 0)]
    out = []
    for off, lean in seq:
        bh = (CX - 1.5 + off * 0.9, GROUND - 13.0 + off * 0.38)
        fh = (CX + 5.0 + off, GROUND - 11.2 + off * 0.42)
        out.append(figure(thrust=(bh, fh, v), lean=lean, feet=((-1.5, -0.5, 0), (1.5, 0.8, 0))))
    return out
