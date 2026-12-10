"""Oak (carvalho) being chopped: hit wobble, fall and the trunk on the ground.
The oak is drawn analytically in its own local frame (height above the cut, sideways offset) so
it can be rotated and squashed cleanly at any angle - no resampling of pixels.
  arvore_carvalho_golpe_1..3.png  8 frames 64x64  (base 36,55)  wobble + chips + leaves
  arvore_carvalho_queda.png       8 frames 96x96  (base 52,71)  the fall, landing with dust
  arvore_carvalho_tronco.png      8 frames 96x96  (base 52,71)  0-3 lying, 4-6 fading to dust, 7 stump
The fall strips are 96 wide because a fallen oak is longer than the 64 frame."""
import sys, os, math
import numpy as np
from PIL import Image
from oak import LEAF, BARK, OUT, SH, vnoise, blobs_for

CUT = 3                     # stump height (px)
TH = 18.0                   # trunk height of the adult oak
TW = 3.6                    # trunk half-width at the base
DUST = [(168, 181, 178), (192, 148, 115), (214, 206, 186)]
CHIP = [BARK[4], BARK[3], (242, 220, 159), BARK[2]]


def colour_at(lx, h, cosr, sinr):
    """Colour of the oak (above the cut) at local (lx sideways, h height above base) or None.
    cosr/sinr: rotation of the tree, used to keep the light coming from the screen's top-left."""
    # canopy
    blobs, R = blobs_for(1.0)
    best = None
    for bx, by, br in blobs:
        dx, dy = lx - bx, -(h - (TH - by))          # dy positive = down, in the tree's frame
        d = (dx * dx + dy * dy) / (br * br)
        if d <= 1 and (best is None or d < best[0]):
            best = (d, dx / br, dy / br)
    if best is not None:
        d, nx, ny = best
        sx, sy = cosr * nx + sinr * ny, -sinr * nx + cosr * ny     # normal in screen space
        lit = -0.62 * sx - 0.78 * sy + 0.25 * (1 - d)
        lit += (vnoise((lx + 36) * 0.45, (55 - h) * 0.45, 3) - 0.5) * 0.7
        i = 4 if lit > 0.75 else 3 if lit > 0.35 else 2 if lit > -0.05 else 1 if lit > -0.45 else 0
        return LEAF[i]
    # trunk
    if 0 <= h <= TH:
        half = TW * (1 - 0.45 * h / TH)
        hi = math.floor(half) if half >= 1 else 0
        if -hi - 0.5 <= lx <= hi + 0.5:
            u = (lx + half) / max(2 * half, 1)
            c = BARK[3] if u < 0.35 else (BARK[2] if u < 0.75 else BARK[1])
            if (int(round(lx)) * 3 - int(round(h))) % 7 == 0 and 0.2 < u < 0.8: c = BARK[1]
            if sinr > 0.3: c = BARK[3] if u > 0.6 else BARK[2] if u > 0.25 else BARK[1]   # lying: top lit
            return c
    # limbs
    for side in (-1, 1):
        for k in range(6):
            px, ph = side * (1 + k * 0.8), TH - 2 + k
            if abs(lx - px) < 0.6 and abs(h - ph) < 0.6:
                return BARK[2] if side < 0 else BARK[1]
    return None


def stump_pixels(AX, AY, fresh=True):
    """Stump + roots (stays in place)."""
    col = {}
    for j in range(CUT + 1):
        half = TW * (1 - 0.45 * j / TH); hi = math.floor(half)
        for x in range(AX - hi, AX + hi + 1):
            u = (x - (AX - half)) / (2 * half)
            col[(x, AY - j)] = BARK[3] if u < 0.35 else (BARK[2] if u < 0.75 else BARK[1])
    for side in (-1, 1):                                   # roots (as the standing oak)
        for k in range(5):
            col[(int(round(AX + side * (TW + k))), AY - (1 if k < 4 else 0))] = BARK[3] if side < 0 else BARK[1]
            col[(int(round(AX + side * (TW + k * 0.7))), AY)] = BARK[2]
    if fresh:                                              # pale cut face with rings
        half = TW * (1 - 0.45 * CUT / TH); hi = math.floor(half)
        for x in range(AX - hi, AX + hi + 1):
            col[(x, AY - CUT)] = (242, 220, 159) if abs(x - AX) < hi else (192, 148, 115)
        col[(AX, AY - CUT)] = (192, 148, 115)
    return col


def outline(img, col):
    keys = set(col)
    for (x, y), c in col.items():
        if 0 <= x < img.shape[1] and 0 <= y < img.shape[0]: img[y, x] = (*c, 255)
    for (x, y) in keys:
        for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            X, Y = x + ex, y + ey
            if (X, Y) not in keys and 0 <= X < img.shape[1] and 0 <= Y < img.shape[0]:
                img[Y, X] = (*OUT, 255)


def shadow(F, cx, cy, rx, ry, strength=0.45):
    ys, xs = np.mgrid[0:F, 0:F] + 0.5
    d = ((xs - cx) / rx) ** 2 + ((ys - cy) / ry) ** 2
    a = np.clip(1 - d, 0, 1) ** 0.8 * strength
    img = np.zeros((F, F, 4), np.uint8); img[..., :3] = SH; img[..., 3] = (a * 255).astype(np.uint8)
    return img


def tree_pixels(F, AX, AY, deg=0.0, squash=1.0, wob=None):
    """The oak above the cut rotated by deg (positive = falls to the left) about the hinge on the
    cut, the sideways axis squashed by `squash` (crown crushed against the ground).
    wob: (angle in degrees) small sway for hits - rotation about the base, stronger at the top."""
    th = math.radians(deg); c, s = math.cos(th), math.sin(th)
    hx, hy = AX - 1, AY - CUT                     # hinge
    col = {}
    for y in range(F):
        for x in range(F):
            X, Y = x + 0.5 - (hx + 0.5), y + 0.5 - (hy + 0.5)
            # inverse of: screen = R(-deg) * (lx, -h)   (falling left = counter-clockwise on screen)
            ux = c * X - s * Y
            uy = s * X + c * Y
            lx, h = ux, -uy
            if squash != 1.0:
                lx = (lx - 0) / squash
            lx += 1                                # back to the trunk axis (hinge is 1px left)
            h += CUT
            if wob:
                lx -= wob * max(0, h - 6) / 40.0   # crown leans more than the trunk
            if h < CUT: continue
            cc = colour_at(lx, h, c, s)
            if cc is not None: col[(x, y)] = cc
    return col


def frame(F, AX, AY, deg=0, squash=1.0, wob=None, tree=True, alpha=1.0, dust_mix=0.0, fresh=False):
    img = shadow(F, AX + 2, AY + 1, 15, 15 * 0.32)
    col = stump_pixels(AX, AY, fresh)
    tp = tree_pixels(F, AX, AY, deg, squash, wob) if tree else {}
    if tree and deg > 45:                          # long shadow of the lying tree
        sh = shadow(F, AX - 20, AY + 2, 24, 6, 0.4)
        img = np.maximum(img, sh)
    if alpha >= 1 and dust_mix == 0:
        col.update(tp); outline(img, col); return img
    outline(img, col)
    if tp:                                         # the fallen part fades/turns to dust
        layer = np.zeros_like(img); outline(layer, tp)
        m = layer[..., 3] > 0
        rgb = layer[..., :3].astype(float)
        if dust_mix:
            g = rgb.mean(-1, keepdims=True)
            rgb = rgb * (1 - dust_mix) + (np.array(DUST[2]) * 0.6 + g * 0.4) * dust_mix
        layer[..., :3] = rgb.clip(0, 255).astype(np.uint8)
        a = (alpha * 255)
        dst = img.astype(float); src = layer.astype(float)
        sa = (src[..., 3:] / 255) * alpha
        dst[..., :3] = np.where(m[..., None], src[..., :3] * sa + dst[..., :3] * (1 - sa), dst[..., :3])
        dst[..., 3:] = np.where(m[..., None], np.maximum(dst[..., 3:], sa * 255), dst[..., 3:])
        img = dst.astype(np.uint8)
    return img


def put(img, x, y, c, a=255):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < img.shape[1] and 0 <= y < img.shape[0]:
        if img[y, x, 3] == 255 and a < 255: return
        img[y, x] = (*c, a)


# ------------------------------------------------------------------ hits
def golpe(variant):
    F, AX, AY = 64, 36, 55
    WOB = [0, -2.2, 1.6, -1.0, 0.6, -0.3, 0.1, 0]
    side = [-1, 1, -1][variant]                     # chips fly away from the axe
    rng = np.random.default_rng(11 + variant * 7)
    chips = [dict(vx=side * rng.uniform(0.8, 2.0), vy=-rng.uniform(0.6, 1.8), c=CHIP[k % 4]) for k in range(5)]
    leaves = [dict(x=AX + rng.uniform(-14, 14), y=AY - 30 + rng.uniform(-4, 6), ph=rng.uniform(0, 6)) for _ in range(2 + variant)]
    out = []
    for t in range(8):
        img = frame(F, AX, AY, wob=WOB[t] * (-side))
        if t == 0:                                   # bite of the axe: a pale notch + spark of wood
            for dy in (0, 1): put(img, AX + side * 3, AY - CUT - dy, (242, 220, 159))
        for p in chips:
            x = AX + side * 3 + p['vx'] * (t + 1); y = min(AY + 1, AY - CUT - 1 + p['vy'] * (t + 1) + 0.45 * (t + 1) ** 2)
            if t < 6: put(img, x, y, p['c'], 255 if t < 4 else 170)
        for p in leaves:                              # leaves shaken loose, drifting down
            if t >= 1:
                x = p['x'] + math.sin(p['ph'] + t * 1.3) * 1.5; y = p['y'] + t * 1.6
                put(img, x, y, LEAF[3 if t % 2 else 4]); put(img, x + 1, y, LEAF[2])
        out.append(img)
    return out


# ------------------------------------------------------------------ fall + trunk
F2, AX2, AY2 = 96, 52, 71
ANG = [0, 3, 9, 19, 35, 57, 82, 90]
SQ = [1, 1, 1, 1, 0.96, 0.88, 0.8, 0.74]


def dust_cloud(img, t, seed=3, cx=AX2 - 24, cy=AY2 + 3, strength=1.0):
    """Soft puffs of dust rolling out from under the crown along the ground (t = 0 on impact)."""
    rng = np.random.default_rng(seed)
    puffs = [(cx + rng.uniform(-26, 16), cy + rng.uniform(2, 12), rng.uniform(1.6, 3.0), rng.choice([-1, 1])) for _ in range(13)]
    H, W = img.shape[:2]
    for k, (px, py, r0, d) in enumerate(puffs):
        r = r0 + t * 0.7
        x0 = px + d * t * 1.6; y0 = py - t * 0.7
        a0 = max(0.0, 0.85 - t * 0.17) * strength
        for y in range(int(y0 - r - 1), int(y0 + r + 2)):
            for x in range(int(x0 - r - 1), int(x0 + r * 1.4 + 2)):
                if not (0 <= x < W and 0 <= y < H): continue
                dd = ((x + 0.5 - x0) / (r * 1.4)) ** 2 + ((y + 0.5 - y0) / r) ** 2
                if dd > 1: continue
                c = DUST[2] if (y + 0.5 - y0) < -r * 0.3 else DUST[0] if dd > 0.6 else DUST[1] if k % 3 == 0 else DUST[2]
                al = a0 * (1 - dd * 0.5)
                if img[y, x, 3] == 255:                   # in front of the crown: blend, stays opaque
                    al *= 0.75
                    img[y, x, :3] = (img[y, x, :3] * (1 - al) + np.array(c) * al).astype(np.uint8)
                else:
                    img[y, x] = (*c, int(max(img[y, x, 3], al * 255)))


def queda():
    out = []
    rng = np.random.default_rng(5)
    leaves = [dict(x=AX2 + rng.uniform(-14, 10), y=AY2 - 34 + rng.uniform(0, 10), ph=rng.uniform(0, 6)) for _ in range(6)]
    for t in range(8):
        img = frame(F2, AX2, AY2, ANG[t], SQ[t], fresh=True)
        if t >= 2:
            for p in leaves:
                x = p['x'] - (t - 2) * 2.2 + math.sin(p['ph'] + t) * 1.2; y = min(AY2 + 2, p['y'] + (t - 2) * 3.5)
                put(img, x, y, LEAF[4 if t % 2 else 3]); put(img, x + 1, y, LEAF[2])
        if t == 7: dust_cloud(img, 0)
        out.append(img)
    return out


def tronco():
    out = []
    for t in range(8):
        if t < 4:
            img = frame(F2, AX2, AY2, 90, SQ[-1], fresh=True)
            if t < 2: dust_cloud(img, t + 1, strength=[1.0, 0.55][t])      # 2-3 clean: frame 2 is the resting log
        elif t < 7:
            a, dm = [(0.85, 0.35), (0.55, 0.75), (0.25, 1.0)][t - 4]
            img = frame(F2, AX2, AY2, 90, SQ[-1], alpha=a, dust_mix=dm, fresh=True)
        else:
            img = frame(F2, AX2, AY2, tree=False, fresh=True)
        out.append(img)
    return out


def strip(frames):
    F = frames[0].shape[0]
    s = Image.new('RGBA', (F * len(frames), F))
    for k, f in enumerate(frames): s.paste(Image.fromarray(f), (k * F, 0))
    return s


if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for v in range(3): strip(golpe(v)).save(f'{out}/arvore_carvalho_golpe_{v + 1}.png')
    strip(queda()).save(f'{out}/arvore_carvalho_queda.png')
    strip(tronco()).save(f'{out}/arvore_carvalho_tronco.png')
    print('ok')
