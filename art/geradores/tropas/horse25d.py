"""Cavalo B em qualquer direção com o MESMO traço do perfil aprovado (horse3).

As peças são as mesmas do desenho de perfil (elipses da garupa, barril e peito; cápsulas do
pescoço, cabeça, pernas, cauda e crina; pixels das orelhas, olho e narina), desenhadas com as
rotinas 2D do horse3 (mesmo sombreado de cima-esquerda e o mesmo contorno).  O modelo 3D do
horse3d só diz onde cada peça cai na tela e quem fica na frente (desenho de trás para a frente).
A altura das peças não é achatada (como no perfil); a profundidade sobe na tela (KV)."""
import math
import numpy as np
import horse3 as H3
import horse3d as H3D

KV = H3D.KV
LIFT = 0.25                    # realce extra (tom) do pescoço, cabeça, peito e pernas de perto fora do perfil
JUMP = 3.0                     # diferença de profundidade que ganha contorno por dentro
OUTL = H3.OUTL


def frame(dirn):
    (fu, fv), (zu, zv) = H3D.basis(dirn)
    return fu, fv, zu, zv


class Proj:
    def __init__(self, dirn, G, CX):
        self.fu, self.fv, self.zu, self.zv = frame(dirn)
        self.G, self.CX = G, CX

    def __call__(self, x, y, z):
        u = x * self.fu + z * self.zu; v = x * self.fv + z * self.zv
        return (self.CX + u, self.G - y - v * KV)

    def depth(self, x, y, z):
        return x * self.fv + z * self.zv                 # maior = mais longe

    def hr(self, rx, rz):
        """raio horizontal na tela de um volume com raios rx (comprimento) e rz (lado)."""
        return math.hypot(rx * self.fu, rz * self.zu)

    def flat(self, zs):
        """fator da grossura aparente de uma peça achatada de lado (pescoço/cabeça)."""
        return math.hypot(self.fu, zs * self.zu)


def draw(dirn, pose=None, coat='murzelo', W=64, H=64, G=56, CX=29.0):
    """Devolve (Layer com as cores, dict pixel -> profundidade da peça, projeção)."""
    hz = H3D.Horse(pose or {})
    pal = H3.COAT[coat]
    pj = Proj(dirn, G, CX)
    lay = H3.Layer(W, H)
    items = []                                           # (profundidade, ordem, função)

    def add(depth, fn, bias=0.0): items.append((depth + bias, len(items), fn))
    lift = LIFT * abs(pj.zu)                             # 0 no perfil, cheio de frente/costas
    # pernas: as de longe um tom mais escuras, como no perfil
    for joints, r, far in hz.legs:
        sj = [pj(*j) for j in joints]
        kd = pj.depth(*joints[1])
        add(kd, (lambda sj=sj, r=r, far=far: H3.leg(lay, pal, sj, r, far)))
    # cauda
    tail = [pj(*p) for p in hz.tail]
    def f_tail():
        H3.capsule(lay, H3.MANE, tail, 1.7, 1.0, base=0.1)
        inner = [H3.lerp(tail[0], tail[1], 0.2), tail[1], H3.lerp(tail[2], tail[3], 0.3)]
        H3.capsule(lay, H3.MANE, inner, 0.8, 0.6, solid=H3.MANE[2])
    add(pj.depth(*hz.tail[1]), f_tail)
    # corpo: garupa, barril, peito
    for (c, r), base in zip(hz.body, (0.05, 0.0, 0.05)):
        cx, cy = pj(*c)
        bb = base + (lift if c[0] > 3 else lift * 0.5)
        add(pj.depth(*c), (lambda cx=cx, cy=cy, r=r, base=bb: H3.ellipse(lay, pal, cx, cy, pj.hr(r[0], r[2]), r[1], base=base)))
    # pescoço + crina (a crina logo depois do pescoço)
    neck = [pj(*p) for p in hz.neck]
    kf = pj.flat(0.85)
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
    # cabeça: queixo, cara, orelhas, olho, narina, topete
    S = H3.HEAD
    poll, muzzle = hz.poll, hz.muzzle
    P0, M0 = pj(*poll), pj(*muzzle)
    jc, jr = hz.jaw
    hk = pj.flat(0.66)
    def f_head():
        jx, jy = pj(*jc)
        H3.ellipse(lay, pal, jx, jy, pj.hr(jr[0], jr[2]), jr[1], base=0.1 + lift)
        H3.capsule(lay, pal, [P0, M0], 2.3 * S * hk, 1.6 * S * hk, base=0.12 + lift)
        mx, my = M0
        if pj.depth(1, 0, 0) <= 0.01:                       # focinho virado para a câmera ou de lado
            lay.put(int(mx + 0.3 * pj.fu), int(my - 0.3), pal[0])
            lay.put(int(mx - 0.6 * pj.fu), int(my + 0.9), pal[1])
    hd = pj.depth(*(poll + muzzle) / 2)
    add(hd, f_head)
    eo = 2.3 * (S - 1); ear = (pose or {}).get('ear', 0)
    def f_ears():
        order = sorted((1.0, -1.0), key=lambda z: -pj.depth(poll[0], poll[1], z))   # a de longe primeiro
        for z in order:
            b = pj(poll[0] - 0.3, poll[1] + 1.2, z)
            t = pj(poll[0] - 0.9 - ear * 0.5, poll[1] + 3.6 + eo, z * 1.25)
            H3.capsule(lay, pal, [b, t], 0.95, 0.4, base=0.1 if pj.depth(0, 0, z) < 0 else -0.2)
    add(hd, f_ears, bias=-0.02)
    def f_face():
        ex, ey = H3.lerp(tuple(poll[:2]), tuple(muzzle[:2]), 0.28)
        for z in (2.35, -2.35):
            n_v = 0.3 * pj.fv + (0.93 if z > 0 else -0.93) * pj.zv
            if n_v < -0.05:
                x, y = pj(ex + 0.3, ey + 0.6, z * 0.9)
                lay.put(int(x), int(y), H3.MANE[0])
        for dx, dy in ((1.0, 0.3), (1.5, -0.6)):                                     # topete
            x, y = pj(poll[0] + dx, poll[1] + dy, 0.0)
            lay.put(int(x), int(y), H3.MANE[1])
    add(hd, f_face, bias=-0.03)
    own = {}                                             # pixel -> profundidade da peça que ficou por cima
    for dep, _, fn in sorted(items, key=lambda t: (-t[0], t[1])):
        before = dict(lay.c)
        fn()
        for k, v in lay.c.items():
            if before.get(k) != v or k not in before: own[k] = dep
    lay.own = own
    return lay, pj


def render(dirn, pose=None, coat='murzelo', W=64, H=64, G=56, CX=29.0, shadow=True):
    lay, pj = draw(dirn, pose, coat, W, H, G, CX)
    img = H3.render(lay, shadow=False)
    # contorno por dentro: onde uma peça bem mais perto (perna da frente, cabeça) passa por cima de outra
    own = lay.own
    for (x, y), d in own.items():
        for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + ex, y + ey)
            if q in own and own[q] - d > JUMP:
                img[q[1], q[0]] = (*OUTL, 255)
    if shadow:                                           # sombra: elipse no chão sob o cavalo, projetada
        ys, xs = np.mgrid[0:H, 0:W] + 0.5
        gu = xs - CX; gv = (G - ys) / KV
        lx = gu * pj.fu + gv * pj.fv; lz = gu * pj.zu + gv * pj.zv
        dd = ((lx - 0.5) / 15.0) ** 2 + (lz / 5.5) ** 2
        a = np.clip(1 - dd, 0, 1) ** 0.8 * 0.35
        m = img[..., 3] == 0
        img[m, 0], img[m, 1], img[m, 2] = 21, 29, 40
        img[m, 3] = (a[m] * 255).astype(np.uint8)
    return img, pj
