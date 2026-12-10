"""Swap the villager's axe for another tool (pickaxe / hoe), frame by frame.
find_tool(): locates the axe head (metal + white blade) and the handle direction.
swap(): erases the axe head and draws the new tool head at the end of the handle."""
import math
import numpy as np
from collections import deque

GRAY = {(116, 112, 111), (93, 92, 92), (75, 74, 74), (140, 135, 133), (58, 54, 54), (142, 147, 157),
        (168, 175, 189), (155, 162, 177), (182, 191, 207), (140, 148, 165), (114, 120, 135), (121, 129, 148)}
WHITE = (252, 254, 254)
OUTL = (32, 32, 32)
WOOD = {(126, 74, 48), (101, 59, 43), (178, 116, 57), (111, 62, 41), (90, 52, 39), (160, 95, 53),
        (151, 88, 54), (192, 130, 58)}
# tool palette (taken from the axe so it matches the villager)
M_HI, M_MID, M_SH, M_DK = (182, 191, 207), (155, 162, 177), (116, 112, 111), (75, 74, 74)
W_HI, W_MID, W_DK = (178, 116, 57), (126, 74, 48), (101, 59, 43)


def comps(mask):
    h, w = mask.shape; seen = np.zeros_like(mask); out = []
    for y in range(h):
        for x in range(w):
            if mask[y, x] and not seen[y, x]:
                q = deque([(y, x)]); seen[y, x] = 1; c = []
                while q:
                    cy, cx = q.popleft(); c.append((cy, cx))
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            ny, nx = cy + dy, cx + dx
                            if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not seen[ny, nx]:
                                seen[ny, nx] = 1; q.append((ny, nx))
                out.append(c)
    return out


def colmask(a, cols):
    h, w = a.shape[:2]
    return np.array([[a[y, x, 3] == 255 and tuple(a[y, x, :3]) in cols for x in range(w)] for y in range(h)])


def torso(a):
    mag = (a[..., 0] > 80) & (a[..., 1] < 30) & (a[..., 2] > 80)
    ys, xs = np.where(mag)
    return (ys.mean(), xs.mean()) if len(ys) else (a.shape[0] / 2, a.shape[1] / 2)


def find_tool(a, box=None):
    """Return dict(head=[(y,x)...], H=(x,y) junction, u=(ux,uy) grip->head, side=+1/-1)."""
    tc = torso(a)
    metal = colmask(a, GRAY | {WHITE})
    if box is not None:                      # manual override: head is inside this box
        x0, y0, x1, y1 = box
        head = []
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= y < a.shape[0] and 0 <= x < a.shape[1] and a[y, x, 3] == 255:
                    r, g, b = (int(v) for v in a[y, x, :3])
                    if max(r, g, b) - min(r, g, b) < 60 and max(r, g, b) > 60:   # greys / whites, not the outline
                        head.append((y, x))
    else:
        cs = [c for c in comps(metal) if len(c) >= 3]
        def score(c):
            cy = np.mean([p[0] for p in c]); cx = np.mean([p[1] for p in c])
            d = math.hypot(cy - tc[0], cx - tc[1])
            return d * 1.5 + min(len(c), 20) * 0.3
        far = [c for c in cs if score(c) > 15]
        if not far:
            return None
        head = max(far, key=score)
    if not head:
        return None
    # grow the head through neighbouring grey/white blade pixels (highlights, edge tones)
    hs_ = set(head)
    ys_ = [p[0] for p in head]; xs_ = [p[1] for p in head]
    by0, by1, bx0, bx1 = min(ys_) - 3, max(ys_) + 3, min(xs_) - 3, max(xs_) + 3
    q = deque(head)
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if (ny, nx) in hs_ or not (by0 <= ny <= by1 and bx0 <= nx <= bx1):
                continue
            if not (0 <= ny < a.shape[0] and 0 <= nx < a.shape[1]) or a[ny, nx, 3] != 255:
                continue
            r_, g_, b_ = (int(v) for v in a[ny, nx, :3])
            if (r_, g_, b_) == OUTL or max(r_, g_, b_) - min(r_, g_, b_) >= 60 or max(r_, g_, b_) <= 60:
                continue
            hs_.add((ny, nx)); q.append((ny, nx))
    head = list(hs_)
    hy = np.mean([p[0] for p in head]); hx = np.mean([p[1] for p in head])
    # handle = wood pixels touching the head, followed along the wood (max ~10px away)
    wood = colmask(a, WOOD)
    h_, w_ = wood.shape
    hs = set(head)
    seeds = [(y, x) for y in range(h_) for x in range(w_) if wood[y, x]
             and min(max(abs(y - py), abs(x - px)) for py, px in head) <= 2]
    seen = set(seeds); q = deque(seeds)
    while q:
        y, x = q.popleft()
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                ny, nx = y + dy, x + dx
                if 0 <= ny < h_ and 0 <= nx < w_ and wood[ny, nx] and (ny, nx) not in seen                         and math.hypot(ny - hy, nx - hx) <= 11:
                    seen.add((ny, nx)); q.append((ny, nx))
    handle = list(seen)
    if len(handle) >= 3:
        P = np.array([[x, y] for y, x in handle], float)
        c0 = P.mean(0)
        _, _, vt = np.linalg.svd(P - c0)
        vx, vy = vt[0]
        if (hx - c0[0]) * vx + (hy - c0[1]) * vy < 0:
            vx, vy = -vx, -vy
        ux, uy = vx, vy
        t_tip = max((x - c0[0]) * ux + (y - c0[1]) * uy for x, y in P)
        t_head = (hx - c0[0]) * ux + (hy - c0[1]) * uy
        t = min(max(t_tip + 0.8, 0), max(t_tip + 0.8, t_head))
        Hx, Hy = c0[0] + ux * t, c0[1] + uy * t
        tipx, tipy = c0[0] + ux * t_tip, c0[1] + uy * t_tip
        wx, wy = c0
    else:
        sk = colmask(a, {(242, 189, 155), (238, 172, 138), (232, 153, 120), (220, 138, 111), (197, 115, 102)})
        hand = [(y, x) for y, x in zip(*np.where(sk)) if min(max(abs(y - py), abs(x - px)) for py, px in head) <= 3]
        if hand:
            wy, wx = np.mean([p[0] for p in hand]), np.mean([p[1] for p in hand])
        else:
            wy, wx = torso(a)
        ux, uy = hx - wx, hy - wy
        n = math.hypot(ux, uy) or 1; ux, uy = ux / n, uy / n
        if hand:   # eye of the tool right past the edge of the hand
            t_edge = max((x - wx) * ux + (y - wy) * uy for y, x in hand)
            tipx, tipy = wx + ux * t_edge, wy + uy * t_edge
            Hx, Hy = tipx + ux * 1.0, tipy + uy * 1.0
        else:
            Hx, Hy = hx - ux * 1.0, hy - uy * 1.0
            tipx, tipy = Hx, Hy
    px_, py_ = -uy, ux
    side = 1 if ((hx - Hx) * px_ + (hy - Hy) * py_) >= 0 else -1
    return dict(head=head, H=(Hx, Hy), u=(ux, uy), side=side, grip=(wx, wy), tip=(tipx, tipy))



def erase_head(a, head):
    out = a.copy()
    hs = set(head)
    h, w = a.shape[:2]
    ring = set()
    for y, x in head:
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                ny, nx = y + dy, x + dx
                if 0 <= ny < h and 0 <= nx < w and (ny, nx) not in hs and tuple(a[ny, nx, :3]) == OUTL and a[ny, nx, 3]:
                    ring.add((ny, nx))
    # an outline pixel belongs to the head only if it does not also border the body
    for y, x in list(ring):
        body = 0
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                ny, nx = y + dy, x + dx
                if 0 <= ny < h and 0 <= nx < w and (ny, nx) not in hs and (ny, nx) not in ring and a[ny, nx, 3] \
                        and tuple(a[ny, nx, :3]) != OUTL:
                    body += 1
        if body >= 1:
            ring.discard((y, x))
    for y, x in hs | ring:
        out[y, x] = 0
    # fill holes left inside the body with the most common neighbour colour
    for y, x in hs | ring:
        nb = [tuple(out[ny, nx]) for ny in range(max(0, y - 1), min(h, y + 2)) for nx in range(max(0, x - 1), min(w, x + 2))
              if out[ny, nx, 3]]
        if len(nb) >= 6:
            vals, cnt = np.unique(np.array(nb), axis=0, return_counts=True)
            out[y, x] = vals[cnt.argmax()]
    return out


def raster(points):
    """Points along a polyline, 1px steps."""
    pts = []
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        n = max(1, int(math.ceil(max(abs(x1 - x0), abs(y1 - y0)))))
        for k in range(n + 1):
            t = k / n
            pts.append((int(round(x0 + (x1 - x0) * t)), int(round(y0 + (y1 - y0) * t))))
    seen = []; [seen.append(p) for p in pts if p not in seen]
    return seen


def draw_tool(a, info, kind, behind=False):
    """kind: 'pick' (two curved points) or 'hoe' (flat blade to one side)."""
    h, w = a.shape[:2]
    (Hx, Hy), (ux, uy), side = info['H'], info['u'], info['side']
    px, py = -uy, ux               # perpendicular to the handle
    hanging = uy > 0.6              # tool hanging down by the leg: keep it above the feet, flatter
    if hanging and info.get('head'):
        foot = max(np.where(a[..., 3] > 0)[0]) if a[..., 3].any() else h - 1
        over_ = Hy + 1.5 - foot
        if over_ > 0:
            Hx, Hy = Hx - ux * over_ / max(uy, 0.3), Hy - over_
    if kind == 'pick':
        L = 4.0 if hanging else 4.6
        cv = 0.4 if hanging else 0.9
        pts = [(Hx + px * L - ux * cv, Hy + py * L - uy * cv), (Hx + px * L * 0.5 + ux * 0.1, Hy + py * L * 0.5 + uy * 0.1),
               (Hx + ux * 0.3, Hy + uy * 0.3), (Hx - px * L * 0.5 + ux * 0.1, Hy - py * L * 0.5 + uy * 0.1), (Hx - px * L - ux * cv, Hy - py * L - uy * cv)]
        core = raster(pts)
        tips = {core[0], core[-1]}
        # thicker around the eye (where the handle goes through)
        for k in (-1, 0, 1):
            q = (int(round(Hx + px * k * 1.2 + ux)), int(round(Hy + py * k * 1.2 + uy)))
            if q not in core: core.append(q)
    else:  # hoe: socket at the handle end + blade going to one side, slightly back toward the user
        s = side
        L = 4.0
        pts = [(Hx, Hy), (Hx + px * s * L - ux * 1.2, Hy + py * s * L - uy * 1.2)]
        core = raster(pts)
        # blade is 2px wide (thickness along the handle direction)
        extra = raster([(Hx + px * s * 1.5 - ux, Hy + py * s * 1.5 - uy), (Hx + px * s * L - ux * 2.2, Hy + py * s * L - uy * 2.2)])
        core = core + [p for p in extra if p not in core]
        tips = {core[len(raster(pts)) - 1]}
    fill = {}
    for i, (x, y) in enumerate(core):
        # light on the side facing up-left, darker toward the tips / bottom
        lit = (-px * 0.7 - py * 0.7) * (1 if (x - Hx) * px + (y - Hy) * py >= 0 else -1)
        c = M_HI if (i % 3 == 0 and lit > -0.2) else (M_MID if (x, y) not in tips else M_SH)
        fill[(x, y)] = c
    socket = (int(round(Hx)), int(round(Hy)))
    fill[socket] = M_DK
    outline = set()
    for (x, y) in fill:
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if abs(dx) + abs(dy) == 1 and (x + dx, y + dy) not in fill:
                    outline.add((x + dx, y + dy))
    out = a.copy()
    tip = info.get('tip')
    if tip is not None:   # short wooden stub so the head always sits on the handle
        for (x, y) in raster([tip, (Hx, Hy)]):
            if (x, y) not in fill:
                fill[(x, y)] = W_MID
        # walk back from the eye toward the hands and fill any hole the erased axe left
        for k in range(1, 8):
            x, y = int(round(Hx - ux * k)), int(round(Hy - uy * k))
            if not (0 <= x < w and 0 <= y < h):
                break
            if a[y, x, 3] and tuple(a[y, x, :3]) in SKIN:
                break                       # reached the hand
            if not a[y, x, 3]:
                fill.setdefault((x, y), W_MID if k % 2 else W_HI)
    def setp(x, y, c):
        if 0 <= x < w and 0 <= y < h:
            if behind and a[y, x, 3] == 255:
                return
            out[y, x] = (*c, 255)
    for (x, y) in outline:
        setp(x, y, OUTL)
    for (x, y), c in fill.items():
        setp(x, y, c)
    drawn = np.zeros(a.shape[:2], bool)
    for (x, y) in list(fill) + list(outline):
        if 0 <= x < w and 0 <= y < h: drawn[y, x] = True
    DRAWN.append(drawn)
    return out


BODYCOL = None
DRAWN = []   # masks of the pixels drawn by draw_tool (used to keep the new tool when cleaning)


def body_colour(c):
    """Skin, team overalls (magenta), hair/boots: never part of the tool."""
    r, g, b = c
    if c in SKIN:
        return True
    if r > 80 and g < 40 and b > 80:        # magenta overalls / team colour
        return True
    return False


def clean_hanging(a, orig=None):
    """Remove outline pixels left floating after the tool was erased (no colour pixel next to them).
    Only looks right next to where the old tool was, so dark hair / thick outlines stay."""
    out = a.copy(); h, w = a.shape[:2]
    if orig is None:
        return out
    gone = (orig[..., 3] > 0) & (a[..., 3] == 0)
    near = gone.copy()
    for _ in range(2):
        near = near | np.roll(near, 1, 0) | np.roll(near, -1, 0) | np.roll(near, 1, 1) | np.roll(near, -1, 1)
    for _ in range(3):
        kill = []
        for y in range(h):
            for x in range(w):
                if near[y, x] and out[y, x, 3] and tuple(out[y, x, :3]) == OUTL:
                    nb = 0
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            ny, nx = y + dy, x + dx
                            if (dy or dx) and 0 <= ny < h and 0 <= nx < w and out[ny, nx, 3] and tuple(out[ny, nx, :3]) != OUTL:
                                nb += 1
                    if nb == 0:
                        kill.append((y, x))
        if not kill:
            break
        for y, x in kill:
            out[y, x] = 0
    return out


def restore_body(orig, new):
    """Bring back any body-coloured pixel (skin, overalls) that the erasing removed."""
    out = new.copy()
    lost = (orig[..., 3] > 0) & (new[..., 3] == 0)
    for y, x in zip(*np.where(lost)):
        if body_colour(tuple(int(v) for v in orig[y, x, :3])):
            out[y, x] = orig[y, x]
            # and its outline neighbours
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    ny, nx = y + dy, x + dx
                    if 0 <= ny < orig.shape[0] and 0 <= nx < orig.shape[1] and out[ny, nx, 3] == 0                             and orig[ny, nx, 3] and tuple(orig[ny, nx, :3]) == OUTL:
                        out[ny, nx] = orig[ny, nx]
    return out


def drop_specks(a, maxn=3):
    op = a[..., 3] > 0
    out = a.copy()
    for c in comps(op):
        if len(c) <= maxn:
            for y, x in c: out[y, x] = 0
    return out


def swap(a, kind, box=None, behind=False, override=None, cover=False):
    info = find_tool(a, box)
    if info is None:
        return a, None
    if override:
        if 'u' in override and 'H' not in override:
            # keep the eye where it was, along the new direction, and re-pick the blade side
            ux, uy = override['u']; Hx, Hy = info['H']
            hy = np.mean([p[0] for p in info['head']]); hx = np.mean([p[1] for p in info['head']])
            info['side'] = 1 if ((hx - Hx) * -uy + (hy - Hy) * ux) >= 0 else -1
        info.update(override)
    if cover:
        b = a.copy()                 # head sits on the torso: just paint the new tool over it
    else:
        b = restore_body(a, clean_hanging(drop_specks(erase_head(a, info['head'])), a))
    return draw_tool(b, info, kind, behind), info


COVER = {('East', 7), ('East', 8), ('South-East', 7)}

# per-frame corrections for the attack frames (None = tool hidden, leave frame as it is)
ATK = {
    ('North', 1): None, ('North', 2): None, ('North', 3): None, ('North', 4): None, ('North', 5): None,
    ('North', 6): None, ('North', 8): (30, 21, 35, 29), ('North', 9): (29, 23, 35, 31),
    ('East', 1): (17, 28, 21, 32), ('East', 3): (23, 24, 25, 28), ('East', 4): (26, 22, 30, 27),
    ('East', 6): (25, 22, 28, 27), ('East', 7): (21, 21, 24, 26), ('East', 8): (21, 21, 25, 26),
    ('South-East', 7): (19, 21, 22, 26), ('South', 7): (11, 14, 14, 18),
}


def swap_atk(a, d, i, kind):
    key = (d, i)
    if key in ATK and ATK[key] is None:
        return a, None
    b, info = swap(a, kind, box=ATK.get(key), cover=key in COVER)
    return (finish(b) if info else b), info


WALK = {('n', i): None for i in range(1, 7)}
WALK.update({('s', 1): None, ('s', 2): None, ('s', 3): None, ('s', 4): None,
             ('e', 2): (27, 30, 34, 35), ('e', 5): (21, 32, 25, 36),
             ('se', 5): (19, 32, 24, 38), ('se', 6): (19, 32, 24, 38)})


def swap_walk(a, d, i, kind, u=None):
    key = (d, i)
    if key in WALK and WALK[key] is None:
        return a, None
    b, info = swap(a, kind, box=WALK.get(key), override=({'u': u} if u is not None else None))
    return (finish(b) if info else b), info


def walk_strip(st, d, kind='pick'):
    """Swap the tool in a whole walk strip with one steady tool angle (average of the frames)."""
    fw = st.shape[0]; n = st.shape[1] // fw
    us = []
    for i in range(n):
        key = (d, i + 1)
        if key in WALK and WALK[key] is None:
            continue
        info = find_tool(st[:, i * fw:(i + 1) * fw].copy(), WALK.get(key))
        if info: us.append(info['u'])
    u = None
    if us:
        mx, my = np.mean([p[0] for p in us]), np.mean([p[1] for p in us])
        n_ = math.hypot(mx, my) or 1; u = (mx / n_, my / n_)
    out = st.copy()
    for i in range(n):
        fr = st[:, i * fw:(i + 1) * fw].copy()
        key = (d, i + 1)
        own = None if (key in WALK and WALK[key] is None) else find_tool(fr, WALK.get(key))
        uu = u
        if own is None or u is None or own['u'][0] * u[0] + own['u'][1] * u[1] < 0.8:
            uu = None                     # this pose holds the tool differently: keep its own angle
        out[:, i * fw:(i + 1) * fw] = swap_walk(fr, d, i + 1, kind, uu)[0]
    return out


SKIN = {(242, 189, 155), (238, 172, 138), (232, 153, 120), (220, 138, 111), (197, 115, 102)}


def hoe_down(a, d, i, tilt=1.7, extra=2):
    """Strike pose with the hoe angled down into the ground (arms stay as drawn).
    Erases the axe head and the part of the handle beyond the hands, then draws a new
    handle from the hands down-forward with the hoe blade biting the soil."""
    info = find_tool(a, ATK.get((d, i)))
    if info is None:
        return a, None
    h, w = a.shape[:2]
    Hx, Hy = info['H']; ux, uy = info['u']
    skin = colmask(a, SKIN)
    ys, xs = np.where(skin)
    cand = [(x, y) for y, x in zip(ys, xs) if math.hypot(x - Hx, y - Hy) <= 10]
    if cand:
        hx, hy = min(cand, key=lambda p: math.hypot(p[0] - Hx, p[1] - Hy))
    else:
        hx, hy = info['grip']
    b = erase_head(a, info['head'])
    # erase the old handle between the hand and the old head
    L = math.hypot(Hx - hx, Hy - hy) or 1
    vx, vy = ux, uy          # handle direction as found from the wood pixels
    for y in range(h):
        for x in range(w):
            if not b[y, x, 3]:
                continue
            t = (Hx - x) * vx + (Hy - y) * vy        # distance back from the head toward the hands
            dist = abs(-(x - Hx) * vy + (y - Hy) * vx)
            if -3.5 <= t < L - 1.0 and dist <= 1.6 and tuple(b[y, x, :3]) in WOOD:
                b[y, x] = 0
    b = restore_body(a, clean_hanging(drop_specks(b, 5), a))
    # new handle direction: tipped down toward the ground
    nx, ny = vx, vy + tilt
    n = math.hypot(nx, ny); nx, ny = nx / n, ny / n
    foot = max(np.where(a[..., 3] > 0)[0])
    length = L + extra
    ex, ey = hx + nx * length, hy + ny * length
    if ey > foot - 1:
        k = (foot - 1 - hy) / max(ny, 0.1); ex, ey = hx + nx * k, hy + ny * k
    out = b.copy()
    line = raster([(hx + nx, hy + ny), (ex, ey)])
    for (x, y) in line:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            X, Y = x + dx, y + dy
            if 0 <= X < w and 0 <= Y < h and not out[Y, X, 3]:
                out[Y, X] = (*OUTL, 255)
    for k, (x, y) in enumerate(line):
        if 0 <= x < w and 0 <= y < h:
            out[y, x] = (*(W_HI if k % 2 == 0 else W_MID), 255)
    # blade points down into the soil
    px, py = -ny, nx
    side = 1 if py >= 0 else -1
    tip = dict(head=[], H=(ex, ey), u=(nx, ny), side=side, tip=None)
    out = finish(draw_tool(out, tip, 'hoe'))
    blade_tip = (ex + px * side * 3.5, ey + py * side * 3.5)
    return out, dict(contact=(min(max(blade_tip[0], 1), w - 2), min(blade_tip[1], foot)), foot=foot)



def clean_floating(img, drawn=None, maxn=15):
    """Drop small pieces that float apart from the villager (leftovers of the old axe),
    keeping anything that touches the newly drawn tool."""
    op = img[..., 3] > 0
    cs = comps(op)
    if not cs:
        return img
    main = max(cs, key=len)
    out = img.copy()
    for c in cs:
        if c is main or len(c) > maxn:
            continue
        if drawn is not None and any(drawn[y, x] for y, x in c):
            continue
        for y, x in c:
            out[y, x] = 0
    return out


def finish(img):
    drawn = DRAWN[-1] if DRAWN else None
    DRAWN.clear()
    return clean_floating(img, drawn)
