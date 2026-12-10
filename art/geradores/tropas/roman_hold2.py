"""Spear in the villager's OWN hand (the arm is never redrawn): the shaft runs vertically through
the middle of the hand, behind the arm, so the hand closes over it."""
import numpy as np
import troops as T
import roman as R
import heads2 as H
import roman_anim2 as V2
import roman_anim3 as A3
import frame_check as FC
from warrior import rgb

ARMSKIN = set(T.SKINS) | {(150, 73, 76), (189, 104, 96), (207, 123, 105)}


def hand_cols(ref, side):
    h = R.hand_above_hem(ref, side)
    if not h: return None
    hx, hy = h
    # the hand blob: skin pixels connected to (hx, hy) within 3 rows above
    pts = [(y, x) for y in range(hy - 2, hy + 1) for x in range(hx - 3, hx + 4)
           if ref[y, x, 3] and rgb(ref, y, x) in ARMSKIN]
    xs = sorted(set(p[1] for p in pts if p[0] >= hy - 1))
    if not xs: return None
    # shaft through the middle of the hand's bottom rows
    return int(round((xs[0] + xs[-1]) / 2)), hy


def spear_in_hand(f, ref, view, length=26, lift=0):
    side = 0 if view == 'side' else 1
    g = hand_cols(ref, side) or hand_cols(ref, 0)
    if not g: return f
    gx, hy = g
    foot = np.where(ref[..., 3] > 0)[0].max() - lift
    tmp = f.copy()
    back = foot - hy - 0.5
    if view == 'side':                                   # profile: slanted forward, clear of the face
        import math
        v = (0.7, -1.0); k = math.hypot(*v)
        T.spear(tmp, (gx + 1.01, hy + 0.5), v, back * k, length - back * k, force_outline=True)
    else:
        T.spear(tmp, (gx + 0.01, hy + 0.5), (0, -1), back, length - back, force_outline=(view != 'back'))
    if view == 'side':
        # in front of the tunic below the chin, but behind the hand and behind the head
        ys, xs = np.where(ref[..., 3] > 0)
        neck = hy - 9
        front = np.zeros(f.shape[:2], bool); front[neck:] = True
        for y in range(hy - 2, hy + 2):
            for x in range(gx - 2, gx + 3):
                if ref[y, x, 3] and rgb(ref, y, x) in ARMSKIN: front[y, x] = False
        front[hy + 2:] = False                           # below the hand: behind the legs and feet
        m = (tmp[..., 3] > 0) & ((f[..., 3] == 0) | front)
    elif view == 'back':                                 # seen from behind: arm, hand and head hide it
        m = (tmp[..., 3] > 0) & (f[..., 3] == 0)
    else:                                                # front / 3-4: whole spear in front, outlined
        m = tmp[..., 3] > 0
    f[m] = tmp[m]
    return f


def shield(f, lh, view, sx):
    if not lh: return
    if view == 'side':
        tmp = f.copy(); R.scutum(tmp, lh[0], lh[1] - 4, view, sx)
        m = (tmp[..., 3] > 0) & (f[..., 3] == 0); f[m] = tmp[m]
    elif view == 'back':
        R.scutum(f, lh[0] - 1, lh[1] - 4, 'front', sx)
    else:
        R.scutum(f, lh[0] - 1, lh[1] - 4, view, sx)


def arm_weapons(f, d, ref, lift=0):
    sx, view = H.VIEW[d]
    lh = R.hand_above_hem(ref, -1)
    if view in ('back', 'side'): shield(f, lh, view, sx)
    spear_in_hand(f, ref, view, lift=lift)
    if view == 'front': shield(f, lh, view, sx)
    return f


def idle(d):
    b = V2.base(d)
    return arm_weapons(b.copy(), d, b)


def walk(d):
    b = V2.base(d)
    body, legs, top, foot = A3.leg_blocks(b)
    fx, fy = A3.FACE[d]
    import math
    out = []
    for k in range(6):
        ph = k / 6 * 2 * math.pi
        s = math.sin(ph); c = math.cos(ph)
        bob = -1 if k in (1, 4) else 0
        moved = []
        if H.VIEW[d][1] == 'side':
            full = legs[0].copy(); m_ = legs[1][..., 3] > 0; full[m_] = legs[1][m_]
            far = full.copy(); mm = far[..., 3] > 0
            dark = (far[..., :3].astype(int) * 0.72).astype(np.uint8)
            isout = np.all(far[..., :3] == (32, 32, 32), axis=-1)
            far[mm & ~isout, :3] = dark[mm & ~isout]
            st = 1 if s > 0.4 else -1 if s < -0.4 else 0
            liftn = -1 if c > 0.4 else 0; liftf = -1 if -c > 0.4 else 0
            moved = [A3.place(full, int(round(fx * st)), liftn, top + bob),
                     A3.place(far, -int(round(fx * st)), liftf, top + bob)]
            legs_ = []
        for i, L in enumerate(legs if not moved else []):
            sg = s if i == 1 else -s
            step = 1 if sg > 0.4 else -1 if sg < -0.4 else 0
            dx = int(round(fx * step)); dy = int(round(fy * step * 0.5))
            lift = -1 if (c if i == 1 else -c) > 0.4 else 0
            moved.append(A3.place(L, dx, dy + lift, top + bob))
        f = A3.compose(np.roll(body, bob, axis=0), moved)
        ref = f.copy()
        out.append(arm_weapons(f, d, ref, lift=1 - bob if False else 1))
    return out
