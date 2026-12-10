"""Spear held like a soldier at rest: the villager's hanging right arm is removed and redrawn bent,
the hand raised to the belly, fingers wrapped around a vertical spear planted on the ground."""
import math
import numpy as np
import troops as T
import troops2 as T2
import roman as R
import heads2 as H
import roman_anim2 as V2
import roman_anim3 as A3
from rig import limb, put
from warrior import rgb

OUTL = (32, 32, 32)
WOOD = None


def armless(d):
    """Roman body (legs split off) with the right arm removed; shoulder point per view."""
    b = V2.base(d)
    sx, view = H.VIEW[d]
    body_nl, legs, top, foot = A3.leg_blocks(b)
    _, hd = T.remove_hat(T.pad(T.load_idle(d), 72, 50))
    shoulder_y = hd['face_top'] + 6
    arm_y = shoulder_y + (2 if view == 'side' else 0)
    core = [x for x in range(b.shape[1]) if body_nl[shoulder_y + 2, x, 3] and rgb(body_nl, shoulder_y + 2, x) in R.IRON]
    edge = max(core) if core else b.shape[1] // 2
    upper = body_nl.copy()
    for y in range(shoulder_y, top):
        for x in range(edge + 1, b.shape[1]):
            upper[y, x] = 0
    if view == 'side':
        ARM = set(T.SKINS) | {(150, 73, 76), (189, 104, 96), (207, 123, 105)}
        iron_rows = [y for y in range(top) if any(upper[y, x, 3] and rgb(upper, y, x) in R.IRON for x in range(b.shape[1]))]
        y0 = max(iron_rows) + 1
        for y in range(y0, top):
            xs_ = [x for x in range(b.shape[1]) if upper[y, x, 3]]
            if not xs_: continue
            x0, x1 = min(xs_), max(xs_)
            arm = [x for x in range(x0 + 1, x1) if rgb(upper, y, x) in ARM]
            if not arm: continue
            for x in range(x0 + 1, max(arm) + 2):
                if x >= x1 or (rgb(upper, y, x) not in ARM and rgb(upper, y, x) != OUTL): continue
                if y == y0: c = R.BRASS[1] if (x - x0) % 3 == 0 else R.LEATH[1]
                elif x == x0 + 1: c = R.TEAM[3]
                else: c = R.TEAM[1] if (x - x0) % 2 else R.TEAM[2]
                upper[y, x] = (*c, 255)
    upper = T2.orphan_outline(upper)
    lh = R.hand_above_hem(b, -1)
    return dict(upper=upper, legs=legs, top=top, foot=foot, sh=(edge + 0.5, arm_y + 0.5),
                view=view, sx=sx, lh=lh, edge=edge, b=b)


def fist_wrap(f, gx, gy):
    """Hand closed around a vertical shaft at column gx: 3 wide x 2 tall, the shaft hidden behind
    the fingers; knuckles lit, thumb on top. Outline only where empty."""
    px = {(gx - 1, gy): R.SKIN[2], (gx, gy): R.SKIN[3], (gx + 1, gy): R.SKIN[2],
          (gx - 1, gy + 1): R.SKIN[1], (gx, gy + 1): R.SKIN[2], (gx + 1, gy + 1): R.SKIN[0]}
    for (X, Y), c in px.items(): f[Y, X] = (*c, 255)
    for (X, Y) in px:
        for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            P = (X + ex, Y + ey)
            if P not in px and not f[P[1], P[0], 3]: f[P[1], P[0]] = (*OUTL, 255)


def hold(f, sh, foot, view, length=26):
    """Bent arm from the shoulder, fist at belly height around a vertical spear planted at the feet."""
    sx_, sy_ = sh
    if view == 'side':                           # profile: forearm forward, spear in front of the body
        elbow = (sx_ - 0.2, sy_ + 3.5); hand = (sx_ + 3.0, sy_ + 4.2)
    elif view == 'back':
        elbow = (sx_ + 0.6, sy_ + 3.4); hand = (sx_ + 1.4, sy_ + 4.8)
    else:                                        # front / 3-4: elbow at the side, hand forward-out
        elbow = (sx_ + 0.6, sy_ + 3.4); hand = (sx_ + 1.4, sy_ + 4.8)
    gx = int(math.floor(hand[0])) + 1            # shaft column: through the middle of the fist
    gy = int(math.floor(hand[1]))
    # spear first, behind everything (only fills empty pixels), then the arm, then the fist on top
    tmp = f.copy()
    T.spear(tmp, (gx - 0.5 + 0.01, gy + 1.0), (0, -1), foot - gy - 0.5, length - (foot - gy - 0.5))
    m = (tmp[..., 3] > 0) & (f[..., 3] == 0); f[m] = tmp[m]
    arm = {}
    limb(arm, [sh, elbow, (hand[0] + 0.3, hand[1])], 1.0, R.SKIN, base=0.1)
    put(arm, sx_ - 0.5, sy_ - 0.5, R.IRON[2]); put(arm, sx_ + 0.5, sy_ - 0.5, R.IRON[1])
    put(arm, sx_ - 0.5, sy_ + 0.5, R.IRON[1]); put(arm, sx_ + 0.5, sy_ + 0.5, R.IRON[0])
    T.paint(f, arm)
    fist_wrap(f, gx, gy)
    return f


def shield(f, A, behind_only=False):
    lh, view, sx = A['lh'], A['view'], A['sx']
    if not lh: return
    if view == 'side':
        tmp = f.copy(); R.scutum(tmp, lh[0], lh[1] - 4, view, sx)
        m = (tmp[..., 3] > 0) & (f[..., 3] == 0); f[m] = tmp[m]
    elif view == 'back':
        R.scutum(f, lh[0] - 1, lh[1] - 4, 'front', sx)
    else:
        R.scutum(f, lh[0] - 1, lh[1] - 4, view, sx)


def idle(d):
    A = armless(d)
    f = A3.compose(A['upper'], A['legs'])
    if A['view'] in ('back', 'side'): shield(f, A)
    hold(f, A['sh'], A['foot'], A['view'])
    if A['view'] == 'front': shield(f, A)
    return f


def walk(d):
    A = armless(d)
    fx, fy = A3.FACE[d]
    out = []
    for k in range(6):
        ph = k / 6 * 2 * math.pi
        s = math.sin(ph); c = math.cos(ph)
        bob = -1 if k in (1, 4) else 0
        moved = []
        for i, L in enumerate(A['legs']):
            sg = s if i == 1 else -s
            step = 1 if sg > 0.4 else -1 if sg < -0.4 else 0
            dx = int(round(fx * step)); dy = int(round(fy * step * 0.5))
            lift = -1 if (c if i == 1 else -c) > 0.4 else 0
            moved.append(A3.place(L, dx, dy + lift, A['top'] + bob))
        f = A3.compose(np.roll(A['upper'], bob, axis=0), moved)
        B = dict(A); B['lh'] = (A['lh'][0], A['lh'][1] + bob) if A['lh'] else None
        if A['view'] in ('back', 'side'): shield(f, B)
        hold(f, (A['sh'][0], A['sh'][1] + bob), A['foot'] - 1 + bob, A['view'])   # carried: butt just off the ground, bobs with the hand
        if A['view'] == 'front': shield(f, B)
        out.append(f)
    return out
