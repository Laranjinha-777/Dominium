"""Human death v2, modelled on the wolf's death strip: 12 frames of 64x64, no flash/blood,
the blow knocks the body off its feet, it flies back turning while its soft shadow stays on
the ground (smaller = higher), lands on its back with a squash and a small bounce, then holds."""
import math
import numpy as np
from PIL import Image

F = 64
GROUND = 46                      # feet row (the wolf's frames rest at y 45-46)
SH = (21, 29, 40)


def over(dst, src):
    a = Image.fromarray(dst); a.alpha_composite(Image.fromarray(src)); return np.array(a)


def shift(img, dx, dy=0):
    out = np.zeros_like(img); h, w = img.shape[:2]
    out[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)] = img[max(0, -dy):h - max(0, dy), max(0, -dx):w - max(0, dx)]
    return out


def place(pose, cx_target=F / 2):
    ys, xs = np.where(pose[..., 3] > 0)
    foot = ys.max(); cx = (xs.min() + xs.max()) / 2
    out = np.zeros((F, F, 4), np.uint8)
    ox, oy = int(round(cx_target - cx)), GROUND - foot
    for y, x in zip(ys, xs):
        X, Y = x + ox, y + oy
        if 0 <= X < F and 0 <= Y < F: out[Y, X] = pose[y, x]
    return out


def rotsprite(img, deg, piv, s=8):
    h, w = img.shape[:2]
    big = np.kron(img, np.ones((s, s, 1), np.uint8))
    th = math.radians(deg); c, sn = math.cos(th), math.sin(th)
    ys, xs = np.mgrid[0:h * s, 0:w * s]
    cx, cy = piv[0] * s, piv[1] * s
    rx = c * (xs - cx) - sn * (ys - cy) + cx
    ry = sn * (xs - cx) + c * (ys - cy) + cy
    ix, iy = np.floor(rx).astype(int), np.floor(ry).astype(int)
    ok = (ix >= 0) & (ix < w * s) & (iy >= 0) & (iy < h * s)
    out = np.zeros_like(big); out[ok] = big[iy[ok], ix[ok]]
    small = np.zeros_like(img)
    blocks = out.reshape(h, s, w, s, 4).transpose(0, 2, 1, 3, 4).reshape(h, w, s * s, 4)
    for yy in range(h):
        for xx in range(w):
            b = blocks[yy, xx]; op = b[b[:, 3] > 0]
            if len(op) >= s * s // 2:
                v, n = np.unique(op, axis=0, return_counts=True); small[yy, xx] = v[n.argmax()]
    a = small[..., 3] > 0
    nb = sum(np.roll(np.roll(a, dy, 0), dx, 1) for dy in (-1, 0, 1) for dx in (-1, 0, 1)) - a
    small[a & (nb <= 1)] = 0
    return small


def lean(img, k):
    """Bend the upper body: rows above the hips move up to k px (k<0 = to the left)."""
    ys = np.where(img[..., 3] > 0)[0]
    top, foot = ys.min(), ys.max()
    hip = foot - int((foot - top) * 0.38)
    out = np.zeros_like(img); out[hip:] = img[hip:]
    for y in range(top, hip):
        t = (hip - y) / max(hip - top, 1)
        dx = int(round(k * t ** 1.2))
        out[y] = shift(img[y:y + 1], dx)[0]
    return out


def squash(img, rows=1):
    """Flatten by dropping `rows` rows near the middle (impact)."""
    ys = np.where(img[..., 3] > 0)[0]
    if len(ys) < 6: return img
    mid = (ys.min() + ys.max()) // 2
    out = img.copy()
    out[ys.min() + rows:mid + 1] = img[ys.min():mid + 1 - rows]
    out[ys.min():ys.min() + rows] = 0
    return out


def shadow(cx, rx, ry, a):
    ys, xs = np.mgrid[0:F, 0:F] + 0.5
    d = ((xs - cx) / rx) ** 2 + ((ys - (GROUND + 0.5)) / ry) ** 2
    sh = np.zeros((F, F, 4), np.uint8); sh[..., :3] = SH
    sh[..., 3] = np.round(np.clip(1 - d, 0, 1) ** 0.8 * a * 255).astype(np.uint8)
    return sh


def death(pose):
    base = place(pose)
    ys, xs = np.where(base[..., 3] > 0)
    height = GROUND - ys.min()
    cx0 = (xs.min() + xs.max()) / 2
    wid = (xs.max() - xs.min()) / 2
    # body lying on its back: whole figure turned 90 deg (head to the left), centred
    piv = (cx0, GROUND - height / 2)

    def turned(deg, lift, dx):
        r = rotsprite(base, -deg, piv)
        ry = np.where(r[..., 3] > 0)[0]
        r = shift(r, dx, GROUND - ry.max() - lift)
        return r

    lying_dx = 0
    frames = []

    def add(body, sh_cx, sh_rx, sh_a):
        frames.append(over(shadow(sh_cx, sh_rx, 3.0, sh_a), body))

    # 0-1: the blow lands - flinch, upper body thrown back
    add(lean(base, 1), cx0 + 1, wid + 2, 0.55)
    add(shift(lean(base, 3), 0, -1), cx0 + 1, wid + 2, 0.5)
    # 2-4: knocked off his feet, turning in the air; the shadow stays on the ground, smaller
    for deg, lift, dx, a in [(28, 4, 1, 0.42), (58, 5, 2, 0.38), (80, 3, 2, 0.45)]:
        b = turned(deg, lift, dx)
        bx = np.where(b[..., 3] > 0)[1]
        add(b, (bx.min() + bx.max()) / 2 + 1, (bx.max() - bx.min()) / 2 * 0.8, a)
    # 5: lands flat on his back - squash
    flat = turned(90, 0, 0)
    fx = np.where(flat[..., 3] > 0)[1]
    flat = shift(flat, int(round(F / 2 + 1 - (fx.min() + fx.max()) / 2)), 0)   # body centred on the spot
    fx = np.where(flat[..., 3] > 0)[1]
    scx, srx = (fx.min() + fx.max()) / 2 + 1, (fx.max() - fx.min()) / 2 + 2
    add(squash(flat, 1), scx, srx, 0.6)
    # 6: small bounce, 7: back down, 8-11: still (last frame = body on the ground)
    add(shift(flat, 0, -1), scx, srx, 0.55)
    for _ in range(5):
        add(flat, scx, srx, 0.6)
    return frames
