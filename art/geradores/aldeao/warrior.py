"""Human tribal warrior ("Guerreiro Tribal") built from the villager's own frames, so it keeps
the game's style: same body, outline and palette.
  - straw hat  -> dark hair, team-coloured headband and a feather
  - white shirt -> bare skin (arms/chest) with red ochre war paint
  - overalls   -> team-coloured loincloth at the hips, leather wraps on the legs
  - axe        -> stone club (rounded stone lashed to a wooden handle)"""
import sys, os, math
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
import tools
from tools import find_tool, erase_head, drop_specks, clean_hanging, restore_body, raster, OUTL, ATK, COVER, WALK

HAT = {(192, 130, 58), (242, 220, 159), (151, 88, 54), (178, 116, 57), (101, 59, 43), (90, 52, 39),
       (217, 150, 49), (234, 166, 50), (209, 159, 91), (160, 95, 53), (81, 49, 37), (130, 96, 80)}
SHIRT = {(252, 254, 254): (242, 189, 155), (182, 191, 207): (238, 172, 138), (168, 175, 189): (238, 172, 138),
         (155, 162, 177): (232, 153, 120), (140, 148, 165): (197, 115, 102), (125, 134, 153): (197, 115, 102)}
TEAM = [(255, 128, 255), (255, 0, 255), (176, 0, 176), (96, 0, 96)]
LEATHER = {(255, 128, 255): (173, 119, 87), (255, 0, 255): (122, 72, 65), (176, 0, 176): (122, 72, 65), (96, 0, 96): (77, 43, 50)}
SKIN_OF_TEAM = {(255, 128, 255): (242, 189, 155), (255, 0, 255): (238, 172, 138), (176, 0, 176): (232, 153, 120), (96, 0, 96): (197, 115, 102)}
HAIR = [(32, 32, 32), (36, 21, 39), (52, 28, 39), (77, 43, 50)]
OCHRE = (165, 48, 48)
BONE = (242, 220, 159)
STONE = [(21, 29, 40), (57, 74, 80), (87, 114, 119), (129, 151, 150), (168, 181, 178)]
STRAP = (122, 72, 65)


def is_team(c):
    return c in TEAM


def rgb(a, y, x):
    return tuple(int(v) for v in a[y, x, :3])


def head_and_body(a):
    """Rows: brim end (last row of the hat) and first face/hair row below it."""
    op = a[..., 3] > 0
    rows = np.where(op.any(1))[0]
    top = rows.min()
    widths = {y: int(op[y].sum()) for y in range(top, top + 10)}
    hat_rows = [y for y in range(top, top + 10) if any(rgb(a, y, x) in HAT for x in np.where(op[y])[0])]
    if not hat_rows:
        return None
    wmax = max(widths[y] for y in hat_rows)
    brim = [y for y in hat_rows if widths[y] >= 0.75 * wmax]
    return top, max(brim)


def remove_hat(a):
    info = head_and_body(a)
    if info is None:
        return a, None
    top, be = info
    out = a.copy()
    h, w = a.shape[:2]
    # face / head columns: the opaque span just below the brim (2 rows down, away from the brim outline)
    below = be + 2
    xs = np.where(a[below, :, 3] > 0)[0]
    # head span: the contiguous run around the centre of the hat
    hat_xs = [x for y in range(top, be + 1) for x in range(w) if a[y, x, 3] and rgb(a, y, x) in HAT]
    cxh = (min(hat_xs) + max(hat_xs)) / 2
    runs, run = [], []
    for x in range(w):
        if a[below, x, 3]:
            run.append(x)
        elif run:
            runs.append(run); run = []
    if run: runs.append(run)
    best = min(runs, key=lambda r: abs((r[0] + r[-1]) / 2 - cxh)) if runs else [int(cxh) - 4, int(cxh) + 4]
    x0, x1 = best[0], best[-1]
    if x1 - x0 < 7:   # head narrower than expected: centre an 8px head on the hat
        x0, x1 = int(cxh) - 4, int(cxh) + 4
    # erase only the hat itself (its colours, band and outline); a raised weapon in those rows stays
    HATX = HAT | {OUTL, (96, 0, 96), (39, 40, 53), (67, 41, 36), (176, 0, 176), (255, 0, 255), (255, 128, 255)}
    for y in range(top, be + 1):
        for x in range(w):
            if a[y, x, 3] and rgb(a, y, x) in HATX:
                out[y, x] = 0
    for x in range(w):
        if not (x0 <= x <= x1) and a[be + 1, x, 3] and rgb(a, be + 1, x) in (HAT | {OUTL}):
            out[be + 1, x] = 0
    # pixels under the brim inside the head span that were hat colours become hair
    for x in range(x0, x1 + 1):
        if out[be + 1, x, 3] and rgb(a, be + 1, x) in HAT:
            out[be + 1, x] = (*HAIR[2], 255)
    return out, dict(x0=x0, x1=x1, face_top=be + 1, top=top)


def draw_head(a, hd, front):
    """Hair cap over the face, team headband on the forehead, feather on the side."""
    out = a.copy()
    h, w = a.shape[:2]
    x0, x1, ft = hd['x0'], hd['x1'], hd['face_top']
    cx = (x0 + x1) / 2 + 0.5
    rx = (x1 - x0 + 1) / 2
    ry = 4.6
    cap = []
    for y in range(max(0, int(ft - ry - 1)), ft + 1):
        for x in range(w):
            dx, dy = (x + 0.5 - cx) / rx, (y + 0.5 - ft) / ry
            if dx * dx + dy * dy <= 1 and y <= ft:
                cap.append((x, y))
    capset = set(cap)
    for x, y in cap:
        edge = any((x + ex, y + ey) not in capset for ex, ey in ((1, 0), (-1, 0), (0, -1)))
        if edge and y < ft:
            out[y, x] = (*OUTL, 255)
        else:
            lit = (x + 0.5 - cx) < -rx * 0.2 and (y + 0.5) < ft - ry * 0.45
            out[y, x] = (*(HAIR[3] if lit else HAIR[2]), 255)
    # headband across the forehead (team colour), knot tails on the back side
    band_y = ft - 1 if front else ft - 1
    for x in range(int(cx - rx) + 1, int(cx + rx)):
        if 0 <= x < w and out[band_y, x, 3]:
            out[band_y, x] = (*(TEAM[1] if (x - int(cx - rx)) % 3 else TEAM[0]), 255)
    # feather: on the side away from the light, sticking up and back
    fx = int(round(cx + rx * 0.55)); fy = int(round(ft - ry + 1))
    for k, (dx, dy) in enumerate([(0, 0), (0, -1), (1, -2), (1, -3), (1, -4)]):
        X, Y = fx + dx, fy + dy
        if 0 <= X < w and 0 <= Y < h:
            out[Y, X] = (*((252, 254, 254) if k < 3 else OCHRE), 255)
            for ox in (-1, 1):
                if 0 <= X + ox < w and not out[Y, X + ox, 3]:
                    out[Y, X + ox] = (*OUTL, 255)
    if 0 <= fy - 5 < h and not out[fy - 5, fx + 1, 3]:
        out[fy - 5, fx + 1] = (*OUTL, 255)
    return out


def recolor_body(a, ft, front):
    out = a.copy()
    h, w = a.shape[:2]
    mrows = [y for y in range(ft, h) if any(is_team(rgb(a, y, x)) for x in range(w) if a[y, x, 3])]
    if not mrows:
        return out
    mtop, mbot = min(mrows), max(mrows)
    waist = mtop + int(round((mbot - mtop) * 0.5))
    loin_end = waist + 3
    for y in range(ft, h):
        for x in range(w):
            if not a[y, x, 3]:
                continue
            c = rgb(a, y, x)
            if c in SHIRT:
                out[y, x] = (*SHIRT[c], 255)
            elif is_team(c):
                if y < waist:
                    out[y, x] = (*SKIN_OF_TEAM[c], 255)       # bare chest where the bib was
                elif y <= loin_end:
                    pass                                     # loincloth keeps the team colour
                else:
                    out[y, x] = (*LEATHER[c], 255)           # leg wraps
            elif c in ((217, 150, 49), (234, 166, 50)) and y < waist + 1:
                out[y, x] = (*BONE, 255)                     # overall buttons -> bone beads
    return out


def draw_club(a, info):
    """Stone club head at the end of the handle (replaces tools.draw_tool for this unit)."""
    h, w = a.shape[:2]
    (Hx, Hy), (ux, uy) = info['H'], info['u']
    cx, cy = Hx + ux * 1.6, Hy + uy * 1.6
    rx, ry = 2.7, 2.3
    fill = {}
    for y in range(int(cy - 4), int(cy + 5)):
        for x in range(int(cx - 4), int(cx + 5)):
            dx, dy = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            d = dx * dx + dy * dy
            if d <= 1:
                lit = dx * -0.7 + dy * -0.7
                c = STONE[4] if (lit > 0.45 and d < 0.6) else (STONE[3] if lit > -0.2 else STONE[2])
                fill[(x, y)] = c
    # leather lashing across the stone where the handle goes in
    for k in (-1, 0, 1):
        q = (int(round(Hx + ux * 0.6 - uy * k)), int(round(Hy + uy * 0.6 + ux * k)))
        if q in fill: fill[q] = STRAP
    tip = info.get('tip')
    if tip is not None:
        for (x, y) in raster([tip, (Hx, Hy)]):
            fill.setdefault((x, y), tools.W_MID)
        for k in range(1, 8):
            x, y = int(round(Hx - ux * k)), int(round(Hy - uy * k))
            if not (0 <= x < w and 0 <= y < h): break
            if a[y, x, 3] and rgb(a, y, x) in tools.SKIN: break
            if not a[y, x, 3]: fill.setdefault((x, y), tools.W_MID if k % 2 else tools.W_HI)
    outline = set()
    for (x, y) in fill:
        for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + ex, y + ey) not in fill: outline.add((x + ex, y + ey))
    out = a.copy()
    for (x, y) in outline:
        if 0 <= x < w and 0 <= y < h: out[y, x] = (*OUTL, 255)
    drawn = np.zeros((h, w), bool)
    for (x, y), c in fill.items():
        if 0 <= x < w and 0 <= y < h: out[y, x] = (*c, 255); drawn[y, x] = True
    for (x, y) in outline:
        if 0 <= x < w and 0 <= y < h: drawn[y, x] = True
    return out, drawn


def face_paint(a, hd):
    """Ochre war paint: a short stripe on each cheek."""
    out = a.copy()
    skin = set(SKIN_OF_TEAM.values()) | set(SHIRT.values()) | tools.SKIN
    y = hd['face_top'] + 3
    if y >= a.shape[0]: return out
    xs = [x for x in range(hd['x0'], hd['x1'] + 1) if a[y, x, 3] and rgb(a, y, x) in skin]
    if len(xs) >= 4:
        for x in (xs[0], xs[-1]):
            out[y, x] = (*OCHRE, 255)
            if y + 1 < a.shape[0] and rgb(a, y + 1, x) in skin: out[y + 1, x] = (*OCHRE, 255)
    return out


def swap_club(a, box=None, cover=False, skip=False):
    if skip:
        return a
    info = find_tool(a, box)
    if info is None:
        return a
    b = a.copy() if cover else restore_body(a, clean_hanging(drop_specks(erase_head(a, info['head'])), a))
    out, drawn = draw_club(b, info)
    return tools.clean_floating(out, drawn)


def warrior(a, front, tool=None):
    """tool: None (no weapon) or dict(box=..., cover=..., skip=...)."""
    info = None
    if tool is not None and not tool.get('skip'):
        info = find_tool(a, tool.get('box'))          # locate the axe on the untouched frame
    b, hd = remove_hat(a)
    if hd is None:
        return a
    b = recolor_body(b, hd['face_top'], front)
    b = draw_head(b, hd, front)
    if front:
        b = face_paint(b, hd)
    if info is not None:
        if not tool.get('cover'):
            b = restore_body(b, clean_hanging(drop_specks(erase_head(b, info['head'])), b))
        b, drawn = draw_club(b, info)
        return tools.clean_floating(b, drawn)
    return tools.clean_floating(b, None, maxn=4)


FRONT = {'s': True, 'se': True, 'e': True, 'sw': True, 'w': True, 'n': False, 'ne': False, 'nw': False}


def idle_with_club(a, d):
    """Idle pose: the club hangs from the lower hand on the right side of the sprite."""
    b = warrior(a, FRONT[d])
    skin = set(SKIN_OF_TEAM.values()) | set(SHIRT.values()) | tools.SKIN
    h, w = b.shape[:2]
    ys, xs = np.where(b[..., 3] > 0)
    cx = (xs.min() + xs.max()) / 2
    pts = [(y, x) for y, x in zip(ys, xs) if rgb(b, y, x) in skin and x > cx + 2]
    if not pts:
        return b
    hy = max(p[0] for p in pts)
    hx = max(p[1] for p in pts if p[0] >= hy - 1)
    ux, uy = 0.18, 1.0
    n = math.hypot(ux, uy); ux, uy = ux / n, uy / n
    H = (hx + 0.5 + ux * 5.5, hy + 0.5 + uy * 5.5)
    foot = ys.max()
    if H[1] + 2.5 > foot:                       # keep the stone off the ground line
        k = (foot - 2.5 - hy - 0.5) / uy; H = (hx + 0.5 + ux * k, hy + 0.5 + uy * k)
    info = dict(H=H, u=(ux, uy), tip=(hx + 0.5, hy + 1.5), head=[])
    out, drawn = draw_club(b, info)
    return out
