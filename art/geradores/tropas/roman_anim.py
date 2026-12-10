"""Walk and attack for the Roman spearman, animating the (clean) idle pose as a puppet:
- walk: the idle's own two legs step (1px stride along the facing, the back foot lifts), the body
  bobs 1px; spear and shield stay in the same hands.
- attack: the spear arm is redrawn from the shoulder (bare arm, fist) and thrusts the spear along
  the facing; the shield stays in front."""
import math
import numpy as np
import troops as T
import roman as R
import heads2 as H
import frame_check as FC
from warrior import rgb, TEAM, SHIRT
from rig import limb, put

OUTL = (32, 32, 32)
FACE = {'n': (0, -1), 'ne': (1, -0.5), 'e': (1, 0), 'se': (1, 0.5), 's': (0, 1)}
W, Hh = 48, 50


def base(d, w=W, h=Hh):
    """Roman idle body without weapons, on a bigger canvas."""
    return R.dress_roman(T.pad(T.load_idle(d), w, h), d)


def split_legs(b):
    """Return (body_without_legs, [leg images]) - legs = the two pieces under the hands/hem."""
    ys = np.where(b[..., 3] > 0)[0]; foot = ys.max()
    top = foot - 3
    zone = np.zeros(b.shape[:2], bool); zone[top:] = True
    comps = sorted(FC.comps((b[..., 3] > 0) & zone), key=len, reverse=True)[:2]
    legs = []
    body = b.copy()
    for c in comps:
        L = np.zeros_like(b)
        for y, x in c: L[y, x] = b[y, x]; body[y, x] = 0
        legs.append(L)
    legs.sort(key=lambda L: np.where(L[..., 3] > 0)[1].mean())          # left leg first
    return body, legs, top


def shift(img, dx, dy):
    out = np.zeros_like(img)
    h, w = img.shape[:2]
    ys, xs = np.where(img[..., 3] > 0)
    for y, x in zip(ys, xs):
        Y, X = y + dy, x + dx
        if 0 <= Y < h and 0 <= X < w: out[Y, X] = img[y, x]
    if dy > 0:                                       # leg moved down: stretch its top row to close the gap
        t = ys.min()
        for x in set(xs[ys == t]):
            for k in range(dy):
                if 0 <= x + dx < w: out[t + k, x + dx] = img[t, x]
    return out


def over(dst, src):
    m = src[..., 3] > 0; dst = dst.copy(); dst[m] = src[m]; return dst


def weapons(f, d, body_ref):
    """Spear (right hand) and scutum (left hand) exactly as in the idle."""
    sx, view = H.VIEW[d]
    rh = T.hand_of(body_ref, 1); lh = T.hand_of(body_ref, -1)
    foot = np.where(f[..., 3] > 0)[0].max()
    if view == 'back' and lh: R.scutum(f, lh[0] - 1, lh[1] - 4, 'front', sx)
    if rh:
        g = (rh[0] + 0.5, rh[1] + 0.5); back = foot - g[1] - 0.5
        T.spear(f, g, (0.08, -1), back, 25 - back); T.fist(f, g[0] - 1, g[1] - 1)
    if view != 'back' and lh: R.scutum(f, lh[0] - (1 if view == 'front' else 0), lh[1] - 4, view, sx)
    return f


def walk(d):
    b = base(d)
    body, legs, top = split_legs(b)
    fx, fy = FACE[d]
    out = []
    for k in range(6):
        ph = k / 6 * 2 * math.pi
        s = math.sin(ph)
        st = 1 if s > 0.3 else -1 if s < -0.3 else 0                   # stride step in px
        bob = -1 if k in (1, 4) else 0
        f = shift(body, 0, bob)
        for i, L in enumerate(legs):
            sgn = st if i == 0 else -st
            dx = int(round(fx * sgn)); dy = int(round(fy * sgn * 0.5 + 0.49 * (abs(fy) < 0.6 and False)))
            lift = -1 if sgn < 0 and st != 0 else 0                      # the back foot comes up
            f = over(f, shift(L, dx, dy + lift))
        body_ref = shift(body, 0, bob)
        f = weapons(f, d, body_ref)
        out.append(f)
    return out


THR = {'e': (1, 0.08), 'se': (1, 0.45), 'ne': (1, -0.45), 's': (0.85, 0.5), 'n': (0.3, -1)}
STAB = [0, -1.5, -3, 3, 5, 3, 1, 0]


def attack(d, AW=72):
    b = np.pad(base(d, AW), ((0, 8), (0, 0), (0, 0)))                 # room for the spear tip below the feet
    sx, view = H.VIEW[d]
    _, hd = T.remove_hat(T.pad(T.load_idle(d), AW, Hh))
    # torso columns and the right arm (screen right) to redraw
    h, w = b.shape[:2]
    team_rows = [y for y in range(h) if any(b[y, x, 3] and rgb(b, y, x) in R.IRON for x in range(w))]
    rh = T.hand_of(b, 1)
    ys = np.where(b[..., 3] > 0)[0]; foot = ys.max()
    shoulder_y = hd['face_top'] + 6
    # columns belonging to the right arm: right of the torso core
    core = [x for x in range(w) if b[shoulder_y + 2, x, 3] and rgb(b, shoulder_y + 2, x) in R.IRON]
    edge = max(core) if core else w // 2
    body = b.copy()
    for y in range(shoulder_y, foot - 3):
        for x in range(edge + 1, w):
            body[y, x] = 0
    body = T2_orphans(body)
    vx, vy = THR[d]; n = math.hypot(vx, vy); vx, vy = vx / n, vy / n
    sh = (edge + 0.5, shoulder_y + 0.5)
    rest = (edge + 2.5, shoulder_y + 4.5)
    lh = T.hand_of(b, -1)
    out = []
    for off in STAB:
        f = body.copy()
        hand = (rest[0] + vx * off, rest[1] + vy * off * 0.6)
        if view == 'back' and lh: R.scutum(f, lh[0] - 1, lh[1] - 4, 'front', sx)
        arm = {}
        elbow = ((sh[0] + hand[0]) / 2 + 0.8, (sh[1] + hand[1]) / 2 + 1.0)
        limb(arm, [sh, elbow, hand], 1.0, R.SKIN, base=0.1)
        put(arm, sh[0] - 0.5, sh[1] - 0.5, R.IRON[2]); put(arm, sh[0] + 0.5, sh[1] - 0.5, R.IRON[1])   # shoulder plate
        if d == 'n':
            tmp = f.copy(); T.spear(tmp, hand, (vx, vy), 6, 14)
            m = (f[..., 3] == 0) & (tmp[..., 3] > 0); f[m] = tmp[m]
            T.paint(f, arm)
        else:
            T.paint(f, arm)
            T.spear(f, hand, (vx, vy), 6, 14)
        T.fist(f, hand[0] - 1, hand[1] - 1)
        if view != 'back' and lh: R.scutum(f, lh[0] - (1 if view == 'front' else 0), lh[1] - 4, view, sx)
        out.append(f)
    return out


def T2_orphans(b):
    import troops2 as T2
    return T2.orphan_outline(b)
