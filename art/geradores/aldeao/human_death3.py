"""Human death v3 - grounded and heavy, no cartoon flight or bounce.
The blow lands, he reels back a step, the head drops, the knees give way, he hangs on his knees
for a moment, then the body slumps forward and collapses on its side. On the ground he goes
still while a dark pool of blood slowly spreads under him.  16 frames, 64x64, soft shadow
like the wolf's strip.  (Played at 12 fps by the game; the last frame is the body.)"""
import math
import numpy as np
from PIL import Image
from human_death2 import rotsprite, shift, over, place, shadow, F, GROUND

BLOOD = [(52, 28, 39), (77, 43, 50), (117, 36, 56)]   # dark, never bright: dried/fresh blood on soil


def lean(img, k, drop_head=0):
    """Bend the upper body: rows above the hips move up to k px sideways; the head can sink."""
    ys = np.where(img[..., 3] > 0)[0]
    top, foot = ys.min(), ys.max()
    hip = foot - int((foot - top) * 0.38)
    out = np.zeros_like(img); out[hip:] = img[hip:]
    for y in range(top, hip):
        t = (hip - y) / max(hip - top, 1)
        dx = int(round(k * t ** 1.3))
        dy = int(round(drop_head * t ** 2))
        row = shift(img[y:y + 1], dx)[0]
        if 0 <= y + dy < img.shape[0]:
            m = row[..., 3] > 0
            out[y + dy][m] = row[m]
    return out


def buckle(img, drop):
    """Knees give way: the upper body sinks `drop` px over the lower legs."""
    ys = np.where(img[..., 3] > 0)[0]
    top, foot = ys.min(), ys.max()
    knee = foot - int((foot - top) * 0.24)
    upper = img.copy(); upper[knee:] = 0
    lower = img.copy(); lower[:knee] = 0
    return over(lower, shift(upper, 0, drop))


def pool(cx, cy, r):
    """Blood pool lying flat on the ground (wide ellipse, darker rim)."""
    out = np.zeros((F, F, 4), np.uint8)
    if r <= 0:
        return out
    ys, xs = np.mgrid[0:F, 0:F] + 0.5
    d = ((xs - cx) / r) ** 2 + ((ys - cy) / (r * 0.42)) ** 2
    rim = (d <= 1) & (d > 0.55)
    core = d <= 0.55
    out[rim] = (*BLOOD[0], 235)
    out[core] = (*BLOOD[1], 235)
    hi = core & (((xs - (cx - r * 0.3)) / (r * 0.35)) ** 2 + ((ys - (cy - 0.6)) / 0.9) ** 2 <= 1)
    out[hi] = (*BLOOD[2], 235)       # wet sheen
    return out


def death(pose):
    base = place(pose)
    ys, xs = np.where(base[..., 3] > 0)
    height = GROUND - ys.min()
    cx0 = (xs.min() + xs.max()) / 2
    wid = (xs.max() - xs.min()) / 2
    frames = []

    def add(body, sh_cx=cx0 + 1, sh_rx=None, sh_a=0.55, blood=None):
        f = shadow(sh_cx, sh_rx or wid + 2, 3.0, sh_a)
        if blood is not None:
            f = over(f, blood)
        frames.append(over(f, body))

    drop_k = max(4, int(height * 0.2))
    # 1-2: the blow - torso jerks back (left), he loses a step back
    add(lean(base, -2))
    add(shift(lean(base, -3, 1), -1))
    # 3-4: reeling, the head drops, the knees start to go
    add(shift(lean(base, -1, 1), -1))
    add(shift(buckle(lean(base, 1, 2), 2), -1))
    # 5-7: on his knees, slumping forward (right, the way he will fall); he hangs there a moment
    kneel = shift(buckle(lean(base, 2, 2), drop_k), -1)
    add(kneel)
    add(kneel)
    sag = shift(buckle(lean(base, 3, 3), drop_k + 1), -1)
    add(sag)
    # 8-10: the body tips over onto its side (around the knees), getting heavier
    kys, kxs = np.where(sag[..., 3] > 0)
    piv = ((kxs.min() + kxs.max()) / 2, GROUND - 2)
    def tip(deg):
        r = rotsprite(sag, -deg, piv)
        ry = np.where(r[..., 3] > 0)[0]
        return shift(r, 0, GROUND - ry.max())
    for deg in (22, 52, 80):
        b = tip(deg)
        bx = np.where(b[..., 3] > 0)[1]
        add(b, (bx.min() + bx.max()) / 2 + 1, (bx.max() - bx.min()) / 2 + 1, 0.55)
    # 11: on the ground (no bounce)
    body = tip(90)
    bx = np.where(body[..., 3] > 0)[1]
    scx, srx = (bx.min() + bx.max()) / 2 + 1, (bx.max() - bx.min()) / 2 + 2
    add(body, scx, srx, 0.6)
    # 12-16: still; blood pool spreads under the torso (toward the head end, which is to the right)
    pcx = bx.min() + (bx.max() - bx.min()) * 0.62
    for r in (3.0, 4.5, 6.0, 7.2, 8.0):
        add(body, scx, srx, 0.6, pool(pcx, GROUND - 0.5, r))
    return frames
