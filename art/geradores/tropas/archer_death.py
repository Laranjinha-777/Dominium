"""Morte do Arqueiro: o mesmo tombo do aldeão usado no Lanceiro (death.py), vestido como o Arqueiro
(couro no lugar das faixas de ferro, galea sem crista).  O arco escorrega da mão, tomba e fica
deitado no chão; a aljava cai das costas e fica no chão do outro lado.
Enquadramento igual às outras mortes: 64x64, chão na linha 46, nada depois da coluna 61."""
import math
import numpy as np
import troops as T
import roman as R
import heads2 as H
import death as DT
import archer as AR
from warrior import rgb, TEAM, remove_hat

OUTL = DT.OUTL
_galea = R.galea


def galea_no_crest(g):
    px = dict(_galea(g))
    crest = {p for p, c in px.items() if c in TEAM}
    cut = set(crest)
    for (x, y), c in px.items():
        if c != OUTL: continue
        nb = [(x + ex, y + ey) for ex in (-1, 0, 1) for ey in (-1, 0, 1) if (ex, ey) != (0, 0)]
        col = [p for p in nb if p in px and px[p] != OUTL]
        if col and all(p in crest for p in col): cut.add((x, y))
    for p in cut: px.pop(p, None)
    for (x, y) in cut:                                             # fecha a cúpula onde estava a crista
        if any((x + ex, y + ey) in px and px[(x + ex, y + ey)] != OUTL for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            px[(x, y)] = OUTL
    return px


def leather(img, y0=0):
    h, w = img.shape[:2]
    for y in range(y0, h):
        for x in range(w):
            if img[y, x, 3] and rgb(img, y, x) in AR.IRON2LEATH:
                img[y, x] = (*AR.IRON2LEATH[rgb(img, y, x)], 255)
    return img


def body_frames(d):
    """death.body_frames com a roupa do Arqueiro."""
    R.galea = galea_no_crest
    try:
        fr = DT.frames(d)
        C = DT.calib(d)
        helm, (hx0, hy0) = DT.helmet_img(d)
        a0 = DT.tilt(fr[0], DT.hat_mask(fr[0]))
        out = []
        for i, f in enumerate(fr):
            if i < DT.UPRIGHT:
                _, hd = remove_hat(f.copy())
                img = R.dress_roman(f.copy(), d)
                out.append(leather(img, hd['face_top'] + 5)); continue
            hm = DT.hat_mask(f)
            img = leather(DT.dress_axis(f, d, C, hm))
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
            out.append(DT.fill_holes(DT.clean_outline(img)))
        return out
    finally:
        R.galea = _galea


def behind(f, tmp):
    m = (tmp[..., 3] > 0) & (f[..., 3] < 255)
    f[m] = tmp[m]


def flat_bow(f, x0, x1, ground):
    """Arco caído no chão, visto de cima: a mesma forma do arco deitado do tiro para baixo
    (barriga encostada no chão, pontas viradas para cima) com a corda reta entre as pontas."""
    px = {}
    half = (x1 - x0) // 2; cx = x0 + half
    for t in range(-half, half + 1):
        y = ground - 2 + round(2 * (1 - (t / half) ** 2))
        px[(cx + t, y)] = AR.WOOD[2] if abs(t) <= half - 2 else AR.WOOD[1]
    px[(cx - half - 1, ground - 3)] = AR.WOOD[1]; px[(cx + half + 1, ground - 3)] = AR.WOOD[1]
    strng = [(x, ground - 2) for x in range(cx - half + 1, cx + half) if (x, ground - 2) not in px]
    tmp = np.zeros_like(f)
    for p in strng: tmp[p[1], p[0]] = (*AR.STRING, 255)
    for (x, y), c in px.items(): tmp[y, x] = (*c, 255)
    for (x, y) in px:
        for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            X, Y = x + ex, y + ey
            if (X, Y) not in px and (X, Y) not in strng and Y <= ground: tmp[Y, X] = (*OUTL, 255)
    behind(f, tmp)


def flat_quiver(f, x0, ground, sx):
    """Aljava caída no chão: tubo de couro deitado, com as penas para fora da boca."""
    px = {}
    L = 7
    for k in range(L):
        x = x0 + k * sx
        px[(x, ground - 1)] = AR.LEATHER[1]; px[(x, ground - 2)] = AR.LEATHER[2 if k % 3 else 3]
    mouth = x0 + L * sx
    px[(mouth, ground - 1)] = R.BRASS[1]; px[(mouth, ground - 2)] = R.BRASS[2]
    for k, (dy, c) in enumerate(((1, AR.FEATHER[0]), (2, TEAM[0]), (1, TEAM[1]))):
        px[(mouth + sx * (1 + k // 2), ground - dy - (k == 2))] = c
    px[(mouth + sx, ground - 1)] = AR.FEATHER[1]
    tmp = np.zeros_like(f)
    for (x, y), c in px.items(): tmp[y, x] = (*c, 255)
    for (x, y) in px:
        for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            X, Y = x + ex, y + ey
            if (X, Y) not in px and Y <= ground: tmp[Y, X] = (*OUTL, 255)
    behind(f, tmp)


def death(d):
    body = body_frames(d)
    sx, view = H.VIEW[d]
    side = view == 'side'
    ref = body[0].copy(); ref[ref[..., 3] < 255] = 0
    foot = int(np.where(ref[..., 3] == 255)[0].max())
    # quadro 0: igual ao parado (aljava nas costas, arco na mão); a aljava do parado é medida no
    # enquadramento do parado, então desloca-se pela diferença do topo da cabeça
    idle_b = AR.dress_archer(d)
    top_idle = int(np.where(idle_b[..., 3] > 0)[0].min()); left_idle = 0
    out = []
    if side:
        g = __import__('roman_hold2').hand_cols(ref, 0)
        hand = (g[0] + 1, g[1] - 1) if g else None
    else:
        lh = R.hand_above_hem(ref, -1)
        hand = (lh[0] - 1, lh[1] - 1) if lh else None
    for i, f0 in enumerate(body):
        f = f0.copy()
        top = int(np.where(f[..., 3] == 255)[0].min())
        if i < DT.UPRIGHT:                                         # ajoelhando: aljava ainda nas costas
            q = f.copy(); AR.quiver(q, f.copy(), d, bob=top - top_idle)
            m = np.any(q != f, axis=-1); f[m] = q[m]
        # arco: na mão, depois tomba para fora e fica deitado no chão
        if hand:
            out_dir = sx if side else -1
            if i == 0:
                AR.bow(f, ref, hand[0], hand[1], out_dir, height=12 if side else 16, foot=foot - (3 if side else 0),
                       angle=sx * AR.SIDE_TILT if side else 0.0, outline=side)
            elif i <= 3:
                ang = math.radians(25 * i) * (out_dir if side else -1)
                tmp = f.copy()
                AR.bow(tmp, ref, hand[0] + out_dir * i, foot - 6 + i, out_dir, height=14, foot=foot,
                       angle=ang, outline=True)
                behind(f, tmp)
            else:
                if out_dir < 0: x1 = hand[0] + 2; x0 = x1 - 13
                else: x0 = hand[0] - 2; x1 = x0 + 13
                x0 = max(2, x0); x1 = min(61, x1)
                flat_bow(f, x0, x1, foot)
        if i >= DT.UPRIGHT:                                        # a aljava caiu das costas
            qx = (hand[0] + 4 if not side else hand[0] - 6 * sx) if hand else 32
            flat_quiver(f, max(3, min(52, qx)), foot, 1 if (not side or sx < 0) else -1)
        out.append(f)
    for f in out:
        f[foot + 1:][f[foot + 1:, :, 3] == 255] = 0
        f[:, 62:] = 0
    return out
