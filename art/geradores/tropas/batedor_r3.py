"""Batedor v4 (perfil, olhando para a direita): couraça de escamas de bronze redesenhada limpa,
luz de cima-esquerda como no resto da arte; capinha curta na cor do time; penacho em curva;
ombreira de escamas; cinto de bronze com tiras de couro (pteruges); coxa, greva e bota.
Cabeça e braço são os do aldeão (braço girado 90° para a frente, segurando a lança)."""
import math
import numpy as np
import troops as T
import roman as R
import roman_anim2 as V2
import archer as AR
import archer_atk2 as A2
import horse3 as H3
from warrior import rgb, TEAM

OUTL = (32, 32, 32)
SC = [(84, 46, 30), (138, 84, 38), (190, 128, 46), (226, 176, 80), (246, 218, 140)]   # bronze: fundo..brilho
GREAVE = [(90, 96, 108), (150, 158, 170), (208, 214, 224)]
BOOT = [(52, 28, 39), (90, 52, 39), (130, 80, 52)]
PANTS = [(58, 32, 40), (88, 50, 56), (116, 70, 72)]
SKINSET = set(T.SKINS) | {(150, 73, 76), (189, 104, 96), (166, 78, 81), (207, 123, 105), (174, 88, 87), (197, 115, 102), (133, 65, 71)}
ARM_E = (30, 34, 31, 43)

TORSO = {            # linha: (x0, x1) do recheio (o contorno fica fora)
    33: (32, 37), 34: (31, 39), 35: (30, 40), 36: (30, 40), 37: (30, 40), 38: (30, 39), 39: (30, 39), 40: (30, 39)}
BELT = 41


def scale_tone(x, y, x0, x1, y0):
    """Escamas em fileiras de 2 linhas desencontradas: a linha de cima de cada fileira é a borda
    clara das escamas, a de baixo a sombra; a cada 3 px a junta entre escamas.  Luz de cima-esquerda:
    as costas um tom acima, a frente e a parte de baixo um tom abaixo."""
    b = (y - y0) // 2; r = (y - y0) % 2
    gap = (x + (b % 2) * 2) % 3 == 0
    t = (x - x0) / max(1, x1 - x0)
    form = 1 if t < 0.3 else (-1 if t > 0.82 else 0)
    if y >= y0 + 6: form -= 1
    tone = (2 if gap else 3) if r == 0 else (1 if gap else 2)
    return SC[max(0, min(4, tone + form))]


def paint_outlined(f, px, over=True):
    h, w = f.shape[:2]
    for (x, y), c in px.items(): f[y, x] = (*c, 255)
    for (x, y) in px:
        for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            X, Y = x + ex, y + ey
            if (X, Y) not in px and 0 <= X < w and 0 <= Y < h and (over or not f[Y, X, 3]):
                f[Y, X] = (*OUTL, 255)


def rider(arm_dx=0):
    f = V2.base('e').copy()
    ft = AR.face_top('e')
    arm = A2.cut_block(f, ARM_E)
    f[33:, :] = 0                                                  # do pescoço para baixo é redesenhado
    f[32, :34] = 0
    h, w = f.shape[:2]
    # tronco com escamas
    px = {}
    for y, (x0, x1) in TORSO.items():
        for x in range(x0, x1 + 1): px[(x, y)] = scale_tone(x, y, 30, 40, 33)
    for x in range(30, 40): px[(x, BELT)] = R.BRASS[2] if x % 3 == 0 else R.BRASS[1]
    for x in range(30, 40):                                        # pteruges: tiras de couro com pontas de bronze
        px[(x, BELT + 1)] = AR.LEATHER[2] if x % 2 else AR.LEATHER[1]
        if x % 2: px[(x, BELT + 2)] = R.BRASS[1]
    paint_outlined(f, px)
    for x in range(30, 40):
        if x % 2 == 0: f[BELT + 2, x] = (*OUTL, 255)
    # pescoço: fecha a junção da cabeça com a gola
    for x in range(33, 38):
        if not f[32, x, 3] or rgb(f, 32, x) == OUTL: f[32, x] = (*SC[3], 255) if 34 <= x <= 36 else (*OUTL, 255)
    # braço do aldeão girado 90° para a frente; manga de escamas até o cotovelo
    rot = np.rot90(arm, 1)
    ax, ay = 33 + arm_dx, 32                                      # arm_dx: recolhe (-) ou estica (+) o braço
    pts = {}
    for i in range(rot.shape[0]):
        for j in range(rot.shape[1]):
            if rot[i, j, 3] and tuple(rot[i, j, :3]) != OUTL:
                c = tuple(int(v) for v in rot[i, j, :3])
                if c not in SKINSET: c = SC[3] if i == 1 else SC[2] if i == 2 else SC[1]
                pts[(ax + j, ay + i)] = c
    paint_outlined(f, pts)
    hx = max(x for x, y in pts); hy = round(sum(y for x, y in pts if x == hx) / len([1 for x, y in pts if x == hx]))
    # ombreira de escamas, em camadas, por cima da raiz do braço
    sh = {}
    for row, (a, b) in enumerate(((32, 35), (31, 36), (31, 36), (32, 35))):
        for x in range(a, b + 1):
            sh[(x, 31 + row)] = SC[4] if row == 0 and x < 34 else SC[3] if row in (0, 1) and (x + row) % 3 else SC[2] if row < 3 else SC[1]
    paint_outlined(f, sh)
    helmet(f)
    # capinha na cor do time: presa nos ombros, cobrindo as costas até o meio
    cape = {}
    rows = {31: (29, 32), 32: (28, 32), 33: (28, 31), 34: (27, 31), 35: (27, 31), 36: (27, 30), 37: (26, 30), 38: (26, 29)}
    for y, (a, b) in rows.items():
        for x in range(a, b + 1):
            k = x - a
            if y == max(rows): c = TEAM[3]
            elif y == 31 or (k == b - a and y < 34): c = TEAM[0]
            elif k == 0: c = TEAM[2]
            elif (x + y) % 4 == 0: c = TEAM[2]
            else: c = TEAM[1]
            cape[(x, y)] = c
    paint_outlined(f, cape)
    # perna montada: coxa (calça), joelho, greva e bota
    leg = {}
    for k in range(5):
        x = 33 + k; y = BELT + 1 + (k >= 2) + (k >= 4)
        leg[(x, y)] = PANTS[2]; leg[(x, y + 1)] = PANTS[1]
    kx, ky = 37, BELT + 4
    for y in range(ky, ky + 6):
        r = y - ky
        leg[(kx, y)] = GREAVE[2] if r < 4 else BOOT[2]
        leg[(kx + 1, y)] = GREAVE[1] if r < 4 else BOOT[1]
    leg[(kx - 1, ky + 5)] = BOOT[1]; leg[(kx + 2, ky + 5)] = BOOT[2]
    paint_outlined(f, leg)
    return f, (35, BELT), (hx, hy)


def helmet(f):
    """Capacete de cavalaria de bronze, combinando com a couraça: cúpula alta com luz de
    cima-esquerda, aba dourada com pala na testa, jugular grande na bochecha, guarda-nuca largo,
    e crista alta de crina na cor do time de frente para trás, com a cauda caindo nas costas."""
    # crina: sai do suporte em leque alto, passa por cima da cúpula e cai pela nuca em cauda
    COLS = {39: (15, 16), 38: (13, 17), 37: (12, 17), 36: (11, 17), 35: (11, 17), 34: (11, 17), 33: (12, 17),
            32: (12, 19), 31: (13, 20), 30: (14, 21), 29: (15, 23), 28: (17, 24), 27: (20, 24)}
    px = {}
    for x, (a, b) in COLS.items():
        for y in range(a, b + 1):
            if y == a: t = 0 if x <= 37 else 1                                     # ponta das cerdas, iluminada
            elif y == a + 1 and x <= 35: t = 0 if x % 2 else 1                      # brilho de cima
            elif x >= 33 and y == b: t = 2                                          # sombra junto do suporte
            elif x <= 29 and y >= b - 1: t = 2 if x % 2 else 3                      # fim da cauda
            else: t = 1 if x % 2 == 0 else 2                                        # cerdas alternadas
            px[(x, y)] = TEAM[t]
    crest = dict(px)
    for x in range(33, 38): px[(x, 18)] = R.BRASS[2] if x in (34, 36) else R.BRASS[1]      # suporte da crista
    dome = {19: (34, 37), 20: (32, 39), 21: (31, 40), 22: (31, 40), 23: (31, 40), 24: (31, 40)}
    for y, (a, b) in dome.items():
        for x in range(a, b + 1):
            d = (x - 31) / 9 + (y - 19) / 6 * 0.7
            t = 4 if d < 0.3 else 3 if d < 0.85 else 2 if d < 1.2 else 1
            if y == 22 and 32 <= x <= 39: t = max(1, t - 1)                       # friso gravado
            px[(x, y)] = SC[t]
    px.update(crest)
    for x in range(30, 42): px[(x, 25)] = R.BRASS[2] if x < 36 else R.BRASS[1]     # aba dourada
    px[(41, 24)] = R.BRASS[1]                                                      # pala da testa
    for y, (a, b) in {26: (29, 32), 27: (28, 32), 28: (28, 31)}.items():           # guarda-nuca
        for x in range(a, b + 1): px[(x, y)] = SC[3] if y == 26 else SC[2] if y == 27 else SC[1]
    for y, (a, b) in {26: (33, 35), 27: (33, 35), 28: (33, 35), 29: (34, 35), 30: (34, 35)}.items():  # jugular
        for x in range(a, b + 1):
            px[(x, y)] = SC[1] if x == b else SC[4] if (x, y) == (34, 27) else SC[3] if y < 29 else SC[2]
    h, w = f.shape[:2]
    for (x, y), c in px.items(): f[y, x] = (*c, 255)
    for (x, y) in px:
        for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            X, Y = x + ex, y + ey
            if (X, Y) in px or not (0 <= X < w and 0 <= Y < h): continue
            if f[Y, X, 3] and rgb(f, Y, X) in SKINSET: continue                  # o rosto encosta sem contorno
            f[Y, X] = (*OUTL, 255)
    for x in range(29, 34):                                                      # embaixo da nuca: cabelo/sombra
        for y in (29, 30):
            if f[y, x, 3] and rgb(f, y, x) not in SKINSET: f[y, x] = (*OUTL, 255)


def paste(c, img, x, y):
    h, w = img.shape[:2]
    for j in range(h):
        for i in range(w):
            if img[j, i, 3] and 0 <= y + j < c.shape[0] and 0 <= x + i < c.shape[1]:
                c[y + j, x + i] = img[j, i]


def saddle(c, sx, sy):
    px = {}
    for y in range(sy + 1, sy + 6):                                # manta na cor do time com borda de bronze
        k = y - sy - 1
        for x in range(sx - 6, sx + 5):
            if k == 4: px[(x, y)] = R.BRASS[2] if x % 2 == 0 else R.BRASS[1]
            elif x in (sx - 6, sx + 4): px[(x, y)] = R.BRASS[1]
            else: px[(x, y)] = TEAM[0] if k == 0 else TEAM[2] if k == 3 else TEAM[1]
    paint_outlined(c, px)
    s = {}
    for x in range(sx - 5, sx + 4): s[(x, sy)] = AR.LEATHER[2]; s[(x, sy + 1)] = AR.LEATHER[1]
    for dy in (1, 2): s[(sx + 4, sy - dy + 1)] = AR.LEATHER[3]; s[(sx - 6, sy - dy + 1)] = AR.LEATHER[2]
    paint_outlined(c, s)


STEEL = [(70, 74, 84), (110, 116, 128), (160, 168, 180), (214, 222, 230), (244, 246, 250)]


LEAF = [0.3, 0.75, 1.05, 1.35, 1.65, 1.95, 2.2, 2.35, 2.2, 1.75, 1.15]      # meia-largura da lâmina, da ponta ao alvado


def elite_lance(c, grip, k=0.45, tip_y=1, back=11, pennant=False, keep=(), sway=0.0, flag=None):
    """Lança de cavalaria de elite, montada linha a linha (ela é íngreme): haste grossa de 2 px
    (lado da luz claro), alvado e anel de latão, lâmina longa de aço em folha com nervura
    brilhante (faceta da esquerda na luz, da direita na sombra), ponteira de bronze atrás;
    opcional: flâmula na cor do time presa embaixo do anel, voando para trás.
    k = quantos px a lança anda para a direita a cada linha que sobe."""
    gx, gy = grip
    px = {}
    NB = len(LEAF)
    for y in range(tip_y, gy + back + 1):
        cx = gx + 1 + (gy - y) * k                         # meio da haste (entre os 2 px)
        x0 = int(math.floor(cx - 1))
        r = y - tip_y
        last = gy + back - y
        if r < NB:                                         # lâmina
            h = LEAF[r]; mid = int(math.floor(cx - 0.5))
            xs = [x for x in range(int(cx) - 4, int(cx) + 5) if abs(x + 0.5 - (cx - 0.5)) <= h] or [mid]
            for x in xs:
                if x == mid: t = 4 if 0 < r < NB - 1 else 3
                elif x < mid: t = 3
                elif x == xs[-1] and len(xs) > 2: t = 1
                else: t = 2
                px[(x, y)] = STEEL[t]
        elif r < NB + 2:                                   # alvado
            px[(x0, y)] = R.BRASS[2]; px[(x0 + 1, y)] = R.BRASS[1]
        elif r == NB + 2:                                  # anel
            for x, t in zip(range(x0 - 1, x0 + 3), (1, 2, 1, 0)): px[(x, y)] = R.BRASS[t]
        elif last <= 1:                                    # ponteira
            px[(x0, y)] = T.BRONZE[3]
            if last == 1: px[(x0 + 1, y)] = T.BRONZE[2]
        else:                                              # haste
            px[(x0, y)] = T.W_HI; px[(x0 + 1, y)] = T.W_MID if (y - gy) % 5 else T.W_DK
    if pennant and flag is not None:                       # andando: a flâmula voa para trás, ondulando
        y0 = tip_y + NB + 2
        x0 = int(math.floor(gx + 1 + (gy - y0) * k - 1))
        Lf = 5
        for i in range(Lf):                                # i = 0 junto da haste .. Lf-1 na ponta
            x = x0 - 1 - i
            top = y0 + round(i * 0.45 + 0.75 * math.sin(i * 1.3 - flag) * (i / (Lf - 1)))
            slope = math.cos(i * 1.15 - flag)              # pano virado para cima (luz) ou para baixo (sombra)
            for j in range(3):
                if i == Lf - 1 and j == 1: continue        # rabo de andorinha
                if j == 0: t = 0 if slope > -0.3 else 1
                elif j == 2: t = 2 if slope > -0.3 else 3
                else: t = 1 if slope > -0.3 else 2
                px.setdefault((x, top + j), TEAM[t])
    elif pennant:                                          # flâmula pendurada (parado, sem vento) na frente da haste
        y0 = tip_y + NB + 2                                # amarrada no anel
        xl = int(math.floor(gx + 1 + (gy - y0) * k - 1)) + 3
        for dy in range(4):
            y = y0 + dy
            sh = 1 if (sway >= 1 and dy >= 2) or (sway >= 0.5 and dy >= 3) else 0    # a brisa empurra a barra do pano
            for i, x in enumerate(range(xl + sh, xl + sh + 3)):
                if dy == 3 and i == 1: continue                            # rabo de andorinha
                if dy == 0: t = 0
                elif dy == 3 or i == 2: t = 2
                elif i == 1 and dy == 1: t = 2                             # dobra do pano
                else: t = 1
                px.setdefault((x, y), TEAM[t])
    before = c.copy()
    paint_outlined(c, px)
    for (y, x) in keep: c[y, x] = before[y, x]


def lance_any(c, grip, ang, front, back, pennant=True, keep=(), sway=0.0, phase=0.0):
    """A mesma lança de elite em qualquer ângulo.  ang: graus a partir da vertical (0 = em pé,
    90 = deitada apontando para a frente, >90 = apontando para a frente e para baixo).
    Íngreme (até 45°) usa a montagem por linhas (elite_lance); deitada usa a mesma montagem por
    colunas: haste de 2 px com o lado de cima claro, lâmina em folha com nervura, alvado, anel,
    ponteira.  front/back: comprimento (px) da mão até a ponta / até o pé."""
    a = math.radians(ang)
    gx, gy = grip
    d = (math.sin(a), -math.cos(a))
    if ang <= 45:
        rows_f = int(round(front * math.cos(a))); rows_b = int(round(back * math.cos(a)))
        gy = int(round(gy))
        elite_lance(c, (gx, gy), k=math.tan(a), tip_y=gy - rows_f, back=rows_b, pennant=pennant, keep=keep, sway=sway)
        return (gx + 1 + rows_f * math.tan(a), int(gy) - rows_f), d
    gy = gy - 0.5
    s = -math.cos(a) / math.sin(a)                         # quanto a lança desce a cada coluna para a frente
    xb = int(round(gx - back * math.sin(a))); xt = int(round(gx + front * math.sin(a)))
    px = {}
    NB = len(LEAF)
    ycol = {}
    for x in range(xb, xt + 1):
        cy = gy + 1 + (x - gx) * s
        y0 = int(math.floor(cy - 1)); ycol[x] = y0
        r = xt - x; last = x - xb
        if r < NB:
            h = LEAF[r]; mid = int(math.floor(cy - 0.5))
            ys = [y for y in range(int(cy) - 4, int(cy) + 5) if abs(y + 0.5 - (cy - 0.5)) <= h] or [mid]
            for y in ys:
                if y == mid: t = 4 if 0 < r < NB - 1 else 3
                elif y < mid: t = 3
                elif y == ys[-1] and len(ys) > 2: t = 1
                else: t = 2
                px[(x, y)] = STEEL[t]
        elif r < NB + 2:
            px[(x, y0)] = R.BRASS[2]; px[(x, y0 + 1)] = R.BRASS[1]
        elif r == NB + 2:
            for y, t in zip(range(y0 - 1, y0 + 3), (2, 2, 1, 0)): px[(x, y)] = R.BRASS[t]
        elif last <= 1:
            px[(x, y0)] = T.BRONZE[3]
            if last == 1: px[(x, y0 + 1)] = T.BRONZE[2]
        else:
            px[(x, y0)] = T.W_HI; px[(x, y0 + 1)] = T.W_MID if (x - int(gx)) % 5 else T.W_DK
    if pennant:                                            # a flâmula escorre para trás por baixo da haste
        xr = xt - NB - 2
        Lf = 5
        for i in range(Lf):
            x = xr - 1 - i
            if x not in ycol: break
            top = ycol[x] + 3 + round(i * 0.3 + 0.6 * math.sin(i * 1.3 - phase) * (i / (Lf - 1)))
            for j in range(3):
                if i == Lf - 1 and j == 1: continue
                if i == 0 and j == 0: continue             # o canto preso no anel
                t = 0 if j == 0 else 2 if j == 2 else 1
                px.setdefault((x, top + j - 1), TEAM[t])
    before = c.copy()
    paint_outlined(c, px)
    for (y, x) in keep: c[y, x] = before[y, x]
    return (xt + 0.5, gy + 1 + (xt - gx) * s - 0.5), d


SPARK = [(255, 255, 255), (255, 244, 196), (246, 218, 140), (234, 168, 70)]


def effects(c, fx, tip, d):
    """Efeitos do golpe, por cima de tudo e sem contorno (como os do resto do jogo):
    'rastro'  linhas de velocidade atrás da lâmina, paralelas à lança;
    'acerto'  estrela de faíscas na ponta (raios em cruz e diagonais);
    'acerto2' a mesma estrela apagando (só o miolo e a cruz curta)."""
    tx, ty = tip; dx, dy = d
    nx, ny = -dy, dx                                       # perpendicular
    h, w = c.shape[:2]
    def put(x, y, col, a=255):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < w and 0 <= y < h:
            if a < 255 and c[y, x, 3] == 255:              # por cima do desenho o rastro clareia o que está embaixo
                f_ = a / 255 * 0.6
                c[y, x, :3] = [int(c[y, x, i] * (1 - f_) + col[i] * f_) for i in range(3)]
                return
            c[y, x] = (*col, a)
    if fx == 'rastro':
        for off, L0, L1, col in ((-3.0, 12, 22, STEEL[3]), (3.0, 13, 21, STEEL[3]), (-5.5, 16, 24, STEEL[2]), (5.5, 17, 23, STEEL[2])):
            for t in range(L0, L1):
                put(tx - dx * t + nx * off, ty - dy * t + ny * off, col, 200 if t < (L0 + L1) / 2 else 130)
    elif fx in ('acerto', 'acerto2'):
        cx, cy = tx + dx * 1.5, ty + dy * 1.5
        big = fx == 'acerto'
        put(cx, cy, SPARK[0])
        for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for k in range(1, 5 if big else 3):
                put(cx + ex * k, cy + ey * k, SPARK[min(3, k - 1 + (0 if big else 1))])
        if big:
            for ex, ey in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
                for k in range(1, 3):
                    put(cx + ex * k, cy + ey * k, SPARK[k])
            for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                put(cx + ex * 5 + ey, cy + ey * 5 + ex, SPARK[3])        # fagulhas soltas


def compose(horse=None, HX=6, HY=20, seat=(18, 15), lance='elite', pennant=True, rider_dy=0, sway=0.0, flag=None, lance_k=0.45, arm_dx=0, lance_pose=None, phase=0.0, lean=0, fx=None, W=64, H=64):
    if horse is None: horse = H3.render(H3.horse(H3.idle_poses(10)[0]), mirror=False)
    c = np.zeros((H, W, 4), np.uint8)
    paste(c, horse, HX, HY)
    up, (wx, wy), hand = rider(arm_dx)
    if lean:                                               # o tronco inclina: ombros e cabeça andam lean, a cintura metade, a sela fica
        sh = np.zeros_like(up)
        for y in range(up.shape[0]):
            s_ = lean if y <= 36 else (int(lean / 2) if y < BELT else 0)
            sh[y] = np.roll(up[y], s_, axis=0)
        up = sh; hand = (hand[0] + lean, hand[1])
    sx, sy = HX + seat[0], HY + seat[1]
    ox, oy = sx - wx, sy - wy + rider_dy
    saddle(c, sx, sy)
    paste(c, up, ox, oy)
    hx, hy = hand[0] + ox, hand[1] + oy
    if lance == 'elite':
        keep = [(y, x) for y in range(hy - 2, hy + 3) for x in range(hx - 3, hx + 2) if c[y, x, 3] and rgb(c, y, x) in SKINSET]
        if lance_pose is not None:
            ang, front, back = lance_pose
            tip, d = lance_any(c, (hx - 1.0, hy), ang, front, back, pennant=pennant, keep=keep, sway=sway, phase=phase)
            if fx: effects(c, fx, tip, d)
            return c
        elite_lance(c, (hx - 1.0, hy), k=lance_k, tip_y=1 + rider_dy, pennant=pennant, keep=keep, sway=sway, flag=flag)
        return c
    keep = [(y, x) for y in range(hy - 2, hy + 3) for x in range(hx - 2, hx + 1) if c[y, x, 3] and rgb(c, y, x) in SKINSET]
    T.spear(c, (hx - 0.5, hy + 0.5), (0.45, -1), 8, 17, keep=keep, force_outline=True)
    return c
