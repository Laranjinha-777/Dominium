"""Cavalo B de frente ('s') e de costas ('n'), com o MESMO traço do perfil aprovado (horse3).

Nessas duas vistas as peças apontam para a câmera e a projeção do horse25d empilha tudo numa
coluna (a cabeça some no peito, o pescoço vira um poste).  Aqui as mesmas peças do perfil
(elipses da garupa, barril e peito; cápsulas das pernas, pescoço, cabeça e cauda; orelhas,
olhos, topete) são colocadas à mão na tela, nas alturas que a câmera das diagonais dá
(mesmo chão, mesmo KV), e desenhadas de trás para a frente com as rotinas 2D do horse3.
Contorno por dentro onde uma peça bem mais perto passa por cima de outra, como no horse25d."""
import math
import numpy as np
import horse3 as H3
import horse25d as H25

KV = H25.KV
OUTL = H3.OUTL


class TLayer(H3.Layer):
    """Camada que anota todo pixel que a peça atual pinta (mesmo se a cor não mudar)."""
    touched = None

    def put(self, x, y, col):
        if 0 <= x < self.W and 0 <= y < self.H:
            self.c[(x, y)] = col
            if self.touched is not None: self.touched.add((x, y))


def _row(G, x, y, fv):
    """linha na tela de um ponto do cavalo (x para a frente, y altura) com o cavalo de frente/costas."""
    return G - y - x * fv * KV


def draw(dirn, pose=None, coat='murzelo', W=64, H=64, G=56, CX=29.0, only=None):
    pose = pose or {}
    pal = H3.COAT[coat]
    lay = TLayer(W, H)
    fv = -1.0 if dirn == 's' else 1.0                    # 's': a frente do cavalo vem para a câmera
    R = lambda x, y: _row(G, x, y, fv)
    b = pose.get('breathe', 0.0)
    ear = pose.get('ear', 0)
    sw = pose.get('tail', 0.0)
    items = []

    def add(depth, fn, name=''):
        if only is None or name in only: items.append((depth, len(items), fn))
    dep = lambda x: x * fv                               # maior = mais longe

    # ---------------- pernas
    def legs(front, near):
        xs = 9.2 if front else -8.6
        top = 15.5 if front else 16.5
        spread = (3.9 if near else 2.3)
        r = (2.0, 1.15, 0.85) if front else (2.6, 1.25, 0.85)
        dark = 0 if near else 1
        lg = pose.get('legs', [(0, 0)] * 4)
        for s in (-1, 1):
            cx = CX + s * spread
            # qual perna da pose é esta: o lado +z do cavalo fica à esquerda de frente e à direita de costas
            zplus = (s < 0) if dirn == 's' else (s > 0)
            dx, lift = lg[(0 if front else 2) + (0 if zplus else 1)]
            if front:
                knee = R(xs - 0.4 + dx * 0.4, 7.5 + lift); fet = R(xs + dx * 0.8, 2.4 + lift * 0.8); hoof = R(xs + dx, lift * 0.5)
            else:
                knee = R(xs - 0.4 + dx * 0.3, 11.0 + lift * 0.5); fet = R(xs + dx * 0.8, 3.0 + lift); hoof = R(xs + dx, lift * 0.6)
            j = [(cx, R(xs - 0.8, top)), (cx + s * 0.1, knee), (cx + s * 0.1, fet), (cx + s * 0.1, hoof)]
            add(dep(xs) + (0.2 if s < 0 else 0.0), (lambda j=j, r=r, dark=dark: H3.leg(lay, pal, j, r, dark)), 'legs')
    front_near = dirn == 's'
    legs(True, front_near)
    legs(False, not front_near)

    # ---------------- corpo: garupa (2 nádegas vistas de trás), barril, peito
    yb = 19.0 + b * 0.2
    if dirn == 'n':
        for s in (-1, 1):
            add(dep(-7.6) - 0.5, (lambda s=s: H3.ellipse(lay, pal, CX + s * 3.1, R(-7.6, 20.2), 4.0, 5.4, base=0.25 + (0.1 if s < 0 else -0.05))), 'rump')
    else:
        add(dep(-7.6), lambda: H3.ellipse(lay, pal, CX, R(-7.6, 20.2), 6.4, 5.4, base=0.05), 'rump')
    add(dep(0.0), lambda: H3.capsule(lay, pal, [(CX, R(-5.0, yb)), (CX, R(5.0, yb))], 7.0, 6.8, base=0.0), 'barrel')
    add(dep(7.6), lambda: H3.ellipse(lay, pal, CX, R(7.6, 19.2), 6.9, 5.2, base=0.05), 'chest')

    # ---------------- cauda: atrás da garupa (de frente some) ou pendurada no meio (de costas)
    if dirn == 'n':
        root = (CX + 0.2, R(-12.2, 25.0)); mid = (CX + 0.4 + sw * 0.4, R(-14.0, 15.0)); end = (CX + 0.6 + sw * 1.2, R(-14.6, 6.5))
        def f_tail():
            H3.capsule(lay, H3.MANE, [root, mid, end], 1.4, 1.1, base=0.1)
            H3.capsule(lay, H3.MANE, [H3.lerp(root, mid, 0.3), mid, H3.lerp(mid, end, 0.6)], 0.6, 0.5, solid=H3.MANE[2])
        add(dep(-14.0) - 1.0, f_tail, 'tail')

    # ---------------- pescoço e cabeça
    poll = (CX, R(14.5, 32.1)); base_n = (CX, R(8.4, 22.0))
    def f_neck():
        top = poll if dirn == 'n' else (poll[0], poll[1] + 1.5)          # de frente o pescoço some atrás da cabeça
        H3.capsule(lay, pal, [base_n, top], 3.3, 2.6 if dirn == 'n' else 2.4, base=0.12)
        side = -1                                          # crina caindo pelo lado de perto do pescoço
        for k in range(6):
            t = k / 5
            x, y = H3.lerp(base_n, poll, t)
            lay.put(int(math.floor(x + side * (2.6 + 0.6 * (1 - t)))), int(math.floor(y)), H3.MANE[1] if k % 2 else H3.MANE[2])
    add(dep(11.0), f_neck, 'neck')

    def ears(z_order):
        for s in z_order:
            bx, by = CX + s * 1.6, poll[1] - 0.6
            tx, ty = CX + s * (2.4 + 0.4 * ear), poll[1] - 3.6
            H3.capsule(lay, pal, [(bx, by), (tx, ty)], 0.95, 0.45, base=0.1 if s < 0 else -0.1)

    if dirn == 's':
        Pr, Mr = poll[1], R(20.9, 25.0)
        def f_ears():
            for s_ in (1, -1):
                H3.capsule(lay, pal, [(CX + s_ * 2.0, Pr + 0.6), (CX + s_ * (2.8 + 0.4 * ear), Pr - 4.4)], 1.4, 0.55,
                           base=0.75 if s_ < 0 else 0.45)
                lay.put(int(math.floor(CX + s_ * 2.2)), int(Pr - 1.0), pal[0])               # dentro da orelha
                lay.put(int(math.floor(CX + s_ * 2.3)), int(Pr - 2.0), pal[0])
        def f_head():
            H3.ellipse(lay, pal, CX, Pr + 2.8, 3.5, 2.8, base=0.45)                         # testa e bochechas
            H3.capsule(lay, pal, [(CX, Pr + 3.0), (CX, Mr - 0.8)], 2.6, 2.1, base=0.45)       # chanfro
            H3.ellipse(lay, pal, CX, Mr - 0.7, 2.5, 1.7, base=0.15)                         # focinho
            for y in range(int(Pr + 1), int(Mr - 2)):                                        # luz no chanfro
                lay.put(int(CX - 1), y, pal[4] if y < Pr + 4 else pal[3])
            for s_ in (-1, 1):
                lay.put(int(math.floor(CX + s_ * 3.1)), int(Pr + 2.3), H3.MANE[0])          # olhos dos lados
                lay.put(int(math.floor(CX + s_ * 1.2)), int(Mr - 0.6), pal[0])              # narinas
            for k, (dx, dy) in enumerate(((0, 0.4), (-1, 1.2), (0, 1.6))):                   # topete
                lay.put(int(math.floor(CX + dx)), int(Pr + dy), H3.MANE[1] if k != 1 else H3.MANE[2])
        add(dep(14.0) - 0.4, f_ears, 'ears')
        add(dep(18.0), f_head, 'head')
    else:
        def f_head_back():
            H3.ellipse(lay, pal, CX, poll[1] - 0.2, 2.9, 2.3, base=0.12)                  # nuca vista de trás
            for k in range(3): lay.put(int(CX), int(poll[1] + 0.5 + k), H3.MANE[1])         # crina descendo do alto
        add(dep(15.0), f_head_back, 'head')
        add(dep(15.0) - 0.4, lambda: ears((-1, 1)), 'ears')

    own = {}
    for d, _, fn in sorted(items, key=lambda t: (-t[0], t[1])):
        lay.touched = set()
        fn()
        for k in lay.touched: own[k] = d
    lay.touched = None
    lay.own = own
    return lay


def render(dirn, pose=None, coat='murzelo', W=64, H=64, G=56, CX=29.0, shadow=True, only=None):
    lay = draw(dirn, pose, coat, W, H, G, CX, only)
    img = H3.render(lay, shadow=False)
    own = lay.own
    for (x, y), d in own.items():
        for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + ex, y + ey)
            if q in own and own[q] - d > H25.JUMP:
                img[q[1], q[0]] = (*OUTL, 255)
    pj = H25.Proj(dirn, G, CX)
    if shadow:
        ys, xs = np.mgrid[0:H, 0:W] + 0.5
        gu = xs - CX; gv = (G - ys) / KV
        lx = gu * pj.fu + gv * pj.fv; lz = gu * pj.zu + gv * pj.zv
        dd = ((lx - 0.5) / 12.0) ** 2 + (lz / 7.5) ** 2           # de frente/costas: sombra mais larga que as patas
        a = np.clip(1 - dd, 0, 1) ** 0.8 * 0.35
        m = img[..., 3] == 0
        img[m, 0], img[m, 1], img[m, 2] = 21, 29, 40
        img[m, 3] = (a[m] * 255).astype(np.uint8)
    return img, pj
