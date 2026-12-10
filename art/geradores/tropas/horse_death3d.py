"""Cavalo B morrendo nas direções que não são de perfil.

As poses são as MESMAS da morte de perfil aprovada (horse_death_keys: se assusta, ajoelha, a
traseira cai, deita de peito com a cabeça no chão), levadas para o modelo 3D do horse3d:
  - df/dh: quanto a frente/traseira do corpo desce (o corpo inclina);
  - pernas: os pontos do perfil viram juntas 3D (lado de perto z+, de longe z-);
  - poll/ctrl/hv: cabeça solta (deitada no chão), orelhas para trás, olho fechado.
O desenho é o do horse25d (mesmas peças sombreadas do perfil), com o corpo um pouco mais largo
de frente/de costas, como no cavalo montado à mão (horse_fb)."""
import math
import numpy as np
import horse3 as H3
import horse3d as H3D
import horse25d as H25
from horse3d import bez3

S = H3.HEAD
W_LEG = 2.5


def _drop(spec):
    df, dh = spec.get('df', 0.0), spec.get('dh', 0.0)
    return lambda x: dh + (df - dh) * min(1.0, max(0.0, (x + 8) / 16))


class DeathHorse:
    def __init__(self, spec):
        drop = _drop(spec)
        self.spec = spec
        hd = spec.get('head', 0.0)
        self.body = [((-7.6, 20.2 - drop(-7.6), 0.0), (5.6, 5.4, 5.5)),
                     ((0.0, 19.0 - drop(0.0), 0.0), (9.4, 4.9, 6.0)),
                     ((7.6, 19.2 - drop(7.6), 0.0), (4.8, 5.2, 5.4))]
        legs = spec.get('legs') or {}
        std_f = [(8.0, 15.5), (8.5, 7.5), (9.0, 2.4), (9.2, 0.0)]
        std_h = [(-8.0, 16.5), (-6.4, 11.0), (-8.8, 3.0), (-8.6, 0.0)]

        def L(name, std, z, sx):
            j = legs.get(name)
            if j is None:
                pts = [list(p) for p in std]; pts[0][1] -= drop(pts[0][0])
            else:
                pts = [(x, -y) for x, y in j]
            return [(x + sx, y, z) for x, y in pts]
        self.legs = [(L('fore_near', std_f, W_LEG, 0.0), (2.0, 1.15, 0.85), 0),
                     (L('fore_far', std_f, -W_LEG, -1.2), (1.9, 1.1, 0.8), 1),
                     (L('hind_near', std_h, W_LEG, 0.0), (2.8, 1.25, 0.85), 0),
                     (L('hind_far', std_h, -W_LEG, 1.2), (2.6, 1.2, 0.8), 1)]
        base_n = np.array([8.4, 22.0 - drop(8.4), 0.0])
        self.free = 'poll' in spec
        if self.free:
            poll = np.array([spec['poll'][0], -spec['poll'][1], 0.0])
            ctrl = np.array([spec['ctrl'][0], -spec['ctrl'][1], 0.0])
        else:
            a, b = (14.4, 32.5 - drop(14.4)), (17.0, 25.0 - drop(17.0))
            poll = np.array(H3.lerp(a, b, hd) + (0.0,))
            a, b = (12.6, 31.0 - drop(12.6)), (15.5, 27.0 - drop(15.5))
            ctrl = np.array(H3.lerp(a, b, hd) + (0.0,))
        self.neck = [bez3(base_n, ctrl, poll, t / 6) for t in range(7)]
        self.NT = 2.6 + 0.9 * (S - 1)
        hv = spec.get('hv') or H3.lerp((4.6, 5.0), (3.0, 6.0), min(1.0, max(0.0, hd)))
        hv = np.array([hv[0] * S, -hv[1] * S, 0.0])
        self.poll, self.muzzle = poll, poll + hv
        self.hv = hv
        self.jaw = (poll + hv * np.array([0.25, 0.35, 0]) + np.array([0, -0.4, 0]), (2.6 * S, 2.5 * S, 1.75 * S))
        crest = []
        for k in range(11):
            t = k / 10
            p = bez3(poll[:2], ctrl[:2], base_n[:2], t); q = bez3(poll[:2], ctrl[:2], base_n[:2], min(1, t + 0.05))
            v = q - p; n = np.hypot(*v) or 1; nx, ny = -v[1] / n, v[0] / n
            if ny < 0: nx, ny = -nx, -ny
            r = self.NT + (4.4 - self.NT) * t
            crest.append((p[0] + nx * (r - 1.1), p[1] + ny * (r - 1.1), 0.0))
        self.crest = crest
        sw = spec.get('tail', 0.0)
        tl = spec.get('tail_pts') or [(-12.2, -19.0), (-14.5 + sw * 0.3, -16.0), (-15.3 + sw, -11.0), (-14.6 + sw * 1.5, -6.5)]
        self.tail = [(x, -y + (3.0 if y < -10.5 else 0.0) - drop(x), 0.0) for x, y in tl]

    def seat(self, x=-3.0, h=24.5):
        """Altura da sela (ponto x do lombo) com o corpo inclinado."""
        return (x, h - _drop(self.spec)(x), 0.0)


ANG = {'e': 0.0, 'se': -35.0, 's': -90.0, 'ne': 35.0, 'n': 90.0}


class ProjA(H25.Proj):
    """Projeção com o cavalo virado num ângulo qualquer (graus; 0 = 'e', negativo = para baixo na tela)."""
    def __init__(self, ang, G, CX):
        a = math.radians(ang)
        self.fu, self.fv = math.cos(a), math.sin(a)
        self.zu, self.zv = self.fv, -self.fu
        self.G, self.CX = G, CX


def draw(dirn, spec, coat='murzelo', W=120, H=120, G=84, CX=60.0, wide=None, ang=None):
    hz = DeathHorse(spec)
    pal = H3.COAT[coat]
    a = ANG[dirn] if ang is None else ang
    pj = ProjA(a, G, CX)
    if wide is None: wide = 1.0 + 0.25 * abs(math.sin(math.radians(a))) ** 4
    lay = H3.Layer(W, H)
    items = []
    wz = wide

    def add(depth, fn, bias=0.0): items.append((depth + bias, len(items), fn))
    lift = H25.LIFT * abs(pj.zu)
    for joints, r, far in hz.legs:
        sj = [pj(*j) for j in joints]
        kd = pj.depth(*joints[1])
        add(kd, (lambda sj=sj, r=r, far=far: H3.leg(lay, pal, sj, r, far)))
    tail = [pj(*p) for p in hz.tail]

    def f_tail():
        H3.capsule(lay, H3.MANE, tail, 1.7, 1.0, base=0.1)
        inner = [H3.lerp(tail[0], tail[1], 0.2), tail[1], H3.lerp(tail[2], tail[3], 0.3)]
        H3.capsule(lay, H3.MANE, inner, 0.8, 0.6, solid=H3.MANE[2])
    add(pj.depth(*hz.tail[1]), f_tail)
    for (c, r), base in zip(hz.body, (0.05, 0.0, 0.05)):
        cx, cy = pj(*c)
        bb = base + (lift if c[0] > 3 else lift * 0.5)
        add(pj.depth(*c), (lambda cx=cx, cy=cy, r=r, base=bb: H3.ellipse(lay, pal, cx, cy, pj.hr(r[0], r[2] * wz), r[1], base=base)))
    neck = [pj(*p) for p in hz.neck]
    kf = pj.flat(0.85) * (1 + (wz - 1) * 0.6)

    def f_neck():
        H3.capsule(lay, pal, neck, 4.4 * kf, hz.NT * kf, base=0.08 + lift)
    nd = pj.depth(*hz.neck[3])
    add(nd, f_neck)
    crest = [pj(*p) for p in hz.crest]

    def f_mane():
        H3.capsule(lay, H3.MANE, crest, 1.1, 1.3, solid=H3.MANE[1])
        for k, (x, y) in enumerate(crest[1:-1]):
            if k % 2 == 0: lay.put(int(math.floor(x - 0.6)), int(math.floor(y - 1.2)), H3.MANE[1])
            else: lay.put(int(math.floor(x)), int(math.floor(y)), H3.MANE[2])
    add(nd, f_mane, bias=-0.01)
    poll, muzzle = hz.poll, hz.muzzle
    P0, M0 = pj(*poll), pj(*muzzle)
    jc, jr = hz.jaw
    hk = pj.flat(0.66) * (1 + (wz - 1) * 0.6)

    def f_head():
        jx, jy = pj(*jc)
        H3.ellipse(lay, pal, jx, jy, pj.hr(jr[0], jr[2] * wz), jr[1], base=0.1 + lift)
        H3.capsule(lay, pal, [P0, M0], 2.3 * S * hk, 1.6 * S * hk, base=0.12 + lift)
        mx, my = M0
        if pj.depth(1, 0, 0) <= 0.01:
            lay.put(int(mx + 0.3 * pj.fu), int(my - 0.3), pal[0])
            lay.put(int(mx - 0.6 * pj.fu), int(my + 0.9), pal[1])
    hd = pj.depth(*(poll + muzzle) / 2)
    add(hd, f_head)
    eo = 2.3 * (S - 1); ear = spec.get('ear', 0)
    hvn = hz.hv / (np.linalg.norm(hz.hv) or 1)

    def f_ears():
        order = sorted((1.0, -1.0), key=lambda z: -pj.depth(poll[0], poll[1], z))
        for z in order:
            if hz.free:                                   # cabeça deitada: orelhas para trás, rente ao chão
                b = pj(*(poll - hvn * 0.6 + np.array([0, 0.6, z])))
                t = pj(*(poll - hvn * 3.6 + np.array([0, 1.0, z * 1.4])))
            else:
                b = pj(poll[0] - 0.3, poll[1] + 1.2, z)
                t = pj(poll[0] - 0.9 - ear * 0.5, poll[1] + 3.6 + eo, z * 1.25)
            H3.capsule(lay, pal, [b, t], 0.95, 0.4, base=0.1 if pj.depth(0, 0, z) < 0 else -0.2)
    add(hd, f_ears, bias=-0.02)

    def f_face():
        ex, ey = H3.lerp(tuple(poll[:2]), tuple(muzzle[:2]), 0.28)
        for z in (2.35, -2.35):
            n_v = 0.3 * pj.fv + (0.93 if z > 0 else -0.93) * pj.zv
            if n_v < -0.05:
                x, y = pj(ex + 0.3, ey + 0.6, z * 0.9 * wz)
                if spec.get('eye') == 'fechado':
                    lay.put(int(x), int(y), pal[1]); lay.put(int(x) - 1, int(y), pal[1])
                elif spec.get('eye', 1) is not None:
                    lay.put(int(x), int(y), H3.MANE[0])
        if not hz.free:
            for dx, dy in ((1.0, 0.3), (1.5, -0.6)):
                x, y = pj(poll[0] + dx, poll[1] + dy, 0.0)
                lay.put(int(x), int(y), H3.MANE[1])
    add(hd, f_face, bias=-0.03)
    own = {}
    for dep, _, fn in sorted(items, key=lambda t: (-t[0], t[1])):
        before = dict(lay.c)
        fn()
        for k, v in lay.c.items():
            if before.get(k) != v or k not in before: own[k] = dep
    lay.own = own
    return lay, pj, hz


def render(dirn, spec, coat='murzelo', W=120, H=120, G=84, CX=60.0, shadow=True, wide=None, ang=None):
    lay, pj, hz = draw(dirn, spec, coat, W, H, G, CX, wide, ang)
    img = H3.render(lay, shadow=False)
    own = lay.own
    for (x, y), d in own.items():
        for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + ex, y + ey)
            if q in own and own[q] - d > H25.JUMP:
                img[q[1], q[0]] = (*H3.OUTL, 255)
    if shadow:
        ys, xs = np.mgrid[0:H, 0:W] + 0.5
        gu = xs - CX; gv = (G - ys) / H25.KV
        lx = gu * pj.fu + gv * pj.fv; lz = gu * pj.zu + gv * pj.zv
        ext = 1.0 + 0.25 * min(1.0, spec.get('dh', 0.0) / 12.0)      # deitado: a sombra se espalha
        dd = ((lx - 1.5) / (15.0 * ext)) ** 2 + (lz / (5.5 * ext * (1.0 + 0.25 * abs(pj.zu) ** 4))) ** 2
        a = np.clip(1 - dd, 0, 1) ** 0.8 * 0.35
        m = img[..., 3] == 0
        img[m, 0], img[m, 1], img[m, 2] = 21, 29, 40
        img[m, 3] = (a[m] * 255).astype(np.uint8)
    return img, pj, hz
