"""Roman spearman v2 animations on the clean idle pose:
- legs are drawn whole every frame (skin + caligae), from the tunic hem down: never broken;
- attack is a full-body overhand spear strike: guard -> raise the spear over the shoulder and
  push the shield -> lunge step with the body leaning in and the spear driven home (motion trail)
  -> recoil -> guard."""
import math
import numpy as np
import troops as T
import troops2 as T2
import roman as R
import heads2 as H
import frame_check as FC
from warrior import rgb
from rig import limb, put

OUTL = (32, 32, 32)
FACE = {'n': (0, -1), 'ne': (1, -0.5), 'e': (1, 0), 'se': (1, 0.5), 's': (0, 1)}
TRAIL = (255, 250, 235)
SPEARV = {'n': (0.45, -1), 'ne': (1, -0.45), 'e': (1, 0.05), 'se': (1, 0.45), 's': (0.85, 0.6)}


def base(d, w=72, h=58):
    b = R.dress_roman(T.pad(T.load_idle(d), w, h - 8), d)
    return np.pad(b, ((0, 8), (0, 0), (0, 0)))


def legs_info(b):
    """Hip points (top of each idle leg) and the ground row."""
    ys = np.where(b[..., 3] > 0)[0]; foot = ys.max()
    top = foot - 3
    zone = np.zeros(b.shape[:2], bool); zone[top:] = True
    comps = sorted(FC.comps((b[..., 3] > 0) & zone), key=len, reverse=True)[:2]
    hips = []
    for c in comps:
        xs = [p[1] for p in c]; ys_ = [p[0] for p in c]
        hips.append(((min(xs) + max(xs) + 1) / 2, min(ys_)))
    hips.sort()
    return hips, foot, comps, top


def strip_legs(b, comps, top):
    out = b.copy()
    for c in comps:
        for y, x in c: out[y, x] = 0
    return out


def draw_leg(img, hip, foot, lift=0.0):
    """Bare leg (skin) and a strapped sandal; outlined; attached at the hip."""
    px = {}
    hx, hy = hip; fx, fy = foot
    fy -= lift
    limb(px, [(hx, hy - 1.0), (fx, fy - 1.2)], 1.35, R.SKIN, base=0.15)
    sole = int(math.floor(fy))
    for x in range(int(math.floor(fx - 1.2)), int(math.floor(fx + 1.9))):
        px[(x, sole)] = R.LEATH[0]                                   # sole
        px[(x, sole - 1)] = R.LEATH[1] if x % 2 == 0 else R.SKIN[2]  # straps over the foot
    px[(int(math.floor(fx)), sole - 2)] = R.LEATH[1]                 # ankle strap
    T.paint(img, px)


def upper_body(b, legs_cut):
    return legs_cut


def walk(d):
    b = base(d)
    hips, foot, comps, top = legs_info(b)
    body = strip_legs(b, comps, top)
    fx, fy = FACE[d]
    out = []
    for k in range(6):
        ph = k / 6 * 2 * math.pi
        s = math.sin(ph); c = math.cos(ph)
        bob = -1 if k in (1, 4) else 0
        f = T2.over(np.zeros_like(body), body) if hasattr(T2, 'over') else body.copy()
        f = np.roll(body, bob, axis=0)
        legs = np.zeros_like(body)
        for i, (hx, hy) in enumerate(hips):
            sg = s if i == 1 else -s
            lift = max(0.0, c if i == 1 else -c) * 1.2
            ffx = hx + fx * sg * 1.6; ffy = foot + fy * sg * 0.8
            draw_leg(legs, (hx, hy + bob), (ffx, ffy), lift)
        m = legs[..., 3] > 0
        # the tunic hem stays over the top of the legs
        g = f.copy(); g[m & (f[..., 3] == 0)] = legs[m & (f[..., 3] == 0)]
        g = weapons_idle(g, d, f)
        out.append(g)
    return out


def weapons_idle(f, d, body_ref):
    sx, view = H.VIEW[d]
    rh = R.hand_above_hem(body_ref, 1); lh = R.hand_above_hem(body_ref, -1)
    foot = np.where(f[..., 3] > 0)[0].max()
    if view == 'back' and lh: R.scutum(f, lh[0] - 1, lh[1] - 4, 'front', sx)
    if view == 'side' and lh:                       # far arm in profile: the shield stays behind the body
        tmp = f.copy(); R.scutum(tmp, lh[0], lh[1] - 4, view, sx)
        m = (tmp[..., 3] > 0) & (f[..., 3] == 0); f[m] = tmp[m]
    R.grip_spear(f, body_ref)
    if view == 'front' and lh: R.scutum(f, lh[0] - (1 if view == 'front' else 0), lh[1] - 4, view, sx)
    return f


# ------------------------------------------------------------------ attack
#        name      lean  step  hand(rel to shoulder: along facing, up)  spear angle(down)  shield fwd  trail
POSES = [('guard',   0,    0,   (2.0, 0.5),   0.15, 0, False),
         ('guard',   0,    0,   (2.0, 0.5),   0.15, 0, False),
         ('raise',  -1,    0,   (-2.5, 1.5),  0.20, 1, False),
         ('raise',  -1,    0,   (-3.5, 2.0),  0.20, 1, False),
         ('lunge',   2,    2,   (5.0, 1.5),   0.30, 2, True),
         ('strike',  3,    2,   (6.5, 1.0),   0.30, 2, True),
         ('recoil',  1,    1,   (3.5, 1.0),   0.20, 1, False),
         ('guard',   0,    0,   (2.0, 0.5),   0.15, 0, False)]


def attack(d):
    b = base(d)
    sx, view = H.VIEW[d]
    hips, foot, comps, top = legs_info(b)
    no_legs = strip_legs(b, comps, top)
    _, hd = T.remove_hat(T.pad(T.load_idle(d), 72, 50))
    shoulder_y = hd['face_top'] + 6
    core = [x for x in range(b.shape[1]) if no_legs[shoulder_y + 2, x, 3] and rgb(no_legs, shoulder_y + 2, x) in R.IRON]
    edge = max(core) if core else b.shape[1] // 2
    upper = no_legs.copy()
    for y in range(shoulder_y, foot - 3):                         # take the spear arm off (redrawn per pose)
        for x in range(edge + 1, b.shape[1]):
            upper[y, x] = 0
    upper = T2.orphan_outline(upper)
    lh = R.hand_above_hem(b, -1)
    fx, fy = FACE[d]; n = math.hypot(fx, fy) or 1; ux, uy = fx / n, fy / n
    out = []
    for name, lean, step, (ha, hu), down, sfwd, trail in POSES:
        ox, oy = int(round(ux * lean)), int(round(uy * lean * 0.5))
        f = np.zeros_like(b)
        body = np.roll(np.roll(upper, oy, 0), ox, 1)
        # legs: front foot steps along the facing on the lunge, back leg braces
        legs = np.zeros_like(b)
        for i, (hx, hy) in enumerate(hips):
            front = (i == 1) if ux >= 0 else (i == 0)
            st = step if front else -0.5 * step
            draw_leg(legs, (hx + ox, hy + oy), (hx + ux * (1.2 + st), foot + uy * (0.6 + st * 0.5) * (1 if abs(uy) > 0.2 else 0)), 0)
        f = T2.over(f, legs) if hasattr(T2, 'over') else f
        m = legs[..., 3] > 0; f[m] = legs[m]
        m = body[..., 3] > 0; f[m] = body[m]
        # shield (moves with the body, pushed forward when striking)
        if lh:
            scx = lh[0] + ox + ux * sfwd - (1 if view == 'front' else 0); scy = lh[1] - 4 + oy + uy * sfwd * 0.5
        # spear arm
        sh = (edge + 0.5 + ox, shoulder_y + 0.5 + oy)
        sv0 = SPEARV[d]; nv0 = math.hypot(*sv0); wx, wy = sv0[0] / nv0, sv0[1] / nv0
        hand = (sh[0] + wx * ha, sh[1] - hu + wy * ha * 0.5)
        sv = SPEARV[d]; nv = math.hypot(*sv); v = (sv[0] / nv, sv[1] / nv + down * 0.6)
        arm = {}
        elbow = ((sh[0] + hand[0]) / 2 + (0.8 if hu < 2 else -0.5), (sh[1] + hand[1]) / 2 + (1.0 if hu < 2 else -1.0))
        limb(arm, [sh, elbow, hand], 1.0, R.SKIN, base=0.1)
        put(arm, sh[0] - 0.5, sh[1] - 0.5, R.IRON[2]); put(arm, sh[0] + 0.5, sh[1] - 0.5, R.IRON[1])
        if view == 'back' and lh: R.scutum(f, scx, scy, 'front', sx)
        if d == 'n':
            tmp = f.copy(); T.spear(tmp, hand, v, 3 if hu > 2 else 7, 13)
            mm = (f[..., 3] == 0) & (tmp[..., 3] > 0); f[mm] = tmp[mm]
            T.paint(f, arm)
        else:
            T.paint(f, arm); T.spear(f, hand, v, 3 if hu > 2 else 7, 13)
            if trail:                                               # motion streak behind the blade
                vn = math.hypot(*v); tx_, ty_ = v[0] / vn, v[1] / vn
                for k in range(3, 9):
                    x = hand[0] + tx_ * (13 - k) - ty_ * 1.5; y = hand[1] + ty_ * (13 - k) + tx_ * 1.5
                    X, Y = int(math.floor(x)), int(math.floor(y))
                    if 0 <= X < f.shape[1] and 0 <= Y < f.shape[0] and not f[Y, X, 3]:
                        f[Y, X] = (*TRAIL, 150 - k * 10)
        T.fist(f, hand[0] - 1, hand[1] - 1)
        if view != 'back' and lh: R.scutum(f, scx, scy, view, sx)
        out.append(f)
    return out
