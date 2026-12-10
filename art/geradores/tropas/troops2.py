"""v3 of the Chefatura troops: fixed head pieces (heads2), legs repaired from similar frames,
weapons always gripped by a visible fist."""
import math
import numpy as np
import troops as T
import heads2 as H
import frame_check as FC
from troops import (load_idle, find_tool, load_walk, load_atk, pad, strip_tool, dress, hand_of, spear, fist, bow,
                    quiver, rgb, WALK, ATK, COVER, VIEW, LONG, TEAM, OUTL, body_frame, raster, paint)
from warrior import remove_hat


def body(b0, d, kind, ref, ft_force=None):
    """Dress the body, then the fixed head piece for this troop."""
    b, hd = dress(b0, d, 'lanceiro', ft_force=ft_force)
    if hd is None:
        return b0, None
    b = H.apply_head(b, d, kind, ref=ref)
    if kind == 'arqueiro':
        quiver_v2(b, d, ref)
    return b, hd


def quiver_v2(b, d, ref):
    """Quiver on the back, placed from the head piece's position (stable across frames)."""
    px_, g = H.piece(d, 'arqueiro')
    anc = H.hat_anchor(ref)
    if anc is None: return
    dx = int(round(anc[0] - g['anchor'][0])); dy = anc[1] - g['anchor'][1]
    hd = dict(x0=g['x0'] + dx, x1=g['x1'] + dx, face_top=g['ft'] + dy + 1)
    quiver(b, hd, d)


# ------------------------------------------------------------------ nothing of the body may vanish
BODYC = set(T.SKINS) | set(T.SHIRT) | set(TEAM) | set(T.HAIR) | {(217, 150, 49), (234, 166, 50)}


def handle_pixels(O, info, limit=40):
    """The whole wooden handle: wood pixels on the grip->head line, grown through touching wood."""
    from collections import deque
    h, w = O.shape[:2]
    far, _ = T.handle_ends(O, info)
    seeds = [(y, x) for (x, y) in raster([far, info['H']]) if 0 <= y < h and 0 <= x < w and O[y, x, 3] and rgb(O, y, x) in T.tools.WOOD]
    seen = set(seeds); q = deque(seeds)
    while q and len(seen) < limit:
        y, x = q.popleft()
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                Y, X = y + dy, x + dx
                if (Y, X) not in seen and 0 <= Y < h and 0 <= X < w and O[Y, X, 3] and rgb(O, Y, X) in T.tools.WOOD:
                    seen.add((Y, X)); q.append((Y, X))
    return seen


def restore_lost(O, F, D, kind, legs_from=None, info=None):
    """O: villager frame, F: our frame, D: the villager frame dressed (same recolouring, axe and
    hat still there). Every body pixel of O (skin, shirt, overalls, hair, buttons) that is missing
    in F comes back from D, with the outline around it - except where the axe was, the hat rows
    and (side walks) the legs we redraw."""
    import lost_check as LC
    h, w = O.shape[:2]
    axe = LC.axe_mask(O, info) if info else np.zeros((h, w), bool)
    _, hd = remove_hat(O)
    top = hd['face_top'] + 2 if hd else 0
    out = F.copy(); back = []
    for y in range(top, h):
        if legs_from is not None and y >= legs_from: break
        for x in range(w):
            if O[y, x, 3] and not out[y, x, 3] and not axe[y, x] and rgb(O, y, x) in BODYC and D[y, x, 3]:
                out[y, x] = D[y, x]; back.append((y, x))
    for y, x in back:                                    # their outline
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                Y, X = y + dy, x + dx
                if 0 <= Y < h and 0 <= X < w and not out[Y, X, 3] and O[Y, X, 3] and rgb(O, Y, X) == OUTL and not axe[Y, X]:
                    out[Y, X] = (*OUTL, 255)
    return out


def waist_of(img):
    ys = [y for y in range(img.shape[0]) for x in range(img.shape[1]) if img[y, x, 3] and rgb(img, y, x) in TEAM]
    return (min(ys) + max(ys)) // 2 if ys else img.shape[0] // 2


def stripped_strip(d):
    """Walk strip with the axe removed; where the axe covered the legs, the legs are copied
    from the most similar frame of the same walk (never invented)."""
    O = load_walk(d); S = []; infos = []
    for k, f in enumerate(O):
        key = (d, k + 1)
        b, info = strip_tool(f, WALK.get(key), hidden=(key in WALK and WALK[key] is None), fill=False)
        S.append(b); infos.append(info)
    n = len(O)
    D = [(O[i][..., 3] > 0) & ((S[i][..., 3] == 0) | np.any(S[i] != O[i], axis=-1)) for i in range(n)]
    h, w = O[0].shape[:2]
    for i in range(n):
        wy = waist_of(O[i])
        legs = np.zeros((h, w), bool); legs[wy:] = True
        need = D[i] & legs
        if not need.any(): continue
        best, bs = None, 1e9
        for j in range(n):
            if j == i: continue
            m = legs & ~D[i] & ~D[j] & ((S[i][..., 3] > 0) | (S[j][..., 3] > 0))
            if not m.any(): continue
            diff = np.abs(S[i][m].astype(int) - S[j][m].astype(int)).sum() / m.sum()
            if diff < bs: bs, best = diff, j
        if best is None: continue
        for y, x in zip(*np.where(need)):
            if not D[best][y, x] and S[best][y, x, 3]:
                S[i][y, x] = S[best][y, x]
    return S, infos


# ------------------------------------------------------------------ legs drawn for the side walks
LEGC = [(52, 28, 39), (77, 43, 50), (122, 72, 65), (136, 75, 43)]      # wraps: dark .. light
BOOT = [(36, 21, 39), (52, 28, 39)]
SKINSET = set(T.SKINS)
HANDLE_DK = {(67, 41, 36), (39, 40, 53), (75, 74, 74), (116, 112, 111), (140, 135, 133), (58, 54, 54), (93, 92, 92)}


def draw_leg(px, hip, foot, lift, dark, facing):
    """Thigh + shin 3px wide (lit / mid / shade), knee bent forward when the foot is lifted,
    a 2-row boot with the toe forward."""
    hx, hy = hip; fx, fy = foot
    kx = (hx + fx) / 2 + facing * (0.6 + lift * 0.7); ky = (hy + fy) / 2 - lift * 0.4
    pal = (LEGC[1], LEGC[2], LEGC[0]) if dark else (LEGC[3], LEGC[2], LEGC[1])
    for a, b in (((hx, hy), (kx, ky)), ((kx, ky), (fx, fy - 2.0))):
        for (x, y) in raster([a, b]):
            px[(x - 1, y)] = pal[0]; px[(x, y)] = pal[1]; px[(x + 1, y)] = pal[2]
    bx, by = int(math.floor(fx + 0.5)), int(math.floor(fy + 0.5))
    bc = BOOT[0] if dark else BOOT[1]
    for x in range(bx - 1, bx + 2):
        px[(x, by - 1)] = bc; px[(x, by)] = bc
    px[(bx + 2 * facing, by)] = bc
    px[(bx - 1, by - 1)] = (77, 43, 50) if not dark else bc


def side_legs(img, k, n, facing, hip_y, foot_y, cx, depth):
    """Two legs for frame k of an n-frame walk cycle. depth: vertical offset between near/far leg
    (diagonal views) ; facing: +1 right."""
    ph = k / n * 2 * math.pi
    L = foot_y - hip_y
    out = {}
    for leg, (sign, dark) in enumerate(((1, True), (-1, False))):        # far leg first, then near
        s = math.sin(ph) * sign
        stride = 2.2 * s * facing
        lift = max(0.0, math.cos(ph) * sign) * 1.8
        hip = (cx + (-1.5 if dark else 1.0), hip_y)
        foot = (hip[0] + stride, foot_y - lift - (depth if dark else 0))
        px = {}
        draw_leg(px, hip, foot, lift, dark, facing)
        paint(img, px)


def walk_body(d, kind):
    """Upper body from the villager's walk (stripped of the axe); legs drawn for side/diagonal views."""
    O = load_walk(d)
    S = []
    for k, f in enumerate(O):
        key = (d, k + 1)
        b, info = strip_tool(f, WALK.get(key), hidden=(key in WALK and WALK[key] is None), fill=False)
        S.append((f, b))
    fts = [remove_hat(f)[1]['face_top'] for f, _ in S]
    med = int(np.median(fts))
    ancs = [H.hat_anchor(f) for f, _ in S]
    H.SNAP = (float(np.median([a[0] for a in ancs])), int(np.median([a[1] for a in ancs])))
    sx = VIEW[d][0]
    out = []
    feet = [int(np.where(f[..., 3] > 0)[0].max()) for f, _ in S]
    foot_y = int(np.median(feet))
    for k, (f, b0) in enumerate(S):
        b, hd = body(b0, d, kind, f, ft_force=(med if fts[k] < med - 1 else None))
        Dd, _ = dress(f, d, 'lanceiro', ft_force=(med if fts[k] < med - 1 else None))
        key = (d, k + 1)
        info = None if (key in WALK and WALK[key] is None) else T.find_tool(f, WALK.get(key))
        legs_from = (hd['waist'] + 4) if (hd is not None and d not in ('n', 's')) else None
        b = restore_lost(f, b, Dd, kind, legs_from=legs_from, info=info)
        b = T.tools.clean_floating(b, None, maxn=8)
        if d not in ('n', 's') and hd is not None:
            hip_y = hd['waist'] + 4
            cx = (hd['tx0'] + hd['tx1']) / 2
            # what is left of the axe handle: only the wood connected to the handle itself
            if info is not None:
                for (y, x) in handle_pixels(f, info):
                    if b[y, x, 3] and rgb(b, y, x) in T.tools.WOOD: b[y, x] = 0
            b = orphan_outline(b)
            # keep the hands that hang below the hip, drop the rest of the old legs
            for y in range(hip_y, b.shape[0]):
                for x in range(b.shape[1]):
                    if b[y, x, 3] and not (rgb(b, y, x) in SKINSET or (rgb(b, y, x) == OUTL and any(
                            0 <= x + dx < b.shape[1] and 0 <= y + dy < b.shape[0] and b[y + dy, x + dx, 3] and rgb(b, y + dy, x + dx) in SKINSET
                            for dx in (-1, 0, 1) for dy in (-1, 0, 1)))):
                        b[y, x] = 0
            # the skirt of the tunic closes the waist
            legs = b.copy(); legs[:] = 0
            side_legs(legs, k, len(S), sx or 1, hip_y - 1, foot_y, cx, depth=(1 if VIEW[d][1] != 'side' else 0))
            m = (legs[..., 3] > 0) & ~((b[..., 3] > 0) & np.isin(b[..., 0], [c[0] for c in SKINSET]))
            b[m] = legs[m]
        out.append(b)
    H.SNAP = None
    return [lone_pixels(b) for b in out]


def lone_pixels(b):
    """Single coloured pixels hanging off the figure (1 or no neighbour)."""
    out = b.copy(); h, w = b.shape[:2]
    for y in range(h):
        for x in range(w):
            if out[y, x, 3] == 255 and rgb(out, y, x) != OUTL:
                nb = sum(1 for Y in range(max(0, y - 1), min(h, y + 2)) for X in range(max(0, x - 1), min(w, x + 2))
                         if (Y, X) != (y, x) and out[Y, X, 3] == 255)
                col = sum(1 for Y in range(max(0, y - 1), min(h, y + 2)) for X in range(max(0, x - 1), min(w, x + 2))
                          if (Y, X) != (y, x) and out[Y, X, 3] == 255 and rgb(out, Y, X) != OUTL)
                if nb <= 1 or col == 0: out[y, x] = 0
    return orphan_outline(out)


def orphan_outline(b, passes=4):
    """Outline pixels that outline nothing (strands left from the axe handle)."""
    out = b.copy(); h, w = b.shape[:2]
    for _ in range(passes):
        kill = []
        for y in range(h):
            for x in range(w):
                if out[y, x, 3] and rgb(out, y, x) == OUTL:
                    col = sum(1 for Y in range(max(0, y - 1), min(h, y + 2)) for X in range(max(0, x - 1), min(w, x + 2))
                              if (Y, X) != (y, x) and out[Y, X, 3] and rgb(out, Y, X) != OUTL)
                    if col == 0: kill.append((y, x))
        if not kill: break
        for y, x in kill: out[y, x] = 0
    return out


# ------------------------------------------------------------------ assembled troops
def smooth_hands(frames, side=1):
    hs = []
    for b in frames:
        hp = hand_of(b, side); hs.append((hp[0] + 0.5, hp[1] + 0.5) if hp else None)
    ok = [h for h in hs if h]
    mx, my = float(np.median([h[0] for h in ok])), float(np.median([h[1] for h in ok]))
    return [(mx + max(-1.0, min(1.0, h[0] - mx)), my + max(-1.5, min(1.5, h[1] - my))) if h else (mx, my) for h in hs]


def idle(d, kind):
    a = pad(load_idle(d), 40, 44)
    b, hd = body(a, d, kind, a)
    hp = hand_of(b, 1)
    if hp:
        g = (hp[0] + 0.5, hp[1] + 0.5)
        foot = np.where(b[..., 3] > 0)[0].max()
        if kind == 'lanceiro':
            back = foot - g[1] - 0.5
            spear(b, g, (0.08, -1), back, 25 - back); fist(b, g[0] - 1, g[1] - 1)
        elif kind == 'arqueiro':
            bow(b, (g[0] + 1.0, g[1] - 1.5), (1, 0), half=8); fist(b, g[0] - 0.5, g[1] - 1)
    return b


def spear_behind_head(b, g, v, back, front):
    """In the hand (on top) below the shoulders, behind the head above them; the bronze blade
    is always seen."""
    tmp = b.copy(); spear(tmp, g, v, back, front)
    blade = np.isin(tmp[..., 0], [c[0] for c in T.BRONZE] + [255]) & (tmp[..., 3] == 255) & np.any(tmp != b, axis=-1)
    ys = np.where(b[..., 3] > 0)[0]; top = ys.min()
    shoulder = top + 13
    h = b.shape[0]
    for y in range(h):
        for x in range(b.shape[1]):
            if tmp[y, x, 3] and np.any(tmp[y, x] != b[y, x]):
                if y >= shoulder or not b[y, x, 3] or blade[y, x]:
                    b[y, x] = tmp[y, x]


def walk(d, kind):
    """The weapon follows the frame's real hand. When the arm swings behind the body (no hand
    near its usual place), the weapon stays against the body, behind it - never floating."""
    frames = [pad(f, f.shape[1], f.shape[0] + 8) for f in walk_body(d, kind)]   # room for the spear tip
    sx = VIEW[d][0]
    raw = []
    for b in frames:
        hp = hand_of(b, 1); raw.append((hp[0] + 0.5, hp[1] + 0.5) if hp else None)
    ok = [h for h in raw if h]
    mx, my = float(np.median([h[0] for h in ok])), float(np.median([h[1] for h in ok]))
    n = len(frames)
    seen = [h is not None and abs(h[0] - mx) <= 3 and abs(h[1] - my) <= 3 for h in raw]
    # where the hand is hidden, interpolate between the frames around it (the cycle loops)
    pos = []
    for k in range(n):
        if seen[k]: pos.append(raw[k]); continue
        a = next(((k - j) % n, raw[(k - j) % n]) for j in range(1, n) if seen[(k - j) % n]) if any(seen) else (k, (mx, my))
        b_ = next(((k + j) % n, raw[(k + j) % n]) for j in range(1, n) if seen[(k + j) % n]) if any(seen) else (k, (mx, my))
        da = (k - a[0]) % n or n; db = (b_[0] - k) % n or n; t = da / (da + db)
        pos.append((a[1][0] + (b_[1][0] - a[1][0]) * t, a[1][1] + (b_[1][1] - a[1][1]) * t))
    # gentle smoothing: the weapon glides, it never jumps
    sm = [(0.5 * pos[k][0] + 0.25 * (pos[k - 1][0] + pos[(k + 1) % n][0]),
           0.5 * pos[k][1] + 0.25 * (pos[k - 1][1] + pos[(k + 1) % n][1])) for k in range(n)]
    # a firm grip: the weapon follows only part of the arm's swing (at most ~1px per frame)
    cx_, cy_ = float(np.mean([p[0] for p in sm])), float(np.mean([p[1] for p in sm]))
    sm = [(cx_ + 0.35 * (p[0] - cx_), cy_ + 0.35 * (p[1] - cy_)) for p in sm]
    out = []
    for b0, g0 in zip(frames, sm):
        g0 = (math.floor(g0[0]) + 0.5, math.floor(g0[1]) + 0.5)
        for shift in range(0, 6):                    # never loose: slide toward the body until it touches
            b = b0.copy(); g = (g0[0] - shift * (sx or 1), g0[1])
            draw_carried(b, g, kind, sx)
            if len(FC.comps(b[..., 3] == 255)) == 1: break
        out.append(b)
    return out


def draw_carried(b, g, kind, sx):
    if kind == 'lanceiro':
        foot = np.where(b[..., 3] > 0)[0].max()
        back = min(6.0, foot - g[1] - 1)
        spear_behind_head(b, g, (0.14 * sx, -1), back, 24 - back); fist(b, g[0] - 1, g[1] - 1)
    elif kind == 'arqueiro':
        bow(b, (g[0] + 1.0, g[1] - 1.5), (1, 0), half=8); fist(b, g[0] - 0.5, g[1] - 1)


def attack_body(D, i, kind, W=60, H=48):
    d = LONG[D]
    b0, hand = body_frame(D, i)
    a0 = load_atk(D, i)
    h_, w_ = b0.shape[:2]; ox, oy = (W - w_) // 2, H - h_
    b0 = pad(b0, W, H); a0 = pad(a0, W, H)
    if hand is not None: hand = (hand[0] + ox, hand[1] + oy)
    b, hd = body(b0, d, kind, b0)
    b = orphan_outline(T.tools.clean_floating(b, None, maxn=16))
    key = (D, i)
    info = None if (key in ATK and ATK[key] is None) else T.find_tool(load_atk(D, i), ATK.get(key))
    O = a0; Dd, _ = dress(O, d, 'lanceiro')
    if info is not None:                                 # axe mask in padded coordinates
        info = dict(info, head=[(y + oy, x + ox) for y, x in info['head']], H=(info['H'][0] + ox, info['H'][1] + oy),
                    u=info['u'], tip=(info['tip'][0] + ox, info['tip'][1] + oy), grip=(info['grip'][0] + ox, info['grip'][1] + oy))
    b = restore_lost(O, b, Dd, kind, info=info)
    b = orphan_outline(T.tools.clean_floating(b, None, maxn=8))
    return b, hd, hand


def lanc_attack(D):
    d = LONG[D]
    vx, vy = T.THRUST[d]; n = math.hypot(vx, vy); vx, vy = vx / n, vy / n
    L = T.SPEAR_LEN[d]
    cache = {}; frames = []
    for i, off in T.STAB:
        i = 8                                           # one body: the spear alone moves (no popping)
        if i not in cache:
            b, hd, hand = attack_body(D, i, 'lanceiro', W=66, H=54)
            if hand is None or d in ('s', 'n'):
                hp = hand_of(b, 1); hand = (hp[0] + 0.5, hp[1] + 0.5)
            cache[i] = (b, hand)
        b, hand = cache[i]
        f = b.copy()
        g = (hand[0] + vx * off, hand[1] + vy * off)
        spear(f, g, (vx, vy), L * 0.35, L * 0.65); fist(f, g[0] - 1, g[1] - 1)
        frames.append(f)
    return frames


def arq_attack(D):
    d = LONG[D]
    b, hd, hand = attack_body(D, 8, 'arqueiro', W=56, H=48)
    if hand is None or d in ('s', 'n'):
        hp = hand_of(b, 1); hand = (hp[0] + 0.5, hp[1] + 0.5)
    fx, fy = T.AIM[d]; n = math.hypot(fx, fy); fx, fy = fx / n, fy / n
    side = d in ('e', 'se', 'ne')
    c = (hand[0] + fx * 4.0, hand[1] - 1.5)
    if d == 'ne':                                    # out to the right of the shoulders, clear of the head
        row = hd['face_top'] + 6; xs = [x for x in range(b.shape[1]) if b[row, x, 3]]
        if xs: c = (max(xs) + 5.0, row + 0.5)
    if side and d != 'ne':
        row = int(hand[1]); xs = [x for x in range(b.shape[1]) if b[row, x, 3]]
        if xs: c = (max(xs) + 2.5, hand[1] - 1.5)
    if side:
        sy = hd['face_top'] + 5
        xs = [x for x in range(b.shape[1]) if b[sy, x, 3]]
        shoulder = (max(xs) - 1.0, sy + 0.5) if xs else (c[0] - 5, c[1])
    frames = []
    for draw, arrow, vib in T.SHOT:
        f = b.copy()
        if d == 'n':
            tmp = f.copy(); bow(tmp, c, (fx, fy), half=8, draw=draw, arrow=arrow, vib=vib)
            m = (f[..., 3] == 0) & (tmp[..., 3] > 0); f[m] = tmp[m]
        else:
            bow(f, c, (fx, fy), half=8, draw=draw, arrow=arrow, vib=vib)
        if side:
            arm = {}
            for k, p in enumerate(raster([shoulder, (c[0] - 1.0, c[1])])):
                arm[p] = (192, 148, 115) if k < 2 else T.SKINT[1]
                arm[(p[0], p[1] + 1)] = (173, 119, 87) if k < 2 else T.SKINT[2]
            paint(f, arm)
        fist(f, c[0] - 0.5, c[1] - 1)
        if d not in ('n', 'ne'):
            nx = c[0] - fx * max(draw, 1.0) - 1.0; ny = c[1] - fy * max(draw, 1.0) * 0.5 - 1.5
            if draw > 0.6 or side: fist(f, nx - (0.5 if side else 0), ny)
        frames.append(f)
    return frames


def _scout_body(b0, d, ft_force=None):
    return body(b0, d, 'batedor', b0, ft_force=ft_force)


T.scout_body = _scout_body


_orig_body_frame = T.body_frame


def _body_frame_safe(D, i):
    """Attack frame without the axe, with every body pixel the cleanup removed put back."""
    import lost_check as LC
    b0, hand = _orig_body_frame(D, i)
    a = load_atk(D, i); key = (D, i)
    info = None if (key in ATK and ATK[key] is None) else T.find_tool(a, ATK.get(key))
    axe = LC.axe_mask(a, info) if info else np.zeros(a.shape[:2], bool)
    h, w = a.shape[:2]; back = []
    for y in range(h):
        for x in range(w):
            if a[y, x, 3] and not b0[y, x, 3] and not axe[y, x] and rgb(a, y, x) in BODYC:
                b0[y, x] = a[y, x]; back.append((y, x))
    for y, x in back:
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                Y, X = y + dy, x + dx
                if 0 <= Y < h and 0 <= X < w and not b0[Y, X, 3] and a[Y, X, 3] and rgb(a, Y, X) == OUTL and not axe[Y, X]:
                    b0[Y, X] = (*OUTL, 255)
    return T.tools.clean_floating(b0, None, maxn=8), hand


T.body_frame = _body_frame_safe
body_frame = _body_frame_safe
