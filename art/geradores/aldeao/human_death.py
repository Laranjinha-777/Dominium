"""Death animation for humanoid units, built from the unit's own idle pose (any size, foot = lowest row).
Output frames are 48x48 with the feet at the same spot as the walk strips.
Sequence: hit flash + knockback -> red flinch -> stagger -> knees buckle -> topples sideways
(eased rotation around the feet) -> hits the ground (squash + dust) -> small bounce -> still."""
import math
import numpy as np
from PIL import Image

F = 48
FOOT_Y = 40          # row of the feet inside the 48x48 frame
OUTL = (32, 32, 32)
FLASH = (255, 246, 228)
HURT = (165, 48, 48)
DUST1, DUST2 = (168, 181, 178), (129, 151, 150)
BLOOD, BLOOD2 = (165, 48, 48), (117, 36, 56)


def over(dst, src):
    a = Image.fromarray(dst); a.alpha_composite(Image.fromarray(src)); return np.array(a)


def shift(img, dx, dy=0):
    out = np.zeros_like(img); h, w = img.shape[:2]
    out[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)] = img[max(0, -dy):h - max(0, dy), max(0, -dx):w - max(0, dx)]
    return out


def place(pose):
    """Put a pose (any size) in a 48x48 frame, centred, feet on FOOT_Y."""
    h, w = pose.shape[:2]
    ys, xs = np.where(pose[..., 3] > 0)
    foot = ys.max(); cx = (xs.min() + xs.max()) / 2
    out = np.zeros((F, F, 4), np.uint8)
    ox, oy = int(round(F / 2 - cx)), FOOT_Y - foot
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


def buckle(img, drop):
    """Knees give way: everything above the knees sinks `drop` px; the lower legs stay and get covered."""
    ys, xs = np.where(img[..., 3] > 0)
    top, foot = ys.min(), ys.max()
    knee = foot - int((foot - top) * 0.22)
    upper = img.copy(); upper[knee:] = 0
    lower = img.copy(); lower[:knee] = 0
    # squash the lower legs into the remaining space (keep the boots)
    return over(lower, shift(upper, 0, drop))


def tint(img, col, k):
    out = img.copy(); m = out[..., 3] > 0
    out[m, :3] = (out[m, :3] * (1 - k) + np.array(col) * k).astype(np.uint8)
    return out


def flash(img):
    out = img.copy(); m = out[..., 3] > 0
    out[m, :3] = FLASH
    return out


def put(img, x, y, rgb, a=255):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < F and 0 <= y < F:
        p = np.zeros_like(img); p[y, x] = (*rgb, a); img[:] = over(img, p)


def death(pose, seed=1):
    """pose: idle frame (RGBA). Returns list of (frame, ms)."""
    base = place(pose)
    ys, xs = np.where(base[..., 3] > 0)
    height = FOOT_Y - ys.min()
    cxm = (xs.min() + xs.max()) / 2
    rng = np.random.default_rng(seed)
    hx, hy = cxm, FOOT_Y - height * 0.62           # where the blow lands (chest)
    drops = [(hx + rng.uniform(-1, 1), hy + rng.uniform(-1, 1), rng.uniform(0.6, 1.4), -rng.uniform(0.6, 1.6)) for _ in range(4)]

    def blood(f, age, dx=0):
        for k, (x, y, vx, vy) in enumerate(drops):
            px, py = x + vx * age + dx, y + vy * age + 0.5 * age * age
            if py < FOOT_Y and age < 6:
                put(f, px, py, BLOOD if k % 2 else BLOOD2, 255 if age < 4 else 140)

    frames = []
    # 1) hit: white flash, knocked back to the right; later he topples to the right as well
    f = flash(shift(base, 1)); frames.append((f, 60))
    f = tint(shift(base, 2), HURT, 0.45); blood(f, 1, 2); frames.append((f, 70))
    f = tint(shift(base, 1), HURT, 0.2); blood(f, 2, 1); frames.append((f, 90))
    # 2) stagger and knees buckle
    f = shift(base, 0); blood(f, 3); frames.append((f, 100))
    k1 = buckle(base, 2); blood(k1, 4); frames.append((k1, 110))
    kneel = buckle(base, max(3, int(height * 0.16)))
    frames.append((kneel, 140))
    # 3) topple sideways (to the left), rotating around the knees; slide so the body ends centred
    kys = np.where(kneel[..., 3] > 0)[0]
    piv = (cxm - 2, FOOT_Y - 1)
    lying = None
    for ang, ms in [(12, 90), (30, 70), (55, 60), (82, 55), (92, 70)]:
        r = rotsprite(kneel, -ang, piv)
        slide = -int(round(min(ang, 90) / 90 * height * 0.45))
        r = shift(r, slide, 0)
        # keep the body on the ground
        ry = np.where(r[..., 3] > 0)[0]
        if len(ry) and ry.max() > FOOT_Y: r = shift(r, 0, FOOT_Y - ry.max())
        frames.append((r, ms))
        lying = r
    # 4) impact: dust + small squash/bounce
    flat = rotsprite(kneel, -90, piv)
    flat = shift(flat, -int(round(height * 0.45)), 0)
    ry = np.where(flat[..., 3] > 0)[0]; flat = shift(flat, 0, FOOT_Y - ry.max())
    fx = np.where(flat[..., 3] > 0)[1]
    f = flat.copy()
    for x in (fx.min() - 1, fx.min() + 4, fx.max() - 3, fx.max() + 1):
        for ox, oy, c in [(0, 0, DUST1), (1, 0, DUST1), (0, -1, DUST1), (-1, 0, DUST2), (1, 1, DUST2)]:
            put(f, x + ox, FOOT_Y + oy, c, 200)
    frames[-1] = (f, 80)
    f = shift(flat, 0, -1)
    for x in (fx.min() - 3, fx.max() + 3):
        for ox, oy, c in [(0, -1, DUST1), (1, -1, DUST2), (-1, 0, DUST2)]:
            put(f, x + ox, FOOT_Y + oy, c, 130)
    frames.append((f, 80))
    frames.append((flat, 120))
    frames.append((flat, 900))      # last frame = body on the ground
    return frames
