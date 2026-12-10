"""Deer death animation built from the deer's own idle pose (32x41 frames, 4 directions).
Sequence: hit flash + knockback -> stagger -> legs buckle -> body hits ground (dust)
-> head sinks to the ground -> last breaths -> still.  Plus an optional fade-out strip."""
import sys, os, math
import numpy as np
from PIL import Image

IMG, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT + '/frames', exist_ok=True)
FW, FH = 32, 41
SH = (21, 29, 40)
DUST1, DUST2 = (168, 181, 178), (129, 151, 150)
BLOOD, BLOOD2 = (165, 48, 48), (117, 36, 56)
FLASH = (255, 246, 228)
DIRS = [  # (idle sheet, name, head side -1 left / +1 right, head in front of the body?)
    (7, 'noroeste', -1, False), (10, 'sudeste', +1, True), (13, 'sudoeste', -1, True), (16, 'nordeste', +1, False)]


def over(dst, src):
    a = Image.fromarray(dst); a.alpha_composite(Image.fromarray(src)); return np.array(a)


def shift(img, dx, dy):
    out = np.zeros_like(img); h, w = img.shape[:2]
    ys0, ys1 = max(0, dy), min(h, h + dy); xs0, xs1 = max(0, dx), min(w, w + dx)
    out[ys0:ys1, xs0:xs1] = img[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx]
    return out


def rotsprite(img, deg, piv, s=8):
    h, w = img.shape[:2]
    big = np.kron(img, np.ones((s, s, 1), np.uint8))
    th = math.radians(deg); c, sn = math.cos(th), math.sin(th)
    ys, xs = np.mgrid[0:h * s, 0:w * s]
    cx, cy = piv[0] * s, piv[1] * s
    rx = c * (xs - cx) - sn * (ys - cy) + cx
    ry = sn * (xs - cx) + c * (ys - cy) + cy
    ix, iy = np.floor(rx).astype(int), np.floor(ry).astype(int)
    ok = (ix >= 0) & (ix < w * s) & (iy >= 0) & (iy < h * s)
    out = np.zeros_like(big); out[ok] = big[iy[ok], ix[ok]]
    small = np.zeros_like(img)
    blocks = out.reshape(h, s, w, s, 4).transpose(0, 2, 1, 3, 4).reshape(h, w, s * s, 4)
    for yy in range(h):
        for xx in range(w):
            b = blocks[yy, xx]; op = b[b[:, 3] > 0]
            if len(op) >= s * s // 2:
                v, n = np.unique(op, axis=0, return_counts=True); small[yy, xx] = v[n.argmax()]
    return small


def soft_shadow(cx, cy, rx, ry, a=0.62):
    ys, xs = np.mgrid[0:FH, 0:FW] + 0.5
    d = ((xs - cx) / rx) ** 2 + ((ys - cy) / ry) ** 2
    sh = np.zeros((FH, FW, 4), np.uint8); sh[..., :3] = SH
    sh[..., 3] = np.round(np.clip(1 - d, 0, 1) ** 0.8 * a * 255).astype(np.uint8)
    return sh


def put(img, x, y, rgb, a=255):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < FW and 0 <= y < FH:
        p = np.zeros_like(img); p[y, x] = (*rgb, a); img[:] = over(img, p)


def split(f):
    spr = f.copy(); spr[spr[..., 3] < 255] = 0
    sh = f.copy(); sh[f[..., 3] == 255] = 0
    return spr, sh


def build(sheet_no, face, front):
    sheet = np.array(Image.open(f'{IMG}/{sheet_no}.png').convert('RGBA'))
    fr = lambda i: sheet[:, i * FW:(i + 1) * FW]
    stand, sh_stand = split(fr(0))
    mid, sh_mid = split(fr(21))       # artist-drawn: head lowering
    low, sh_low = split(fr(22))       # artist-drawn: head at the ground
    op = stand[..., 3] > 0
    cnt = op.sum(1); mx = cnt.max()
    body_rows = np.where(cnt >= 0.6 * mx)[0]
    T, B = body_rows.min(), body_rows.max()
    hoof = np.where(cnt > 0)[0].max()
    bx = np.where(op[T:B + 1].any(0))[0]; bcx = (bx.min() + bx.max()) / 2
    DMAX = hoof - B - 1                                   # legs fully folded

    leg_cols = (stand[B + 1:, :, 3] > 0).any(0)

    def layers(spr):
        """legs = unchanged pixels below the belly in leg columns; upper = everything else"""
        legs = np.zeros_like(spr)
        m = np.zeros(spr.shape[:2], bool)
        m[B + 1:] = (spr[B + 1:, :, 3] > 0) & leg_cols[None, :] & (spr[B + 1:] == stand[B + 1:]).all(-1)
        legs[m] = spr[m]
        up = spr.copy(); up[m] = 0
        if front:
            # head hangs in front of the body: body sinks fully, the head (pixels that differ
            # from the standing pose) moves as one piece and only until it touches the ground
            H = (up[..., 3] > 0) & ((up[..., :3] != stand[..., :3]).any(-1) | (stand[..., 3] == 0))
            H[:B + 1] &= ~((stand[:B + 1, :, 3] > 0) & (np.abs(np.arange(FW) - bcx) < (bx.max() - bx.min()) / 2 - 3))[...]
            xs_ = np.arange(FW)[None, :]
            H &= (xs_ > bcx - 3) if face > 0 else (xs_ < bcx + 3)   # head side only (keeps the tail on the body)
            hb = np.where(H.any(1))[0].max() if H.any() else hoof
            return legs, up, ('front', H, max(0, hoof - hb))
        # how far each column can sink before touching the ground, slope-limited for a soft neck
        D = np.zeros(FW)
        for x in range(FW):
            ys = np.where(up[:, x, 3] > 0)[0]
            D[x] = min(DMAX, hoof - ys.max()) if len(ys) else DMAX
        for _ in range(FW):
            D = np.minimum(D, np.minimum(np.r_[D[1:], 99], np.r_[99, D[:-1]]) + 2)
        return legs, up, D

    L_low = layers(low); L_mid = layers(mid); L_st = layers(stand)
    lie_shadow = soft_shadow(bcx + 1.5, hoof - 0.5, (bx.max() - bx.min()) / 2 + 3.5, 3.4)

    def sink(L, t, extra=0, head_extra=0, breathe=0):
        legs, up, D = L
        if isinstance(D, tuple):
            _, H, room = D
            head = up.copy(); head[~H] = 0
            body = up.copy(); body[H] = 0
            db = int(round(DMAX * t)) + extra
            if breathe:
                for x in range(FW):
                    ys = np.where(body[:, x, 3] > 0)[0]
                    if len(ys) and ys.min() > 0: body[ys.min() - 1, x] = body[ys.min(), x]
            dh = min(int(round(DMAX * t)), room) + head_extra
            return over(over(legs, shift(body, 0, db)), shift(head, 0, dh))
        out = np.zeros_like(up)
        for x in range(FW):
            full = D[x] >= DMAX - 0.5
            d = int(round(D[x] * t)) + (extra if full else head_extra)
            col = up[:, x]
            if breathe and full:   # top of the back rises 1px
                ys = np.where(col[:, 3] > 0)[0]
                if len(ys):
                    col = col.copy(); col[ys.min() - 1] = col[ys.min()]
            if d > 0: out[d:, x] = col[:-d]
            elif d < 0: out[:d, x] = col[-d:]
            else: out[:, x] = col
        return over(legs, out)

    def frame(spr, sh, t=0.0, dx=0, flash=False, tint=0.0):
        img = shift(spr, dx, 0)
        if flash: img[img[..., 3] > 0, :3] = FLASH
        elif tint:
            m = img[..., 3] > 0
            img[m, :3] = (img[m, :3] * (1 - tint) + np.array(BLOOD2) * tint).astype(np.uint8)
        shd = shift((sh * (1 - t) + lie_shadow * t).astype(np.uint8), dx, 0)
        return over(shd, img)

    back = -face
    frames, delays = [], []
    def add(img, ms): frames.append(img); delays.append(ms)

    hx, hy = (bx.min() + 4, T + 3) if face < 0 else (bx.max() - 4, T + 3)
    rng = np.random.default_rng(sheet_no)
    drops = [(hx + rng.uniform(-1, 1), hy + rng.uniform(-1, 1), back * rng.uniform(0.4, 1.2), -rng.uniform(0.8, 1.8)) for _ in range(5)]
    def blood(img, age, dx=0):
        for k, (x, y, vx, vy) in enumerate(drops):
            px, py = x + vx * age + dx, y + vy * age + 0.45 * age * age
            if py < hoof and age < 6:
                put(img, px, py, BLOOD if k % 2 else BLOOD2, 255 if age < 4 else 150)
    def dust(img, xs, a, big):
        for x in xs:
            pts = [(0, 0, DUST1), (1, 0, DUST1), (0, -1, DUST1), (-1, 0, DUST2), (1, 1, DUST2)] if big else [(0, -1, DUST1), (1, -1, DUST2), (-1, 0, DUST2)]
            for ox, oy, c in pts: put(img, x + ox, hoof + oy, c, a)

    # 1) hit: white flash + knockback, red tint, recoil
    f = frame(stand, sh_stand, dx=back, flash=True)
    for ox, oy in [(0, 0), (-1, -1), (-1, 1), (1, -1), (1, 1)]:
        put(f, hx + ox - face * 2, hy + oy, FLASH)
    add(f, 60)
    f = frame(stand, sh_stand, dx=back * 2, tint=0.45); blood(f, 1, back); add(f, 70)
    f = frame(stand, sh_stand, dx=back, tint=0.2); blood(f, 2, back); add(f, 90)
    # 2) stagger forward, head droops (artist frames 21 / 22)
    f = frame(stand, sh_stand, dx=0); blood(f, 3); add(f, 90)
    f = frame(mid, sh_mid, dx=0); blood(f, 4); add(f, 120)
    f = frame(mid, sh_mid, dx=-back); blood(f, 5); add(f, 110)
    f = frame(sink(L_mid, 0.15), sh_mid, t=0.15, dx=-back); add(f, 100)
    # 3) legs buckle, ease-in, head goes down
    for t, ms in [(0.3, 80), (0.55, 65), (0.85, 55)]:
        add(frame(sink(L_low, t), sh_low, t=t), ms)
    # 4) impact squash + dust, bounce
    f = frame(sink(L_low, 1.0, extra=1), sh_low, t=1); dust(f, (bx.min() - 1, bx.min() + 4, bx.max() - 3, bx.max() + 1), 200, True); add(f, 70)
    f = frame(sink(L_low, 1.0, extra=-1), sh_low, t=1); dust(f, (bx.min() - 3, bx.max() + 3), 130, False); add(f, 80)
    f = frame(sink(L_low, 1.0), sh_low, t=1); add(f, 110)
    # 5) head settles, last breaths, still
    add(frame(sink(L_low, 1.0, head_extra=1), sh_low, t=1), 140)
    add(frame(sink(L_low, 1.0, head_extra=1, breathe=1), sh_low, t=1), 280)
    add(frame(sink(L_low, 1.0, head_extra=1), sh_low, t=1), 340)
    add(frame(sink(L_low, 1.0, head_extra=1, breathe=1), sh_low, t=1), 420)
    add(frame(sink(L_low, 1.0, head_extra=1), sh_low, t=1), 900)

    corpse = frames[-1]
    fades = []
    for k in (0.75, 0.5, 0.25, 0.0):
        g = corpse.copy(); g[..., 3] = (g[..., 3] * k).astype(np.uint8); fades.append(g)
    return frames, delays, fades


strips, all_d = [], None
for sheet_no, name, face, front in DIRS:
    frames, delays, fades = build(sheet_no, face, front)
    all_d = delays
    strip = Image.new('RGBA', (FW * len(frames), FH))
    for i, f in enumerate(frames):
        im = Image.fromarray(f); strip.paste(im, (i * FW, 0))
        im.save(f'{OUT}/frames/morte_{name}_{i:02d}.png')
    strip.save(f'{OUT}/veado_morte_{name}.png')
    fs = Image.new('RGBA', (FW * len(fades), FH))
    for i, f in enumerate(fades): fs.paste(Image.fromarray(f), (i * FW, 0))
    fs.save(f'{OUT}/veado_morte_sumir_{name}.png')
    strips.append((strip, frames, fades))

n = len(strips[0][1])
sheet = Image.new('RGBA', (FW * n, FH * 4))
for r, (s, _, _) in enumerate(strips): sheet.paste(s, (0, r * FH))
sheet.save(f'{OUT}/veado_morte_spritesheet.png')

# preview: 4 directions side by side, death then fade, looping
S = 5; pv = []; pd = []
seq = [(i, 'd') for i in range(n)] + [(i, 'f') for i in range(4)] + [(None, 'blank')]
for i, kind in seq:
    c = Image.new('RGBA', (FW * 4 + 24, FH + 6), (236, 232, 220, 255))
    for r, (_, frames, fades) in enumerate(strips):
        if kind == 'blank': continue
        f = frames[i] if kind == 'd' else fades[i]
        c.alpha_composite(Image.fromarray(f), (4 + r * (FW + 5), 3))
    pv.append(c.convert('RGB').resize((c.width * S, c.height * S), Image.NEAREST))
    pd.append(all_d[i] if kind == 'd' else (90 if kind == 'f' else 500))
pv[0].save(f'{OUT}/veado_morte_preview.gif', save_all=True, append_images=pv[1:], duration=pd, loop=0)
v = Image.new('RGBA', sheet.size, (236, 232, 220, 255)); v.alpha_composite(sheet)
v.resize((sheet.width * 3, sheet.height * 3), Image.NEAREST).save(sys.argv[3])
print('frames per direction', n, 'delays', all_d)
