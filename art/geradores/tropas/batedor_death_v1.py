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
        cut = DT.hat_with_outline(f, hm)
        img[cut] = 0
        DT.outline_cut(img, cut)
        (hx, hy), _ = DT.axis(f, hm)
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
    (K.SLUMP, 18.0, ('voo', 17, 21, 2), ('chao',)),
    (K.DEAD, 18.5, ('voo', 18, 22, 2), ('chao',)),
    (K.DEAD, 18.5, ('voo', 19, 22, 2), ('chao',)),
    (K.DEAD, 18.5, ('voo', 21, 22, 2), ('chao',)),
]
LANCE_BUTT = (6, 0.5)          # o pé da lança bate no chão na frente do cavalo e ela tomba para a frente
LANCE_LEN = 40.0


def death(coat='murzelo'):
    falls = {i: f for i, f in zip(range(12, 24), rider_frames(list(range(12, 24))))}
    out = []
    import batedor_idle as BI
    idle0 = BI.idle(coat)[0]
    for spec, srx, rd, ln in TIMELINE:
        c = np.zeros((SIZE, SIZE, 4), np.uint8)
        if ln[0] == 'mao0':                                # quadro 0: o próprio quadro 0 do parado
            c[SY:SY + 64, SX:SX + 64] = idle0; out.append(c); continue
        hz = horse_img(spec, coat, srx)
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
            B.paste(c, up, ox, oy)
            hand = (hand[0] + ox, hand[1] + oy)
        else:                                              # o corpo do aldeão vestido, no ar/no chão
            _, i, dx, dy = rd
            f = falls[i]
            # no quadro do aldeão o chão é a linha 46 e o corpo começa perto da coluna 25
            px, py = X0 + dx - 25, G + dy - 46
            B.paste(c, f, px, py)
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
        out.append(c)
    return out
