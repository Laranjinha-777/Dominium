"""Horse (cavalo) in the style of the deer/wolf: 41x41 frames, no black outline, light from the
top-left, edges in the darker tones, soft shadow under the feet. Built from a small skeleton
(barrel, rump, chest, neck, head, legs, tail, mane) so every pose is clean pixel art.
Facing right = 'se' (and 'ne' with the back lit); 'sw'/'nw' are mirrors.
Animations: parado (idle: breathing, ear flick, tail swish, grazing), andar (walk cycle)."""
import sys, os, math
import numpy as np
from PIL import Image

F = 41
GROUND = 32
SH = (21, 29, 40)
COATS = {
    #           deep            shade           body            light           high           mane            mane hi         hoof           nose
    'baio':     [(52, 28, 39), (77, 43, 50), (122, 72, 65), (173, 119, 87), (192, 148, 115), (36, 21, 39), (77, 43, 50), (21, 29, 40), (52, 28, 39)],
    'alazao':   [(96, 44, 44), (165, 48, 48), (190, 102, 50), (218, 134, 62), (232, 193, 112), (117, 36, 56), (165, 48, 48), (52, 28, 39), (96, 44, 44)],
    'tordilho': [(66, 76, 90), (122, 132, 140), (168, 181, 178), (214, 218, 210), (240, 240, 232), (82, 92, 104), (168, 181, 178), (52, 60, 72), (82, 92, 104)],
}
L = np.array([-0.62, -0.78])


def lerp(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def bez(p0, p1, p2, t):
    a = lerp(p0, p1, t); b = lerp(p1, p2, t); return lerp(a, b, t)


class Canvas:
    def __init__(self):
        self.z = np.full((F, F), -1e9)      # draw order (later = in front)
        self.tone = np.zeros((F, F), int)   # palette index
        self.on = np.zeros((F, F), bool)
        self.k = 0

    def put(self, x, y, tone, front=True):
        if 0 <= x < F and 0 <= y < F:
            self.on[y, x] = True; self.tone[y, x] = tone

    def shade(self, nx, ny, base=0.0, dark=0):
        lit = -(L[0] * nx + L[1] * ny) + base
        t = 4 if lit > 0.8 else 3 if lit > 0.3 else 2 if lit > -0.25 else 1 if lit > -0.7 else 0
        return max(0, t - dark)

    def ellipse(self, cx, cy, rx, ry, dark=0, base=0.0):
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                dx, dy = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
                d = dx * dx + dy * dy
                if d <= 1: self.put(x, y, self.shade(dx, dy, base + 0.2 * (1 - d), dark))

    def capsule(self, pts, r0, r1, dark=0, base=0.0, tone=None):
        """Thick stroke along a polyline, radius r0 -> r1; shaded by the stroke's normal."""
        segs = list(zip(pts[:-1], pts[1:]))
        tot = sum(math.dist(a, b) for a, b in segs) or 1
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; R = max(r0, r1) + 1
        for y in range(int(min(ys) - R), int(max(ys) + R + 1)):
            for x in range(int(min(xs) - R), int(max(xs) + R + 1)):
                px, py = x + 0.5, y + 0.5; best = None; acc = 0
                for a, b in segs:
                    vx, vy = b[0] - a[0], b[1] - a[1]; ln2 = vx * vx + vy * vy or 1
                    t = max(0, min(1, ((px - a[0]) * vx + (py - a[1]) * vy) / ln2))
                    cx, cy = a[0] + vx * t, a[1] + vy * t
                    d = math.hypot(px - cx, py - cy)
                    u = (acc + t * math.sqrt(ln2)) / tot
                    r = r0 + (r1 - r0) * u
                    if d <= r and (best is None or d / r < best[0]): best = (d / r, (px - cx) / max(r, 1e-3), (py - cy) / max(r, 1e-3))
                    acc += math.sqrt(ln2)
                if best:
                    self.put(x, y, tone if tone is not None else self.shade(best[1], best[2], base + 0.15 * (1 - best[0]), dark))


def leg(c, hip, knee, hoof, r_top, dark, coat_hoof=True):
    c.capsule([hip, knee, (hoof[0], hoof[1] - 1.0)], r_top, 0.75, dark=dark, base=-0.1)
    c.put(int(hoof[0] - 0.5), int(hoof[1] - 1), 7); c.put(int(hoof[0] + 0.5), int(hoof[1] - 1), 7)


def horse(pose):
    """pose: dict with head (0 = up, 1 = grazing), legs phases (fore/hind near/far as x offsets),
    tail swing, breathe, ear."""
    c = Canvas()
    b = pose.get('breathe', 0)
    g = pose.get('graze', 0.0)
    lp = pose.get('legs', (0, 0, 0, 0))   # near fore, far fore, near hind, far hind (stride offsets)
    lift = pose.get('lift', (0, 0, 0, 0))
    # far legs (darker, behind the body)
    leg(c, (20.5, 19.5), (20.8 + lp[1] * 0.5, 25.5 - lift[1]), (20.6 + lp[1], GROUND - lift[1]), 1.5, 1)
    leg(c, (11.0, 19.0), (12.6 + lp[3] * 0.3, 24.0 - lift[3]), (10.8 + lp[3], GROUND - lift[3]), 1.9, 1)
    # tail (behind the rump)
    sw = pose.get('tail', 0)
    c.capsule([(6.2, 15.2), (4.0 + sw * 0.3, 18.5), (3.4 + sw, 23.5), (3.8 + sw * 1.4, 27.0)], 1.5, 0.9, tone=5)
    c.capsule([(5.6, 16.0), (4.4 + sw * 0.4, 19.5)], 0.7, 0.6, tone=6)
    # body: rump, barrel, chest
    c.ellipse(9.2, 17.0, 4.3, 4.0 + b * 0.15, base=0.05)
    c.ellipse(15.0, 18.0 - b * 0.2, 8.0, 3.7 + b * 0.2)
    c.ellipse(20.6, 17.6, 3.6, 3.7, base=0.05)
    # near legs
    leg(c, (21.2, 20.0), (21.8 + lp[0] * 0.5, 25.8 - lift[0]), (21.6 + lp[0], GROUND - lift[0]), 1.6, 0)
    leg(c, (9.6, 19.5), (11.2 + lp[2] * 0.3, 24.5 - lift[2]), (9.4 + lp[2], GROUND - lift[2]), 2.1, 0)
    # neck + head: from raised (g=0) to grazing (g=1)
    base_n = (21.0, 15.5)
    poll = lerp((25.2, 8.8), (26.6, 23.5), g)
    mid = lerp((23.8, 11.5), (24.6, 19.5), g)
    hd = lerp((3.0, 3.9), (2.0, 5.2), g)                      # head vector (poll -> muzzle)
    muzzle = (poll[0] + hd[0], poll[1] + hd[1])
    c.capsule([base_n, mid, poll], 3.0, 1.9, base=0.05)
    c.capsule([poll, muzzle], 2.0, 1.55, base=0.1)
    # nose + eye
    c.put(int(muzzle[0] + 0.4), int(muzzle[1] + 0.2), 8)
    ex, ey = lerp(poll, muzzle, 0.3); c.put(int(ex), int(ey - 0.3), 0)
    # ears
    ear = pose.get('ear', 0)
    for k, (ox, oy) in enumerate([(-0.4, -1.2), (-0.8, -2.2)]):
        c.put(int(poll[0] + ox + ear * k * 0.6), int(poll[1] + oy), 2 if k else 3)
    c.put(int(poll[0] + 0.6), int(poll[1] - 1.2), 2)
    # mane along the top of the neck (+ forelock), jagged; follows the neck when it bends
    for k in range(10):
        t = k / 9
        p = bez(poll, mid, (base_n[0] - 0.8, base_n[1] - 1.5), t)
        q = bez(poll, mid, (base_n[0] - 0.8, base_n[1] - 1.5), min(1, t + 0.05))
        vx, vy = q[0] - p[0], q[1] - p[1]; ln = math.hypot(vx, vy) or 1
        nx, ny = vy / ln, -vx / ln                      # perpendicular...
        if ny > 0 or (abs(ny) < 0.2 and nx > 0): nx, ny = -nx, -ny   # ...on the upper/back side of the neck
        r = 2.4 - 0.6 * t
        x, y = p[0] + nx * r, p[1] + ny * r
        c.put(int(x), int(y), 5 if k % 3 else 6)
        c.put(int(x - nx * 0.9), int(y - ny * 0.9), 5)
        if k % 2 == 0: c.put(int(x + nx * 0.8), int(y + ny * 0.8), 5)
    c.put(int(poll[0] + 1.0), int(poll[1] - 0.2), 5)
    return c


def render(c, coat, back_lit=False, mirror=False):
    pal = COATS[coat]
    img = np.zeros((F, F, 4), np.uint8)
    # soft shadow (like the deer: lower right)
    ys, xs = np.mgrid[0:F, 0:F] + 0.5
    d = ((xs - 16.5) / 11.5) ** 2 + ((ys - (GROUND + 0.8)) / 2.6) ** 2
    a = np.clip(1 - d, 0, 1) ** 0.8 * 0.35
    img[..., :3] = SH; img[..., 3] = (a * 255).astype(np.uint8)
    for y in range(F):
        for x in range(F):
            if c.on[y, x]:
                t = int(c.tone[y, x])
                if back_lit and t <= 4: t = min(4, t + (1 if y < 18 else 0))
                img[y, x] = (*pal[t], 255)
    if mirror: img = img[:, ::-1].copy()
    return img


def anims():
    idle = []
    # 24 frames like the deer: stand and breathe, ear flick, tail swish, lower the head to graze, chew, lift
    for k in range(24):
        if k < 10: g = 0.0
        elif k < 14: g = (k - 9) / 4
        elif k < 20: g = 1.0
        else: g = 1 - (k - 19) / 4
        idle.append(dict(breathe=math.sin(k / 24 * 2 * math.pi * 2), graze=min(1, max(0, g)),
                         tail=math.sin(k / 24 * 2 * math.pi * 3) * 1.2 if 4 <= k < 12 else 0.0,
                         ear=1 if k in (2, 3, 15) else 0))
    walk = []
    for k in range(8):
        ph = k / 8 * 2 * math.pi
        s = lambda o: math.sin(ph + o) * 2.2
        up = lambda o: max(0, math.cos(ph + o)) * 1.6
        walk.append(dict(breathe=0, graze=0.05, tail=math.sin(ph) * 0.6,
                         legs=(s(0), s(math.pi), s(math.pi * 1.5), s(math.pi * 0.5)),
                         lift=(up(0), up(math.pi), up(math.pi * 1.5), up(math.pi * 0.5))))
    return {'parado': idle, 'andar': walk}


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    A = anims()
    for coat in COATS:
        for name, poses in A.items():
            cs = [horse(p) for p in poses]
            for d, (bl, mi) in {'se': (False, False), 'sw': (False, True), 'ne': (True, False), 'nw': (True, True)}.items():
                strip = Image.new('RGBA', (F * len(cs), F))
                for k, cc in enumerate(cs): strip.paste(Image.fromarray(render(cc, coat, bl, mi)), (k * F, 0))
                strip.save(f'{out}/unit_cavalo_{coat}_{name}_{d}.png')
    print('ok')
