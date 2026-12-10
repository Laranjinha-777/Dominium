"""Arqueiro atirando PARA BAIXO (vista s), em perspectiva: ele mira em quem olha.
Visto de frente a flecha aponta para a câmera, então dela só aparece a ponta (um losango de aço
na pegada) e o arco fica em pé e reto (os braços do arco se curvam para a câmera, não para o lado).
O braço do arco vem na nossa direção: aparece só a mão, na frente do ombro.  A mão da corda vai da
corda até a bochecha e o cotovelo sai para o lado, na altura do ombro, enquanto puxa."""
import numpy as np
import troops as T
import archer as AR
import archer_atk2 as A2
from warrior import rgb, TEAM
TEAM_C = TEAM[0]

OUTL = A2.OUTL
STEEL = [(120, 124, 136), (196, 200, 210), (236, 238, 244)]

LEFT = (27, 31, 31, 42)        # braço do arco (lado esquerdo da tela), com contorno
RIGHT = (41, 45, 31, 42)       # braço da corda
BOW_X = 26                     # o arco em pé, logo à esquerda do rosto
GRIP_Y = 31                    # altura da flecha = altura do queixo
HALF = 8
CHEEK = (32, 31)               # onde a mão da corda ancora (bochecha, do lado do arco)


def outline_px(f, px, only_empty=True, skip=()):
    h, w = f.shape[:2]
    for (x, y) in list(px):
        for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            X, Y = x + ex, y + ey
            if (X, Y) not in px and (X, Y) not in skip and 0 <= X < w and 0 <= Y < h and (not only_empty or not f[Y, X, 3]):
                f[Y, X] = (*OUTL, 255)


def piece_rows(piece, keep):
    """Só as linhas `keep` (índices) do bloco; o resto fica transparente."""
    p = np.zeros_like(piece)
    p[keep] = piece[keep]
    return p


def front_pose(draw=0.0, arrow=True, release=False):
    d = 's'
    f = AR.dress_archer(d)
    q = f.copy(); AR.quiver(q, f.copy(), d)
    qmask = np.any(q != f, axis=-1)
    left = A2.cut_block(f, LEFT)
    right = A2.cut_block(f, RIGHT)
    A2.reseal(f)
    f[qmask] = q[qmask]
    lx0, _, ly0, _ = LEFT
    rx0, _, ry0, _ = RIGHT

    # ombreira do braço do arco fica no ombro; o resto do braço some (vem em direção à câmera)
    A2.paste(f, piece_rows(left, slice(0, 6)), lx0, ly0)
    A2.reseal(f)

    # cotovelo da mão da corda: o braço direito deitado para fora, saindo atrás do ombro,
    # mais comprido quanto mais puxa
    pull = 1.0 if release else draw
    upper = piece_rows(right, slice(0, 7))[:7]                    # ombreira + braço, sem a mão
    elbow = np.rot90(upper, 1)                                     # aponta para a direita
    reach = int(round(3 * pull))                               # quanto o cotovelo sai do corpo
    ex = rx0 - elbow.shape[1] + reach + 1
    A2.paste(f, elbow, ex, ry0 + 1, over=False)
    A2.paste(f, piece_rows(right, slice(0, 6)), rx0, ry0, over=False)

    # arco em pé, reto: madeira de 1 px com contorno dos dois lados, pontas claras
    wood = {}
    for t in range(-HALF, HALF + 1):
        y = GRIP_Y + t
        wood[(BOW_X, y)] = T.W_HI if abs(t) >= HALF - 1 else (T.W_DK if abs(t) <= 1 else T.W_MID)
    wood[(BOW_X + 1, GRIP_Y - HALF)] = T.W_HI                       # pontinhas viradas (recurvo)
    wood[(BOW_X + 1, GRIP_Y + HALF)] = T.W_HI
    tips = ((BOW_X + 1, GRIP_Y - HALF + 1), (BOW_X + 1, GRIP_Y + HALF - 1))

    # mão da corda: da corda (junto do arco) até a bochecha
    if release:
        nock = None; hand = CHEEK
    else:
        hand = (round(BOW_X + 2 + (CHEEK[0] - BOW_X - 2) * draw), round(GRIP_Y + (CHEEK[1] - GRIP_Y) * draw))
        nock = hand
    if nock is None:
        strng = T.raster([tips[0], tips[1]])
    else:
        strng = T.raster([tips[0], nock]) + T.raster([nock, tips[1]])
    tmp = f.copy()
    for (x, y) in strng: tmp[y, x] = (*T.STRING_C, 255)
    for (x, y), c in wood.items(): tmp[y, x] = (*c, 255)
    outline_px(tmp, wood, only_empty=False, skip=set(strng))
    m = np.any(tmp != f, axis=-1)
    f[m] = tmp[m]

    # mão do arco (a mão do próprio aldeão) segurando o arco logo abaixo da flecha
    hand_piece = piece_rows(left, slice(7, 12))                     # punho + mão, com contorno
    A2.paste(f, hand_piece, BOW_X - 2, GRIP_Y - 7 + 1)

    # mão da corda (a mão do aldeão, do braço direito) na corda / bochecha
    rhand = piece_rows(right, slice(8, 12))
    hj = [j for j in range(rhand.shape[1]) if rhand[:, j, 3].any()]
    hi = [i for i in range(rhand.shape[0]) if rhand[i, :, 3].any()]
    cx = (hj[0] + hj[-1]) // 2; cy = (hi[0] + hi[-1]) // 2
    A2.paste(f, rhand, hand[0] - cx, hand[1] - cy)

    # ponta da flecha apontando para a câmera: losango de aço na pegada
    if arrow and not release:
        head = {(BOW_X, GRIP_Y - 1): STEEL[1], (BOW_X - 1, GRIP_Y): STEEL[1], (BOW_X + 1, GRIP_Y): STEEL[0],
                (BOW_X, GRIP_Y + 1): STEEL[0], (BOW_X, GRIP_Y): STEEL[2]}
        for (x, y), c in head.items(): f[y, x] = (*c, 255)
        outline_px(f, head, only_empty=False)
    return f


def attack():
    return [AR.idle('s'),
            front_pose(0.0),
            front_pose(0.35),
            front_pose(0.7),
            front_pose(1.0),
            front_pose(1.0),
            front_pose(release=True),
            front_pose(release=True)]


# ---------------------------------------------------------------- v3: arco deitado, tiro para baixo
# Convenção de jogo visto de cima: atirando para baixo, a flecha fica em pé apontando para baixo na
# tela e o arco fica deitado na frente do corpo, com a barriga (a curva) para baixo, para o alvo.
GRIP3 = (36, 41)          # centro do arco (mão do arco)
HALF3, BEND3 = 7, 2       # meia largura do arco e quanto a curva desce
CHEST3 = (36, 34)         # até onde a corda é puxada (peito, embaixo do queixo)
TIP3 = 45                 # linha da ponta da flecha (acima dos pés, linha 47)


# o antebraço do braço do arco desce do ombro em diagonal até a pegada (cada linha do próprio
# antebraço do aldeão deslocada para dentro, sem redesenhar): linhas 37..42 do bloco
SHEAR = [1, 3, 4, 6, 7, 8]


def shear_paste(f, piece, x, y, shifts):
    """Cola o bloco (linhas 6..11 são o antebraço) deslocando cada linha para a direita."""
    h, w = piece.shape[:2]
    for i in range(6, min(h, 12)):
        dx = shifts[i - 6]
        for j in range(w):
            if piece[i, j, 3]: f[y + i, x + j + dx] = piece[i, j]


def down_pose(draw=0.0, arrow=True, release=False):
    d = 's'
    f = AR.dress_archer(d)
    q = f.copy(); AR.quiver(q, f.copy(), d)
    qmask = np.any(q != f, axis=-1)
    left = A2.cut_block(f, LEFT)
    right = A2.cut_block(f, RIGHT)
    A2.reseal(f)
    f[qmask] = q[qmask]
    lx0, _, ly0, _ = LEFT
    rx0, _, ry0, _ = RIGHT
    gx, gy = GRIP3

    # braço do arco: ombreira no ombro, antebraço trazido para a frente do corpo até a pegada
    A2.paste(f, piece_rows(left, slice(0, 6)), lx0, ly0)
    fore = piece_rows(left, slice(6, 12))
    shear_paste(f, fore, lx0, ly0, SHEAR)

    # arco deitado: pontas no alto, barriga para baixo
    wood = {}
    prev = None
    for t in range(-HALF3, HALF3 + 1):
        x = gx + t
        y = gy + round(BEND3 * (1 - (t / HALF3) ** 2))
        if prev is not None and abs(y - prev) > 1:
            for yy in range(min(y, prev) + 1, max(y, prev)): wood[(x - (1 if t > 0 else 0) * 0, yy)] = T.W_MID
        wood[(x, y)] = T.W_HI if abs(t) <= HALF3 - 2 else T.W_MID
        prev = y
    wood[(gx - HALF3 - 1, gy - 1)] = T.W_MID                         # pontas viradas para cima (recurvo)
    wood[(gx + HALF3 + 1, gy - 1)] = T.W_MID
    tips = ((gx - HALF3, gy - 1), (gx + HALF3, gy - 1))

    if release:
        nock = None; hand = CHEST3
    else:
        nock = (gx, round(gy - 1 + (CHEST3[1] - gy + 1) * draw)); hand = nock
    strng = T.raster([tips[0], tips[1]]) if nock is None else T.raster([tips[0], nock]) + T.raster([nock, tips[1]])
    arr = {}
    if arrow and not release:
        for y in range(nock[1], TIP3 + 1):
            arr[(gx, y)] = STEEL[1] if y >= TIP3 - 1 else (TEAM_C if y == nock[1] else T.W_MID)
        arr[(gx - 1, TIP3 - 1)] = STEEL[0]; arr[(gx + 1, TIP3 - 1)] = STEEL[0]   # farpas da ponta
    tmp = f.copy()
    for (x, y) in strng:
        if not f[y, x, 3]: tmp[y, x] = (*T.STRING_C, 255)
    for (x, y), c in wood.items(): tmp[y, x] = (*c, 255)
    for (x, y), c in arr.items(): tmp[y, x] = (*c, 255)
    solid = dict(wood); solid.update(arr)
    outline_px(tmp, solid, only_empty=False, skip=set(strng))
    m = np.any(tmp != f, axis=-1)
    f[m] = tmp[m]

    # a mão do arco por cima da pegada (sem cobrir a flecha)
    hp = piece_rows(left, slice(8, 12))
    shear_paste(f, hp, lx0, ly0, SHEAR)
    if arrow and not release:
        for (x, y), c in arr.items():
            if y < gy - 2 or y > gy + 1: continue
            f[y, x] = (*c, 255)

    # braço da corda: o braço direito do aldeão deitado atravessando o corpo até a corda
    darm = np.rot90(right, -1)
    j, rows = A2.hand_end(darm, 'left')
    A2.paste(f, darm, hand[0] - j - 1, hand[1] - (rows[0] + rows[-1]) // 2)
    return f


def attack():
    return [AR.idle('s'),
            down_pose(0.0),
            down_pose(0.35),
            down_pose(0.7),
            down_pose(1.0),
            down_pose(1.0),
            down_pose(release=True),
            down_pose(release=True)]


# ---------------------------------------------------------------- v4: braços com contorno próprio
def arm_px(piece, rows, place):
    """Pixels coloridos (sem o contorno do bloco) das linhas `rows`, levados por place(i, j)->(x, y)."""
    px = {}
    for i in rows:
        for j in range(piece.shape[1]):
            if piece[i, j, 3] and tuple(piece[i, j, :3]) != OUTL:
                px[place(i, j)] = tuple(int(v) for v in piece[i, j, :3])
    return px


def paint_arm(f, px):
    """Pinta o braço e fecha um contorno preto em volta dele, inclusive por cima do corpo."""
    h, w = f.shape[:2]
    for (x, y), c in px.items(): f[y, x] = (*c, 255)
    for (x, y) in px:
        for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            X, Y = x + ex, y + ey
            if (X, Y) not in px and 0 <= X < w and 0 <= Y < h:
                f[Y, X] = (*OUTL, 255)


L_SHEAR = [1, 3, 4, 6, 7]          # antebraço esquerdo descendo em diagonal até a pegada
R_SHEAR = [-1, -3, -4, -6, -7]     # o direito, espelhado, até a corda


def down_pose4(draw=0.0, arrow=True, release=False):
    d = 's'
    f = AR.dress_archer(d)
    q = f.copy(); AR.quiver(q, f.copy(), d)
    qmask = np.any(q != f, axis=-1)
    left = A2.cut_block(f, LEFT)
    right = A2.cut_block(f, RIGHT)
    lx0, _, ly0, _ = LEFT
    rx0, _, ry0, _ = RIGHT
    A2.paste(f, piece_rows(left, slice(0, 6)), lx0, ly0)            # as duas ombreiras ficam no ombro
    A2.paste(f, piece_rows(right, slice(0, 6)), rx0, ry0)
    A2.reseal(f)
    f[qmask] = q[qmask]
    gx, gy = GRIP3

    # arco deitado (igual ao aprovado)
    wood = {}
    for t in range(-HALF3, HALF3 + 1):
        wood[(gx + t, gy + round(BEND3 * (1 - (t / HALF3) ** 2)))] = T.W_HI if abs(t) <= HALF3 - 2 else T.W_MID
    wood[(gx - HALF3 - 1, gy - 1)] = T.W_MID
    wood[(gx + HALF3 + 1, gy - 1)] = T.W_MID
    tips = ((gx - HALF3, gy - 1), (gx + HALF3, gy - 1))
    if release:
        nock = None; hand = CHEST3
    else:
        nock = (gx, round(gy - 1 + (CHEST3[1] - gy + 1) * draw)); hand = nock
    strng = T.raster([tips[0], tips[1]]) if nock is None else T.raster([tips[0], nock]) + T.raster([nock, tips[1]])
    arr = {}
    if arrow and not release:
        for y in range(nock[1], TIP3 + 1):
            arr[(gx, y)] = STEEL[1] if y >= TIP3 - 1 else (TEAM_C if y == nock[1] else T.W_MID)
        arr[(gx - 1, TIP3 - 1)] = STEEL[0]; arr[(gx + 1, TIP3 - 1)] = STEEL[0]
    tmp = f.copy()
    for (x, y) in strng:
        if not f[y, x, 3]: tmp[y, x] = (*T.STRING_C, 255)
    for (x, y), c in wood.items(): tmp[y, x] = (*c, 255)
    for (x, y), c in arr.items(): tmp[y, x] = (*c, 255)
    solid = dict(wood); solid.update(arr)
    outline_px(tmp, solid, only_empty=False, skip=set(strng))
    m = np.any(tmp != f, axis=-1); f[m] = tmp[m]

    # braço do arco: antebraço do aldeão descendo do ombro até a pegada
    paint_arm(f, arm_px(left, range(6, 11), lambda i, j: (lx0 + j + L_SHEAR[i - 6], ly0 + i)))

    # braço da corda: com a mão baixa desce em diagonal; puxando alto, fica deitado saindo da ombreira
    if hand[1] >= 38:
        up = 41 - hand[1]
        rpx = arm_px(right, range(6, 11), lambda i, j: (rx0 + j + R_SHEAR[i - 6], ry0 + i - up))
    else:
        # girado 90°: a linha 10 (a mão) vai para a ponta esquerda, na corda
        rpx = arm_px(right, range(6, 11), lambda i, j: (hand[0] + (10 - i), hand[1] - 2 + j))
    paint_arm(f, rpx)

    # a flecha passa por cima das mãos (fica apoiada nelas)
    for (x, y), c in arr.items():
        if (x, y) in rpx or y >= gy - 3: f[y, x] = (*c, 255)
    return f


def attack():
    return [AR.idle('s'),
            down_pose4(0.0),
            down_pose4(0.35),
            down_pose4(0.7),
            down_pose4(1.0),
            down_pose4(1.0),
            down_pose4(release=True),
            down_pose4(release=True)]
