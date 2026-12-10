"""Batedor na diagonal de frente ('se': andando para baixo-direita na tela), parado.

Cavalo: o cavalo B em volumes 3D (horse3d), com as mesmas medidas, cores e luz do perfil.
Cavaleiro: cabeça do aldeão andando em 'se' (a arte do jogo, que olha para baixo-direita), sem o
chapéu; capacete de bronze com crista na cor do time, couraça de escamas, cinto com pteruges,
capinha, perna montada no flanco do cavalo, e a lança de elite quase em pé do lado de perto."""
import math
import numpy as np
import troops as T
import roman as R
import archer as AR
import batedor_r3 as B
import horse3 as H3
import horse_death  # registra a pelagem 'murzelo'
import horse3d as H3D
import horse25d as H25
import helmet3d as HELM
from warrior import rgb, TEAM

OUTL = B.OUTL
SC, GREAVE, BOOT, PANTS = B.SC, B.GREAVE, B.BOOT, B.PANTS
SKINSET = B.SKINSET

W = Hh = 64
G, CX = 56, 29.0                  # chão (centro do cavalo) e coluna do meio do cavalo no quadro


# ------------------------------------------------------------------ cavaleiro (camada 48x48, mesmas coordenadas do aldeão)
def head_layer():
    """Rosto e cabelo do aldeão andando em 'se' (sem o chapéu)."""
    f = T.load_walk('se')[0]
    out = np.zeros_like(f)
    for y in range(17, 23):
        for x in range(16, 32):
            if f[y, x, 3] and rgb(f, y, x) != OUTL: out[y, x] = f[y, x]
    return out


def helmet_se(f):
    """Capacete de bronze em 3/4, tirado do capacete de perfil aprovado (helmet3d): cúpula redonda,
    aba justa em faixa (não desce nos olhos), crista com as cerdas do perfil um pouco mais baixa,
    guarda-nuca atrás; jugular de perto só na borda do rosto."""
    HELM.paint(f, HELM.render('se', (24.0, 15.0), yaw=42, crest_k=CREST_K))
    px = {}
    for y in range(17, 21):
        px[(19, y)] = SC[2] if y < 20 else SC[1]
        px[(20, y)] = SC[4] if y == 17 else SC[3] if y < 20 else SC[2]
    HELM.paint(f, px)


def helmet_se_v1(f):
    """(1ª versão, recusada) Capacete de bronze visto de 3/4 de frente (olhando para baixo-direita)."""
    px = {}
    dome = {10: (22, 27), 11: (20, 29), 12: (19, 30), 13: (19, 30), 14: (18, 30), 15: (18, 30)}
    for y, (a, b) in dome.items():
        for x in range(a, b + 1):
            d = (x - 18) / 12 + (y - 10) / 6 * 0.7
            t = 4 if d < 0.3 else 3 if d < 0.8 else 2 if d < 1.15 else 1
            if y == 13 and 20 <= x <= 29: t = max(1, t - 1)                    # friso gravado
            px[(x, y)] = SC[t]
    for x in range(18, 31): px[(x, 16)] = R.BRASS[2] if x < 25 else R.BRASS[1]  # aba dourada
    px[(31, 16)] = R.BRASS[1]; px[(30, 17)] = R.BRASS[0]                       # pala da testa (frente)
    for y, (a, b) in {15: (16, 17), 16: (15, 17), 17: (15, 18), 18: (16, 18)}.items():   # guarda-nuca (atrás, à esquerda)
        for x in range(a, b + 1): px[(x, y)] = SC[3] if y <= 16 else SC[2] if y == 17 else SC[1]
    for y, (a, b) in {17: (19, 21), 18: (19, 21), 19: (19, 21), 20: (20, 21), 21: (20, 21)}.items():  # jugular de perto
        for x in range(a, b + 1):
            px[(x, y)] = SC[1] if x == a and y > 18 else SC[4] if (x, y) == (20, 18) else SC[3] if y < 20 else SC[2]
    for y in (17, 18, 19): px[(30, y)] = SC[1]                                  # jugular de longe (só a borda)
    # crista: suporte no alto da cúpula e crina da frente (direita) para trás, caindo pela nuca (esquerda)
    COLS = {28: (6, 8), 27: (4, 9), 26: (3, 9), 25: (3, 9), 24: (3, 9), 23: (3, 9), 22: (4, 9), 21: (5, 10),
            20: (6, 11), 19: (7, 13), 18: (9, 15), 17: (11, 16)}
    crest = {}
    for x, (a, b) in COLS.items():
        for y in range(a, b + 1):
            if y == a: t = 0 if x >= 23 else 1
            elif y == a + 1 and x >= 24: t = 0 if x % 2 else 1
            elif x <= 18 and y >= b - 1: t = 2 if x % 2 else 3
            elif y == b and x >= 21: t = 2
            else: t = 1 if x % 2 == 0 else 2
            crest[(x, y)] = TEAM[t]
    for x in range(21, 28): px[(x, 9 + (x < 23))] = R.BRASS[2] if x % 2 else R.BRASS[1]   # suporte
    px.update(crest)
    h, w = f.shape[:2]
    for (x, y), c in px.items(): f[y, x] = (*c, 255)
    for (x, y) in px:
        for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            X, Y = x + ex, y + ey
            if (X, Y) in px or not (0 <= X < w and 0 <= Y < h): continue
            if f[Y, X, 3] and rgb(f, Y, X) in SKINSET: continue
            f[Y, X] = (*OUTL, 255)


# rosto em 3/4 (paleta de pele do aldeão): faixa de sombra sob a aba, olho de perto (branco + pupila),
# olho de longe, nariz para a direita, boca pequena e queixo; pescoço na sombra acima da gola
FACE_SE = {
    17: '.0TT00T0',
    18: '.12WP33p1',
    19: '.1233321',
    20: '.0123MM1',
    21: '..01221',
}
FACE_X0 = 20


def face_se(f):
    S = R.SKIN
    key = {'0': S[0], '1': S[1], '2': S[2], '3': S[3], 'W': (252, 254, 254), 'P': OUTL, 'p': (20, 42, 26),
           'T': (133, 65, 71), 'M': (189, 104, 96)}
    xs = []
    for y, row in FACE_SE.items():
        for i, ch in enumerate(row):
            if ch in key: f[y, FACE_X0 + i] = (*key[ch], 255); xs.append(FACE_X0 + i)
    right = max(xs)
    for y in range(17, 21): f[y, right + 1] = (*OUTL, 255)
    f[21, FACE_X0 + 1] = (*OUTL, 255); f[21, FACE_X0 + 7] = (*OUTL, 255)
    for x in range(FACE_X0 + 2, FACE_X0 + 7): f[22, x] = (*OUTL, 255)


def rider_se():
    f = head_layer()
    px = {}
    # tronco de escamas (3/4): costas/lado de perto iluminados à esquerda, frente de longe mais escura
    TOR = {22: (21, 27), 23: (19, 29), 24: (19, 29), 25: (19, 29), 26: (19, 29), 27: (19, 29), 28: (20, 29), 29: (20, 29)}
    for y, (a, b) in TOR.items():
        for x in range(a, b + 1): px[(x, y)] = B.scale_tone(x, y, 19, 29, 22)
    for x in range(23, 26): px[(x, 22)] = SC[3]                                 # gola
    BELT = 30
    for x in range(20, 30): px[(x, BELT)] = R.BRASS[2] if x % 3 == 0 else R.BRASS[1]
    for x in range(20, 30):
        px[(x, BELT + 1)] = AR.LEATHER[2] if x % 2 else AR.LEATHER[1]
        if x % 2: px[(x, BELT + 2)] = R.BRASS[1]
    # capinha: aparece atrás do ombro de perto
    for y, (a, b) in {22: (17, 19), 23: (16, 18), 24: (16, 18), 25: (16, 17), 26: (16, 17), 27: (16, 17)}.items():
        for x in range(a, b + 1): px[(x, y)] = TEAM[0] if y == 22 else TEAM[3] if y == 27 else TEAM[2] if x == a else TEAM[1]
    B.paint_outlined(f, px)
    for x in range(20, 30):
        if x % 2 == 0: f[BELT + 2, x] = (*OUTL, 255)
    # perna de perto (lado esquerdo da tela): a coxa aponta para a frente (encurtada), o joelho e a
    # greva descem pelo flanco do cavalo, bota embaixo da manta
    leg = {}
    for y, (a_, b_) in {32: (19, 22), 33: (19, 22), 34: (19, 21)}.items():
        for x in range(a_, b_ + 1): leg[(x, y)] = PANTS[2] if x < 21 else PANTS[1]
    for y in range(35, 39):
        leg[(19, y)] = GREAVE[2]; leg[(20, y)] = GREAVE[1]
    for x, col in ((18, BOOT[1]), (19, BOOT[2]), (20, BOOT[2]), (21, BOOT[1])): leg[(x, 39)] = col; leg[(x, 40)] = BOOT[1] if x > 18 else BOOT[0]
    B.paint_outlined(f, leg)
    # braço de perto (à esquerda): ombreira de escamas, manga, antebraço para a frente e mão na rédea
    arm = {}
    for y, (a_, b_) in {22: (17, 20), 23: (16, 20), 24: (16, 20), 25: (17, 20)}.items():
        for x in range(a_, b_ + 1): arm[(x, y)] = SC[4] if y == 22 and x < 19 else SC[3] if y < 24 else SC[2]
    for y in (26, 27): arm[(17, y)] = SC[2]; arm[(18, y)] = SC[1]
    arm[(18, 28)] = R.SKIN[2]; arm[(19, 28)] = R.SKIN[1]
    for (x, y), col in {(19, 29): R.SKIN[3], (20, 29): R.SKIN[2], (21, 29): R.SKIN[1], (20, 30): R.SKIN[1]}.items(): arm[(x, y)] = col
    B.paint_outlined(f, arm)
    # braço de longe (à direita): ombreira, braço e a mão fechada na lança, na frente do ombro
    far = {}
    for y, (a_, b_) in {22: (28, 30), 23: (29, 31), 24: (29, 31)}.items():
        for x in range(a_, b_ + 1): far[(x, y)] = SC[3] if y == 22 else SC[2] if x < 31 else SC[1]
    for y in (25, 26): far[(30, y)] = SC[1]; far[(31, y)] = SC[0]
    for (x, y), col in {(30, 27): R.SKIN[2], (31, 27): R.SKIN[1], (32, 27): R.SKIN[1], (30, 28): R.SKIN[1], (31, 28): R.SKIN[0], (32, 28): R.SKIN[0]}.items():
        far[(x, y)] = col
    B.paint_outlined(f, far)
    face_se(f)
    helmet_se(f)
    return f, (24, 32), (31, 27.5)          # camada, assento (meio do quadril), mão da lança (a de longe)


# ------------------------------------------------------------------ sela no lombo (em 3D, projetada)
HEADROOM = 6


def headroom(fn):
    """A crista passa do topo da tela de 48 do cavaleiro: refaz o cavaleiro com HEADROOM linhas a mais
    em cima, pintando ali só o pedaço do capacete que ficava de fora (o resto não muda)."""
    def wrap():
        rec, orig = [], HELM.paint
        def rp(f, px):
            rec.append(dict(px)); orig(f, px)
        HELM.paint = rp
        try:
            rid, (hx, hy), hand = fn()
        finally:
            HELM.paint = orig
        P = HEADROOM
        big = np.zeros((rid.shape[0] + P, rid.shape[1], 4), np.uint8)
        tmp = big.copy()
        for px in rec: orig(tmp, {(x, y + P): c for (x, y), c in px.items()})
        big[:P] = tmp[:P]; big[P:] = rid
        return big, (hx, hy + P), (hand[0], hand[1] + P)
    wrap.__name__ = fn.__name__
    return wrap


rider_se = headroom(rider_se)


def saddle_se(c, proj):
    """Manta na cor do time pendurada no flanco de perto, borda de bronze; couro da sela em cima."""
    px = {}
    for xi in np.arange(-10.0, 1.51, 0.25):
        for h in np.arange(18.25, 25.01, 0.25):
            z = 4.9 if h < 23.5 else 4.9 - (h - 23.5) * 2.2           # dobra por cima do lombo
            X, Y = proj(xi, h, z)
            k = 25.0 - h
            if h <= 18.75: col = R.BRASS[2] if int(math.floor(X)) % 2 == 0 else R.BRASS[1]
            elif xi <= -9.75 or xi >= 1.25: col = R.BRASS[1]
            else: col = TEAM[0] if k < 1.2 else TEAM[2] if h < 20.0 else TEAM[1]
            px[(int(math.floor(X)), int(math.floor(Y)))] = col
    B.paint_outlined(c, px)
    s = {}
    for xi in np.arange(-8.0, 0.01, 0.25):
        for z in np.arange(-3.0, 4.6, 0.25):
            X, Y = proj(xi, 25.2 + 0.15 * (z < 0), z)
            s[(int(math.floor(X)), int(math.floor(Y)))] = AR.LEATHER[2] if z > 0 else AR.LEATHER[1]
    B.paint_outlined(c, s)


def compose(coat='murzelo', pose=None, rider_dy=0, sway=0.0, flag=None, lance_k=None):
    """rider_dy: o cavaleiro afunda na sela; sway: brisa na flâmula parada; flag: fase da flâmula voando (andando)."""
    pose = pose or H3.idle_poses()[0]
    c, proj = H25.render('se', pose, coat=coat, W=W, H=Hh, G=G, CX=CX)
    horse_px = c[..., 3] == 255
    saddle_se(c, proj)
    rid, (hx, hy), hand = rider_se()
    sx, sy = proj(-3.0, SEAT_H, 0.0)
    ox, oy = int(round(sx - hx)), int(round(sy - hy)) + rider_dy
    B.paste(c, rid, ox, oy)
    grip = (hand[0] + ox, hand[1] + oy)
    keep = [(y, x) for y in range(int(grip[1]) - 2, int(grip[1]) + 3) for x in range(int(grip[0]) - 2, int(grip[0]) + 3)
            if c[y, x, 3] and rgb(c, y, x) in SKINSET]
    before = c.copy()
    B.elite_lance(c, (grip[0], int(grip[1])), k=LANCE_K if lance_k is None else lance_k, tip_y=LANCE_TIP + rider_dy, back=13,
                  pennant=True, keep=keep, sway=sway, flag=flag)
    rmask = np.zeros(c.shape[:2], bool)                     # onde está o cavaleiro
    h_, w_ = rid.shape[:2]
    ys, xs = np.nonzero(rid[..., 3])
    ok = (ys + oy >= 0) & (ys + oy < Hh) & (xs + ox >= 0) & (xs + ox < W)
    rmask[ys[ok] + oy, xs[ok] + ox] = True
    for y in range(0, int(grip[1]) - 1):                    # acima da mão: a flâmula voando para trás passa atrás da cabeça
        for x in range(W):
            if rmask[y, x] and np.any(c[y, x] != before[y, x]): c[y, x] = before[y, x]
    for y in range(int(grip[1]) + 2, Hh):                   # abaixo da mão: o pescoço/peito do cavalo fica na frente
        for x in range(W):
            if horse_px[y, x] and np.any(c[y, x] != before[y, x]): c[y, x] = before[y, x]
    return c, grip, proj


LANCE_K = 0.12
LANCE_TIP = 1                     # linha da ponta da lança (no quadro de 72 do batedor_dirs: 9)
CREST_K = 0.75                    # crista um pouco mais baixa que a do perfil: cabe no quadro de 64
SEAT_H = 24.5                     # assento (1 linha mais fundo na sela que a 1ª versão)
