"""Roman Lanceiro death, from the villager's own death strip (kneels, then falls on his side):
- upright frames (kneeling): dressed exactly like the idle (roman.dress_roman, helmet tracks the head);
- falling / lying frames: the same dress rules measured ALONG THE BODY AXIS (head -> feet), so the
  armour bands, belt, tunic hem and bare legs stay in place when the body is rotated; the helmet is
  the idle galea rotated with the head (RotSprite-style: 8x up, rotate, majority down);
- the spear tips over and lands on the ground, the shield falls flat."""
import math
import numpy as np
from PIL import Image
import troops as T
import roman as R
import heads2 as H
import frame_check as FC
from warrior import rgb, HAT, SHIRT, TEAM, remove_hat

SRC = 'C:/Users/Usuario/Dominium/public/assets/unidades/aldeao/morrer/unit_aldeao_%s_%s.png'
HATONLY = set(HAT) - {(81, 49, 37), (90, 52, 39), (101, 59, 43)}
OUTL = R.OUTL
SHADE = {(252, 254, 254): 3, (182, 191, 207): 2, (168, 175, 189): 2, (155, 162, 177): 1, (140, 148, 165): 1, (125, 134, 153): 0}
TSH = {TEAM[0]: 3, TEAM[1]: 2, TEAM[2]: 1, TEAM[3]: 0}
UPRIGHT = 13            # frames before this are dressed like the idle


def frames(d, kind='morrer'):
    a = np.array(Image.open(SRC % (kind, d)).convert('RGBA'))
    return [a[:, i * 64:(i + 1) * 64].copy() for i in range(a.shape[1] // 64)]


def hat_mask(f):
    m = np.zeros(f.shape[:2], bool)
    for y, x in zip(*np.where(f[..., 3] == 255)):
        if rgb(f, y, x) in HATONLY: m[y, x] = True
    cs = sorted(FC.comps(m), key=len, reverse=True)
    out = np.zeros_like(m)
    if cs:
        for y, x in cs[0]: out[y, x] = True
        # brim pieces touching the main comp
        for c in cs[1:]:
            if len(c) >= 2 and min(abs(y - yy) + abs(x - xx) for y, x in c for yy, xx in cs[0][:200]) <= 2:
                for y, x in c: out[y, x] = True
    return out


def axis(f, hm):
    hy, hx = np.argwhere(hm).mean(0)
    b = np.zeros(f.shape[:2], bool)
    for y, x in zip(*np.where(f[..., 3] == 255)):
        if rgb(f, y, x) in R.BOOTC and not hm[y, x]: b[y, x] = True
    fy, fx = np.argwhere(b).mean(0)
    return (hx, hy), (fx, fy)


def calib(d):
    """Body-axis distances (from the hat centre) of the idle's armour/belt/hem lines, from frame 0."""
    f = frames(d)[0]
    hm = hat_mask(f); (hx, hy), _ = axis(f, hm)
    b, hd = remove_hat(f)
    h, w = b.shape[:2]; ft = hd['face_top']
    mrows = [y for y in range(ft, h) if any(rgb(b, y, x) in TEAM for x in range(w) if b[y, x, 3] == 255)]
    mtop, mbot = min(mrows), max(mrows)
    waist = mtop + int(round((mbot - mtop) * 0.5))
    srows = [y for y in range(ft, h) if any(rgb(b, y, x) in SHIRT for x in range(w) if b[y, x, 3] == 255)]
    stop = min(srows)
    bib = [x for y in range(mtop, waist) for x in range(w) if b[y, x, 3] == 255 and rgb(b, y, x) in TEAM]
    half = (max(bib) - min(bib)) / 2 + 1
    return dict(waist=waist - hy, mtop=mtop - hy, stop=stop - hy, half=half, bx=(max(bib) + min(bib)) / 2 - hx)


def dress_axis(f, d, C, hm):
    (hx, hy), (fx, fy) = axis(f, hm)
    ax, ay = fx - hx, fy - hy; n = math.hypot(ax, ay); ax, ay = ax / n, ay / n
    out = f.copy()
    for y, x in zip(*np.where(f[..., 3] == 255)):
        if hm[y, x]: continue
        c = rgb(f, y, x)
        u = (x + 0.5 - hx) * ax + (y + 0.5 - hy) * ay           # along the body, from the head
        v = (x + 0.5 - hx) * -ay + (y + 0.5 - hy) * ax          # across it
        wu = u - C['waist']
        if c in SHIRT:
            if wu < 0 and abs(v - C['bx']) <= C['half']:
                r = int(math.floor(u - C['stop']))
                col = R.IRON[0] if r % 3 == 2 else R.IRON[min(3, SHADE[c] + (1 if r % 3 == 0 else 0))]
            elif u - C['stop'] <= 1.5:
                col = R.IRON[min(3, SHADE[c] + 1)]
            else:
                col = R.TUNIC[c]
            out[y, x] = (*col, 255)
        elif c in TEAM:
            if wu < 0:
                r = int(math.floor(u - C['mtop']))
                col = R.IRON[0] if r % 3 == 2 else R.IRON[min(3, max(0, TSH[c] + (1 if r % 3 == 0 else 0)))]
            elif wu < 2: col = R.BRASS[1] if (x + y) % 3 == 0 else R.LEATH[1]
            elif wu < 4: col = R.LEATH[1] if (x + y) % 2 else R.LEATH[0]
            elif wu < 5: col = c
            else: col = R.SKIN[TSH[c]]
            out[y, x] = (*col, 255)
        elif c in R.BOOTC:
            out[y, x] = (*(R.LEATH[1] if (y % 2 == 0 or c in ((67, 41, 36), (81, 49, 37))) else R.SKIN[1]), 255)
        elif c in ((217, 150, 49), (234, 166, 50)):
            out[y, x] = (*R.BRASS[2], 255)
    return out


def helmet_img(d):
    """The idle galea as an image plus its offset from the villager hat centre (idle frame)."""
    g = H.geom(d); px = R.galea(g)
    a = T.load_idle(d)
    anc = H.hat_anchor(a); dx = anc[0] - g['anchor'][0]; dy = anc[1] - g['anchor'][1]
    pts = {(x + dx, y + dy): c for (x, y), c in px.items()}
    hm = hat_mask(a); hy, hx = np.argwhere(hm).mean(0)
    return pts, (hx, hy)


def rotsprite(pts, ang, centre):
    """Rotate a pixel dict about centre by ang degrees (clockwise on screen) RotSprite-style."""
    S = 8
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    x0, y0 = min(xs) - 8, min(ys) - 8; W = max(xs) - x0 + 9; Hh = max(ys) - y0 + 9
    big = {}
    th = math.radians(ang); co, si = math.cos(th), math.sin(th)
    cx, cy = centre
    res = {}
    votes = {}
    for (x, y), c in pts.items():
        for sy in range(S):
            for sx in range(S):
                px_ = x + (sx + 0.5) / S - cx; py_ = y + (sy + 0.5) / S - cy
                rx = px_ * co - py_ * si + cx; ry = px_ * si + py_ * co + cy
                k = (int(math.floor(rx)), int(math.floor(ry)))
                votes.setdefault(k, {}); votes[k][c] = votes[k].get(c, 0) + 1
    for k, vv in votes.items():
        tot = sum(vv.values())
        if tot >= S * S * 0.45:
            # the outline loses to colours unless it clearly dominates, so details survive
            best = max(vv.items(), key=lambda kv: kv[1] * (0.8 if kv[0] == OUTL else 1.0))
            res[k] = best[0]
    return res


def outline_cut(img, removed):
    """Body pixels exposed where the hat was taken away get an outline on the empty side."""
    h, w = img.shape[:2]
    for y, x in zip(*np.where(removed)):
        if img[y, x, 3]: continue
        if any(0 <= y + ey < h and 0 <= x + ex < w and img[y + ey, x + ex, 3] == 255 and not removed[y + ey, x + ex]
               and rgb(img, y + ey, x + ex) != OUTL for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            img[y, x] = (*OUTL, 255)


def tilt(f, hm):
    (hx, hy), (fx, fy) = axis(f, hm)
    return math.degrees(math.atan2(hx - fx, fy - hy))


def body_frames(d):
    """Dressed death frames (no weapons yet)."""
    fr = frames(d)
    C = calib(d)
    helm, (hx0, hy0) = helmet_img(d)
    a0 = tilt(fr[0], hat_mask(fr[0]))
    out = []
    for i, f in enumerate(fr):
        if i < UPRIGHT:
            out.append(R.dress_roman(f.copy(), d)); continue
        hm = hat_mask(f)
        img = dress_axis(f, d, C, hm)
        cut = hat_with_outline(f, hm)
        img[cut] = 0
        outline_cut(img, cut)
        (hx, hy), _ = axis(f, hm)
        ang = tilt(f, hm) - a0
        rot = rotsprite(helm, ang, (hx0, hy0))
        h, w = img.shape[:2]
        for (x, y), c in rot.items():
            X, Y = int(round(x + hx - hx0)), int(round(y + hy - hy0))
            if 0 <= X < w and 0 <= Y < h:
                if c == OUTL and img[Y, X, 3] == 255 and rgb(img, Y, X) != OUTL: continue
                img[Y, X] = (*c, 255)
        out.append(fill_holes(clean_outline(img)))
    return out


def hat_with_outline(f, hm):
    """Hat pixels plus the outline that only outlined the hat."""
    h, w = f.shape[:2]; out = hm.copy()
    for y, x in zip(*np.where(f[..., 3] == 255)):
        if rgb(f, y, x) != OUTL: continue
        nb = [(y + ey, x + ex) for ey in (-1, 0, 1) for ex in (-1, 0, 1) if (ey or ex) and 0 <= y + ey < h and 0 <= x + ex < w]
        col = [(Y, X) for Y, X in nb if f[Y, X, 3] == 255 and rgb(f, Y, X) != OUTL]
        if col and all(hm[Y, X] for Y, X in col): out[y, x] = True
    return out


def clean_outline(img, passes=3):
    h, w = img.shape[:2]
    for _ in range(passes):
        kill = []
        for y, x in zip(*np.where(img[..., 3] == 255)):
            if rgb(img, y, x) != OUTL: continue
            if not any(img[Y, X, 3] == 255 and rgb(img, Y, X) != OUTL
                       for Y in range(max(0, y - 1), min(h, y + 2)) for X in range(max(0, x - 1), min(w, x + 2))):
                kill.append((y, x))
        if not kill: break
        for y, x in kill: img[y, x] = 0
    return img


def flat_shield(f, x0, x1, y):
    """Scutum lying flat on the ground (seen from above at an angle): team face with brass rim and
    boss, outlined; behind the body."""
    rows = [OUTL, R.BRASS[2], TEAM[0], TEAM[1], TEAM[2], R.BRASS[0], OUTL]
    tmp = np.zeros_like(f); cx = (x0 + x1) // 2
    for k, c in enumerate(rows):
        for x in range(x0, x1 + 1):
            if x in (x0, x1): cc = OUTL
            elif x in (x0 + 1, x1 - 1) and 0 < k < len(rows) - 1: cc = R.BRASS[1]
            else: cc = c
            if k in (2, 3, 4) and x == cx: cc = TEAM[3] if k != 3 else R.BRASS[2]     # spine + boss
            tmp[y - len(rows) + 1 + k, x] = (*cc, 255)
    m = (tmp[..., 3] > 0) & (f[..., 3] < 255)
    f[m] = tmp[m]


def falling_shield(f, cx, cy, view, sx, drop):
    tmp = np.zeros_like(f)
    R.scutum(tmp, cx, cy + drop, 'front' if view == 'back' else view, sx)
    m = (tmp[..., 3] > 0) & (f[..., 3] < 255)
    f[m] = tmp[m]


def with_weapons(d):
    import roman_hold2 as RH
    body = body_frames(d)
    sx, view = H.VIEW[d]
    ref = body[0].copy(); ref[ref[..., 3] < 255] = 0                  # no shadow in the measurements
    out = [RH.arm_weapons(body[0].copy(), d, ref)]
    side = view == 'side'
    g = RH.hand_cols(ref, 0 if side else 1) or RH.hand_cols(ref, 0)
    lh = R.hand_above_hem(ref, -1)
    foot = np.where(ref[..., 3] == 255)[0].max()
    gx = g[0] + (1 if side else 0)
    dirn = 1                                                       # tips over away from the body, outward
    a_start = math.degrees(math.atan(0.7)) if side else 0
    lie = (1, 0.0)                                                 # flat on the ground line, like the other units
    a_end = math.degrees(math.atan2(lie[0], -lie[1]))
    L_end = min(20, 55 - gx)
    TIP = [(a_start + (a_end - a_start) * t, 22 + (L_end - 22) * t) for t in (0.3, 0.62, 0.88)]
    for i in range(1, len(body)):
        f = body[i].copy()
        # shield: slips down, then lies flat beside the feet
        if lh:
            scx, scy = (lh[0], lh[1] - 4) if side else (lh[0] - 1, lh[1] - 4)
            if i == 1: falling_shield(f, scx, scy, view, sx, 2)
            elif i == 2: falling_shield(f, scx, scy, view, sx, 4)
            else:
                w = 10 if not side else 8
                x0 = max(19, int(round(scx - w / 2)) - 3)
                flat_shield(f, x0, x0 + w, foot)
        # spear: tips over around its butt and lands on the ground
        tmp = f.copy()
        if i <= 3:
            a, L = TIP[i - 1]; a = math.radians(a)
            T.spear(tmp, (gx + 0.01, foot - 0.5), (math.sin(a), -math.cos(a)), 0, L)
        else:
            T.spear(tmp, (gx + 0.01, foot - 0.99), lie, 0, L_end)
        m = (tmp[..., 3] > 0) & (f[..., 3] < 255)
        f[m] = tmp[m]
        out.append(f)
    for f in out: f[foot + 1:][f[foot + 1:, :, 3] == 255] = 0   # ground line, as in the other deaths
    return out


def fill_holes(img):
    from collections import deque
    m = img[..., 3] == 255; h, w = m.shape
    outside = np.zeros_like(m)
    q = deque([(y, x) for y in range(h) for x in (0, w - 1) if not m[y, x]] + [(y, x) for x in range(w) for y in (0, h - 1) if not m[y, x]])
    for y, x in q: outside[y, x] = True
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and not m[ny, nx] and not outside[ny, nx]:
                outside[ny, nx] = True; q.append((ny, nx))
    for y, x in zip(*np.where(~m & ~outside)): img[y, x] = (*OUTL, 255)
    return img
