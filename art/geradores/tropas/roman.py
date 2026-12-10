"""The villager dressed as a Roman soldier (idle poses, 5 directions + mirrors).
Head: Roman galea (iron dome, brass brow band, cheek guards, flared neck guard, team crest).
Body: lorica segmentata (iron bands) over a team tunic, cingulum with hanging leather straps,
bare legs and caligae (strapped sandals)."""
import numpy as np
import troops as T
import heads2 as H
import troops as T
from warrior import remove_hat, rgb, SHIRT, TEAM, HAT

OUTL = (32, 32, 32)
IRON = [(70, 74, 84), (110, 116, 128), (160, 168, 180), (214, 222, 230)]
BRASS = [(150, 96, 40), (200, 140, 50), (234, 190, 90)]
LEATH = [(52, 28, 39), (77, 43, 50), (122, 72, 65)]
SKIN = [(197, 115, 102), (232, 153, 120), (238, 172, 138), (242, 189, 155)]
BOOTC = {(67, 41, 36), (81, 49, 37), (90, 52, 39), (111, 62, 41), (101, 59, 43), (126, 74, 48)}
TUNIC = {(252, 254, 254): TEAM[0], (182, 191, 207): TEAM[1], (168, 175, 189): TEAM[1],
         (155, 162, 177): TEAM[2], (140, 148, 165): TEAM[2], (125, 134, 153): TEAM[3]}


def galea(g):
    """Roman helmet piece on the idle head geometry (forehead + brows come from heads2.face_rows)."""
    px = {}
    x0, x1, ft, sx, view = g['x0'], g['x1'], g['ft'], g['sx'], g['view']
    H.face_rows(g, px)
    cx = (x0 + x1 + 1) / 2
    rx = (x1 - x0 + 1) / 2 + 0.3
    H.dome(px, cx, ft - 1, rx, 5.4, IRON)
    for x in range(int(cx - rx), int(cx + rx) + 1):                     # brass brow band
        if (x, ft - 1) in px: px[(x, ft - 1)] = BRASS[1] if x > cx - 1 else BRASS[2]
    for x in range(int(cx - rx * 0.6), int(cx + rx * 0.6)):              # brass ridge over the top
        top = min(y for (xx, y) in px if xx == x) if any(xx == x for (xx, _) in px) else None
    gl = (int(cx - rx * 0.45), ft - 4)
    if gl in px: px[gl] = (240, 246, 252)
    xl, xr = x0 + 1, x1 - 1
    if view == 'front' and sx == 0:                                      # facing us: a guard on each cheek
        for y in (ft, ft + 1, ft + 2):
            px[(xl, y)] = IRON[2]; px[(xr, y)] = IRON[1]
        px[(xl, ft + 3)] = IRON[1]; px[(xr, ft + 3)] = IRON[0]
    elif view == 'front':                                                # 3/4: far guard on the head's edge, never on the face
        bx = x0 if sx > 0 else x1                                        # only the neck guard, outside the head
        px[(bx - sx, ft)] = IRON[1]; px[(bx - sx, ft + 1)] = IRON[0]
    elif view == 'side':                                                 # profile: guard over the ear, neck guard at the back
        mid = int(round(cx - sx * 2.5))                                  # over the hair, behind the ear
        for y in (ft, ft + 1, ft + 2): px[(mid, y)] = IRON[2] if y < ft + 2 else IRON[1]
        bx = xl if sx > 0 else xr
        for y in (ft, ft + 1):
            px[(bx, y)] = IRON[1]; px[(bx - sx, y + 1)] = IRON[0]
    else:
        for x in range(x0, x1 + 1): px[(x, ft)] = IRON[1] if x % 2 else IRON[0]
        for x in range(x0 - 1, x1 + 2): px[(x, ft + 1)] = IRON[0]           # wide neck guard
    top = min(y for (_, y) in px); xc = int(round(cx - 0.5))
    # crest holder + tall crest (team colour), front to back
    px[(xc, top)] = BRASS[2]
    if view == 'side':
        for k in range(6):
            x = xc + sx * (2 - k); y = top - 1 + (1 if k in (0, 5) else 0)
            px[(x, y)] = TEAM[0] if k < 2 else TEAM[1] if k < 4 else TEAM[2]
            if 1 <= k <= 4: px[(x, y - 1)] = TEAM[0] if k < 3 else TEAM[1]
            if 2 <= k <= 3: px[(x, y - 2)] = TEAM[1]
    else:
        for k in range(4):
            px[(xc, top - 1 - k)] = TEAM[0] if k < 2 else TEAM[1]
            px[(xc + 1, top - 1 - k)] = TEAM[1] if k < 2 else TEAM[2]
    return H.outline_into(px, ft)


def dress_roman(a, d):
    b, hd = remove_hat(a)
    sx, view = H.VIEW[d]
    h, w = b.shape[:2]; ft = hd['face_top']
    out = b.copy()
    mrows = [y for y in range(ft, h) if any(rgb(b, y, x) in TEAM for x in range(w) if b[y, x, 3])]
    mtop, mbot = min(mrows), max(mrows)
    waist = mtop + int(round((mbot - mtop) * 0.5))
    bib = [x for y in range(mtop, waist) for x in range(w) if b[y, x, 3] and rgb(b, y, x) in TEAM]
    tx0, tx1 = (min(bib) - 1, max(bib) + 1) if bib else (0, -1)
    srows = [y for y in range(ft, h) if any(rgb(b, y, x) in SHIRT for x in range(w) if b[y, x, 3])]
    stop = min(srows) if srows else mtop
    SHADE = {(252, 254, 254): 3, (182, 191, 207): 2, (168, 175, 189): 2, (155, 162, 177): 1, (140, 148, 165): 1, (125, 134, 153): 0}
    for y in range(ft, h):
        for x in range(w):
            if not b[y, x, 3]: continue
            c = rgb(b, y, x)
            if c in SHIRT:
                if tx0 <= x <= tx1 and y < waist and view != 'side' or (view == 'side' and y < waist and abs(x - (tx0 + tx1) / 2) <= 2):
                    r = y - stop                                              # chest under the iron bands
                    col = IRON[0] if r % 3 == 2 else IRON[min(3, SHADE[c] + (1 if r % 3 == 0 else 0))]
                    out[y, x] = (*col, 255)
                elif y <= stop + 1:
                    out[y, x] = (*IRON[min(3, SHADE[c] + 1)], 255)            # shoulder plates
                else:
                    out[y, x] = (*TUNIC[c], 255)                              # short tunic sleeves
            elif c in TEAM:
                if y < waist:                                                 # lorica segmentata
                    r = (y - mtop)
                    shade = {TEAM[0]: 3, TEAM[1]: 2, TEAM[2]: 1, TEAM[3]: 0}[c]
                    if r % 3 == 2: col = IRON[0]                              # gap between the bands
                    else: col = IRON[min(3, max(0, shade + (1 if r % 3 == 0 else 0)))]
                    out[y, x] = (*col, 255)
                elif y <= waist + 1:                                          # cingulum (belt)
                    out[y, x] = (*(BRASS[1] if (x + y) % 3 == 0 else LEATH[1]), 255)
                elif y <= waist + 3:                                          # hanging studded straps
                    out[y, x] = (*(LEATH[1] if x % 2 else BRASS[0] if y == waist + 3 else LEATH[0]), 255)
                elif y <= waist + 4:
                    out[y, x] = (*{TEAM[0]: TEAM[0], TEAM[1]: TEAM[1], TEAM[2]: TEAM[2], TEAM[3]: TEAM[3]}[c], 255)  # tunic hem
                else:                                                         # bare legs
                    out[y, x] = (*SKIN[{TEAM[0]: 3, TEAM[1]: 2, TEAM[2]: 1, TEAM[3]: 0}[c]], 255)
            elif c in BOOTC:                                                  # caligae: straps over skin
                out[y, x] = (*(LEATH[1] if (y % 2 == 0 or c in ((67, 41, 36), (81, 49, 37))) else SKIN[1]), 255)
            elif c in ((217, 150, 49), (234, 166, 50)):
                out[y, x] = (*BRASS[2], 255)
    # helmet
    g = H.geom(d); px = galea(g)
    anc = H.hat_anchor(a); dx = int(round(anc[0] - g['anchor'][0])); dy = anc[1] - g['anchor'][1]
    for (x, y), c in px.items():
        X, Y = x + dx, y + dy
        if 0 <= X < w and 0 <= Y < h:
            if c == OUTL and out[Y, X, 3] and rgb(out, Y, X) != OUTL: continue
            out[Y, X] = (*c, 255)
    return out


def idle_all():
    return {d: dress_roman(T.pad(T.load_idle(d), 40, 44), d) for d in ['n', 'ne', 'e', 'se', 's', 'sw', 'w', 'nw']}


def scutum(out, cx, cy, view, sx):
    """Curved rectangular shield in the team colour, brass rim and boss; seen edge-on from the side."""
    px = {}
    wdt = 3 if view == 'side' else 6
    for y in range(int(cy - 5), int(cy + 6)):
        for x in range(int(cx - wdt / 2), int(cx + wdt / 2 + 0.5)):
            i = x - int(cx - wdt / 2); j = y - int(cy - 5)
            edge = i in (0, wdt - 1) or j in (0, 10)
            if edge: c = BRASS[2] if (i == 0 or j == 0) else BRASS[0]
            else:
                c = TEAM[3] if i == 1 else TEAM[2] if i < wdt - 2 else TEAM[1]
            px[(x, y)] = c
    if view != 'side':
        bx, by = int(cx - 0.5), int(cy)
        px[(bx, by)] = BRASS[2]; px[(bx + 1, by)] = BRASS[1]; px[(bx, by + 1)] = BRASS[1]; px[(bx + 1, by + 1)] = BRASS[0]
        for y in range(int(cy - 4), int(cy + 5)):
            if (bx, y) in px and y not in (by, by + 1): px[(bx, y)] = TEAM[1]           # spine of the shield
    T.paint(out, px)


def lanceiro_idle(d):
    import math
    out = idle_all()[d].copy() if False else dress_roman(T.pad(T.load_idle(d), 40, 44), d)
    sx, view = H.VIEW[d]
    rh = hand_above_hem(out, 1); lh = hand_above_hem(out, -1)
    foot = np.where(out[..., 3] > 0)[0].max()
    if view == 'back':                                    # shield carried on the left, seen from behind
        if lh: scutum(out, lh[0] - 1, lh[1] - 4, 'front', sx)
    if view == 'side' and lh:
        tmp = out.copy(); scutum(tmp, lh[0], lh[1] - 4, view, sx)
        m = (tmp[..., 3] > 0) & (out[..., 3] == 0); out[m] = tmp[m]
    grip_spear(out, out.copy())
    if view == 'front' and lh:
        scutum(out, lh[0] - (1 if view == 'front' else 0), lh[1] - 4, view, sx)
    return out


def hand_above_hem(img, side=1):
    """The hand (lowest skin on one side) - searched only above the tunic hem, because the
    Roman's bare legs are skin too."""
    h, w = img.shape[:2]
    team_rows = [y for y in range(h) if any(img[y, x, 3] and rgb(img, y, x) in TEAM for x in range(w))]
    ys, xs = np.where(img[..., 3] > 0)
    foot = ys.max()
    hem = max([y for y in team_rows if y < foot - 2], default=foot - 5)
    cx = (xs.min() + xs.max()) / 2
    chest = hem - 9                                                    # hands hang at belt height, never at the face
    pts = [(y, x) for y, x in zip(ys, xs) if chest + 2 <= y <= hem and rgb(img, y, x) in set(T.SKINS) and ((x - cx) * side > 1 if side else True)]
    if not pts: return None
    hy = max(p[0] for p in pts)
    row = [p[1] for p in pts if p[0] >= hy - 1]
    return (max(row) if side >= 0 else min(row)), hy


def grip_spear(f, body_ref, length=25):
    """Spear held in the fist: the shaft is drawn so it runs right beside the hand's skin, and a
    2x2 fist is painted ON the shaft (covering it), touching the hand - fingers wrapped around it.
    The fist outline only goes on empty pixels, so the shaft is never cut above/below the hand."""
    import math
    rh = hand_above_hem(body_ref, 1); front = False
    if not rh:
        rh = hand_above_hem(body_ref, 0); front = True
    if not rh: return f
    hx, hy = rh
    foot = np.where(f[..., 3] > 0)[0].max()
    WOOD = {T.W_MID, T.W_DK, T.W_HI}
    def draw(gx):
        tmp = f.copy()
        if front:
            v = (-0.35, -1.0); n = math.hypot(*v); down = (foot - hy - 0.5) * n
            T.spear(tmp, (gx + 0.5, hy + 0.5), v, down, length - down)
        else:
            T.spear(tmp, (gx + 0.5, hy + 0.5), (0, -1), foot - hy - 0.5, length - (foot - hy - 0.5))
        return tmp
    def shaft_x(tmp, y):
        xs = [x for x in range(f.shape[1]) if tmp[y, x, 3] and rgb(tmp, y, x) in WOOD and not (f[y, x, 3] and rgb(f, y, x) in WOOD)]
        return min(xs, key=lambda x: abs(x - hx)) if xs else None
    want = hx + 2                                                  # shaft just past the hand outline (shared)
    tmp = draw(want)
    got = shaft_x(tmp, hy)
    if got is not None and got != want:
        tmp = draw(want - (got - want)); got = shaft_x(tmp, hy)
    if front:
        rows = np.zeros(f.shape[:2], bool); rows[hy - 9:] = True
        m = (tmp[..., 3] > 0) & ((f[..., 3] == 0) | rows)
    else:
        m = (tmp[..., 3] > 0) & (f[..., 3] == 0)
        m[hy - 1:hy + 1, want - 1:want + 2] |= tmp[hy - 1:hy + 1, want - 1:want + 2, 3] > 0
    f[m] = tmp[m]
    sx_ = got if got is not None else want
    # fist: knuckles over the shaft and the hand edge (2 wide x 2 tall), lit from the top-left
    px = {(sx_ - 1, hy - 1): T.SKINT[0], (sx_, hy - 1): T.SKINT[1],
          (sx_ - 1, hy): T.SKINT[1], (sx_, hy): T.SKINT[2]}
    for (X, Y), c in px.items(): f[Y, X] = (*c, 255)
    for (X, Y) in px:
        for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            P = (X + ex, Y + ey)
            if P in px: continue
            if not f[P[1], P[0], 3]: f[P[1], P[0]] = (*OUTL, 255)
    return f


def fist_on(f, x, y):
    """2x2 fist over a shaft: outline only on empty pixels, so the shaft runs through the hand."""
    import math
    x, y = int(math.floor(x)), int(math.floor(y))
    px = {(x, y): T.SKINT[0], (x + 1, y): T.SKINT[1], (x, y + 1): T.SKINT[1], (x + 1, y + 1): T.SKINT[2]}
    h, w = f.shape[:2]
    for (X, Y), c in px.items():
        if 0 <= X < w and 0 <= Y < h: f[Y, X] = (*c, 255)
    for (X, Y) in px:
        for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            P = (X + ex, Y + ey)
            if P not in px and 0 <= P[0] < w and 0 <= P[1] < h and not f[P[1], P[0], 3]:
                f[P[1], P[0]] = (*OUTL, 255)
