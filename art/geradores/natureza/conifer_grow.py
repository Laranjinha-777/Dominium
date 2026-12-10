"""Growth of the original tree (the conifer of arvore_balanco_a): sprout -> sapling -> adult.
64x64 frames, base (36,55), same palette and no black outline (edges in the darkest greens, like
the adult). The crown of the young stages is the adult crown itself resampled smaller (nearest,
centre of pixel), so texture, light and colours match and the last step lands exactly on the adult
frame. Seedlings and the thin staked stem are drawn by hand in the same colours.
  arvore_crescer.png  12 frames
  arvore_muda_00..02  saplings (three sizes)"""
import sys, os, math
import numpy as np
from PIL import Image

F, AX, AY = 64, 36, 55
LEAF = [(25, 51, 45), (37, 86, 46), (70, 130, 50), (117, 167, 67), (168, 202, 88)]
BARK = [(52, 28, 39), (77, 43, 50), (122, 72, 65), (173, 119, 87), (192, 148, 115)]
DEEP = (32, 46, 55)
SH = (21, 29, 40)
SRC = r'C:/Users/Usuario/Dominium/public/assets/arvores/arvore_balanco_a.png'

adult = np.array(Image.open(SRC).convert('RGBA').crop((0, 0, F, F)))
CROWN_BOT = 47                                   # last crown row of the adult
crown = adult.copy(); crown[CROWN_BOT + 1:] = 0; crown[crown[..., 3] < 255] = 0
ys, xs = np.where(crown[..., 3] == 255)
CX = (xs.min() + xs.max() + 1) / 2               # crown centre (x), bottom edge y = CROWN_BOT + 1
CB = CROWN_BOT + 1


def shadow(r):
    ys_, xs_ = np.mgrid[0:F, 0:F] + 0.5
    d = ((xs_ - (AX + 3)) / r) ** 2 + ((ys_ - (AY + 0.5)) / (r * 0.3)) ** 2
    a = np.clip(1 - d, 0, 1) ** 0.8 * 0.42
    img = np.zeros((F, F, 4), np.uint8); img[..., :3] = SH; img[..., 3] = (a * 255).astype(np.uint8)
    return img


def put(img, x, y, c):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < F and 0 <= y < F: img[y, x] = (*c, 255)


def scaled_crown(img, s, bottom_y, cx):
    """Adult crown resampled by s, its bottom-centre placed at (cx, bottom_y)."""
    for y in range(F):
        for x in range(F):
            sx = CX + (x + 0.5 - cx) / s
            sy = CB + (y + 0.5 - bottom_y) / s
            ix, iy = int(math.floor(sx)), int(math.floor(sy))
            if 0 <= ix < F and 0 <= iy < F and crown[iy, ix, 3] == 255:
                img[y, x] = crown[iy, ix]


def edge_dark(img, mask_cols):
    """Pixels of the crown touching transparency get the darkest green (the adult's edge style)."""
    a = img[..., 3] == 255
    leaf = a & np.isin(img[..., 1], [c[1] for c in mask_cols])
    P = np.pad(a, 1)
    out_n = ~P[:-2, 1:-1] | ~P[2:, 1:-1] | ~P[1:-1, :-2] | ~P[1:-1, 2:]
    e = leaf & out_n
    lit = np.isin(img[..., 1], [LEAF[4][1], LEAF[3][1]])
    img[e & ~lit] = (*LEAF[0], 255)
    img[e & lit] = (*LEAF[2], 255)


def trunk(img, h, w):
    """Stem/trunk from the ground up h px, half-width w (0 = single pixel), light on the left."""
    for j in range(h):
        y = AY - j
        hw = w * (1 - 0.3 * j / max(h, 1))
        hi = int(round(hw))
        for x in range(AX - hi, AX + hi + 1):
            u = (x - (AX - hi)) / max(2 * hi, 1)
            c = BARK[3] if (u < 0.3 and hi > 0) else BARK[2] if u < 0.7 else BARK[1]
            if hi == 0: c = BARK[3] if j % 3 else BARK[2]
            put(img, x, y, c)
        if hi > 0: put(img, AX + hi + 1, y, BARK[0])         # shaded right side
    if w >= 1:                                                # root flare
        put(img, AX - w - 1, AY, BARK[3]); put(img, AX + w + 1, AY, BARK[2]); put(img, AX + w + 2, AY, BARK[1])
    if w >= 2:
        put(img, AX - w - 2, AY, BARK[4]); put(img, AX - w - 1, AY - 1, BARK[3]); put(img, AX + w + 2, AY - 1, BARK[1])


def seedling(stage):
    """Tiny pine seedling: a stem with tiers of needles, darkest at the edges, lit tip."""
    img = shadow(2.5 + stage)
    for i in range(-2, 3): put(img, AX + i, AY, BARK[2] if i < 1 else BARK[1])      # turned earth
    put(img, AX - 1, AY - 1, BARK[3]); put(img, AX + 1, AY - 1, BARK[2])
    tiers = [[(0, 1)], [(0, 1), (1, 3)], [(0, 1), (1, 3), (1, 3), (2, 5)]][stage]
    stem = 2 + stage
    for j in range(stem): put(img, AX, AY - 1 - j, BARK[3] if j % 2 else BARK[2])
    y = AY - stem - len(tiers)
    for k, (_, wdt) in enumerate(tiers):
        hw = wdt // 2
        for i in range(-hw, hw + 1):
            c = LEAF[4] if (k == 0) else LEAF[3] if i < 0 else LEAF[2] if i == 0 else LEAF[1]
            if abs(i) == hw and hw > 0: c = LEAF[2] if i < 0 else LEAF[0]
            put(img, AX + i, y + k, c)
    put(img, AX, y - 1, LEAF[4])                                                   # leading shoot
    if stage == 0:                                                                 # first needles
        put(img, AX - 1, y - 1, LEAF[3]); put(img, AX + 1, y - 1, LEAF[1]); put(img, AX - 1, y - 2, LEAF[4]); put(img, AX + 1, y - 2, LEAF[2])
    return img


def stake(img, height):
    sx = AX - 3
    for j in range(height): put(img, sx, AY - j, BARK[3] if j % 4 else BARK[2])
    put(img, sx, AY - height, BARK[4])
    ty = AY - int(height * 0.55)
    for x in range(sx + 1, AX): put(img, x, ty, BARK[4])                            # rope


def whole(s):
    """The whole adult (crown, trunk, roots and shadow) resampled by s about the base."""
    img = np.zeros((F, F, 4), np.uint8)
    ax, ay = AX + 0.5, AY + 1
    for y in range(F):
        for x in range(F):
            ix = int(math.floor(ax + (x + 0.5 - ax) / s)); iy = int(math.floor(ay + (y + 0.5 - ay) / s))
            if 0 <= ix < F and 0 <= iy < F: img[y, x] = adult[iy, ix]
    edge_dark(img, LEAF)
    return img


def young(s):
    """Sapling/young tree with the adult crown at scale s (0.25 .. 0.95)."""
    if s >= 0.55: return whole(s)
    img = shadow(3 + 7 * s)
    th = int(round(1 + 4 * s))                    # visible trunk below the crown
    w = 0 if s < 0.4 else 1 if s < 0.65 else 2
    trunk(img, th + 2, w)
    cx = AX + 1.5 + (CX - AX - 1.5) * s
    scaled_crown(img, s, AY - th + 1, cx)
    edge_dark(img, LEAF)
    if s < 0.5: stake(img, int(th + (CB - 24) * s * 0.6))
    return img


def growth():
    frames = [seedling(0), seedling(1), seedling(2)]
    for s in (0.26, 0.34, 0.43, 0.52, 0.61, 0.7, 0.79, 0.89):
        frames.append(young(s))
    frames.append(adult.copy())
    return frames


def strip(frames):
    out = Image.new('RGBA', (F * len(frames), F))
    for k, f in enumerate(frames): out.paste(Image.fromarray(f), (k * F, 0))
    return out


if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    g = growth()
    strip(g).save(f'{out}/arvore_crescer.png')
    for k, f in enumerate((seedling(1), young(0.26), young(0.43))):
        strip([f]).save(f'{out}/arvore_muda_{k:02d}.png')
    print('ok', len(g))
