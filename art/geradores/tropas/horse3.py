"""Horse v3 for the mounted troops: sturdy, readable at 1x, outlined like the characters.
Built from shaded volumes (barrel, chest, rump, arched neck, long head with jaw, jointed legs),
light from the top-left, 1px dark outline. Facing right; mirrored for the left directions.
Coat 'baio' (bay): brown body, black mane/tail and black lower legs."""
import math
import numpy as np

OUTL = (32, 32, 32)
COAT = {
    #           deep           shade          mid            light          high
    'baio': [(52, 28, 39), (90, 52, 39), (136, 75, 43), (178, 116, 57), (209, 159, 91)],
}
MANE = [(21, 21, 30), (36, 21, 39), (66, 50, 60), (66, 50, 60), (90, 72, 80)]
LEG_DARK = [(21, 21, 30), (21, 21, 30), (36, 21, 39), (58, 54, 54), (75, 74, 74)]
HOOF = (58, 54, 54)
L = (-0.62, -0.78)
HEAD = 1.4          # escala da cabeça (comprimento e grossura); o pescoço engrossa junto no alto


def lerp(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def bez(p0, p1, p2, t):
    return lerp(lerp(p0, p1, t), lerp(p1, p2, t), t)


class Layer:
    """Per-pixel: (draw order, colour key). Later shapes cover earlier ones."""
    def __init__(self, W, H):
        self.W, self.H = W, H
        self.c = {}

    def put(self, x, y, col):
        if 0 <= x < self.W and 0 <= y < self.H: self.c[(x, y)] = col


def tone(nx, ny, base=0.0):
    lit = (L[0] * nx + L[1] * ny) + base
    return 4 if lit > 0.85 else 3 if lit > 0.35 else 2 if lit > -0.2 else 1 if lit > -0.7 else 0


def ellipse(lay, pal, cx, cy, rx, ry, base=0.0, dark=0):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx, dy = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            d = dx * dx + dy * dy
            if d <= 1:
                lay.put(x, y, pal[max(0, tone(dx, dy, base + 0.25 * (1 - d)) - dark)])


def capsule(lay, pal, pts, r0, r1, base=0.0, dark=0, solid=None):
    segs = list(zip(pts[:-1], pts[1:]))
    lens = [math.dist(a, b) for a, b in segs]; tot = sum(lens) or 1
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; R = max(r0, r1) + 1
    for y in range(int(min(ys) - R), int(max(ys) + R + 1)):
        for x in range(int(min(xs) - R), int(max(xs) + R + 1)):
            px, py = x + 0.5, y + 0.5; best = None; acc = 0
            for (a, b), ln in zip(segs, lens):
                vx, vy = b[0] - a[0], b[1] - a[1]; l2 = vx * vx + vy * vy or 1
                t = max(0, min(1, ((px - a[0]) * vx + (py - a[1]) * vy) / l2))
                cx, cy = a[0] + vx * t, a[1] + vy * t
                r = r0 + (r1 - r0) * ((acc + t * ln) / tot)
                d = math.hypot(px - cx, py - cy)
                if d <= r and (best is None or d / r < best[0]):
                    best = (d / r, (px - cx) / max(r, 1e-3), (py - cy) / max(r, 1e-3))
                acc += ln
            if best:
                lay.put(x, y, solid if solid is not None else pal[max(0, tone(best[1], best[2], base + 0.2 * (1 - best[0])) - dark)])


def leg(lay, pal, joints, r, dark, sock=True):
    """Upper leg in the coat, lower leg (below the knee/hock) black like a bay's, hoof at the end."""
    up, knee, fet, hoof = joints
    capsule(lay, pal, [up, knee], r[0], r[1], dark=dark)
    mid = lerp(knee, fet, 0.45)
    capsule(lay, pal, [knee, mid], r[1], r[2], dark=dark)
    lowpal = LEG_DARK if sock else pal
    capsule(lay, lowpal, [mid, fet], r[2], r[2], dark=0)
    capsule(lay, lowpal, [fet, (hoof[0], hoof[1] - 0.6)], r[2], r[2] * 0.9, dark=0)
    hx, hy = hoof
    for dx in (-1, 0, 1):
        lay.put(int(math.floor(hx + dx * 0.9)), int(math.floor(hy - 0.5)), HOOF)


def horse(pose, coat='baio', W=48, H=43, G=40, X0=21):         # 1 linha a mais em cima: a orelha da cabeça maior não encosta na borda
    """pose: breathe, head (0 up .. 1 low), tail (swing), ear, legs: 4 phases (near fore, far fore,
    near hind, far hind) as (dx, lift)."""
    pal = COAT[coat]
    lay = Layer(W, H)
    P = lambda x, y: (X0 + x, G + y - (3.0 if y < -10.5 else 0.0) - (3.0 * (y + 10.5) / -10.5 + 0.0 if False else 0))
    Q = lambda x, y: (X0 + x, G + y)
    b = pose.get('breathe', 0.0)
    lg = pose.get('legs', [(0, 0)] * 4)
    # --- far legs (behind, darker)
    def fore(dx, lift, dark):
        return [Q(8.0, -15.5), Q(8.5 + dx * 0.4, -7.5 - lift), Q(9.0 + dx * 0.8, -2.4 - lift * 0.8), Q(9.2 + dx, -lift * 0.5)]
    def hind(dx, lift, dark):
        return [Q(-8.0, -16.5), Q(-6.4 + dx * 0.3, -11.0 - lift * 0.5), Q(-8.8 + dx * 0.8, -3.0 - lift), Q(-8.6 + dx, -lift * 0.6)]
    j = fore(*lg[1], 1); j = [(x - 2.2, y) for x, y in j]; leg(lay, pal, j, (1.9, 1.1, 0.8), 1)
    j = hind(*lg[3], 1); j = [(x + 2.2, y) for x, y in j]; leg(lay, pal, j, (2.6, 1.2, 0.8), 1)
    # --- tail (behind the rump)
    sw = pose.get('tail', 0.0)
    tail = [P(-12.2, -19.0), P(-14.5 + sw * 0.3, -16.0), P(-15.3 + sw, -11.0), P(-14.6 + sw * 1.5, -6.5)]
    capsule(lay, MANE, tail, 1.7, 1.0, base=0.1)
    capsule(lay, MANE, [P(-12.6, -18.6), P(-15.0 + sw * 0.6, -14.0), P(-16.0 + sw * 1.2, -9.5)], 0.8, 0.6, solid=MANE[2])
    # --- body
    ellipse(lay, pal, *P(-7.6, -17.2 - b * 0.1), 5.6, 5.4, base=0.05)          # rump
    ellipse(lay, pal, *P(0.0, -16.0 - b * 0.2), 9.4, 4.9 + b * 0.15)           # barrel
    ellipse(lay, pal, *P(7.6, -16.2), 4.8, 5.2, base=0.05)                      # chest / shoulder
    # --- near legs
    leg(lay, pal, fore(*lg[0], 0), (2.0, 1.15, 0.85), 0)
    leg(lay, pal, hind(*lg[2], 0), (2.8, 1.25, 0.85), 0)
    # --- neck (arched) and head
    hd = pose.get('head', 0.0)
    base_n = P(8.4, -19.0)
    poll = lerp(P(14.4, -29.5), P(17.0, -22.0), hd)
    ctrl = lerp(P(12.6, -28.0), P(15.5, -24.0), hd)
    neck = [bez(base_n, ctrl, poll, t / 6) for t in range(7)]
    S = HEAD; NT = 2.6 + 0.9 * (S - 1)                                          # pescoço no alto (garganta)
    capsule(lay, pal, neck, 4.4, NT, base=0.08)
    hv = lerp((4.6, 5.0), (3.0, 6.0), hd)                                        # poll -> muzzle
    hv = (hv[0] * S, hv[1] * S)
    muzzle = (poll[0] + hv[0], poll[1] + hv[1])
    ellipse(lay, pal, poll[0] + hv[0] * 0.25, poll[1] + hv[1] * 0.35 + 0.4, 2.6 * S, 2.5 * S, base=0.1)   # jaw
    capsule(lay, pal, [poll, muzzle], 2.3 * S, 1.6 * S, base=0.12)
    # nostril, mouth, eye
    lay.put(int(muzzle[0] + 0.3), int(muzzle[1] - 0.3), pal[0])
    lay.put(int(muzzle[0] - 0.6), int(muzzle[1] + 0.9), pal[1])
    ex, ey = lerp(poll, muzzle, 0.28)
    lay.put(int(ex + 0.3), int(ey - 0.6), MANE[0])
    # ears
    ear = pose.get('ear', 0)
    eo = 2.3 * (S - 1)                                                         # a orelha sai do alto da cabeça maior
    ears = [(-0.6, -2.0), (-0.9, -3.0)] + ([(-1.1, -4.0)] if S > 1.15 else [])
    for k, (ox, oy) in enumerate(ears):
        lay.put(int(poll[0] + ox + ear * 0.6 * min(k, 1)), int(poll[1] + oy - eo), pal[2] if k == 0 else pal[1])
    lay.put(int(poll[0] + 0.5), int(poll[1] - 2.0 - eo), pal[1])
    if S > 1.15: lay.put(int(poll[0] + 0.5), int(poll[1] - 1.0 - eo), pal[2])
    # mane: a solid dark band riding the top of the arched neck, ragged on top, + forelock
    crest = []
    for k in range(11):
        t = k / 10
        p = bez(poll, ctrl, base_n, t); q = bez(poll, ctrl, base_n, min(1, t + 0.05))
        vx, vy = q[0] - p[0], q[1] - p[1]; n = math.hypot(vx, vy) or 1
        nx, ny = vy / n, -vx / n
        if ny > 0: nx, ny = -nx, -ny
        r = NT + (4.4 - NT) * t                         # neck radius at this point
        crest.append((p[0] + nx * (r - 0.6), p[1] + ny * (r - 0.6)))
    capsule(lay, MANE, crest, 1.1, 1.3, solid=MANE[1])
    for k, (x, y) in enumerate(crest[1:-1]):
        if k % 2 == 0: lay.put(int(math.floor(x - 0.6)), int(math.floor(y - 1.2)), MANE[1])
        else: lay.put(int(math.floor(x)), int(math.floor(y)), MANE[2])
    lay.put(int(poll[0] + 1.0), int(poll[1] - 0.3), MANE[1]); lay.put(int(poll[0] + 1.5), int(poll[1] + 0.6), MANE[1])
    return lay


def render(lay, mirror=False, shadow=True):
    W, H = lay.W, lay.H
    img = np.zeros((H, W, 4), np.uint8)
    keys = set(lay.c)
    if shadow:
        ys, xs = np.mgrid[0:H, 0:W] + 0.5
        cx = np.mean([x for x, _ in keys]); gy = max(y for _, y in keys) + 0.5
        d = ((xs - cx - 1) / 14.0) ** 2 + ((ys - gy) / 2.6) ** 2
        a = np.clip(1 - d, 0, 1) ** 0.8 * 0.35
        img[..., :3] = (21, 29, 40); img[..., 3] = (a * 255).astype(np.uint8)
    for (x, y), c in lay.c.items(): img[y, x] = (*c, 255)
    for (x, y) in keys:
        for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            X, Y = x + ex, y + ey
            if (X, Y) not in keys and 0 <= X < W and 0 <= Y < H: img[Y, X] = (*OUTL, 255)
    if mirror: img = img[:, ::-1].copy()
    return img


def idle_poses(n=10):
    return [dict(breathe=math.sin(k / n * 2 * math.pi), tail=math.sin(k / n * 2 * math.pi * 2) * 0.9 if k >= 4 else 0.0,
                 ear=1 if k in (2, 3) else 0, head=0.05 + 0.05 * math.sin(k / n * 2 * math.pi)) for k in range(n)]


def walk_poses(n=8):
    out = []
    for k in range(n):
        ph = k / n * 2 * math.pi
        def L_(o):
            return (math.sin(ph + o) * 2.4, max(0.0, math.cos(ph + o)) * 2.2)
        out.append(dict(breathe=0, tail=math.sin(ph) * 0.7, head=0.1 + 0.08 * math.sin(ph * 2),
                        legs=[L_(0), L_(math.pi), L_(math.pi * 1.5), L_(math.pi * 0.5)]))
    return out


if __name__ == '__main__':
    import sys
    from PIL import Image
    fr = [render(horse(p)) for p in idle_poses()[:4] + walk_poses()]
    bg = Image.new('RGBA', (48 * len(fr), 42), (236, 232, 220, 255))
    for k, f in enumerate(fr): bg.alpha_composite(Image.fromarray(f), (k * 48, 0))
    bg.resize((bg.width * 5, bg.height * 5), Image.NEAREST).save(sys.argv[1])
