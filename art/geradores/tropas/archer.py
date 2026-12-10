"""Roman archer (sagittarius) on the villager base, same rules as the approved Lanceiro:
villager's own arms; leather armour instead of iron bands; galea without the crest;
bow in the shield hand; quiver on the back with the fletchings showing."""
import math
import numpy as np
import troops as T
import troops2 as T2
import roman as R
import heads2 as H
import roman_anim2 as V2
import roman_anim3 as A3
import roman_hold2 as RH
from rig import limb, put
from warrior import rgb, remove_hat, TEAM

OUTL = (32, 32, 32)
LEATHER = [(90, 52, 39), (136, 82, 52), (178, 116, 72), (214, 160, 110)]   # tanned leather, lighter than the boots
IRON2LEATH = {c: LEATHER[i] for i, c in enumerate(R.IRON)}
WOOD = [T.W_DK, T.W_MID, T.W_HI]
STRING = T.STRING_C
FEATHER = [(214, 206, 186), (242, 236, 220)]


def face_top(d):
    _, hd = remove_hat(T.pad(T.load_idle(d), 72, 50))
    return hd['face_top']


def dress_archer(d):
    b = V2.base(d)
    ft = face_top(d)
    h, w = b.shape[:2]
    out = b.copy()
    # body iron -> leather (helmet and cheek guards stay iron)
    for y in range(ft + 5, h):
        for x in range(w):
            if out[y, x, 3] and rgb(out, y, x) in IRON2LEATH:
                out[y, x] = (*IRON2LEATH[rgb(out, y, x)], 255)
    # no crest: team pixels above the brow; the outline that only outlined the crest goes too
    crest = np.zeros((h, w), bool)
    for y in range(0, ft - 2):
        for x in range(w):
            if out[y, x, 3] and rgb(out, y, x) in TEAM: crest[y, x] = True
    cut = crest.copy()
    for y, x in zip(*np.where(out[..., 3] > 0)):
        if rgb(out, y, x) != OUTL: continue
        col = [(Y, X) for Y in range(y - 1, y + 2) for X in range(x - 1, x + 2)
               if (Y, X) != (y, x) and 0 <= Y < h and 0 <= X < w and out[Y, X, 3] and rgb(out, Y, X) != OUTL]
        if col and all(crest[Y, X] for Y, X in col): cut[y, x] = True
    out[cut] = 0
    for y, x in zip(*np.where(cut)):                       # close the dome where the crest sat
        if any(0 <= y + ey < h and out[y + ey, x + ex, 3] and rgb(out, y + ey, x + ex) != OUTL and not cut[y + ey, x + ex]
               for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            out[y, x] = (*OUTL, 255)
    return out


def shoulders(b, d, bob=0):
    ft = face_top(d); sy = ft + 6 + bob
    xs = [x for x in range(b.shape[1]) if b[sy + 1, x, 3] and rgb(b, sy + 1, x) != OUTL]
    return sy, min(xs), max(xs)


def quiver(f, b, d, bob=0):
    """Quiver strapped on the back: full tube from behind; from the front only the fletchings
    over the shoulder (behind the head)."""
    sx, view = H.VIEW[d]
    sy, x0, x1 = shoulders(b, d, bob)
    px = {}
    if view == 'back':
        top = (x1 - 2.5, sy - 3.0); bot = (x0 + 4.5, sy + 9.0)
        limb(px, [top, bot], 1.3, [LEATHER[0], LEATHER[1], LEATHER[2], LEATHER[3]], base=0.1)
        for k in range(3):                                         # brass mouth
            put(px, top[0] - 1 + k, top[1] + 0.5, R.BRASS[1 + (k == 1)])
        for k, dx in enumerate((-1.5, 0.0, 1.5)):                  # fletchings
            put(px, top[0] + dx, top[1] - 1, FEATHER[k % 2]); put(px, top[0] + dx, top[1] - 2, TEAM[k % 2])
        T.paint(f, px)
        return
    if view == 'side':                                            # on the back, slanting up behind the shoulder
        bk = x0 if sx > 0 else x1
        top = (bk - sx * 0.5, sy - 3.0); bot = (bk + sx * 1.5, sy + 9.0)
        limb(px, [top, bot], 1.2, [LEATHER[0], LEATHER[1], LEATHER[2], LEATHER[3]], base=0.1)
        for k, dx in enumerate((-1.0, 0.0, 1.0)):
            put(px, top[0] + dx, top[1] - 1, FEATHER[k % 2]); put(px, top[0] + dx, top[1] - 2, TEAM[k % 2])
    else:                                                          # front: arrows over the right shoulder
        cx = x1 - 1.0                                              # just outside the head, over the shoulder
        for k, dx in enumerate((0.0, 1.0, 2.0)):
            put(px, cx + dx, sy - 3 + (k == 1), T.W_MID)            # shafts
            put(px, cx + dx, sy - 4 + (k == 1), FEATHER[k % 2]); put(px, cx + dx, sy - 5 + (k == 1), FEATHER[(k + 1) % 2])
            put(px, cx + dx, sy - 6 + (k == 1), TEAM[k % 2])
    tmp = f.copy(); T.paint(tmp, px)
    m = (tmp[..., 3] > 0) & (f[..., 3] == 0); f[m] = tmp[m]


def bow(f, ref, gx, gy, out_dir, height=16, bulge=3.0, behind_below=None, foot=None, angle=0.0, outline=False):
    """Short recurve bow gripped at (gx, gy): limbs curve out_dir (-1 left / +1 right), string straight
    on the inner side, tilted by angle (radians, + = top leans right); the hand stays over the grip.
    outline: black on both sides of the wood (like the spear shaft) so it reads over the body."""
    half = height / 2
    ca, sa = math.cos(angle), math.sin(angle)
    rot = lambda dx, dy: (dx * ca - dy * sa, dx * sa + dy * ca)
    rel = []
    for k in range(int(height) + 1):
        t = (k - half) / half                                     # -1 top .. +1 bottom
        dx = out_dir * bulge * (1 - t * t) - out_dir * 0.6 * (abs(t) > 0.85)   # recurved tips
        rel.append(rot(dx, t * half))
    cy = gy
    if foot is not None:                                           # never below the feet (footRow anchor)
        cy = min(gy, foot - 0.51 - max(y for _, y in rel))
    pts = [(gx + x, cy + y) for x, y in rel]
    wood = {}
    for i, p in enumerate(T.raster(pts)):
        wood[p] = WOOD[2] if i % 4 == 1 else WOOD[1]
    ix, iy = rot(-out_dir * 1.0, 0)                                # string one pixel inside the tips
    s0 = (pts[1][0] + ix, pts[1][1] + iy); s1 = (pts[-2][0] + ix, pts[-2][1] + iy)
    strng = {p: STRING for p in T.raster([s0, s1]) if p not in wood}
    tmp = f.copy()
    T.paint(tmp, strng); T.paint(tmp, wood)
    if outline:
        h_, w_ = f.shape[:2]
        for (x, y) in wood:
            for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                X, Y = x + ex, y + ey
                if (X, Y) not in wood and (X, Y) not in strng and 0 <= X < w_ and 0 <= Y < h_:
                    tmp[Y, X] = (*OUTL, 255)
    m = np.any(tmp != f, axis=-1)
    if behind_below is not None:                                   # lower limb passes behind the legs
        m[behind_below:] &= f[behind_below:, :, 3] == 0
    for y in range(gy - 2, gy + 3):                                # the fist over the grip
        for x in range(gx - 2, gx + 3):
            if 0 <= y < f.shape[0] and ref[y, x, 3] and rgb(ref, y, x) in RH.ARMSKIN: m[y, x] = False
    f[m] = tmp[m]


SIDE_TILT = math.radians(5)                                       # profile: bow leans forward like the spear


def arm_weapons(f, d, ref, bob=0, sway=0.0):
    """sway: -1..1, the bow rocks with the step."""
    sx, view = H.VIEW[d]
    foot = int(np.where(ref[..., 3] > 0)[0].max())
    quiver(f, ref, d, bob)
    if view == 'side':
        g = RH.hand_cols(ref, 0)
        if g: bow(f, ref, g[0] + 1, g[1] - 1, +sx, height=12, foot=foot - 3,
                  angle=sx * (SIDE_TILT + math.radians(8) * sway), outline=True)
    else:
        lh = R.hand_above_hem(ref, -1)
        if lh: bow(f, ref, lh[0] - 1, lh[1] - 1, -1, foot=foot, angle=math.radians(7) * sway)
    return f


def idle(d):
    b = dress_archer(d)
    return arm_weapons(b.copy(), d, b)


LEG_N = {'strap': (77, 43, 50), 'skin': (232, 153, 120), 'skin2': (242, 189, 155), 'sole': (52, 28, 39)}


def side_legs(f, hem, foot, xb, sx, st, lift_n, lift_f):
    """Two sandalled legs in profile under the hem: far one (darker) then near one, each outlined;
    st = stride offset of the near foot, the far foot mirrors it; feet keep the ground row."""
    h, w = f.shape[:2]
    def leg(xoff, lift, dark):
        px = {}
        bottom = foot - 1 - lift                                   # last coloured row (outline under it)
        for y in range(hem + 1, bottom + 1):
            r = bottom - y
            if r == 0:   cols = [(0, 'strap'), (1, 'strap'), (2, 'skin'), (3, 'skin2')]      # sandal, toes in front
            elif r == 1: cols = [(0, 'strap'), (1, 'skin'), (2, 'strap')]                    # ankle strap
            else:        cols = [(0, 'skin'), (1, 'skin2')]                                  # bare shin
            for cx, key in cols:
                c = LEG_N[key]
                if dark: c = tuple(int(v * 0.8) for v in c)
                x = xb + xoff + cx if sx > 0 else xb - xoff - cx
                px[(x, y)] = c
        return px
    for px, near in ((leg(-st, lift_f, True), False), (leg(st, lift_n, False), True)):
        for (x, y), c in px.items(): f[y, x] = (*c, 255)
        for (x, y) in px:
            for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                X, Y = x + ex, y + ey
                if (X, Y) in px or not (0 <= X < w and 0 <= Y < h) or Y <= hem: continue
                if not f[Y, X, 3] or near: f[Y, X] = (*OUTL, 255)
    return f


HEM_SIDE, XB_SIDE = 43, 33                                         # profile hem outline row, back of the legs


def walk(d):
    """Same legs as the approved Lanceiro walk; bow and quiver ride on the body."""
    b = dress_archer(d)
    body, legs, top, foot = A3.leg_blocks(b)
    fx, fy = A3.FACE[d]
    out = []
    for k in range(6):
        ph = k / 6 * 2 * math.pi
        s = math.sin(ph); c = math.cos(ph)
        bob = -1 if k in (1, 4) else 0
        moved = []
        if H.VIEW[d][1] == 'side':
            sx = H.VIEW[d][0]
            f = np.roll(b, bob, axis=0)
            hem = HEM_SIDE + bob
            f[hem + 1:] = 0
            st = int(round(1.2 * s))
            ln = -1 if (c > 0.5 and abs(st) < 2) else 0; lf = -1 if (-c > 0.5 and abs(st) < 2) else 0
            side_legs(f, hem, foot, XB_SIDE, sx, st, -ln, -lf)
            out.append(arm_weapons(f, d, f.copy(), bob, sway=s))
            continue
        else:
            for i, L in enumerate(legs):
                sg = s if i == 1 else -s
                step = 1 if sg > 0.4 else -1 if sg < -0.4 else 0
                dx = int(round(fx * step)); dy = int(round(fy * step * 0.5))
                lift = -1 if (c if i == 1 else -c) > 0.4 else 0
                moved.append(A3.place(L, dx, dy + lift, top + bob))
        f = A3.compose(np.roll(body, bob, axis=0), moved)
        out.append(arm_weapons(f, d, f.copy(), bob, sway=s))
    return out
