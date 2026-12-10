"""Batedor atacando nas direções novas ('se', 's', 'ne', 'n'): a mesma estocada do perfil aprovado
(batedor_atk: recua e ergue, arma a lança para trás e para baixo, dispara num quadro com rastro,
acerta com faíscas, segura e recolhe; o cavalo abaixa a cabeça), agora para onde o rosto olha.

A lança é pensada em 3D: inclinação para a frente (theta, 0 = em pé, 90 = deitada para a frente),
um pouco para fora no parado e um pouco cruzada por cima do cavalo na estocada (sigma), projetada
com a mesma câmera do cavalo.  A lança de elite é desenhada na tela com as rotinas do perfil
(lance_any / elite_lance), espelhando o quadro quando ela aponta para a esquerda ou desce íngreme.
O tronco do cavaleiro (do peito para cima) inclina na direção do golpe; braço e mão vão junto.
Quadro de 80x80 como o ataque de perfil (o de 64 com 8 colunas de cada lado e 16 linhas em cima)."""
import math
import numpy as np
import troops as T
import batedor_r3 as B
import horse3 as H3
import horse_death  # registra a pelagem 'murzelo'
import horse25d as H25
import horse_fb as HFB
import batedor_se as BS
import batedor_dirs as BD
from warrior import rgb

SIZE = 80
G, CX = 72, 37.0
KV = H25.KV
LSIDE = {'se': -1, 'ne': -1, 's': 1, 'n': 1}          # lado (sinal de z) da mão da lança
IDLE_K = {'se': BS.LANCE_K, 's': -0.16, 'n': 0.12, 'ne': -0.16}
TH_IDLE = 10.0
SIG_T = {'se': 0.0, 'ne': 0.0, 's': -0.30, 'n': 0.25}    # de frente a estocada cruza por cima do cavalo; de costas sai ao lado do capacete
# de frente/costas a inclinação para a frente quase não aparece (a lança vira um ponto): a lança armada
# vai para trás e para fora, e o recolher fica mais em pé  (quadro: (theta, sigma))
OVR = {'s': {2: (-12, 0.40), 3: (-12, 0.40), 8: (20, 0.20)}, 'n': {2: (-12, 0.35), 3: (-12, 0.35), 8: (20, 0.20)}}
BOOST = {'se': 1.0, 'ne': 1.0, 's': 1.1, 'n': 1.3}        # de frente/costas a estocada encurta muito: um pouco mais longa

# quadro: (theta, frente, trás, inclinação do tronco, cabeça do cavalo, brisa, efeito, fase do sigma)
SEQ = [
    (TH_IDLE,       28.5, 12.0, 0, 0.05, 0.0, None, 'i'),
    (TH_IDLE - 8,   27.0, 13.0, -1, 0.05, 0.5, None, 'i'),     # recua e ergue
    (40,            23.0, 17.0, -1, 0.10, 1.0, None, 'h'),     # armada: desliza para trás e desce
    (40,            23.0, 17.0, -1, 0.15, 1.0, None, 'h'),     # segura a tensão
    (100,           26.0, 5.0, 1, 0.45, 0.0, 'rastro', 't'),   # dispara
    (102,           29.0, 4.0, 2, 0.70, 0.0, 'acerto', 't'),   # acerta
    (102,           29.0, 4.0, 2, 0.70, 0.0, 'acerto2', 't'),
    (102,           28.0, 4.5, 2, 0.55, 0.0, None, 't'),       # segura o golpe
    (62,            27.0, 9.0, 1, 0.25, 0.0, None, 'h'),       # recolhe
    (TH_IDLE + 10,  28.0, 11.0, 0, 0.10, 0.5, None, 'i'),
]


def screen_dir(pj, dirn, th, sig):
    """Direção da lança na tela (unitária) e quanto 1 unidade dela anda na tela."""
    t = math.radians(th)
    x, y, z = math.sin(t), math.cos(t), sig * LSIDE[dirn]
    n = math.sqrt(x * x + y * y + z * z); x, y, z = x / n, y / n, z / n
    du = x * pj.fu + z * pj.zu
    dv = x * pj.fv + z * pj.zv
    dy = -y - dv * KV
    L = math.hypot(du, dy)
    return (du / L, dy / L), L


def sigma_idle(pj, dirn):
    """sigma do parado: a lança fica com a mesma inclinação na tela do Batedor parado."""
    best = None
    for s in np.linspace(-1.0, 1.0, 401):
        (dx, dy), _ = screen_dir(pj, dirn, TH_IDLE, s)
        err = abs(dx / -dy - IDLE_K[dirn])
        if best is None or err < best[0]: best = (err, s)
    return best[1]


def lance_screen(c, grip, d, front, back, keep=(), pennant=True, sway=0.0, phase=0.0):
    """Lança de elite com a ponta na direção d (tela).  lance_any só sabe apontar para a direita
    (de em pé até um pouco para baixo): espelha o quadro quando ela aponta para a esquerda ou desce
    íngreme (aí sem flâmula).  Devolve a ponta na tela."""
    dx, dy = d
    H, W = c.shape[:2]
    fh = dx < 0
    fv = dy > 0 and abs(dy) > abs(dx)
    work = c
    gx, gy = grip
    kp = list(keep)
    if fh:
        work = work[:, ::-1]; gx = W - 2 - gx; dx = -dx; kp = [(y, W - 1 - x) for y, x in kp]
    if fv:
        work = work[::-1, :]; gy = H - 1 - gy; dy = -dy; kp = [(H - 1 - y, x) for y, x in kp]; pennant = False
    work = np.ascontiguousarray(work)
    ang = math.degrees(math.atan2(dx, -dy))
    B.lance_any(work, (gx, gy), ang, front, back, pennant=pennant, keep=kp, sway=sway, phase=phase)
    if fv: work = work[::-1, :]
    if fh: work = work[:, ::-1]
    c[...] = work
    return (grip[0] + 1 + d[0] * front, grip[1] + d[1] * front)


def lean_rider(rid, lx, ly, split=29 + BS.HEADROOM):
    """Do peito para cima (linhas < split) anda (lx, ly); cintura, cinto e pernas ficam."""
    out = np.zeros_like(rid)
    out[split - 1:] = rid[split - 1:]                    # a linha de cima da cintura fica como ponte
    up = rid.copy(); up[split - 1:] = 0
    ys, xs = np.nonzero(up[..., 3])
    for y, x in zip(ys, xs):
        Y, X = y + ly, x + lx
        if 0 <= Y < out.shape[0] and 0 <= X < out.shape[1]: out[Y, X] = up[y, x]
    # tronco subindo (ly < 0) deixa um buraco: estica a última linha do peito para fechar
    for Y in range(split - 1 + ly, split - 1):
        src = rid[split - 2]
        for x in np.nonzero(src[..., 3])[0]:
            X = x + lx
            if 0 <= X < out.shape[1] and out[Y, X, 3] == 0: out[Y, X] = src[x]
    return out


def setup():
    """Moldura de 80 nos módulos do 'se' e das outras direções."""
    BS.W = BS.Hh = SIZE; BS.G = G; BS.CX = CX
    BD.W = BD.Hh = SIZE; BD.G = G; BD.CX = CX


def frame(dirn, k, coat='murzelo'):
    setup()
    th, front, back, lean, hd, sw, fx, ph = SEQ[k]
    pose = dict(H3.idle_poses(10)[k % 10]); pose['head'] = hd
    if dirn == 'se':
        c, pj = H25.render('se', pose, coat=coat, W=SIZE, H=SIZE, G=G, CX=CX)
        BS.saddle_se(c, pj)
        rid, (hx, hy), hand = BS.rider_se()
    elif dirn == 'ne':
        c, pj = H25.render('ne', pose, coat=coat, W=SIZE, H=SIZE, G=G, CX=CX)
        BD.saddle(c, pj, 4.9)
        rid, (hx, hy), hand = BD.rider_ne()
    else:
        c, pj = HFB.render(dirn, pose, coat=coat, W=SIZE, H=SIZE, G=G, CX=CX)
        BD.saddle_fb(c, pj)
        rid, (hx, hy), hand = (BD.rider_s if dirn == 's' else BD.rider_n)()
    horse = c.copy()
    # tronco inclinado na direção do golpe (para onde o rosto olha)
    (fx_, fy_), _ = screen_dir(pj, dirn, 90, 0.0)
    lx = int(round(lean * fx_)); ly = int(round(lean * fy_ * 0.8))
    if lean: rid = lean_rider(rid, lx, ly)
    sx, sy = pj(-3.0, BS.SEAT_H, 0.0)
    ox, oy = int(round(sx - hx)), int(round(sy - hy))
    grip = (hand[0] + ox + lx, hand[1] + oy + ly)
    si = sigma_idle(pj, dirn)
    sig = si if ph == 'i' else SIG_T[dirn] if ph == 't' else 0.5 * (si + SIG_T[dirn])
    if k in OVR.get(dirn, {}): th, sig = OVR[dirn][k]
    d, L = screen_dir(pj, dirn, th, sig)
    fl, bl = front * L * BOOST[dirn] if th > 45 else front * L, back * L
    gi = (grip[0], int(round(grip[1])))
    upright = th <= 45
    phase = k / len(SEQ) * 2 * math.pi

    def keep_hand():
        return [(y, x) for y in range(gi[1] - 2, gi[1] + 3) for x in range(int(gi[0]) - 2, int(gi[0]) + 3)
                if 0 <= y < SIZE and 0 <= x < SIZE and c[y, x, 3] and rgb(c, y, x) in B.SKINSET]

    if dirn in ('n', 'ne'):                              # de costas: a lança passa atrás do corpo
        tip = lance_screen(c, gi, d, fl, bl, pennant=True, sway=sw, phase=phase)
        B.paste(c, rid, ox, oy)
    elif dirn == 's':
        B.paste(c, rid, ox, oy)
        head, _ = HFB.render('s', pose, coat=coat, W=SIZE, H=SIZE, G=G, CX=CX, shadow=False, only=('neck', 'ears', 'head'))
        m = head[..., 3] == 255
        if upright:                                      # parado: a cabeça do cavalo fica na frente da lança
            tip = lance_screen(c, gi, d, fl, bl, keep_hand(), pennant=True, sway=sw, phase=phase)
            c[m] = head[m]
        else:                                            # estocada: a lança vem para a câmera, na frente de tudo
            c[m] = head[m]
            tip = lance_screen(c, gi, d, fl, bl, keep_hand(), pennant=True, sway=sw, phase=phase)
    else:                                                # 'se'
        B.paste(c, rid, ox, oy)
        before = c.copy()
        tip = lance_screen(c, gi, d, fl, bl, keep_hand(), pennant=True, sway=sw, phase=phase)
        if upright:                                      # como no parado: abaixo da mão o pescoço do cavalo fica na frente
            hp = horse[..., 3] == 255
            for y in range(gi[1] + 2, SIZE):
                for x in range(SIZE):
                    if hp[y, x] and np.any(c[y, x] != before[y, x]): c[y, x] = before[y, x]
    if fx: B.effects(c, fx, tip, d)
    return c


def attack(dirn):
    if dirn == 'e':
        import pickle
        return pickle.load(open(r"C:/Users/Usuario/Dominium/art/geradores/tropas/dados/atk3.pkl", 'rb'))
    return [frame(dirn, k) for k in range(len(SEQ))]
