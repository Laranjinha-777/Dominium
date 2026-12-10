"""Roman spearman v3. Legs = the villager's own shins+feet below the tunic hem, split left/right and
moved as blocks (front foot forward, back foot lifts); the gap under the hem is filled by stretching
the shin, so the leg is always whole and the feet keep the villager's shape.
Attack reuses v2's full-body strike with the legs from here and the shield placed per view."""
import math
import numpy as np
import troops as T
import troops2 as T2
import roman as R
import heads2 as H
import roman_anim2 as V2
from warrior import rgb

FACE = V2.FACE


def leg_blocks(b):
    """Rows under the hem (from the last team-coloured row down to the feet), split at the gap
    between the two legs. Returns (body_without_legs, [left_block, right_block], leg_top, foot)."""
    ys = np.where(b[..., 3] > 0)[0]; foot = ys.max()
    hem = max(y for y in range(b.shape[0]) if any(b[y, x, 3] and rgb(b, y, x) in R.TEAM[0:4] for x in range(b.shape[1]))
              and y < foot - 1)
    top = hem + 1
    zone = b.copy(); zone[:top] = 0
    xs = np.where(zone[..., 3] > 0)[1]
    # split column: the emptiest column between the two legs near the middle
    lo, hi = xs.min(), xs.max(); mid = (lo + hi) / 2
    best = min(range(int(mid) - 3, int(mid) + 4), key=lambda x: (int((zone[:, x, 3] > 0).sum()), abs(x - mid)))
    left = zone.copy(); left[:, best:] = 0
    right = zone.copy(); right[:, :best] = 0
    body = b.copy(); body[top:] = 0
    return body, [left, right], top, foot


def place(block, dx, dy, top):
    """Move a leg block; if it moves away from the hem, stretch its first row up to the hem."""
    out = np.zeros_like(block)
    h, w = block.shape[:2]
    ys, xs = np.where(block[..., 3] > 0)
    if not len(ys): return out
    for y, x in zip(ys, xs):
        Y, X = y + dy, x + dx
        if 0 <= Y < h and 0 <= X < w: out[Y, X] = block[y, x]
    t = ys.min()
    if t + dy > top:
        row = [(x, block[t, x]) for x in range(w) if block[t, x, 3]]
        for yy in range(top, t + dy):
            for x, c in row:
                if 0 <= x + dx < w: out[yy, x + dx] = c
    return out


def compose(body, legs):
    f = body.copy()
    for L in legs:
        m = (L[..., 3] > 0) & (f[..., 3] == 0)
        f[m] = L[m]
    return f


def walk(d):
    b = V2.base(d)
    body, legs, top, foot = leg_blocks(b)
    fx, fy = FACE[d]
    out = []
    for k in range(6):
        ph = k / 6 * 2 * math.pi
        s = math.sin(ph); c = math.cos(ph)
        bob = -1 if k in (1, 4) else 0
        moved = []
        for i, L in enumerate(legs):
            sg = s if i == 1 else -s
            step = 1 if sg > 0.4 else -1 if sg < -0.4 else 0
            dx = int(round(fx * step)); dy = int(round(fy * step * 0.5))
            lift = -1 if (c if i == 1 else -c) > 0.4 else 0
            moved.append(place(L, dx, dy + lift, top + bob))      # the shin always reaches the (bobbing) hem
        f = compose(np.roll(body, bob, axis=0), moved)
        f = V2.weapons_idle(f, d, f.copy())          # reference has legs: the hem/hand search needs the feet
        out.append(f)
    return out


def shield_pos(d, body, lh, ox, oy, fwd):
    """Where the scutum goes: held at the front of the body in side views, on the left arm otherwise."""
    sx, view = H.VIEW[d]
    ux, uy = FACE[d]
    if view == 'side':                                              # far arm: same place as the idle, behind
        return lh[0] + ox, lh[1] - 4 + oy
    if False:
        ys, xs = np.where(body[..., 3] > 0)
        row = int(ys.max()) - 3                                     # belly height, just above the hem
        front = max(xs[ys == row]) if sx > 0 else min(xs[ys == row])
        return front + sx * (1 + fwd) + ox, row - 2 + oy
    return lh[0] + ox + ux * fwd - (1 if view == 'front' else 0), lh[1] - 4 + oy + uy * fwd * 0.5


def attack(d):
    b = V2.base(d)
    sx, view = H.VIEW[d]
    body_nl, legs, top, foot = leg_blocks(b)
    _, hd = T.remove_hat(T.pad(T.load_idle(d), 72, 50))
    shoulder_y = hd['face_top'] + 6
    arm_y = shoulder_y + (2 if view == 'side' else 0)          # in profile the arm works below the chin
    core = [x for x in range(b.shape[1]) if body_nl[shoulder_y + 2, x, 3] and rgb(body_nl, shoulder_y + 2, x) in R.IRON]
    edge = max(core) if core else b.shape[1] // 2
    upper = body_nl.copy()
    for y in range(shoulder_y, top):
        for x in range(edge + 1, b.shape[1]):
            upper[y, x] = 0
    if view == 'side':                                             # the hanging near arm is redrawn per pose:
        ARM = set(T.SKINS) | {(150, 73, 76), (189, 104, 96), (207, 123, 105)}   # cover it with belt + tunic
        OUT = (32, 32, 32)
        iron_rows = [y for y in range(top) if any(upper[y, x, 3] and rgb(upper, y, x) in R.IRON for x in range(b.shape[1]))]
        y0 = max(iron_rows) + 1
        for y in range(y0, top):
            xs_ = [x for x in range(b.shape[1]) if upper[y, x, 3]]
            if not xs_: continue
            x0, x1 = min(xs_), max(xs_)
            arm = [x for x in range(x0 + 1, x1) if rgb(upper, y, x) in ARM]
            if not arm: continue
            for x in range(x0 + 1, max(arm) + 2):
                if x >= x1 or (rgb(upper, y, x) not in ARM and rgb(upper, y, x) != OUT): continue
                if y == y0: c = R.BRASS[1] if (x - x0) % 3 == 0 else R.LEATH[1]
                elif x == x0 + 1: c = R.TEAM[3]
                else: c = R.TEAM[1] if (x - x0) % 2 else R.TEAM[2]
                upper[y, x] = (*c, 255)
    upper = T2.orphan_outline(upper)
    lh = R.hand_above_hem(b, -1)
    fx, fy = FACE[d]; n = math.hypot(fx, fy) or 1; ux, uy = fx / n, fy / n
    out = []
    for name, lean, step, (ha, hu), down, sfwd, trail in V2.POSES:
        ox, oy = int(round(ux * lean * 0.6)), int(round(uy * lean * 0.3))
        body = np.roll(np.roll(upper, oy, 0), ox, 1)
        moved = []
        for i, L in enumerate(legs):
            front = (i == 1) if ux >= 0 else (i == 0)
            st = (1 if step else 0) if front else (-1 if step >= 2 else 0)
            if view == 'side': st = 0                               # in profile the legs stay planted
            moved.append(place(L, int(round(ux * st)), int(round(uy * st * 0.5)), top + oy))
        f = compose(body, moved)
        scx, scy = shield_pos(d, body, lh, 0, 0, sfwd) if lh else (None, None)
        sh = (edge + 0.5 + ox, arm_y + 0.5 + oy)
        sv0 = V2.SPEARV[d]; nv0 = math.hypot(*sv0); wx, wy = sv0[0] / nv0, sv0[1] / nv0
        hand = (sh[0] + wx * ha, sh[1] + 3.5 - hu + wy * ha * 0.5)     # spear carried at the waist
        v = (wx, wy + down * 0.6)
        arm = {}
        elbow = ((sh[0] + hand[0]) / 2 + (0.8 if hu < 2 else -0.5), (sh[1] + hand[1]) / 2 + (1.0 if hu < 2 else -1.0))
        V2.limb(arm, [sh, elbow, hand], 1.0, R.SKIN, base=0.1)
        V2.put(arm, sh[0] - 0.5, sh[1] - 0.5, R.IRON[2]); V2.put(arm, sh[0] + 0.5, sh[1] - 0.5, R.IRON[1])
        back = 4
        if view == 'back':
            if lh: R.scutum(f, scx, scy, 'front', sx)
            tmp = f.copy(); T.spear(tmp, hand, v, back, 13)
            mm = (f[..., 3] == 0) & (tmp[..., 3] > 0); f[mm] = tmp[mm]
            T.paint(f, arm)
        else:
            if lh and view == 'side':                            # far arm: shield behind the body
                tmp = f.copy(); R.scutum(tmp, scx, scy, 'side', sx)
                mm = (tmp[..., 3] > 0) & (f[..., 3] == 0); f[mm] = tmp[mm]
            T.paint(f, arm); T.spear(f, hand, v, back, 13)
            if trail:
                vn = math.hypot(*v); tx_, ty_ = v[0] / vn, v[1] / vn
                for k in range(3, 9):
                    x = hand[0] + tx_ * (13 - k) - ty_ * 1.5; y = hand[1] + ty_ * (13 - k) + tx_ * 1.5
                    X, Y = int(math.floor(x)), int(math.floor(y))
                    if 0 <= X < f.shape[1] and 0 <= Y < f.shape[0] and not f[Y, X, 3]:
                        f[Y, X] = (*V2.TRAIL, 150 - k * 10)
        R.fist_on(f, hand[0] - 1, hand[1] - 1)
        if lh and view == 'front': R.scutum(f, scx, scy, 'front', sx)
        out.append(f)
    return out
