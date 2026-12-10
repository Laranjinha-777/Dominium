"""Human death v4 - the body falls FORWARD, along the direction the unit is facing, like a body
and not like a tree pivoting sideways:
   e  : topples forward to the right                      (in-plane turn, head ends to the right)
   se : topples forward toward the camera and right      (body ends lying on the SE diagonal)
   ne : topples forward away from the camera and right   (body ends lying on the NE diagonal)
   s  : falls face-down toward the camera                (body foreshortens, ends seen from the back, head nearest us)
   n  : falls face-down away from the camera             (body foreshortens upward, back visible)
sw/w/nw are mirrored by the game.
Sequence (12 fps): blow -> reel back -> knees give -> hangs on the knees -> falls forward
(accelerating) -> hits the ground (small dust, no bounce) -> still, blood spreads.
Nothing is drawn below the shadow line, so the game's foot anchor stays put."""
import math
import numpy as np
from PIL import Image
from human_death2 import rotsprite, shift, over, place, shadow, F, GROUND

BLOOD = [(52, 28, 39), (96, 30, 40), (117, 36, 56), (165, 48, 48)]
DUST = [(192, 148, 115), (173, 119, 87)]
LOW = GROUND + 2          # lowest row anything may use (the shadow's bottom)

FWD = {'e': (1, 0), 'se': (0.89, 0.45), 'ne': (0.89, -0.45), 's': (0.45, 0.89), 'n': (0.45, -0.89)}


def lean(img, k, drop_head=0):
    ys = np.where(img[..., 3] > 0)[0]
    top, foot = ys.min(), ys.max()
    hip = foot - int((foot - top) * 0.38)
    out = np.zeros_like(img); out[hip:] = img[hip:]
    for y in range(top, hip):
        t = (hip - y) / max(hip - top, 1)
        dx = int(round(k * t ** 1.3)); dy = int(round(drop_head * t ** 2))
        row = shift(img[y:y + 1], dx)[0]
        if 0 <= y + dy < img.shape[0]:
            m = row[..., 3] > 0
            out[y + dy][m] = row[m]
    return out


def buckle(img, drop):
    ys = np.where(img[..., 3] > 0)[0]
    top, foot = ys.min(), ys.max()
    knee = foot - int((foot - top) * 0.24)
    upper = img.copy(); upper[knee:] = 0
    lower = img.copy(); lower[:knee] = 0
    return over(lower, shift(upper, 0, drop))


def vscale(img, s, anchor='bottom'):
    """Nearest-row vertical scale (crisp). anchor = row kept in place."""
    ys = np.where(img[..., 3] > 0)[0]
    if len(ys) == 0: return img
    top, bot = ys.min(), ys.max()
    h = bot - top + 1
    nh = max(1, int(round(h * s)))
    out = np.zeros_like(img)
    for i in range(nh):
        src = top + min(h - 1, int(i / s))
        dst = (bot - nh + 1 + i) if anchor == 'bottom' else (top + i)
        if 0 <= dst < img.shape[0]:
            out[dst] = img[src]
    return out


def bottom_to(img, row):
    ys = np.where(img[..., 3] > 0)[0]
    return shift(img, 0, row - ys.max()) if len(ys) else img


def pool(cx, cy, r, aspect=0.42):
    out = np.zeros((F, F, 4), np.uint8)
    if r <= 0: return out
    ys, xs = np.mgrid[0:F, 0:F] + 0.5
    d = ((xs - cx) / r) ** 2 + ((ys - cy) / (r * aspect)) ** 2
    out[(d <= 1) & (d > 0.6)] = (*BLOOD[0], 255)
    out[d <= 0.6] = (*BLOOD[1], 255)
    sheen = (((xs - (cx - r * 0.3)) / (r * 0.3)) ** 2 + ((ys - (cy - r * aspect * 0.35)) / 0.8) ** 2) <= 1
    out[(d <= 0.6) & sheen] = (*BLOOD[2], 255)
    return out


def put(img, x, y, rgb, a=255):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < F and 0 <= y < min(F, LOW + 1):
        p = np.zeros_like(img); p[y, x] = (*rgb, a); img[:] = over(img, p)


# final orientation of the body on the ground: rotation (deg, clockwise) of the upright sprite,
# which view to use once he is down, and ground foreshortening
LIE = {'e': (90, 'e', 1.0), 'se': (110, 'se', 0.85), 'ne': (65, 'ne', 0.85),
       's': (150, 'n', 0.72),   # face-down toward us, slightly to the right: we see his back
       'n': (30, 'n', 0.72)}    # face-down away from us, slightly to the right


def lying_body(d, poses):
    ang, view, k = LIE[d]
    b = rotsprite(place(poses[view]), -ang, (F / 2, GROUND - 13))
    return vscale(b, k) if k < 1 else b


def death(d, poses):
    """poses: dict of idle frames for 'n','ne','e','se','s' of this unit; d: direction to build."""
    base = place(poses[d])
    ys, xs = np.where(base[..., 3] > 0)
    height = GROUND - ys.min()
    cx0 = (xs.min() + xs.max()) / 2
    wid = (xs.max() - xs.min()) / 2
    fx, fy = FWD[d]
    back = -1 if fx > 0 else (1 if fx < 0 else 0)        # horizontal recoil sign
    frames = []

    def add(body, sh=None, blood=None, dust=None):
        bx = np.where(body[..., 3] > 0)[1]
        if sh is None:
            sh = ((bx.min() + bx.max()) / 2 + 1, (bx.max() - bx.min()) / 2 + 2)
        f = shadow(sh[0], sh[1], 3.0, 0.6)
        if blood is not None: f = over(f, blood)
        f = over(f, bottom_to(body, min(GROUND, np.where(body[..., 3] > 0)[0].max())))
        if dust: dust(f)
        frames.append(f)

    drop_k = max(4, int(height * 0.2))
    # blow: torso snaps back, head jerks; then he reels a step back
    add(lean(base, 2 * back, 0) if back else vscale(base, 0.96))
    add(lean(base, 3 * back, 1) if back else shift(vscale(base, 0.93), 0, 0))
    add(shift(lean(base, 1 * back, 1), back) if back else shift(base, 0, -fy))
    # knees give way, the torso folds forward
    fwd_lean = int(round(2 * fx))
    add(shift(buckle(lean(base, fwd_lean, 2), 2), back))
    kneel = shift(buckle(lean(base, fwd_lean + int(round(fx)), 3), drop_k), back)
    add(kneel); add(kneel); add(kneel)               # hangs on his knees (readable beat)
    # falls forward, accelerating
    kys, kxs = np.where(kneel[..., 3] > 0)
    knee = ((kxs.min() + kxs.max()) / 2, GROUND - 3)
    for t in (0.18, 0.42, 0.72):
        ang, _, k = LIE[d]
        b = rotsprite(kneel, -ang * t, knee)
        if k < 1: b = vscale(b, 1 - (1 - k) * t)
        add(b)
    # hits the ground: body down, a little dust where the torso lands
    body = lying_body(d, poses)
    bys, bxs = np.where(body[..., 3] > 0)
    # keep the body over the spot: centre it on the unit, nudged forward
    body = shift(body, int(round(cx0 + fx * 4 - (bxs.min() + bxs.max()) / 2)), 0)
    body = bottom_to(body, GROUND if d != 's' else GROUND)
    bys, bxs = np.where(body[..., 3] > 0)
    head = (bxs.max() if fx > 0 else (bxs.min() if fx < 0 else (bxs.min() + bxs.max()) / 2),
            bys.max() if fy > 0 else (bys.min() if fy < 0 else (bys.min() + bys.max()) / 2))
    def dust_a(f):
        for k, (ox, oy) in enumerate([(-4, 0), (-2, -1), (3, 0), (5, -1), (0, 1)]):
            put(f, head[0] - fx * 4 + ox, min(LOW - 1, GROUND - 0 + oy), DUST[k % 2], 210)
    def dust_b(f):
        for k, (ox, oy) in enumerate([(-6, -1), (6, -1), (-3, -2), (4, -2)]):
            put(f, head[0] - fx * 4 + ox, GROUND + oy, DUST[k % 2], 120)
    add(vscale(body, 0.94), dust=dust_a)
    add(body, dust=dust_b)
    # still; blood spreads from under the chest (toward the head end)
    pcx = (bxs.min() + bxs.max()) / 2 + fx * (bxs.max() - bxs.min()) * 0.2
    pcy = min(LOW - 1.5, GROUND - 0.5 + fy * 1.5)
    for r in (2.5, 4.0, 5.5, 6.5, 7.5, 8.0, 8.0):
        add(body, blood=pool(pcx, min(pcy, LOW + 0.4 - r * 0.42), r))   # never below the shadow line
    return frames
