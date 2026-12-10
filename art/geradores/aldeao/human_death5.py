"""Human death v5 - smooth and clean.
 * Kneeling changes ONLY the legs: the shins fold back onto the ground, the rest of the body
   drops intact (no squashing of torso or head).
 * One continuous fall: the same kneeling body tips forward (toward where he faces) until it
   lies on the ground - no pose swap, no foreshortening squash.
 * Cleaner rotation: Scale2x x3 (EPX) before rotating + nearest-centre sampling, then the dark
   outline is closed again around the silhouette.
 * More in-betweens with easing; 12 fps in game."""
import math
import numpy as np
from PIL import Image
from human_death2 import shift, over, place, shadow, F, GROUND

OUTL = (32, 32, 32)
BLOOD = [(52, 28, 39), (96, 30, 40), (117, 36, 56)]
DUST = [(192, 148, 115), (173, 119, 87)]
LOW = GROUND + 2
FWD = {'e': (1, 0), 'se': (0.89, 0.45), 'ne': (0.89, -0.45), 's': (0.45, 0.89), 'n': (0.45, -0.89)}
FALL_DEG = {'e': 90, 'se': 108, 'ne': 68, 's': 122, 'n': 54}


# ------------------------------------------------------------------ clean rotation
def scale2x(img):
    h, w = img.shape[:2]
    P = np.pad(img, ((1, 1), (1, 1), (0, 0)), mode='edge')
    E = P[1:-1, 1:-1]; B = P[:-2, 1:-1]; D = P[1:-1, :-2]; Fp = P[1:-1, 2:]; H_ = P[2:, 1:-1]
    eq = lambda a, b: np.all(a == b, axis=-1)
    c1 = eq(D, B) & ~eq(B, Fp) & ~eq(D, H_)
    c2 = eq(B, Fp) & ~eq(B, D) & ~eq(Fp, H_)
    c3 = eq(D, H_) & ~eq(D, B) & ~eq(H_, Fp)
    c4 = eq(H_, Fp) & ~eq(D, H_) & ~eq(B, Fp)
    out = np.zeros((h * 2, w * 2, 4), img.dtype)
    out[0::2, 0::2] = np.where(c1[..., None], D, E)
    out[0::2, 1::2] = np.where(c2[..., None], Fp, E)
    out[1::2, 0::2] = np.where(c3[..., None], D, E)
    out[1::2, 1::2] = np.where(c4[..., None], Fp, E)
    return out


def close_outline(img):
    """Any empty pixel touching a coloured (non-outline) pixel becomes outline; drop lone pixels."""
    a = img[..., 3] > 0
    col = a & ~np.all(img[..., :3] == OUTL, axis=-1)
    P = np.pad(col, 1)
    touch = P[:-2, 1:-1] | P[2:, 1:-1] | P[1:-1, :-2] | P[1:-1, 2:]
    out = img.copy()
    out[~a & touch] = (*OUTL, 255)
    a = out[..., 3] > 0
    P = np.pad(a, 1)
    nb = sum(P[1 + dy:P.shape[0] - 1 + dy, 1 + dx:P.shape[1] - 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1)) - a
    out[a & (nb <= 1)] = 0
    return out


def rotsprite(img, deg, piv):
    if abs(deg) < 0.5:
        return img
    big = scale2x(scale2x(scale2x(img)))          # 8x, edges smoothed
    s = 8
    h, w = img.shape[:2]
    th = math.radians(deg); c, sn = math.cos(th), math.sin(th)
    ys, xs = np.mgrid[0:h, 0:w] + 0.5               # sample the centre of each output pixel
    cx, cy = piv
    rx = c * (xs - cx) - sn * (ys - cy) + cx
    ry = sn * (xs - cx) + c * (ys - cy) + cy
    ix, iy = np.floor(rx * s).astype(int), np.floor(ry * s).astype(int)
    ok = (ix >= 0) & (ix < w * s) & (iy >= 0) & (iy < h * s)
    out = np.zeros_like(img)
    out[ok] = big[iy[ok], ix[ok]]
    return close_outline(out)


# ------------------------------------------------------------------ poses
def rows_of(img):
    ys = np.where(img[..., 3] > 0)[0]
    return ys.min(), ys.max()


def lean(img, k):
    """Upper body sways sideways by up to k px (shear above the hips, no squash)."""
    if k == 0: return img
    top, foot = rows_of(img)
    hip = foot - int((foot - top) * 0.38)
    out = np.zeros_like(img); out[hip:] = img[hip:]
    for y in range(top, hip):
        t = (hip - y) / max(hip - top, 1)
        out[y] = shift(img[y:y + 1], int(round(k * t ** 1.3)))[0]
    return out


def kneel(img, k, back):
    """k=0 standing .. 1 on the knees. Only the shins change: they fold back onto the ground;
    everything above the knees drops intact."""
    if k <= 0: return img
    top, foot = rows_of(img)
    knee = foot - int(round((foot - top) * 0.25))
    shin_h = foot - knee + 1
    new_h = max(2, int(round(shin_h * (1 - 0.8 * k))))          # shins end ~2px tall (lying on the ground)
    drop = shin_h - new_h
    out = np.zeros_like(img)
    # shins: resampled into new_h rows sitting on the ground, slid back as they fold
    sb = int(round(back * 2 * k))
    for i in range(new_h):
        src = knee + min(shin_h - 1, int(i * shin_h / new_h))
        dst = foot - new_h + 1 + i
        out[dst] = shift(img[src:src + 1], sb)[0]
    # upper body (hips, torso, head, arms): moved down, untouched
    upper = img.copy(); upper[knee:] = 0
    return over(out, shift(upper, 0, drop))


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
    if 0 <= x < F and 0 <= y <= LOW:
        p = np.zeros_like(img); p[y, x] = (*rgb, a); img[:] = over(img, p)


def ease_in(t):
    return t * t * (1.6 - 0.6 * t)       # starts slow, accelerates into the ground


def death(d, pose):
    base = place(pose)
    top, foot = rows_of(base)
    xs = np.where(base[..., 3] > 0)[1]
    cx0 = (xs.min() + xs.max()) / 2
    fx, fy = FWD[d]
    back = -1 if fx > 0 else 1
    frames = []

    def add(body, blood=None, dust=None, sh_a=0.6):
        ys_, xs_ = np.where(body[..., 3] > 0)
        if ys_.max() > GROUND:                    # nothing below the feet line
            body = shift(body, 0, GROUND - ys_.max()); ys_, xs_ = np.where(body[..., 3] > 0)
        f = shadow((xs_.min() + xs_.max()) / 2 + 1, (xs_.max() - xs_.min()) / 2 + 2, 3.0, sh_a)
        if blood is not None: f = over(f, blood)
        f = over(f, body)
        if dust: dust(f)
        frames.append(f)
        return body

    # 1) the blow: upper body snaps back, then reels (back step)
    for k, dx in [(-1, 0), (-2, 0), (-3, back), (-2, back)]:
        add(shift(lean(base, k * (1 if fx > 0 else -1) if fx != 0 else k), dx))
    # 2) legs give way: only the shins fold; torso starts to tip forward
    for k, ln in [(0.2, -1), (0.45, 0), (0.7, 1), (0.9, 1), (1.0, 2)]:
        add(shift(kneel(lean(base, ln if fx >= 0 else -ln), k, back), back))
    kn = shift(kneel(lean(base, 2 if fx >= 0 else -2), 1.0, back), back)
    add(kn); add(kn)                                           # hangs on his knees
    slump = shift(kneel(lean(base, 3 if fx >= 0 else -3), 1.0, back), back)
    add(slump)
    # 3) one continuous fall forward around the knees, accelerating
    kys, kxs = np.where(slump[..., 3] > 0)
    piv = ((kxs.min() + kxs.max()) / 2 + fx * 1.0, GROUND - 1.5)
    deg = FALL_DEG[d]
    last = None
    sgn = 1 if fx >= 0 else -1
    for t in (0.08, 0.2, 0.36, 0.55, 0.75, 0.92, 1.0):
        e = ease_in(t)
        # as the torso goes down the legs straighten out behind him (lying flat at the end)
        unfold = min(1.0, max(0.0, (t - 0.3) / 0.7))
        pose_t = shift(kneel(lean(base, int(round(3 * sgn * (1 - e)))), 1.0 - unfold, back), back)
        last = add(rotsprite(pose_t, -deg * e, piv))
    body = last
    # where the chest ends up: follow a point on the chest through the final rotation (+ the
    # same lift that keeps the body above the feet line), so the blood comes from under it
    r_final = rotsprite(pose_t, -deg, piv)
    lift = min(0, GROUND - np.where(r_final[..., 3] > 0)[0].max())
    ptop, pfoot = rows_of(pose_t)
    hip = pfoot - int((pfoot - ptop) * 0.40)
    pxs = np.where(pose_t[..., 3] > 0)[1]
    chx, chy = (pxs.min() + pxs.max()) / 2, ptop + (hip - ptop) * 0.55
    th = math.radians(-deg); c, sn = math.cos(th), math.sin(th)
    vx, vy = chx - piv[0], chy - piv[1]
    chest = (c * vx + sn * vy + piv[0], -sn * vx + c * vy + piv[1] + lift)
    # 4) impact: a puff of dust where the chest lands (no bounce)
    bys, bxs = np.where(body[..., 3] > 0)
    hx = chest[0] + fx * 5
    def dust_a(f):
        for i, (ox, oy) in enumerate([(-3, 0), (-1, -1), (2, 0), (4, -1), (0, 1)]):
            put(f, hx - fx * 5 + ox, GROUND + oy, DUST[i % 2], 200)
    def dust_b(f):
        for i, (ox, oy) in enumerate([(-5, -1), (6, -1), (-2, -2), (3, -2)]):
            put(f, hx - fx * 5 + ox, GROUND + oy, DUST[i % 2], 110)
    frames[-1] = frames[-1]
    add(body, dust=dust_a)
    add(body, dust=dust_b)
    # 5) still; blood spreads from under the chest
    # pool centred just in front of / below the chest so it seeps out from under the body
    pcx, pcy = chest[0] + fx * 2.0, chest[1] + 2.5
    for r in (3.0, 4.5, 6.0, 7.2, 8.2, 9.0, 9.6, 10.0, 10.2):
        add(body, blood=pool(pcx, min(pcy, LOW + 0.4 - r * 0.46), r, aspect=0.46))
    return frames
