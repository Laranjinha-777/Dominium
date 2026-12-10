"""Guerreiro Tribal dos humanos, v2 (lore-driven).
Humans are not the strongest race: they win by adapting and making tools. The tribal-era
warrior wears the pelt of the game's own wolves (wolf-head hood, fur mantle) with the tribe's
mark painted on it in the team colour, a stitched leather jerkin and wraps, and carries a
flint axe lashed with leather - a crafted tool turned into a weapon."""
import sys, os, math
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import tools
from tools import find_tool, erase_head, drop_specks, clean_hanging, restore_body, raster, OUTL
from warrior import remove_hat, rgb, SHIRT, TEAM, HAT

FUR = [(21, 29, 40), (32, 46, 55), (57, 74, 80), (87, 114, 119), (129, 151, 150), (168, 181, 178)]
LEATHER_T = {(255, 128, 255): (192, 148, 115), (255, 0, 255): (173, 119, 87), (176, 0, 176): (122, 72, 65), (96, 0, 96): (77, 43, 50)}
WRAP = {(255, 128, 255): (136, 75, 43), (255, 0, 255): (122, 72, 65), (176, 0, 176): (77, 43, 50), (96, 0, 96): (52, 28, 39)}
SKIN = {(252, 254, 254): (242, 189, 155), (182, 191, 207): (238, 172, 138), (168, 175, 189): (238, 172, 138),
        (155, 162, 177): (232, 153, 120), (140, 148, 165): (197, 115, 102), (125, 134, 153): (197, 115, 102)}
FURMAP = {(252, 254, 254): FUR[4], (182, 191, 207): FUR[3], (168, 175, 189): FUR[3], (155, 162, 177): FUR[2],
          (140, 148, 165): FUR[1], (125, 134, 153): FUR[1]}
BONE = (242, 220, 159)
FLINT = [(21, 29, 40), (57, 74, 80), (87, 114, 119), (129, 151, 150), (168, 181, 178)]
LASH = (173, 119, 87)
EYE = (255, 202, 40)

# facing per direction: x sign of the snout (0 = straight at/away from camera) and whether we see the face
VIEW = {'s': (0, 'front'), 'se': (1, 'front'), 'sw': (-1, 'front'), 'e': (1, 'side'), 'w': (-1, 'side'),
        'ne': (1, 'back'), 'nw': (-1, 'back'), 'n': (0, 'back')}


def body(a, ft, view):
    out = a.copy(); h, w = a.shape[:2]
    mrows = [y for y in range(ft, h) if any(rgb(a, y, x) in TEAM for x in range(w) if a[y, x, 3])]
    srows = [y for y in range(ft, h) if any(rgb(a, y, x) in SHIRT for x in range(w) if a[y, x, 3])]
    if not mrows:
        return out
    mtop, mbot = min(mrows), max(mrows)
    waist = mtop + int(round((mbot - mtop) * 0.5))
    belt_end = waist + 2
    stop = min(srows) if srows else ft + 4
    mantle_end = stop + 2                     # fur over the shoulders
    # torso columns = where the overall bib is (arms are outside it)
    bib = [x for y in range(mtop, waist) for x in range(w) if a[y, x, 3] and rgb(a, y, x) in TEAM]
    tx0, tx1 = (min(bib) - 1, max(bib) + 1) if bib else (0, -1)
    for y in range(ft, h):
        for x in range(w):
            if not a[y, x, 3]:
                continue
            c = rgb(a, y, x)
            if c in SHIRT:
                if y <= mantle_end + (1 if (x * 7 + y) % 3 == 0 else 0):   # ragged fur edge
                    out[y, x] = (*FURMAP[c], 255)
                elif tx0 <= x <= tx1 and y < waist and view != 'side':
                    lc = {(252, 254, 254): (192, 148, 115), (182, 191, 207): (173, 119, 87), (168, 175, 189): (173, 119, 87)}
                    out[y, x] = (*lc.get(c, (122, 72, 65)), 255)        # leather jerkin over the chest
                else:
                    out[y, x] = (*SKIN[c], 255)
            elif c in TEAM:
                if y < waist:
                    if view == 'back' and y <= mantle_end + 4:
                        out[y, x] = (*FURMAP.get((182, 191, 207)), 255) if c != (96, 0, 96) else (*FUR[1], 255)
                    else:
                        out[y, x] = (*LEATHER_T[c], 255)            # leather jerkin
                elif y <= belt_end:
                    pass                                             # team-coloured belt / kilt
                else:
                    out[y, x] = (*WRAP[c], 255)                      # leg wraps
            elif c in ((217, 150, 49), (234, 166, 50)):
                out[y, x] = (*BONE, 255)                             # bone toggles
    # stitching on the jerkin (front): a dotted seam down the middle
    if view != 'back':
        xs = [x for x in range(w) if out[waist - 2, x, 3] and rgb(out, waist - 2, x) in set(LEATHER_T.values())]
        if xs:
            xm = xs[len(xs) // 2]
            for y in range(max(mantle_end + 1, ft + 2), waist, 2):
                if rgb(out, y, xm) in set(LEATHER_T.values()):
                    out[y, xm] = (*LEATHER_T[(96, 0, 96)], 255)
    return out


def wolf_hood(a, hd, d):
    """Wolf head worn as a hood: grey fur cap, ears, snout over the brow, tribe mark in team colour."""
    out = a.copy(); h, w = a.shape[:2]
    sx, view = VIEW[d]
    x0, x1, ft = hd['x0'], hd['x1'], hd['face_top']
    cx = (x0 + x1) / 2 + 0.5 - sx * 0.5
    rx = (x1 - x0 + 1) / 2 + 0.1
    ry = 4.4
    px = {}
    for y in range(max(0, int(ft - ry - 1)), ft + (2 if view == 'back' else 1)):
        for x in range(w):
            dx, dy = (x + 0.5 - cx) / rx, (y + 0.5 - ft) / ry
            if dx * dx + dy * dy <= 1 or (view == 'back' and abs(dx) <= 1 and y >= ft):
                k = dx * -0.6 + dy * -0.8              # light from the upper-left
                c = FUR[4] if k > 0.75 else (FUR[3] if k > 0.2 else FUR[2])
                if (x * 3 + y * 5) % 7 == 0 and c != FUR[4]:
                    c = FUR[1]                          # fur tufts
                px[(x, y)] = c
    # ears on top
    for ex in (-1, 1):
        if view == 'side' and ex == -sx:
            continue
        bx = int(round(cx + ex * rx * 0.45 - 0.5))
        top = int(round(ft - ry))
        for (ox, oy, c) in [(0, 0, FUR[3]), (1, 0, FUR[1]), (0, -1, FUR[2])]:
            X = bx + (ox if ex < 0 else -ox)
            px[(X, top + oy)] = c
    # snout / brow of the wolf
    eyes = []
    if view != 'back':
        if view == 'front' and sx == 0:
            for X in range(int(cx) - 2, int(cx) + 2):
                px[(X, ft - 1)] = FUR[4] if X < cx else FUR[3]
            px[(int(cx) - 1, ft)] = FUR[0]; px[(int(cx), ft)] = FUR[0]            # nose
            eyes = [(int(cx) - 2, ft - 2), (int(cx) + 1, ft - 2)]
        else:
            front = int(round(cx + sx * rx))
            for k in range(2):
                X = front + sx * k
                px[(X, ft - 1)] = FUR[3] if k == 0 else FUR[2]
            px[(front + sx * 2, ft - 1)] = FUR[0]                                  # nose tip
            eyes = [(int(round(cx + sx * rx * 0.45)), ft - 2)]
    # tribe mark painted on the pelt (team colour): a band across the crown
    band_y = int(round(ft - ry * 0.78))
    for (x, y) in list(px):
        if y == band_y and px[(x, y)] in (FUR[2], FUR[3], FUR[1]):
            px[(x, y)] = TEAM[1] if (x % 3) else TEAM[0]
    for e in eyes:
        px[e] = EYE
    # outline + paint
    keys = set(px)
    for (x, y), c in px.items():
        if 0 <= x < w and 0 <= y < h:
            out[y, x] = (*c, 255)
    for (x, y) in keys:
        for ex, ey in ((1, 0), (-1, 0), (0, -1), (0, 1)):
            X, Y = x + ex, y + ey
            if (X, Y) not in keys and 0 <= X < w and 0 <= Y < h and (Y < ft or not out[Y, X, 3]):
                out[Y, X] = (*OUTL, 255)
    return out


def draw_flint(a, info):
    """Flint axe: knapped stone blade on one side of the handle, lashed with leather."""
    h, w = a.shape[:2]
    (Hx, Hy), (ux, uy), side = info['H'], info['u'], info.get('side', 1)
    px_, py_ = -uy * side, ux * side
    fill = {}
    # blade: wedge from the handle (2px) widening to 4px at the cutting edge, 4px out
    for k in range(0, 5):
        half = 1.0 + k * 0.45
        for j in range(-4, 5):
            t = j * 0.5
            if abs(t) > half: continue
            x = int(round(Hx + px_ * (k + 0.5) + ux * t)); y = int(round(Hy + py_ * (k + 0.5) + uy * t))
            edge = k == 4
            chip = (k + j) % 3 == 0
            c = FLINT[4] if (edge and chip) else (FLINT[3] if (edge or (t < 0 and k > 1)) else (FLINT[2] if chip else FLINT[1]))
            fill[(x, y)] = c
    # handle stub and lashing
    for k in (-1, 0, 1):
        q = (int(round(Hx + ux * k * 0.9)), int(round(Hy + uy * k * 0.9)))
        fill[q] = LASH if k != 0 else tools.W_MID
    tip = info.get('tip')
    if tip is not None:
        for (x, y) in raster([tip, (Hx, Hy)]):
            fill.setdefault((x, y), tools.W_MID)
        for k in range(1, 8):
            x, y = int(round(Hx - ux * k)), int(round(Hy - uy * k))
            if not (0 <= x < w and 0 <= y < h): break
            if a[y, x, 3] and rgb(a, y, x) in tools.SKIN | set(SKIN.values()): break
            if not a[y, x, 3]: fill.setdefault((x, y), tools.W_MID if k % 2 else tools.W_HI)
    outline = set()
    for (x, y) in fill:
        for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + ex, y + ey) not in fill: outline.add((x + ex, y + ey))
    out = a.copy(); drawn = np.zeros((h, w), bool)
    for (x, y) in outline:
        if 0 <= x < w and 0 <= y < h: out[y, x] = (*OUTL, 255); drawn[y, x] = True
    for (x, y), c in fill.items():
        if 0 <= x < w and 0 <= y < h: out[y, x] = (*c, 255); drawn[y, x] = True
    return out, drawn


def warrior(a, d, tool=None):
    info = None
    if tool is not None and not tool.get('skip'):
        info = find_tool(a, tool.get('box'))
    if info is not None and not tool.get('cover'):
        # take the axe head off the untouched frame first (before any recolouring)
        a = restore_body(a, clean_hanging(drop_specks(erase_head(a, info['head'])), a))
    b, hd = remove_hat(a)
    if hd is None:
        return a
    b = body(b, hd['face_top'], VIEW[d][1])
    b = wolf_hood(b, hd, d)
    if info is not None:
        b, drawn = draw_flint(b, info)
        return tools.clean_floating(b, drawn)
    return tools.clean_floating(b, None, maxn=4)


def idle(a, d):
    b = warrior(a, d)
    skin = set(SKIN.values()) | tools.SKIN
    ys, xs = np.where(b[..., 3] > 0)
    cx = (xs.min() + xs.max()) / 2
    pts = [(y, x) for y, x in zip(ys, xs) if rgb(b, y, x) in skin and x > cx + 2]
    if not pts:
        return b
    hy = max(p[0] for p in pts); hx = max(p[1] for p in pts if p[0] >= hy - 1)
    ux, uy = 0.12, 1.0; n = math.hypot(ux, uy); ux, uy = ux / n, uy / n
    foot = ys.max()
    k = min(6.0, (foot - 1.5 - hy - 0.5) / uy)
    info = dict(H=(hx + 0.5 + ux * k, hy + 0.5 + uy * k), u=(ux, uy), tip=(hx + 0.5, hy + 1.5), side=1, head=[])
    return draw_flint(b, info)[0]
