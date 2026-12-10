"""Horse (cavalo) built from the deer (cervo) strips: same body, frames and timing.
  - antlers removed, small ears on the head
  - coat recoloured (three coats: baio, alazao, tordilho)
  - dark mane along the top of the neck and a long hanging tail at the rump
Output: animais/cavalo/unit_cavalo_<coat>_<anim>_<dir>.png  (anim: parado, andar, correr, morrer)"""
import sys, os
import numpy as np
from PIL import Image

SRC = r'C:/Users/Usuario/Dominium/public/assets/animais/cervo'
DIRS = ['ne', 'nw', 'se', 'sw']
ANIMS = ['parado', 'andar', 'correr', 'morrer']
HEAD = {'ne': 1, 'se': 1, 'nw': -1, 'sw': -1}

# deer palette
BODY, LIGHT, SHADE, ANT_D, DARK, ANT_L, CREAM, DEEP = (207, 87, 60), (218, 134, 62), (165, 48, 48), (96, 44, 44), (52, 28, 39), (136, 75, 43), (232, 193, 112), (117, 36, 56)
BODYCOL = {BODY, LIGHT, SHADE, CREAM, DEEP}
COATS = {
    #           body             light            shade            cream(muzzle)    deep             mane             mane hi
    'baio':     [(136, 75, 43), (173, 119, 87), (96, 44, 44), (192, 148, 115), (77, 43, 50), (36, 21, 39), (77, 43, 50)],
    'alazao':   [(190, 102, 50), (218, 134, 62), (136, 62, 43), (232, 193, 112), (96, 44, 44), (122, 52, 40), (173, 89, 55)],
    'tordilho': [(168, 181, 178), (214, 218, 210), (122, 132, 140), (236, 236, 228), (82, 92, 104), (66, 76, 90), (122, 132, 140)],
}


def frames_of(path):
    im = np.array(Image.open(path).convert('RGBA'))
    F = im.shape[0]
    return [im[:, k * F:(k + 1) * F].copy() for k in range(im.shape[1] // F)], F


def col(f, x, y):
    return tuple(int(v) for v in f[y, x, :3])


def opaque(f):
    return f[..., 3] == 255


def components(mask):
    H, W = mask.shape
    lab = -np.ones((H, W), int); comps = []
    for y in range(H):
        for x in range(W):
            if mask[y, x] and lab[y, x] < 0:
                st = [(y, x)]; lab[y, x] = len(comps); cur = []
                while st:
                    cy, cx = st.pop(); cur.append((cy, cx))
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        ny, nx = cy + dy, cx + dx
                        if 0 <= ny < H and 0 <= nx < W and mask[ny, nx] and lab[ny, nx] < 0:
                            lab[ny, nx] = len(comps); st.append((ny, nx))
                comps.append(cur)
    return comps


def convert(f, side, coat, standing=True):
    f = f.copy(); H, W = f.shape[:2]
    op = opaque(f)
    # 1) antlers: their two browns, then dark tips left floating
    gone = set()
    for y in range(H):
        for x in range(W):
            if op[y, x] and col(f, x, y) in (ANT_D, ANT_L): f[y, x] = 0; gone.add((x, y))
    # dark antler tips: dark pixels chained to what was removed (flood through the darkest colour)
    st = list(gone)
    while st:
        x, y = st.pop()
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                X, Y = x + dx, y + dy
                if 0 <= X < W and 0 <= Y < H and (X, Y) not in gone and f[Y, X, 3] == 255 and col(f, X, Y) == DARK and dy <= 0:
                    f[Y, X] = 0; gone.add((X, Y)); st.append((X, Y))
    op = opaque(f)
    comps = components(op)
    if comps:
        big = max(comps, key=len)
        for c in comps:
            if c is not big and len(c) < 12:
                for y, x in c: f[y, x] = 0
    op = opaque(f)
    if not op.any(): return f
    ys, xs = np.where(op)
    top = {x: ys[xs == x].min() for x in set(xs.tolist())}
    pal = COATS[coat]
    mane = set(); tail = set(); ears = set(); muzzle = set()
    if standing:
        # body columns = those whose top pixel is a body colour (legs/shadow excluded by the height)
        cxm = (xs.min() + xs.max()) / 2
        head_cols = [x for x in top if (x - cxm) * side > 0]
        hx = min(head_cols, key=lambda x: (top[x], -abs(x - cxm))) if head_cols else int(cxm)
        # 2) ears on top of the head
        ty = top[hx]
        for dy in (1, 2):
            if ty - dy >= 0: ears.add((hx, ty - dy))
        if ty - 1 >= 0 and (hx - side) in top: ears.add((hx - side, ty - 1))
        # 3) mane: along the top of the neck, from just behind the head down to the withers
        back = top.get(int(round(cxm)), top[hx] + 4)
        for k in range(2, 12):
            x = hx - side * k
            if x not in top or top[x] >= back: break
            mane.add((x, top[x])); mane.add((x, top[x] + 1))
            if k % 2 == 0 and top[x] - 1 >= 0: mane.add((x, top[x] - 1))      # tufts
        # longer face: the muzzle reaches one-two pixels further forward
        band = [(x, y) for y, x in zip(ys, xs) if ty + 2 <= y <= ty + 5 and abs(x - hx) <= 5]
        rows = {}
        for x, y in band:
            if y not in rows or (x - rows[y]) * side > 0: rows[y] = x
        for y, fx in rows.items():
            n = 2 if y in (ty + 3, ty + 4) else 1
            c = col(f, fx, y)
            for i in range(1, n + 1):
                if 0 <= fx + side * i < W and f[y, fx + side * i, 3] < 255:
                    f[y, fx + side * i] = (*c, 255)
            muzzle.add((fx + side * n, y))
        # 4) tail: long and hanging from the rump (the far end of the back)
        rear = [x for x in top if (x - cxm) * side < 0]
        if rear:
            xr = min(rear, key=lambda x: x * side)              # farthest from the head
            inner = xr + side
            y0 = top.get(inner, top[xr]) + 1
            for j in range(9):
                tx = xr - side * (1 if j < 6 else 2 if j < 8 else 2)
                tail.add((tx, y0 + j))
                if 1 <= j <= 6: tail.add((tx + side, y0 + j + 1))
            tail.add((xr, y0 - 1)); tail.add((xr - side, y0 - 1))
    # 5) recolour the coat
    cmap = {BODY: pal[0], LIGHT: pal[1], SHADE: pal[2], CREAM: pal[3], DEEP: pal[4]}
    for y in range(H):
        for x in range(W):
            if f[y, x, 3] == 255:
                c = col(f, x, y)
                if c in cmap: f[y, x, :3] = cmap[c]
    for (x, y) in ears:
        if 0 <= x < W and 0 <= y < H: f[y, x] = (*(pal[0] if (x, y) != min(ears, key=lambda p: p[1]) else pal[2]), 255)
    for (x, y) in muzzle:
        if 0 <= x < W and 0 <= y < H and f[y, x, 3] == 255: f[y, x, :3] = pal[4]          # dark nose
    for (x, y) in mane:
        if 0 <= x < W and 0 <= y < H: f[y, x] = (*(pal[6] if (x + y) % 3 == 0 else pal[5]), 255)
    for (x, y) in tail:
        if 0 <= x < W and 0 <= y < H and not (f[y, x, 3] == 255 and col(f, x, y) in (pal[0], pal[1], pal[3])):
            f[y, x] = (*(pal[6] if (x * 2 + y) % 4 == 0 else pal[5]), 255)
    return f


def build(coat):
    out = {}
    for a in ANIMS:
        for d in DIRS:
            fr, F = frames_of(f'{SRC}/unit_cervo_{a}_{d}.png')
            out[(a, d)] = [convert(f, HEAD[d], coat, standing=(a != 'morrer' or k < 2)) for k, f in enumerate(fr)]
    return out


def save(anim, coat, base):
    os.makedirs(base, exist_ok=True)
    for (a, d), frs in anim.items():
        F = frs[0].shape[0]
        s = Image.new('RGBA', (F * len(frs), F))
        for k, f in enumerate(frs): s.paste(Image.fromarray(f), (k * F, 0))
        s.save(f'{base}/unit_cavalo_{coat}_{a}_{d}.png')


if __name__ == '__main__':
    base = sys.argv[1]
    for coat in COATS:
        save(build(coat), coat, base)
    print('ok')
