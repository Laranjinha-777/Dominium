"""Morte do Batedor nas direções novas ('se', 's', 'ne', 'n'): a MESMA morte do perfil aprovado
(batedor_death).
  - O cavalo se assusta e ergue a frente, as patas da frente dobram, ajoelha, a traseira cai e ele
    deita de peito com a cabeça no chão.  São as poses do perfil no modelo 3D (horse_death3d).
  - De frente e de costas o cavalo deitado vira um poste, então ele torce o corpo para o lado
    enquanto cai e termina deitado na diagonal.
  - O cavaleiro dá um tranco para trás, é jogado para a frente (para onde o rosto olha) e cai no
    chão com o tombo do aldeão vestido de Batedor.
  - A lança escapa, o pé bate no chão e ela tomba para a frente.
  - O sangue é o mesmo do perfil.
Quadro de 120x120 como a morte de perfil: o quadro 0 é o quadro 0 do parado (72x72) no mesmo lugar."""
import math
import pickle
import numpy as np
import troops as T
import roman as R
import death as DT
import batedor_r3 as B
import horse3 as H3
import horse_death  # pelagem 'murzelo'
import horse_death_keys as K
import horse_death3d as HD3
import horse_fb as HFB
import helmet3d as HELM
import batedor_se as BS
import batedor_dirs as BD
import batedor_atk_dirs as BA
import batedor_death as BDE
from warrior import rgb

SP = r"C:/Users/Usuario/Dominium/art/geradores/tropas/dados"
SIZE = 120
G, CX = 84, 60.0
SX, SY = 27, 20                       # o quadro 72x72 do parado (chão 64, centro 33) dentro deste
KV = HD3.H25.KV
OUTL = DT.OUTL

# giro do corpo do cavalo quadro a quadro (graus; 0 = 'e', negativo = para baixo na tela)
TWIST = {'se': [-35] * 10, 'ne': [35] * 10,
         's': [-90, -90, -90, -58, -50, -45, -42, -40, -40, -40],
         'n': [90, 90, 90, 58, 50, 45, 42, 40, 40, 40]}
# o tombo do aldeão usado para o cavaleiro em cada direção (todos caem com a cabeça para a direita)
FALL_DIR = {'se': 'e', 'ne': 'e', 's': 's', 'n': 'n'}

# quadro: pose do cavalo, cavaleiro, lança  (como o TIMELINE do perfil)
#   ('sela', inclinação) | ('voo', quadro do aldeão, frente, altura)
TL = [
    (K.KEYS[0], None, None),
    (K.KEYS[1], ('sela', -1), ('mao', 2.0)),
    (K.KEYS[2], ('sela', 1), ('tomba', 22)),
    (K.KEYS[3], ('voo', 14, 6, -16), ('tomba', 55)),
    (K.KEYS[4], ('voo', 15, 12, -12), ('tomba', 80)),
    (K.KEYS[5], ('voo', 16, 17, -5), ('chao',)),
    (K.SLUMP, ('voo', 17, 20, 2), ('chao',)),
    (K.DEAD, ('voo', 18, 20, 2), ('chao',)),
    (K.DEAD, ('voo', 19, 20, 2), ('chao',)),
    (K.DEAD, ('voo', 21, 20, 2), ('chao',)),
]
LANCE_BUTT = 6.0
LANCE_LEN = 40.0


def setup():
    BS.W = BS.Hh = SIZE; BS.G = G; BS.CX = CX
    BD.W = BD.Hh = SIZE; BD.G = G; BD.CX = CX


class DropProj(HD3.ProjA):
    """A projeção do cavalo com o corpo inclinado (df/dh): serve para sela e cavaleiro."""
    def __init__(self, ang, spec, sink=0.0):
        super().__init__(ang, G, CX)
        self.drop = HD3._drop(spec)
        self.sink = sink                                   # sem cavaleiro: o couro da sela assenta no lombo

    def __call__(self, x, y, z):
        if y >= 25.0 and self.sink: return (-36.0, -36.0)  # o couro alto da sela sai; vai o assento baixo
        return super().__call__(x, y - self.drop(x), z)


# ------------------------------------------------------------------ cavaleiro caindo (aldeão vestido)
HELM_S = dict(s=dict(yaw=90, crest_k=0.9, crest_w=3.4, taper=True), n=dict(yaw=-90, crest_k=0.9, crest_w=3.4, taper=True))


def helmet_pts_dir(d):
    """O capacete do Batedor de frente/de costas encaixado no chapéu do aldeão (quadro 0 da morte)."""
    f0 = DT.frames(d)[0]
    hm = DT.hat_mask(f0)
    ys, xs = np.nonzero(hm)
    hat_cx, hat_bot = (xs.min() + xs.max()) / 2, ys.max()
    px = HELM.render(d, (24.0, 15.0), **HELM_S[d])
    f = np.zeros((64, 48, 4), np.uint8); HELM.paint(f, px)
    yy, xx = np.nonzero(f[..., 3])
    # a aba do capacete na linha de baixo do chapéu (a testa), centrado nele
    dx = int(round(hat_cx - (xx.min() + xx.max()) / 2)); dy = int(hat_bot - 1 - 17)
    return {(x + dx, y + dy): rgb(f, y, x) for y, x in zip(yy, xx)}


FALLS = {}


def rider_falls(d):
    """Quadros 12..23 do tombo do aldeão na direção d, vestidos de Batedor (como no perfil)."""
    if d in FALLS: return FALLS[d]
    if d == 'e':
        out = dict(zip(range(12, 24), BDE.rider_frames(list(range(12, 24)))))
        chest = {i: BDE.CHEST[i] for i in out}; torso = {i: BDE.TORSO[i] for i in out}
        FALLS[d] = (out, chest, torso); return FALLS[d]
    fr = DT.frames(d)
    C = DT.calib(d)
    helm = helmet_pts_dir(d)
    h0 = DT.hat_mask(fr[0]); hy0, hx0 = np.argwhere(h0).mean(0)
    a0 = DT.tilt(fr[0], h0)
    (_, _), (fx0, fy0) = DT.axis(fr[0], h0)
    knee_u = C['waist'] + 0.55 * (math.hypot(fx0 - hx0, fy0 - hy0) - C['waist'])
    out, chest, torso = {}, {}, {}
    for i in range(12, 24):
        f = np.pad(fr[i], ((0, 8), (0, 20), (0, 0)))
        hm = DT.hat_mask(f)
        img = BDE.dress(f, C, hm, knee_u)
        sc = np.array([(x, y) for y, x in zip(*np.where(img[..., 3] == 255)) if not hm[y, x] and rgb(img, y, x) in BDE.SCSET])
        torso[i] = tuple(sc.mean(0) + 0.5) if len(sc) else (32, 40)
        cut = DT.hat_with_outline(f, hm)
        img[cut] = 0
        DT.outline_cut(img, cut)
        (hx, hy), (fx, fy) = DT.axis(f, hm)
        n_ = math.hypot(fx - hx, fy - hy); ux, uy = (fx - hx) / n_, (fy - hy) / n_
        chest[i] = (hx + ux * (C['waist'] - 4.5), hy + uy * (C['waist'] - 4.5), ux, uy)
        ang = DT.tilt(f, hm) - a0
        rot = DT.rotsprite(helm, ang, (hx0, hy0))
        h, w = img.shape[:2]
        for (x, y), c in rot.items():
            X, Y = int(round(x + hx - hx0)), int(round(y + hy - hy0))
            if 0 <= X < w and 0 <= Y < h:
                if c == OUTL and img[Y, X, 3] == 255 and rgb(img, Y, X) != OUTL: continue
                img[Y, X] = (*c, 255)
        img[img[..., 3] < 255] = 0
        out[i] = DT.fill_holes(DT.clean_outline(img))
    FALLS[d] = (out, chest, torso)
    return FALLS[d]


ANCHOR = {}


def fall_anchor(d):
    """Coluna do quadro do aldeão que fica no ponto de queda (no perfil: 25 com o corpo em pé perto de 32)."""
    if d not in ANCHOR:
        cx = lambda f: np.nonzero(f[..., 3] == 255)[1].mean()
        ANCHOR[d] = cx(DT.frames(d)[0]) - (cx(DT.frames('e')[0]) - 25)
    return ANCHOR[d]


# ------------------------------------------------------------------ sangue no chão (como no perfil, com a linha do chão livre)
def pool(layer, cx, cy, rx, src_x, lobes_extra=()):
    ry = max(1.8, rx * 0.36)
    lobes = [(cx, rx, ry)] + [(cx + a * rx, rx * b, ry * 0.8) for a, b in lobes_extra]
    inside = lambda X, Y: any(((X + 0.5 - ex) / erx) ** 2 + ((Y + 0.5 - cy) / ery) ** 2 < 1 for ex, erx, ery in lobes)
    for Y in range(int(cy - ry - 2), int(cy + ry + 3)):
        for X in range(int(cx - 2 * rx - 3), int(cx + 2 * rx + 3)):
            if not (0 <= X < layer.shape[1] and 0 <= Y < layer.shape[0]) or not inside(X, Y): continue
            side = not (inside(X + 1, Y) and inside(X - 1, Y))
            tip = side and not (inside(X + 2, Y) and inside(X - 2, Y)) and not inside(X, Y + 1)
            dd = abs(X + 0.5 - src_x) / max(rx, 1)
            col = BDE.BL_DK if tip else BDE.BL_POOL if side else (BDE.BL_HI if dd < 0.3 or (X * 5 + Y * 3) % 11 == 0 else BDE.BL_MID)
            layer[Y, X] = (*col, BDE.POOL_A)


def under(c, img):
    m = (img[..., 3] > 0) & (c[..., 3] < 255)
    c[m] = img[m]


def chest_point(pj, hz):
    """Ponto do peito do cavalo virado para a câmera (onde entra o golpe)."""
    (cx, cy, cz), (rx, ry, rz) = hz.body[2]
    tx, tz = -pj.fv, -pj.zv                                # para a câmera, no chão
    n = math.hypot(tx, tz) or 1; tx, tz = tx / n, tz / n
    return pj(cx + 1.5 + tx * rx * 0.55, cy - 2.0, cz + tz * rz * 0.7)


def frame(dirn, k, coat='murzelo', idle0=None):
    setup()
    spec, rd, ln = TL[k]
    c = np.zeros((SIZE, SIZE, 4), np.uint8)
    if rd is None:
        c[SY:SY + 72, SX:SX + 72] = idle0; return c
    bl = BDE.BLOOD[k]
    ang = TWIST[dirn][k]
    fb = dirn in ('s', 'n') and k <= 2                     # de frente/costas, ainda montado: o cavalo de frente à mão
    if fb:
        lift = 3.0 if k == 1 else 0.0
        pose = dict(H3.idle_poses(10)[0]); pose['legs'] = [(0, lift), (0, lift), (0, 0), (0, 0)]
        hz_img, pj = HFB.render(dirn, pose, coat=coat, W=SIZE, H=SIZE, G=G, CX=CX)
        hz = None
    else:
        hz_img, pj0, hz = HD3.render(dirn, spec, coat=coat, ang=ang)
        pj = DropProj(ang, spec)
    BDE.COATSET = set(H3.COAT[coat])
    # ferida no peito
    if fb:
        hx_, hy_ = CX + (1 if dirn == 's' else 0), G - 20
    else:
        hx_, hy_ = chest_point(pj, hz)
    hx_, hy_ = int(round(hx_)), int(round(hy_))
    if bl.get('wound') and dirn != 'n':
        ys = [y for y in range(hy_ - 3, hy_ + 4) if 0 <= y < SIZE and hz_img[y, hx_, 3] == 255 and rgb(hz_img, y, hx_) in BDE.COATSET]
        if ys: BDE.wound_on(hz_img, hx_, ys[len(ys) // 2], bl['wound'], bl.get('drip', 0))
    B.paste(c, hz_img, 0, 0)
    # sela no lombo
    spj = pj if fb or rd[0] == 'sela' else DropProj(ang, spec, sink=1.6)
    if fb:
        BD.saddle_fb(c, pj)
    elif dirn == 'se' or (dirn == 's' and not fb):
        on_padded(c, BS.saddle_se, spj)
    else:
        on_padded(c, lambda cc, pp: BD.saddle(cc, pp, 4.9), spj)
    if spj is not pj:                                       # assento vazio, rente ao lombo
        seat = {}
        for xi in np.arange(-7.0, -0.99, 0.25):
            for z in np.arange(-1.5, 3.01, 0.25):
                X, Y = pj(xi, 24.2, z)
                seat[(int(math.floor(X)), int(math.floor(Y)))] = T.LEATHER[2] if xi > -5.5 else T.LEATHER[1]
        B.paint_outlined(c, seat)
    fwd = (pj.fu, -pj.fv * KV)                              # para a frente, no chão, na tela
    away = pj.fv > 0                                        # a frente vai para longe da câmera
    rider_chest = None
    hand = None
    if rd[0] == 'sela':
        lean = rd[1]
        if dirn == 'se': rid, (rx, ry), hand = BS.rider_se()
        elif dirn == 'ne': rid, (rx, ry), hand = BD.rider_ne()
        else: rid, (rx, ry), hand = (BD.rider_s if dirn == 's' else BD.rider_n)()
        (fx_, fy_), _ = BA.screen_dir(pj, dirn, 90, 0.0)
        lx = int(round(lean * fx_)); ly = int(round(lean * fy_ * 0.8))
        if dirn in ('s', 'n'): ly = -lean if dirn == 's' else lean
        if lean: rid = BA.lean_rider(rid, lx, ly)
        if k == 2 and fb:                                   # as patas da frente dobram: tudo afunda
            pass
        sx, sy = pj(-3.0, BS.SEAT_H, 0.0)
        ox, oy = int(round(sx - rx)), int(round(sy - ry))
        if bl.get('rw'):
            sc = np.array([(x, y) for y, x in zip(*np.where(rid[..., 3] == 255))
                           if 22 + BS.HEADROOM <= y < 30 + BS.HEADROOM and rgb(rid, y, x) in BDE.SCSET])
            if len(sc):
                tx, ty = sc.mean(0) + 0.5
                if dirn != 'n': BDE.rider_stain(rid, tx, ty, 0.0, 1.0, big=bl['rw'] >= 2)
                rider_chest = (tx + ox, ty + oy)
        grip = (hand[0] + ox + lx, int(round(hand[1] + oy + ly)))
        if ln[0] == 'mao':                                  # a lança ainda na mão, puxada para trás no tranco
            si = BA.sigma_idle(pj, dirn) if dirn in BA.IDLE_K else 0.0
            d, L = BA.screen_dir(pj, dirn, ln[1], si)
            if dirn in ('n', 'ne'):
                BA.lance_screen(c, grip, d, 27.0 * L, 12.5 * L, pennant=True, sway=1.0)
                B.paste(c, rid, ox, oy)
            else:
                B.paste(c, rid, ox, oy)
                keep = [(y, x) for y in range(grip[1] - 2, grip[1] + 3) for x in range(grip[0] - 2, grip[0] + 3)
                        if c[y, x, 3] and rgb(c, y, x) in B.SKINSET]
                BA.lance_screen(c, grip, d, 27.0 * L, 12.5 * L, keep, pennant=True, sway=1.0)
        else:
            B.paste(c, rid, ox, oy)
        if dirn == 's' and fb:                              # de frente a cabeça do cavalo fica na frente
            head, _ = HFB.render('s', pose, coat=coat, W=SIZE, H=SIZE, G=G, CX=CX, shadow=False, only=('neck', 'ears', 'head'))
            m = head[..., 3] == 255
            c[m] = head[m]
            if bl.get('wound'): BDE.wound_on(c, hx_, hy_ + 2, bl['wound'], bl.get('drip', 0))
    else:
        _, i, dx, dy = rd
        fd = FALL_DIR[dirn]
        falls, chest, torso = rider_falls(fd)
        f = falls[i].copy()
        a = fall_anchor(fd)
        bx, by = CX + fwd[0] * dx, G + fwd[1] * dx
        px, py = int(round(bx - a)), int(round(by + dy - 46))
        _, _, rux, ruy = chest[i]
        rcx, rcy = torso[i]
        if bl.get('rw'): BDE.rider_stain(f, rcx, rcy, rux, ruy)
        if away and i >= 16: under(c, _shift(f, px, py, c.shape))
        else: B.paste(c, f, px, py)
        rider_chest = (rcx + px, rcy + py)
    # a lança solta: o pé bate no chão na frente do cavalo e ela tomba para a frente
    if ln[0] in ('tomba', 'chao'):
        th = 90 if ln[0] == 'chao' else ln[1]
        zl = 3.0 * BA.LSIDE[dirn]
        bx, by = HD3.ProjA(ang, G, CX)(LANCE_BUTT, 0.5, zl)
        d, L = BA.screen_dir(pj, dirn, th, 0.0)
        tmp = c.copy()
        BA.lance_screen(tmp, (bx, int(round(by))), d, LANCE_LEN * L, 0.0, pennant=ln[0] != 'chao', sway=1.0, phase=1.0)
        m = np.any(tmp != c, axis=-1)
        if pj.depth(LANCE_BUTT, 0.0, zl) > 0:               # o pé dela fica atrás do cavalo: ela passa por trás
            m &= c[..., 3] < 255
        c[m] = tmp[m]
    if bl.get('spray') and dirn != 'n': BDE.spray(c, hx_, hy_, bl['spray'])
    if 'rdrops' in bl and rider_chest is not None:
        x, y = rider_chest
        bx_, by_ = -fwd[0], -fwd[1]
        n = math.hypot(bx_, by_) or 1; bx_, by_ = bx_ / n, by_ / n
        pts = {0: [5, 7, 6, 9, 8], 1: [3, 5, 4], 2: [3, 6, 5, 8]}[bl['rdrops']]
        for j, r in enumerate(pts):
            jit = (-1, 0, 1, -2, 1)[j % 5]
            BDE._put(c, x + bx_ * r - by_ * jit, y + by_ * r + bx_ * jit - 1, BDE.BL_HI if j % 2 == 0 else BDE.BL_MID, only_empty=True)
    lay = np.zeros_like(c)
    if bl.get('hpool') and not fb:
        gx, gy = HD3.ProjA(ang, G, CX)(*(hz.body[2][0][0] + 4.0, 0.0, 0.0))
        pool(lay, gx - 1, gy + 0.4, bl['hpool'], gx, ((-0.75, 0.55), (-1.15, 0.6)))
    if bl.get('rpool') and rider_chest is not None:
        pool(lay, rider_chest[0] + 3, rider_chest[1] + 4.4, bl['rpool'], rider_chest[0] + 1, ((0.6, 0.6),))
    under(c, lay)
    return c


class _Off:
    """Projeção deslocada para uma tela com folga (o que cai fora do quadro não dá a volta no índice)."""
    def __init__(self, pj, o):
        self.pj, self.o = pj, o
        self.fu, self.fv, self.zu, self.zv = pj.fu, pj.fv, pj.zu, pj.zv

    def __call__(self, x, y, z):
        X, Y = self.pj(x, y, z)
        return (X + self.o, Y + self.o)


def on_padded(c, fn, pj, o=40):
    big = np.zeros((c.shape[0] + 2 * o, c.shape[1] + 2 * o, 4), np.uint8)
    big[o:-o, o:-o] = c
    fn(big, _Off(pj, o))
    c[...] = big[o:-o, o:-o]


def _shift(img, x, y, shape):
    out = np.zeros(shape, np.uint8)
    B.paste(out, img, x, y)
    return out


def death(dirn, coat='murzelo'):
    if dirn == 'e': return BDE.death(coat)
    idle0 = pickle.load(open(SP + '/batedor_idle_8dir.pkl', 'rb'))[dirn][0]
    return [frame(dirn, k, coat, idle0) for k in range(len(TL))]
