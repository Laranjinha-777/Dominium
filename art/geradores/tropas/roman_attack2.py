"""Lanceiro attack with the villager's OWN arm (never redrawn): the spear is levelled at the hip,
held in the hand, and the thrust comes from the whole body - wind back, lunge step, strike with a
motion trail, recoil. Same spear rules as the approved idle/walk: over the hand/arm with the black
outline in front and side views; behind the arm in back views."""
import math
import numpy as np
import troops as T
import roman as R
import heads2 as H
import roman_anim2 as V2
import roman_anim3 as A3
import roman_hold2 as RH
from warrior import rgb

OUTL = (32, 32, 32)
TRAIL = (255, 250, 235)
# where the villager art actually looks: its 'se' faces down-LEFT and 'ne' up-LEFT on screen
LEVEL = {'n': (0.2, -1), 'ne': (-1, -0.5), 'e': (1, 0.0), 'se': (-1, 0.5), 's': (0.2, 1)}
LOOK = {'n': (0, -1), 'ne': (-1, -0.5), 'e': (1, 0), 'se': (-1, 0.5), 's': (0, 1)}
#          lean  step  slide  trail
POSES = [(0,    0,    0,     False),     # guard
         (-1,   0,   -2,     False),     # wind back
         (-1,   0,   -3,     False),
         (1,    1,    2,     False),     # lunge
         (2,    2,    5,     True),      # strike
         (2,    2,    5,     True),
         (1,    1,    2,     False),     # recoil
         (0,    0,    0,     False)]


def attack(d):
    b = V2.base(d)
    sx, view = H.VIEW[d]
    side = view == 'side'
    body, legs, top, foot = A3.leg_blocks(b)
    fx, fy = LOOK[d]; n = math.hypot(fx, fy) or 1; ux, uy = fx / n, fy / n
    vx, vy = LEVEL[d]; vn = math.hypot(vx, vy); vx, vy = vx / vn, vy / vn
    out = []
    for lean, step, slide, trail in POSES:
        ox, oy = int(round(ux * lean)), int(round(uy * lean * 0.5))
        up = np.roll(np.roll(body, oy, 0), ox, 1)
        moved = []
        if side:                                     # profile: near leg forward on the lunge, far leg back
            full = legs[0].copy(); m_ = legs[1][..., 3] > 0; full[m_] = legs[1][m_]
            far = full.copy(); mm = far[..., 3] > 0
            isout = np.all(far[..., :3] == OUTL, axis=-1)
            far[mm & ~isout, :3] = (far[mm & ~isout, :3].astype(int) * 0.72).astype(np.uint8)
            st = 1 if step else 0
            moved = [A3.place(full, st + (1 if step >= 2 else 0), 0, top + oy), A3.place(far, -st, 0, top + oy)]
        else:
            for i, L in enumerate(legs):
                front = (i == 1) if ux >= 0 else (i == 0)
                st = (1 if step else 0) if front else (-1 if step >= 2 else 0)
                moved.append(A3.place(L, int(round(ux * st)), int(round(uy * st * 0.5)), top + oy))
        f = A3.compose(up, moved)
        ref = f.copy()
        lh = R.hand_above_hem(ref, -1)
        if lh and step: lh = (lh[0] + int(round(ux * step * 0.5)), lh[1])      # shield pushed forward
        if view in ('back', 'side'): RH.shield(f, lh, view, sx)
        g = RH.hand_cols(ref, 0 if side else 1) or RH.hand_cols(ref, 0)
        if g:
            gx, hy = g
            grip = (gx + 0.01 + vx * slide * (0.65 if d in ('s', 'n') else 1), hy + 0.5 + vy * slide * 0.6)
            fore = 0.65 if d in ('s', 'n') else 1.0           # pointing at / away from the camera: foreshortened
            back, front_len = (2 if view == "back" else int(round(7 * fore))), int(round(13 * fore))
            if d == 'ne': front_len = 18                      # long enough for the point to clear the body
            tmp = f.copy()
            T.spear(tmp, grip, (vx, vy), back, front_len, force_outline=(view != 'back'))
            if view == 'back':                               # seen from behind: hidden by the body, only
                m = (tmp[..., 3] > 0) & (f[..., 3] == 0)      # what sticks out shows (the point, the butt)
            else:
                m = tmp[..., 3] > 0
                # the near hand closes over the shaft: its skin stays on top
                for y in range(hy - 2, hy + 2):
                    for x in range(gx - 2, gx + 3):
                        if ref[y, x, 3] and rgb(ref, y, x) in RH.ARMSKIN: m[y, x] = False
            f[m] = tmp[m]
            if trail:
                tipx, tipy = grip[0] + vx * front_len, grip[1] + vy * front_len
                for k in range(2, 9):
                    for off in (-1.5, 1.5):
                        x = tipx - vx * k - vy * off; y = tipy - vy * k + vx * off
                        X, Y = int(math.floor(x)), int(math.floor(y))
                        if 0 <= X < f.shape[1] and 0 <= Y < f.shape[0] and not f[Y, X, 3]:
                            f[Y, X] = (*TRAIL, 170 - k * 18)
        if view == 'front': RH.shield(f, lh, view, sx)
        out.append(np.pad(f, ((0, 6), (0, 0), (0, 0))))           # room for the tip below the feet
    return out
