"""Cavalo B (horse3) como volumes 3D, para as direções que não são de perfil.

As medidas são as mesmas do desenho de perfil aprovado (horse3.py): x para a frente, y para cima
(altura acima do chão), z para o lado esquerdo do cavalo (o lado que aparece de perfil 'e').
O desenho é feito por ray marching de uma função de distância (SDF) com união suave entre
garupa, barril, peito e pescoço; cada pixel pega o tom da paleta pela luz (de cima-esquerda,
como no resto do jogo) e ganha o contorno escuro de 1 px.

Câmera: ortográfica, olhando de cima com elevação PHI, e a altura não é achatada (a vertical
fica com o mesmo tamanho do perfil), como nos sprites do jogo.
"""
import math
import numpy as np
import horse3 as H3

PHI = math.radians(28)
JUMP = 2.2 
SMOOTH = 0.9                  # união suave só entre as massas do corpo (as bossas do perfil continuam)
#                   # salto de profundidade que ganha contorno por dentro
KV = math.tan(PHI)                    # quanto a profundidade sobe na tela
OUTL = H3.OUTL
LIGHT = np.array([-0.56, 0.74, -0.38])  # (tela-direita, cima, para dentro da tela): de cima-esquerda e da frente
LIGHT = LIGHT / np.linalg.norm(LIGHT)

# direção: para onde o cavalo anda no chão, em (tela-direita, para dentro da tela)
YAW = math.radians(35)        # diagonais: 35° (a 45° o corpo encurta demais e o cavalo some sob o cavaleiro)
HEADING = {'e': (1.0, 0.0), 'se': (math.cos(YAW), -math.sin(YAW)), 's': (0.0, -1.0),
           'ne': (math.cos(YAW), math.sin(YAW)), 'n': (0.0, 1.0)}


# ------------------------------------------------------------------ SDFs (numpy, p = (..., 3))
def sd_ellipsoid(p, c, r):
    q = (p - c) / r
    k0 = np.linalg.norm(q, axis=-1)
    k1 = np.linalg.norm(q / r, axis=-1)
    return k0 * (k0 - 1.0) / np.maximum(k1, 1e-6)


def sd_capsule(p, a, b, ra, rb, zs=1.0):
    """Cone arredondado de a até b (raio ra -> rb); zs < 1 achata de lado (pescoço/cabeça)."""
    s = np.array([1.0, 1.0, 1.0 / zs])
    p = p * s; a = np.asarray(a) * s; b = np.asarray(b) * s
    ba = b - a; l2 = float(ba @ ba) or 1e-6
    t = np.clip(((p - a) @ ba) / l2, 0, 1)
    q = a + t[..., None] * ba
    return (np.linalg.norm(p - q, axis=-1) - (ra + (rb - ra) * t)) * min(1.0, zs)


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def chain(p, pts, r0, r1, zs=1.0):
    lens = [math.dist(a, b) for a, b in zip(pts[:-1], pts[1:])]; tot = sum(lens); acc = 0; d = None
    for (a, b), ln in zip(zip(pts[:-1], pts[1:]), lens):
        ra = r0 + (r1 - r0) * acc / tot; rb = r0 + (r1 - r0) * (acc + ln) / tot
        di = sd_capsule(p, a, b, ra, rb, zs); d = di if d is None else np.minimum(d, di); acc += ln
    return d


def bez3(p0, p1, p2, t):
    p0, p1, p2 = map(np.asarray, (p0, p1, p2))
    return (1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t * t * p2


# ------------------------------------------------------------------ o cavalo
MAT_COAT, MAT_MANE, MAT_LEG, MAT_HOOF, MAT_EYE, MAT_NOSE = range(6)
BASE = {MAT_COAT: 0.05, MAT_MANE: 0.1}


class Horse:
    """Monta as peças (para uma pose) e devolve distância + material por ponto."""

    def __init__(self, pose=None):
        pose = pose or {}
        self.b = pose.get('breathe', 0.0)
        hd = pose.get('head', 0.05)
        S = H3.HEAD
        W = 2.5                                            # meia distância entre as pernas de cada lado
        # garupa, barril, peito (centro x, altura, z) e raios (x, y, z)
        # (o lado é um pouco mais largo que o real: nas diagonais o corpo encurta e o cavalo virava só pernas)
        self.body = [((-7.6, 20.2 + self.b * 0.1, 0.0), (5.6, 5.4, 5.5)),
                     ((0.0, 19.0 + self.b * 0.2, 0.0), (9.4, 4.9 + self.b * 0.15, 6.0)),
                     ((7.6, 19.2, 0.0), (4.8, 5.2, 5.4))]
        lg = pose.get('legs', [(0, 0)] * 4)

        def fore(dx, lift, z, sx):
            return [(8.0 + sx, 15.5, z), (8.5 + dx * 0.4 + sx, 7.5 + lift, z), (9.0 + dx * 0.8 + sx, 2.4 + lift * 0.8, z), (9.2 + dx + sx, lift * 0.5, z)]

        def hind(dx, lift, z, sx):
            return [(-8.0 + sx, 16.5, z), (-6.4 + dx * 0.3 + sx, 11.0 + lift * 0.5, z), (-8.8 + dx * 0.8 + sx, 3.0 + lift, z), (-8.6 + dx + sx, lift * 0.6, z)]
        # perto (z+) e longe (z-); como no perfil, a dianteira de longe um pouco atrás e a traseira de longe um pouco à frente
        self.legs = [(fore(*lg[0], W, 0.0), (2.0, 1.15, 0.85), 0), (fore(*lg[1], -W, -1.2), (1.9, 1.1, 0.8), 1),
                     (hind(*lg[2], W, 0.0), (2.8, 1.25, 0.85), 0), (hind(*lg[3], -W, 1.2), (2.6, 1.2, 0.8), 1)]
        # pescoço (curva) e cabeça
        base_n = np.array([8.4, 22.0, 0.0])
        poll = np.array(H3.lerp((14.4, 32.5), (17.0, 25.0), hd) + (0.0,))
        ctrl = np.array(H3.lerp((12.6, 31.0), (15.5, 27.0), hd) + (0.0,))
        self.neck = [bez3(base_n, ctrl, poll, t / 6) for t in range(7)]
        self.NT = 2.6 + 0.9 * (S - 1)
        hv = H3.lerp((4.6, 5.0), (3.0, 6.0), hd); hv = np.array([hv[0] * S, -hv[1] * S, 0.0])
        self.poll, self.muzzle = poll, poll + hv
        self.jaw = (poll + hv * np.array([0.25, 0.35, 0]) + np.array([0, -0.4, 0]), (2.6 * S, 2.5 * S, 1.75 * S))
        self.headr = (2.3 * S, 1.6 * S)
        # crina: ao longo do alto do pescoço
        crest = []
        for k in range(11):
            t = k / 10
            p = bez3(poll[:2], ctrl[:2], base_n[:2], t); q = bez3(poll[:2], ctrl[:2], base_n[:2], min(1, t + 0.05))
            v = q - p; n = np.hypot(*v) or 1; nx, ny = -v[1] / n, v[0] / n
            if ny < 0: nx, ny = -nx, -ny                       # normal para cima
            r = self.NT + (4.4 - self.NT) * t
            crest.append((p[0] + nx * (r - 1.1), p[1] + ny * (r - 1.1), 0.0))
        self.crest = crest
        eo = 2.3 * (S - 1); ear = pose.get('ear', 0)
        self.ears = [((poll[0] - 0.3, poll[1] + 1.2, z), (poll[0] - 0.9 - ear * 0.5, poll[1] + 3.6 + eo, z * 1.25)) for z in (1.0, -1.0)]
        sw = pose.get('tail', 0.0)
        self.tail = [(-12.2, 22.0, 0.0), (-14.5 + sw * 0.3, 19.0, 0.0), (-15.3 + sw, 14.0, 0.0), (-14.6 + sw * 1.5, 6.5, 0.0)]

    def parts(self, p):
        """Cada peça: (distância, material, base do tom, escura?) — como as camadas do desenho de perfil."""
        P = []
        for (c, r), base in zip(self.body, (0.05, 0.0, 0.05)):
            P.append((sd_ellipsoid(p, np.array(c), np.array(r)), MAT_COAT, base, 0))
        P.append((chain(p, self.neck, 4.4, self.NT, zs=0.72), MAT_COAT, 0.08, 0))
        jc, jr = self.jaw
        P.append((sd_ellipsoid(p, jc, np.array(jr)), MAT_COAT, 0.1, 0))
        P.append((sd_capsule(p, self.poll, self.muzzle, *self.headr, zs=0.66), MAT_COAT, 0.12, 0))
        for joints, (r0, r1, r2), far in self.legs:
            up, knee, fet, hoof = [np.array(j) for j in joints]
            mid = knee + (fet - knee) * 0.45
            P.append((np.minimum(sd_capsule(p, up, knee, r0, r1), sd_capsule(p, knee, mid, r1, r2)), MAT_COAT, 0.0, far))
            P.append((np.minimum(sd_capsule(p, mid, fet, r2, r2), sd_capsule(p, fet, hoof + np.array([0, 0.6, 0]), r2, r2 * 0.9)), MAT_LEG, 0.0, far))
            P.append((sd_capsule(p, hoof + np.array([-0.2, 0.5, 0]), hoof + np.array([0.3, 0.5, 0]), 1.0, 1.0), MAT_HOOF, 0.0, far))
        P.append((chain(p, self.crest, 1.5, 1.9, zs=1.7), MAT_MANE, 0.1, 0))
        P.append((sd_capsule(p, self.poll + np.array([0.6, 0.6, 0]), self.poll + np.array([1.8, -0.6, 0]), 0.9, 0.6, zs=0.7), MAT_MANE, 0.1, 0))
        P.append((chain(p, self.tail, 1.7, 1.0, zs=0.8), MAT_MANE, 0.1, 0))
        for a, b in self.ears:
            P.append((sd_capsule(p, a, b, 0.95, 0.35, zs=0.7), MAT_COAT, 0.0, 0))
        return P

    NMASS = 6                                              # garupa, barril, peito, pescoço, queixo, cabeça

    def sdf(self, p):
        P = self.parts(p)
        tot = P[0][0]
        for k in range(1, self.NMASS): tot = smin(tot, P[k][0], SMOOTH)
        for d, *_ in P[self.NMASS:]: tot = np.minimum(tot, d)
        stack = np.stack([d for d, *_ in P])
        return tot, np.argmin(stack, axis=0)


# ------------------------------------------------------------------ câmera e desenho
def basis(dirn):
    fu, fv = HEADING[dirn]
    zu, zv = fv, -fu                                      # lado esquerdo do cavalo
    return (fu, fv), (zu, zv)


def to_local(P, dirn):
    """(u, h, v) no mundo -> (x, y, z) do cavalo."""
    (fu, fv), (zu, zv) = basis(dirn)
    u, h, v = P[..., 0], P[..., 1], P[..., 2]
    return np.stack([u * fu + v * fv, h, u * zu + v * zv], -1)


def render(dirn, pose=None, coat='murzelo', W=64, H=64, G=60, CX=32.0, shadow=True, far_dark=True):
    """Desenha o cavalo; devolve imagem RGBA, mapa de profundidade e de material, e a função
    de projeção (x, y, z do cavalo -> pixel)."""
    hz = Horse(pose)
    pal = H3.COAT[coat]
    view = np.array([0.0, -math.sin(PHI), math.cos(PHI)])     # (u, h, v): para dentro da tela e para baixo
    up = np.array([0.0, math.cos(PHI), math.sin(PHI)])
    right = np.array([1.0, 0.0, 0.0])
    ys, xs = np.mgrid[0:H, 0:W]
    su = xs + 0.5 - CX
    sup = (G - (ys + 0.5)) * math.cos(PHI)                  # altura na tela (desfeito o esticão vertical)
    base = su[..., None] * right + sup[..., None] * up
    t = np.full((H, W), -60.0)
    hit = np.zeros((H, W), bool); dist = np.full((H, W), 1e9)
    for _ in range(140):
        P = base + t[..., None] * view
        d, _m = hz.sdf(to_local(P, dirn))
        live = ~hit & (t < 60)
        newhit = live & (d < 0.02)
        hit |= newhit
        t = np.where(live & ~newhit, t + np.maximum(d * 0.8, 0.02), t)
    P = base + t[..., None] * view
    L = to_local(P, dirn)
    _, owner = hz.sdf(L)
    meta = hz.parts(L[:1, :1])                              # material/base/escura de cada peça
    e = 0.05; n = np.zeros(P.shape)
    for k in range(3):
        dp = np.zeros(3); dp[k] = e
        A = np.stack([d for d, *_ in hz.parts(to_local(P + dp, dirn))])
        B = np.stack([d for d, *_ in hz.parts(to_local(P - dp, dirn))])
        n[..., k] = np.take_along_axis(A - B, owner[None], 0)[0]
    n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6)
    Lw = -0.62 * right + 0.78 * up                          # a mesma luz do perfil: de cima-esquerda, no plano da tela
    lit = n @ Lw
    toward = -(n @ view)                                    # de frente para a câmera (o miolo fica um tom mais claro)
    mat = owner
    img = np.zeros((H, W, 4), np.uint8)
    if shadow:                                               # sombra: elipse no chão, projetada
        (fu, fv), (zu, zv) = basis(dirn)
        gu = su; gv = (G - (ys + 0.5)) / KV                  # ponto do chão sob o pixel
        lx = gu * fu + gv * fv; lz = gu * zu + gv * zv
        dd = ((lx - 0.5) / 15.5) ** 2 + (lz / 6.0) ** 2
        a = np.clip(1 - dd, 0, 1) ** 0.8 * 0.35
        img[..., :3] = (21, 29, 40); img[..., 3] = (a * 255).astype(np.uint8)
    depth = np.where(hit, t, np.inf)
    for y in range(H):
        for x in range(W):
            if not hit[y, x]: continue
            _, m, bs, far = meta[owner[y, x]]
            v = lit[y, x] + 0.25 * max(0.0, toward[y, x]) + bs
            tn = 4 if v > 0.85 else 3 if v > 0.35 else 2 if v > -0.2 else 1 if v > -0.7 else 0
            far = far_dark and far
            if m == MAT_COAT: col = pal[max(0, tn - (1 if far else 0))]
            elif m == MAT_LEG: col = H3.LEG_DARK[max(0, tn - (1 if far else 0))]
            elif m == MAT_HOOF: col = H3.HOOF
            else: col = H3.MANE[2] if tn >= 3 else H3.MANE[1] if tn >= 1 else H3.MANE[0]   # crina/cauda escuras como no perfil
            img[y, x] = (*col, 255)
    # limpeza: pixel de tom isolado (os 4 vizinhos iguais entre si e da mesma peça) vira o tom dos vizinhos
    for _ in range(2):
        cl = img.copy()
        for y in range(1, H - 1):
            for x in range(1, W - 1):
                if not hit[y, x]: continue
                nb = [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
                if not all(hit[Y, X] and meta[owner[Y, X]][1] == meta[owner[y, x]][1] for X, Y in nb): continue
                cols = [tuple(img[Y, X, :3]) for X, Y in nb]
                if len(set(cols)) == 1 and cols[0] != tuple(img[y, x, :3]): cl[y, x, :3] = cols[0]
                elif cols.count(cols[0]) == 3 and tuple(img[y, x, :3]) not in cols and cols[0] == cols[1] == cols[2]: cl[y, x, :3] = cols[0]
        img = cl
    # contorno: em volta da silhueta, e entre peças que estão longe uma da outra (perna na frente do corpo etc.)
    out = img.copy()
    for y in range(H):
        for x in range(W):
            if hit[y, x]:
                for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    X, Y = x + ex, y + ey
                    if 0 <= X < W and 0 <= Y < H and hit[Y, X] and depth[y, x] - depth[Y, X] > JUMP:
                        out[y, x] = (*OUTL, 255); break
                continue
            for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                X, Y = x + ex, y + ey
                if 0 <= X < W and 0 <= Y < H and hit[Y, X]:
                    out[y, x] = (*OUTL, 255); break

    def proj(x, y, z):
        (fu, fv), (zu, zv) = basis(dirn)
        u = x * fu + z * zu; v = x * fv + z * zv
        return CX + u, G - y - v * KV

    def depth_of(x, y, z):
        (fu, fv), (zu, zv) = basis(dirn)
        u = x * fu + z * zu; v = x * fv + z * zv
        return v * math.cos(PHI) - y * math.sin(PHI)

    pal_eye = H3.MANE[0]
    ex, ey = H3.lerp(tuple(hz.poll[:2]), tuple(hz.muzzle[:2]), 0.28)
    marks = [((ex + 0.3, ey + 0.4, z), pal_eye) for z in (2.35, -2.35)]
    mx, my = hz.muzzle[:2]
    marks += [((mx + 0.6, my + 0.3, z), pal[0]) for z in (0.9, -0.9)]
    marks += [((mx - 0.3, my - 1.2, 0.0), pal[1])]
    for (x3, y3, z3), col in marks:
        X, Y = proj(x3, y3, z3)
        X, Y = int(math.floor(X)), int(math.floor(Y))
        if 0 <= X < W and 0 <= Y < H and hit[Y, X] and abs(depth[Y, X] - depth_of(x3, y3, z3)) < 1.2 and tuple(out[Y, X, :3]) != OUTL:
            out[Y, X] = (*col, 255)
    return out, depth, mat, proj

