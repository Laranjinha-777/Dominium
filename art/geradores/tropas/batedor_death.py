"""Morte do Batedor (de perfil): o cavalo se assusta, ajoelha, deita de peito e larga o pescoço no
chão; o cavaleiro dá um tranco para trás, é jogado para a frente por cima do pescoço e cai no chão
na frente do cavalo, com o MESMO tombo do aldeão usado nas mortes do Lanceiro e do Arqueiro, vestido
como o Batedor (escamas de bronze, cinto, tiras de couro, calça escura, botas e o capacete de crista
girando junto com a cabeça).  A lança escapa da mão, tomba e fica no chão."""
import math
import numpy as np
import troops as T
import roman as R
import death as DT
import roman_anim2 as V2
import batedor_r3 as B
from warrior import rgb, SHIRT, TEAM

OUTL = DT.OUTL
BASE2DEATH = (-3, -1)          # quadro do aldeão de perfil (72x58) -> quadro da morte do aldeão (64x64)


def helmet_pts():
    """O capacete do Batedor como pixels (com contorno), nas coordenadas do quadro 0 da morte."""
    f = np.zeros_like(V2.base('e'))
    B.helmet(f)
    dx, dy = BASE2DEATH
    return {(x + dx, y + dy): rgb(f, y, x) for y, x in zip(*np.where(f[..., 3] == 255))}


def dress(f, C, hm, knee_u):
    (hx, hy), (fx, fy) = DT.axis(f, hm)
    ax, ay = fx - hx, fy - hy; n = math.hypot(ax, ay); ax, ay = ax / n, ay / n
    out = f.copy()
    for y, x in zip(*np.where(f[..., 3] == 255)):
        if hm[y, x]: continue
        c = rgb(f, y, x)
        u = (x + 0.5 - hx) * ax + (y + 0.5 - hy) * ay
        v = (x + 0.5 - hx) * -ay + (y + 0.5 - hy) * ax
        wu = u - C['waist']
        if c in SHIRT or c in TEAM:
            sh = DT.SHADE[c] if c in SHIRT else DT.TSH[c]
            if wu < 0:                                     # couraça de escamas (e as mangas)
                r = int(math.floor(u - C['stop'])); b = r // 2
                gap = (int(math.floor(v)) + (b % 2) * 2) % 3 == 0
                t = (2 if gap else 3) if r % 2 == 0 else (1 if gap else 2)
                col = B.SC[max(0, min(4, t + sh - 2))]
            elif wu < 1.5: col = R.BRASS[2] if (x + y) % 3 == 0 else R.BRASS[1]          # cinto
            elif wu < 3.5: col = T.LEATHER[2] if (x + y) % 2 else R.BRASS[1]               # tiras de couro
            elif u < knee_u: col = B.PANTS[max(0, min(2, sh - 1))]                          # calça
            else: col = B.GREAVE[max(0, min(2, sh - 1))]                                    # greva
            out[y, x] = (*col, 255)
        elif c in R.BOOTC:
            out[y, x] = (*(B.BOOT[0] if c in ((67, 41, 36), (81, 49, 37)) else B.BOOT[1] if c in ((90, 52, 39), (101, 59, 43)) else B.BOOT[2]), 255)
        elif c in ((217, 150, 49), (234, 166, 50)):
            out[y, x] = (*R.BRASS[2], 255)
    return out


CHEST = {}                     # quadro do aldeão -> (x, y, eixo) do meio do peito
TORSO = {}                     # quadro do aldeão -> centro das escamas da couraça
SCSET = set(B.SC)


def rider_frames(idx):
    """Quadros idx da morte do aldeão (de perfil, 'e'), vestidos de Batedor."""
    fr = DT.frames('e')
    C = DT.calib('e')
    helm = helmet_pts()
    h0 = DT.hat_mask(fr[0]); hy0, hx0 = np.argwhere(h0).mean(0)
    a0 = DT.tilt(fr[0], h0)
    (_, _), (fx0, fy0) = DT.axis(fr[0], h0)
    knee_u = C['waist'] + 0.55 * (math.hypot(fx0 - hx0, fy0 - hy0) - C['waist'])
    out = []
    for i in idx:
        f = np.pad(fr[i], ((0, 8), (0, 20), (0, 0)))     # folga à direita/embaixo: a crista girada não é cortada
        hm = DT.hat_mask(f)
        img = dress(f, C, hm, knee_u)
        sc = np.array([(x, y) for y, x in zip(*np.where(img[..., 3] == 255)) if not hm[y, x] and rgb(img, y, x) in SCSET])
        TORSO[i] = tuple(sc.mean(0) + 0.5)
        cut = DT.hat_with_outline(f, hm)
        img[cut] = 0
        DT.outline_cut(img, cut)
        (hx, hy), (fx, fy) = DT.axis(f, hm)
        n_ = math.hypot(fx - hx, fy - hy); ux, uy = (fx - hx) / n_, (fy - hy) / n_
        CHEST[i] = (hx + ux * (C['waist'] - 4.5), hy + uy * (C['waist'] - 4.5), ux, uy)
        ang = DT.tilt(f, hm) - a0
        rot = DT.rotsprite(helm, ang, (hx0, hy0))
        h, w = img.shape[:2]
        for (x, y), c in rot.items():
            X, Y = int(round(x + hx - hx0)), int(round(y + hy - hy0))
            if 0 <= X < w and 0 <= Y < h:
                if c == OUTL and img[Y, X, 3] == 255 and rgb(img, Y, X) != OUTL: continue
                img[Y, X] = (*c, 255)
        img[img[..., 3] < 255] = 0                         # sem a sombra do aldeão (o conjunto tem a sua)
        out.append(DT.fill_holes(DT.clean_outline(img)))
    return out


# ------------------------------------------------------------------ montagem
import horse3 as H3
import horse_death as HD
import horse_death_keys as K

SIZE = 120                    # quadro quadrado; o cavalo fica no mesmo lugar do parado (centro e pé)
SX, SY = SIZE // 2 - 32, 24   # deslocamento do quadro 64x64 do parado para este
X0, G = 27 + SX, 60 + SY      # origem do cavalo (meio do corpo) e linha do chão (contorno dos cascos)
SEAT = (-3, -25)              # sela, relativa ao cavalo


def drop_at(spec, x):
    df, dh = spec.get('df', 0.0), spec.get('dh', 0.0)
    t = min(1.0, max(0.0, (x + 8) / 16)); return dh + (df - dh) * t


def horse_img(spec, coat, shadow_rx):
    lay = HD.draw(spec, coat=coat, W=SIZE, H=SIZE, G=G, X0=X0)
    keys = list(lay.c)
    cx = sum(x for x, _ in keys) / len(keys) + 1
    return HD.render(lay, shadow=(cx, G - 0.5, shadow_rx, 2.6, 0.35))


def paste_under(c, img):
    m = (img[..., 3] > 0) & (c[..., 3] < 255)
    c[m] = img[m]


# quadro a quadro: pose do cavalo, sombra, cavaleiro, lança
#   cavaleiro: ('sela', braço, inclinação) ou ('voo', quadro do aldeão, dx, dy) no chão do quadro
#   lança: ('mao', ângulo, frente, trás) | ('solta', (x, y) da mão, ângulo, frente, trás) | ('chao', x0)
TIMELINE = [
    (K.KEYS[0], 14.0, ('sela', 0, 0), ('mao0',)),
    (K.KEYS[1], 14.0, ('sela', -1, -2), ('mao', 12, 27.0, 12.5)),
    (K.KEYS[2], 14.5, ('sela', 1, 2), ('tomba', 22)),
    (K.KEYS[3], 15.0, ('voo', 14, 6, -16), ('tomba', 55)),
    (K.KEYS[4], 16.0, ('voo', 15, 12, -12), ('tomba', 80)),
    (K.KEYS[5], 17.0, ('voo', 16, 17, -5), ('chao',)),
    (K.SLUMP, 18.0, ('voo', 17, 20, 2), ('chao',)),
    (K.DEAD, 18.5, ('voo', 18, 20, 2), ('chao',)),
    (K.DEAD, 18.5, ('voo', 19, 20, 2), ('chao',)),
    (K.DEAD, 18.5, ('voo', 21, 20, 2), ('chao',)),
]
LANCE_BUTT = (6, 0.5)          # o pé da lança bate no chão na frente do cavalo e ela tomba para a frente
LANCE_LEN = 40.0


# ------------------------------------------------------------------ sangue (as mesmas cores das carcaças do jogo)
BL_DK, BL_POOL, BL_MID, BL_HI = (52, 28, 39), (77, 43, 50), (117, 36, 56), (165, 48, 48)
POOL_A = 235                                               # a poça deixa o chão aparecer de leve, como na carcaça
# por quadro: ferida no peito do cavalo (0-2), escorrido (px), respingo do golpe (0-2), ferida no cavaleiro,
# gotas soltas atrás dele, poça do cavalo (raio) e poça do cavaleiro (raio)
BLOOD = [
    {},
    dict(wound=1, spray=1, rw=1, rdrops=0),
    dict(wound=2, drip=2, spray=2, rw=2),
    dict(wound=2, drip=3, rw=2, rdrops=1),
    dict(wound=2, drip=4, rw=2, rdrops=2),
    dict(wound=2, drip=8, rw=1, hpool=4.0),
    dict(wound=2, drip=8, rw=1, hpool=7.0, rpool=3.0),
    dict(wound=2, drip=8, rw=1, hpool=9.0, rpool=4.5),
    dict(wound=2, drip=8, rw=1, hpool=10.5, rpool=5.5),
    dict(wound=2, drip=8, rw=1, hpool=12.0, rpool=6.5),
]
COATSET = None


def _put(c, x, y, col, only_empty=False, only=None, a=255):
    x, y = int(x), int(y)
    if not (0 <= x < c.shape[1] and 0 <= y < c.shape[0]): return
    if only_empty and c[y, x, 3] == 255: return
    if only is not None and (c[y, x, 3] != 255 or rgb(c, y, x) not in only): return
    c[y, x] = (*col, a)


def horse_wound(hz, spec):
    """O ponto da ferida: a frente do peito/pescoço do cavalo, 2 px para dentro do contorno."""
    y = int(round(G - 15.5 - 3.0 + drop_at(spec, 11.5)))
    xs = [x for x in range(X0, X0 + 20) if hz[y, x, 3] == 255 and rgb(hz, y, x) in COATSET]
    return max(xs) - 1, y


def wound_on(c, x, y, stage, drip):
    blob = ((0, 0, BL_HI), (-1, 0, BL_HI), (0, -1, BL_HI), (-1, -1, BL_HI), (-2, 0, BL_MID), (-2, -1, BL_MID),
            (0, -2, BL_MID), (-1, -2, BL_MID), (-1, 1, BL_HI), (0, 1, BL_MID), (-2, 1, BL_MID)) if stage >= 2         else ((0, 0, BL_HI), (-1, 0, BL_HI), (0, -1, BL_HI), (-1, -1, BL_MID), (-1, 1, BL_MID))
    for dx, dy, col in blob: _put(c, x + dx, y + dy, col, only=COATSET)
    if not drip: return
    for k in range(2, 30):                                 # escorre peito abaixo até sair do corpo
        if c[y + k, x - 1, 3] != 255 or rgb(c, y + k, x - 1) not in COATSET: break
        if k > drip + 1 and drip < 6: break
        _put(c, x - 1, y + k, BL_HI if k % 3 else BL_MID, only=COATSET)
        if k <= 3 or drip >= 6: _put(c, x, y + k, BL_MID, only=COATSET)


def spray(c, x, y, kind):
    """O respingo do golpe, saindo do peito para a frente (gotas no ar, só onde não há corpo)."""
    pts = ([(2, -1, BL_HI), (2, 0, BL_HI), (3, -2, BL_MID), (3, 0, BL_HI), (4, 0, BL_HI), (4, -1, BL_MID), (5, -2, BL_HI),
            (6, -1, BL_MID), (6, 1, BL_HI), (7, 1, BL_MID), (4, 2, BL_HI), (5, 2, BL_MID), (8, -2, BL_HI), (3, 1, BL_MID)]
           if kind == 1 else
           [(3, 4, BL_HI), (4, 4, BL_MID), (6, 6, BL_HI), (7, 6, BL_MID), (2, 6, BL_HI), (8, 3, BL_HI), (5, 8, BL_MID)])
    for dx, dy, col in pts: _put(c, x + dx, y + dy, col, only_empty=True)


STAINABLE = None


def rider_stain(f, cx, cy, ux, uy, big=True):
    """Mancha de sangue no peito do cavaleiro (por cima da armadura/pele, nunca do contorno nem do capacete)."""
    global STAINABLE
    if STAINABLE is None: STAINABLE = set(B.SC) | set(B.SKINSET) | set(R.BRASS) | {T.LEATHER[2]}
    ru, rv = (3.2, 2.2) if big else (2.0, 1.6)
    for y in range(int(cy) - 5, int(cy) + 6):
        for x in range(int(cx) - 5, int(cx) + 6):
            if not (0 <= x < f.shape[1] and 0 <= y < f.shape[0]) or f[y, x, 3] != 255: continue
            if rgb(f, y, x) not in STAINABLE: continue
            du = (x + 0.5 - cx) * ux + (y + 0.5 - cy) * uy
            dv = (x + 0.5 - cx) * -uy + (y + 0.5 - cy) * ux
            e = (du / ru) ** 2 + (dv / rv) ** 2
            if e < 0.3: f[y, x] = (*BL_HI, 255)
            elif e < 1: f[y, x] = (*BL_MID, 255)
            elif e < 1.8 and (x * 3 + y) % 4 == 0: f[y, x] = (*BL_MID, 255)


def pool(layer, cx, rx, src_x, lobes_extra=()):
    """Poça no chão: elipse achatada em volta da linha do chão (a parte de trás fica escondida pelo corpo).
    Miolo vivo perto de onde o sangue sai, borda escura só nas pontas.  Nunca passa da linha G+3 (o pé da tira)."""
    ry = max(1.8, rx * 0.36); cy = G + 0.4
    lobes = [(cx, rx, ry)] + [(cx + a * rx, rx * b, ry * 0.8) for a, b in lobes_extra]
    inside = lambda X, Y: any(((X + 0.5 - ex) / erx) ** 2 + ((Y + 0.5 - cy) / ery) ** 2 < 1 for ex, erx, ery in lobes)
    for Y in range(int(cy - ry - 2), G + 4):
        for X in range(int(cx - 2 * rx - 3), int(cx + 2 * rx + 3)):
            if not inside(X, Y): continue
            side = not (inside(X + 1, Y) and inside(X - 1, Y))
            tip = side and not (inside(X + 2, Y) and inside(X - 2, Y)) and not inside(X, Y + 1)
            d = abs(X + 0.5 - src_x) / max(rx, 1)
            col = BL_DK if tip else BL_POOL if side else (BL_HI if d < 0.3 or (X * 5 + Y * 3) % 11 == 0 else BL_MID)
            layer[Y, X] = (*col, POOL_A)
    if rx >= 5:                                            # brilho do sangue fresco
        _put(layer, src_x - 1, G + 3, BL_HI, a=POOL_A); _put(layer, src_x + 2, G + 3, BL_HI, a=POOL_A)


def pool_over(c, layer):
    """A poça por baixo de tudo; embaixo da lança (linhas G+2, G+3) o sangue cobre o contorno de baixo da
    haste, como se ela estivesse deitada dentro da poça."""
    m = (layer[..., 3] > 0) & (c[..., 3] < 255)
    c[m] = layer[m]
    for Y in (G + 2, G + 3):
        for X in range(c.shape[1]):
            if layer[Y, X, 3] and c[Y, X, 3] == 255 and rgb(c, Y, X) == OUTL and Y - 1 >= 0 and c[Y - 1, X, 3] == 255 \
               and rgb(c, Y - 1, X) != OUTL and Y + 1 < c.shape[0] and c[min(Y + 1, c.shape[0] - 1), X, 3] < 255:
                c[Y, X] = (*BL_POOL, 255)

def death(coat='murzelo'):
    falls = {i: f for i, f in zip(range(12, 24), rider_frames(list(range(12, 24))))}
    global COATSET
    COATSET = set(H3.COAT[coat])
    out = []
    import batedor_idle as BI
    idle0 = BI.idle(coat)[0]
    for k, (spec, srx, rd, ln) in enumerate(TIMELINE):
        bl = BLOOD[k]
        c = np.zeros((SIZE, SIZE, 4), np.uint8)
        if ln[0] == 'mao0':                                # quadro 0: o próprio quadro 0 do parado
            c[SY:SY + 64, SX:SX + 64] = idle0; out.append(c); continue
        hz = horse_img(spec, coat, srx)
        hwx, hwy = horse_wound(hz, spec)
        if bl.get('wound'): wound_on(hz, hwx, hwy, bl['wound'], bl.get('drip', 0))
        B.paste(c, hz, 0, 0)
        d = drop_at(spec, SEAT[0])
        sx, sy = X0 + SEAT[0], int(round(G + SEAT[1] + d))
        if rd[0] == 'sela' or spec is K.KEYS[0]:
            B.saddle(c, sx, sy)
        else:                                              # a sela fica no lombo do cavalo caído
            B.saddle(c, sx, sy)
        hand = None
        if rd[0] == 'sela':
            _, arm, lean = rd
            up, (wx, wy), hand = B.rider(arm)
            if lean:
                sh = np.zeros_like(up)
                for y in range(up.shape[0]):
                    s_ = lean if y <= 36 else (int(lean / 2) if y < B.BELT else 0)
                    sh[y] = np.roll(up[y], s_, axis=0)
                up = sh; hand = (hand[0] + lean, hand[1])
            ox, oy = sx - wx, sy - wy
            if bl.get('rw'):
                sc = np.array([(x, y) for y, x in zip(*np.where(up[..., 3] == 255)) if 32 <= y < B.BELT and rgb(up, y, x) in SCSET])
                tx, ty = sc.mean(0) + 0.5
                rider_stain(up, tx + 1, ty - 1, 0.0, 1.0, big=bl['rw'] >= 2)
                rider_chest = (tx + ox, ty + oy)
            B.paste(c, up, ox, oy)
            hand = (hand[0] + ox, hand[1] + oy)
        else:                                              # o corpo do aldeão vestido, no ar/no chão
            _, i, dx, dy = rd
            f = falls[i].copy()
            # no quadro do aldeão o chão é a linha 46 e o corpo começa perto da coluna 25
            px, py = X0 + dx - 25, G + dy - 46
            _, _, rux, ruy = CHEST[i]
            rcx, rcy = TORSO[i]
            if bl.get('rw'): rider_stain(f, rcx, rcy, rux, ruy)
            B.paste(c, f, px, py)
            rider_chest = (rcx + px, rcy + py)
        # lança
        if ln[0] == 'mao0':
            keep = [(y, x) for y in range(hand[1] - 2, hand[1] + 3) for x in range(hand[0] - 3, hand[0] + 2) if c[y, x, 3] and rgb(c, y, x) in B.SKINSET]
            B.elite_lance(c, (hand[0] - 1.0, hand[1]), k=0.45, tip_y=1 + SY, pennant=True, keep=keep)
        elif ln[0] == 'mao':
            keep = [(y, x) for y in range(hand[1] - 2, hand[1] + 3) for x in range(hand[0] - 3, hand[0] + 2) if c[y, x, 3] and rgb(c, y, x) in B.SKINSET]
            B.lance_any(c, (hand[0] - 1.0, hand[1]), ln[1], ln[2], ln[3], pennant=True, keep=keep, sway=1.0)
        else:                                              # o pé bate no chão e ela tomba para a frente
            ang = 90 if ln[0] == 'chao' else ln[1]
            tmp = c.copy()
            B.lance_any(tmp, (X0 + LANCE_BUTT[0], G + LANCE_BUTT[1]), ang, LANCE_LEN, 0.0,
                        pennant=ln[0] != 'chao', sway=1.0, phase=1.0)
            m = np.any(tmp != c, axis=-1); c[m] = tmp[m]
        if bl.get('spray'): spray(c, hwx, hwy, bl['spray'])
        if 'rdrops' in bl:                                 # gotas que saem das costas do cavaleiro / ficam para trás no voo
            x, y = rider_chest
            if bl['rdrops'] == 0:                          # o golpe atravessa: as gotas saem logo atrás das costas
                row = int(y) - 1
                x = next(X for X in range(int(x), 2, -1) if c[row, X - 1, 3] < 255 and c[row, X - 2, 3] < 255) + 4
            pts = {0: [(-5, -1), (-7, 0), (-6, -2), (-9, 1), (-8, -1)], 1: [(-3, -1), (-5, 1), (-4, -3)],
                   2: [(-3, 1), (-6, 2), (-5, -1), (-8, 3)]}[bl['rdrops']]
            for j, (a, b) in enumerate(pts): _put(c, x + a, y + b, BL_HI if j % 2 == 0 else BL_MID, only_empty=True)
        lay = np.zeros_like(c)
        if bl.get('hpool'): pool(lay, hwx - 1, bl['hpool'], hwx, ((-0.75, 0.55), (-1.15, 0.6)))
        if bl.get('rpool'): pool(lay, rider_chest[0] + 3, bl['rpool'], rider_chest[0] + 1, ((0.6, 0.6),))
        pool_over(c, lay)
        out.append(c)
    return out
