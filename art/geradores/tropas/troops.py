"""Chefatura troops of the humans, built from the villager's own frames (same body, outline,
palette and motion) like the Guerreiro Tribal:
  lanceiro : leather cap with bronze rim and a team crest, team tunic, quilted linen sleeves,
             leather belt, leg wraps; bronze-tipped spear
  arqueiro : green hood, team tunic under a leather chest strap, quiver on the back; wooden bow
Shared helpers: take the villager's axe off a frame, dress the body, draw headgear/weapons."""
import sys, os, math
import numpy as np
from PIL import Image

OLD = r'C:/Users/Usuario/Dominium/art/geradores/aldeao'
sys.path.insert(0, OLD)
import tools
from tools import find_tool, erase_head, drop_specks, clean_hanging, restore_body, raster, OUTL, ATK, COVER, WALK
from warrior import remove_hat, rgb, SHIRT, TEAM, HAT, HAIR

BASE = r'C:/Users/Usuario/Dominium/public/assets/unidades/aldeao'
VIEW = {'s': (0, 'front'), 'se': (1, 'front'), 'sw': (-1, 'front'), 'e': (1, 'side'), 'w': (-1, 'side'),
        'ne': (1, 'back'), 'nw': (-1, 'back'), 'n': (0, 'back')}
LONG = {'North': 'n', 'North-East': 'ne', 'East': 'e', 'South-East': 'se', 'South': 's'}
SKINS = set(tools.SKIN) | {(242, 189, 155), (238, 172, 138), (232, 153, 120), (197, 115, 102)}

LEATHER = [(52, 28, 39), (77, 43, 50), (122, 72, 65), (173, 119, 87), (192, 148, 115)]
BRONZE = [(77, 43, 50), (136, 75, 43), (190, 119, 43), (218, 134, 62), (232, 193, 112)]
LINEN = {(252, 254, 254): (242, 220, 159), (182, 191, 207): (192, 148, 115), (168, 175, 189): (192, 148, 115),
         (155, 162, 177): (173, 119, 87), (140, 148, 165): (122, 72, 65), (125, 134, 153): (122, 72, 65)}
TUNIC = {(252, 254, 254): TEAM[0], (182, 191, 207): TEAM[1], (168, 175, 189): TEAM[1],
         (155, 162, 177): TEAM[2], (140, 148, 165): TEAM[2], (125, 134, 153): TEAM[3]}
WRAP = {TEAM[0]: (136, 75, 43), TEAM[1]: (122, 72, 65), TEAM[2]: (77, 43, 50), TEAM[3]: (52, 28, 39)}
GREEN = [(25, 51, 45), (37, 86, 46), (70, 130, 50), (117, 167, 67)]
GLINEN = {(252, 254, 254): (117, 167, 67), (182, 191, 207): (70, 130, 50), (168, 175, 189): (70, 130, 50),
          (155, 162, 177): (37, 86, 46), (140, 148, 165): (25, 51, 45), (125, 134, 153): (25, 51, 45)}
W_HI, W_MID, W_DK = tools.W_HI, tools.W_MID, tools.W_DK
BUTTON = {(217, 150, 49), (234, 166, 50)}


# ------------------------------------------------------------------ io
def load_atk(d, i):
    return np.array(Image.open(f'{BASE}/atacar/{d}_{i:04d}.png').convert('RGBA'))


def load_idle(d):
    return np.array(Image.open(f'{BASE}/parado/unit_aldeao_{d}.png').convert('RGBA'))


def load_walk(d):
    st = np.array(Image.open(f'{BASE}/andar/unit_aldeao_andar_{d}.png').convert('RGBA'))
    fw = st.shape[0]
    return [st[:, k * fw:(k + 1) * fw].copy() for k in range(st.shape[1] // fw)]


def pad(img, W, H):
    """Centre a frame in a bigger canvas, feet kept at the same distance from the bottom."""
    h, w = img.shape[:2]
    out = np.zeros((H, W, 4), np.uint8)
    ox, oy = (W - w) // 2, H - h
    out[oy:oy + h, ox:ox + w] = img
    return out


# ------------------------------------------------------------------ the old axe
def strip_tool(a, box=None, hidden=False, fill=True):
    """Take the axe (head + handle) off a frame. Returns (frame, info or None)."""
    if hidden:
        return a, None
    info = find_tool(a, box)
    if info is None:
        return a, None
    b = restore_body(a, clean_hanging(drop_specks(erase_head(a, info['head'])), a))
    # the handle: wood pixels along grip -> head, plus their outline
    info['far'], info['hand'] = handle_ends(a, info)
    line = raster([info['far'], info['H']])
    kill = set()
    for (x, y) in line:
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                X, Y = x + dx, y + dy
                if 0 <= X < a.shape[1] and 0 <= Y < a.shape[0] and b[Y, X, 3] and rgb(b, Y, X) in tools.WOOD:
                    kill.add((X, Y))
    for (X, Y) in kill: b[Y, X] = 0
    b = clean_hanging(b, a)
    b = scrub(b, info['head'])
    if fill: b = fill_holes(a, b)
    b = trim_sticks(b)
    b = tools.clean_floating(b, None, maxn=6)
    return b, info


def trim_sticks(b):
    """The handle's other end sticking out behind the body: wood beyond the body's width in a row."""
    out = b.copy(); h, w = b.shape[:2]
    ys = np.where(b[..., 3] > 0)[0]
    if not len(ys): return out
    foot = ys.max()
    for y in range(h):
        if y >= foot - 5: break
        ext = [x for x in range(w) if b[y, x, 3] and rgb(b, y, x) not in tools.WOOD and rgb(b, y, x) != OUTL]
        if not ext: continue
        lo, hi = min(ext), max(ext)
        for x in range(w):
            if b[y, x, 3] and rgb(b, y, x) in tools.WOOD and (x < lo - 1 or x > hi + 1):
                out[y, x] = 0
    for _ in range(2):                                   # outline left around it
        for y in range(h):
            for x in range(w):
                if out[y, x, 3] and rgb(out, y, x) == OUTL and not any(
                        out[Y, X, 3] and rgb(out, Y, X) != OUTL for Y in range(max(0, y - 1), min(h, y + 2))
                        for X in range(max(0, x - 1), min(w, x + 2)) if (Y, X) != (y, x)):
                    out[y, x] = 0
    return out


def fill_holes(orig, b, reach=3):
    """Where the axe was drawn over the body, erasing it leaves holes: fill pixels that have the
    body on both sides (left+right or above+below) with the nearest body colour."""
    out = b.copy(); h, w = b.shape[:2]
    for _ in range(3):
        add = []
        for y in range(h):
            for x in range(w):
                if out[y, x, 3] or not orig[y, x, 3]:
                    continue
                def hit(dx, dy):
                    for k in range(1, reach + 1):
                        X, Y = x + dx * k, y + dy * k
                        if 0 <= X < w and 0 <= Y < h and out[Y, X, 3]: return rgb(out, Y, X)
                    return None
                l, r, u, d = hit(-1, 0), hit(1, 0), hit(0, -1), hit(0, 1)
                okh = l and r and l != OUTL and r != OUTL
                okv = u and d and u != OUTL and d != OUTL
                if okh or okv:
                    add.append((y, x, (l if okh else u)))
        if not add: break
        for y, x, c in add: out[y, x] = (*c, 255)
    return out


def scrub(b, head):
    """Bits of the axe head left around where it was: metal pixels not touching the body, then
    outline pixels left with nothing coloured beside them."""
    out = b.copy(); h, w = b.shape[:2]
    ys = [p[0] for p in head]; xs = [p[1] for p in head]
    y0, y1, x0, x1 = max(0, min(ys) - 3), min(h - 1, max(ys) + 3), max(0, min(xs) - 3), min(w - 1, max(xs) + 3)
    metal = tools.GRAY | {tools.WHITE, (39, 40, 53), (71, 58, 62), (130, 96, 80), (217, 235, 249), (235, 244, 253),
                          (194, 203, 216), (140, 135, 133), (116, 112, 111)}
    def bodyish(c): return c in SKINS or c in TEAM or c in HAIR or (c != OUTL and c not in metal)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if out[y, x, 3] and rgb(out, y, x) in metal:
                nb = [rgb(out, Y, X) for Y, X in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1))
                      if 0 <= Y < h and 0 <= X < w and out[Y, X, 3]]
                if not any(c in SKINS or c in TEAM for c in nb):
                    out[y, x] = 0
    for _ in range(3):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if out[y, x, 3] and rgb(out, y, x) == OUTL:
                    if not any(out[Y, X, 3] and rgb(out, Y, X) != OUTL for Y in range(max(0, y - 1), min(h, y + 2))
                               for X in range(max(0, x - 1), min(w, x + 2)) if (Y, X) != (y, x)):
                        out[y, x] = 0
    return out


def handle_ends(a, info):
    """Far end of the handle (away from the head) and where the hands hold it."""
    ux, uy = info['u']; Hx, Hy = info['H']
    wood = [(x, y) for y in range(a.shape[0]) for x in range(a.shape[1]) if a[y, x, 3] and rgb(a, y, x) in tools.WOOD
            and abs((x + 0.5 - Hx) * -uy + (y + 0.5 - Hy) * ux) <= 1.2 and ((x + 0.5 - Hx) * ux + (y + 0.5 - Hy) * uy) < 0.5]
    tmin = min([((x + 0.5 - Hx) * ux + (y + 0.5 - Hy) * uy) for x, y in wood], default=-4)
    far = (Hx + ux * tmin, Hy + uy * tmin)
    skin = [((x + 0.5 - Hx) * ux + (y + 0.5 - Hy) * uy) for y in range(a.shape[0]) for x in range(a.shape[1])
            if a[y, x, 3] and rgb(a, y, x) in SKINS and abs((x + 0.5 - Hx) * -uy + (y + 0.5 - Hy) * ux) <= 2.2
            and tmin - 2 <= ((x + 0.5 - Hx) * ux + (y + 0.5 - Hy) * uy) <= 0.5]
    tg = float(np.mean(skin)) if skin else tmin * 0.6
    return far, (Hx + ux * tg, Hy + uy * tg)


FACING = {'n': (0, -1), 'ne': (1, -0.6), 'e': (1, 0), 'se': (1, 0.6), 's': (0, 1)}


def hand_of(img, side=1):
    """Lowest skin pixel on one side of the body (the hand hanging there)."""
    ys, xs = np.where(img[..., 3] > 0)
    cx = (xs.min() + xs.max()) / 2
    pts = [(y, x) for y, x in zip(ys, xs) if rgb(img, y, x) in SKINS and (x - cx) * side > 2]
    if not pts:
        return None
    hy = max(p[0] for p in pts)
    row = [p[1] for p in pts if p[0] >= hy - 1]
    hx = max(row) if side > 0 else min(row)
    return hx, hy


# ------------------------------------------------------------------ body
def dress(a, d, kind, ft_force=None):
    b, hd = remove_hat(a)
    if hd is None:
        return a, None
    if ft_force is not None and ft_force > hd['face_top']:
        # tilted hat: everything hat-coloured down to the forced face line goes
        for y in range(hd['top'], ft_force):
            for x in range(b.shape[1]):
                if b[y, x, 3] and (rgb(a, y, x) in HAT or rgb(a, y, x) in ((96, 0, 96), (39, 40, 53), (67, 41, 36)) or
                                   (rgb(a, y, x) == OUTL and y < ft_force - 1)):
                    b[y, x] = 0
        hd = dict(hd, face_top=ft_force)
    sx, view = VIEW[d]
    h, w = b.shape[:2]; ft = hd['face_top']
    for y in range(ft, min(h, ft + 3)):                       # a tilted brim can reach below the face line
        for x in range(w):
            if b[y, x, 3] and rgb(b, y, x) in HAT and rgb(a, y, x) in HAT:
                b[y, x] = (*HAIR[2], 255) if hd['x0'] <= x <= hd['x1'] else (0, 0, 0, 0)
    out = b.copy()
    mrows = [y for y in range(ft, h) if any(rgb(b, y, x) in TEAM for x in range(w) if b[y, x, 3])]
    if not mrows:
        return out, hd
    mtop, mbot = min(mrows), max(mrows)
    waist = mtop + int(round((mbot - mtop) * 0.5))
    bib = [x for y in range(mtop, waist) for x in range(w) if b[y, x, 3] and rgb(b, y, x) in TEAM]
    tx0, tx1 = (min(bib) - 1, max(bib) + 1) if bib else (0, -1)
    sleeves = LINEN
    for y in range(ft, h):
        for x in range(w):
            if not b[y, x, 3]:
                continue
            c = rgb(b, y, x)
            if c in SHIRT:
                if tx0 <= x <= tx1 and y < waist and view != 'side':
                    out[y, x] = (*TUNIC[c], 255)                      # tunic over the chest
                else:
                    out[y, x] = (*sleeves[c], 255)                    # sleeves
                    if kind == 'lanceiro' and (y - ft) % 3 == 0 and c != (252, 254, 254):
                        out[y, x] = (*LEATHER[2], 255)                # quilting
            elif c in TEAM:
                if y < waist:
                    pass                                              # tunic
                elif y <= waist + 1:
                    out[y, x] = (*(LEATHER[1] if c in (TEAM[2], TEAM[3]) else LEATHER[2]), 255)   # belt
                elif y <= waist + 3:
                    pass                                              # tunic skirt
                else:
                    out[y, x] = (*WRAP[c], 255)                       # leg wraps
            elif c in BUTTON:
                out[y, x] = (*BRONZE[3], 255)
    # bronze buckle on the belt (front views)
    if view != 'back':
        xs = [x for x in range(w) if out[waist, x, 3] and rgb(out, waist, x) in (LEATHER[1], LEATHER[2])]
        if xs:
            xm = xs[len(xs) // 2] + (sx if view == 'side' else 0)
            out[waist, xm] = (*BRONZE[4], 255)
            if 0 <= waist + 1 < h and rgb(out, waist + 1, xm) in (LEATHER[1], LEATHER[2]): out[waist + 1, xm] = (*BRONZE[2], 255)
    hd = dict(hd, waist=waist, tx0=tx0, tx1=tx1, mtop=mtop)
    return out, hd


def paint(out, px, ft=None, under=False):
    """Put coloured pixels and close their outline on empty pixels (and above the face line)."""
    h, w = out.shape[:2]; keys = set(px)
    for (x, y), c in px.items():
        if 0 <= x < w and 0 <= y < h:
            if under and out[y, x, 3]: continue
            out[y, x] = (*c, 255)
    for (x, y) in keys:
        for ex, ey in ((1, 0), (-1, 0), (0, -1), (0, 1)):
            X, Y = x + ex, y + ey
            if (X, Y) not in keys and 0 <= X < w and 0 <= Y < h and (not out[Y, X, 3] or (ft is not None and Y < ft and rgb(out, Y, X) not in SKINS)):
                if under and out[Y, X, 3]: continue
                out[Y, X] = (*OUTL, 255)


def cap(out, hd, d, scout=False):
    """Close-fitting leather helmet: dark dome, bronze-studded rim, tall plume in the team colour.
    scout: a soft cap with a team-coloured band and a feather instead."""
    sx, view = VIEW[d]
    x0, x1, ft = hd['x0'], hd['x1'], hd['face_top']
    cx = (x0 + x1) / 2 + 0.5 - sx * 0.5
    rx = (x1 - x0 + 1) / 2 - 0.2; ry = 3.7
    px = {}
    for y in range(int(ft - ry - 1), ft + (1 if view == 'back' else 0)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx, dy = (x + 0.5 - cx) / rx, (y + 0.5 - ft) / ry
            if dx * dx + dy * dy <= 1 or (view == 'back' and abs(dx) <= 1 and y >= ft - 1):
                k = dx * -0.6 + dy * -0.8
                c = LEATHER[3] if k > 0.75 else LEATHER[2] if k > 0.15 else LEATHER[1]
                px[(x, y)] = c
    rim = max(y for (_, y) in px)
    for (x, y) in list(px):
        if y == rim:
            px[(x, y)] = (TEAM[1] if x % 3 else TEAM[0]) if scout else (BRONZE[4] if (x % 2 == 0) else LEATHER[0])
    if view == 'side':                                                    # neck guard
        xb = int(round(cx - sx * rx)); px[(xb, rim + 1)] = LEATHER[1]; px[(xb, rim + 2)] = LEATHER[1]
    top = min(y for (_, y) in px)
    xc = int(round(cx - 0.5))
    if scout:
        fb = -(sx or 1)                                                   # feather leans back
        for k, (ox, oy) in enumerate([(0, -1), (fb, -2), (fb, -3), (2 * fb, -4)]):
            px[(xc + ox, top + oy)] = (242, 220, 159) if k % 2 == 0 else (214, 206, 186)
        paint(out, px, ft); return
    px[(xc, top)] = BRONZE[4]; px[(xc + (1 if view != 'side' else 0), top)] = BRONZE[3]   # bronze crest holder
    if view == 'side':
        crest = [(xc, top - 1, TEAM[0]), (xc, top - 2, TEAM[0]), (xc - sx, top - 2, TEAM[1]), (xc - sx, top - 1, TEAM[1]),
                 (xc - 2 * sx, top - 1, TEAM[1]), (xc - 3 * sx, top, TEAM[2]), (xc - 3 * sx, top + 1, TEAM[2]),
                 (xc - 4 * sx, top + 2, TEAM[3]), (xc - 4 * sx, top + 3, TEAM[3])]
    else:
        crest = [(xc, top - 1, TEAM[0]), (xc + 1, top - 1, TEAM[1]), (xc, top - 2, TEAM[0]), (xc + 1, top - 2, TEAM[1]),
                 (xc, top - 3, TEAM[1]), (xc + 1, top - 3, TEAM[2])]
        if view == 'back':
            crest += [(xc, top + 1, TEAM[1]), (xc + 1, top + 1, TEAM[2]), (xc, top + 2, TEAM[2]), (xc + 1, top + 2, TEAM[3])]
    for x, y, c in crest: px[(x, y)] = c
    paint(out, px, ft)


def hood(out, hd, d):
    """Green cloth hood: over the crown, down the sides of the face, a point at the back."""
    sx, view = VIEW[d]
    x0, x1, ft = hd['x0'], hd['x1'], hd['face_top']
    cx = (x0 + x1) / 2 + 0.5 - sx * 0.5
    rx = (x1 - x0 + 1) / 2 + 0.1; ry = 4.0
    px = {}
    for y in range(int(ft - ry - 1), ft + 4):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx, dy = (x + 0.5 - cx) / rx, (y + 0.5 - ft) / ry
            inside = dx * dx + dy * dy <= 1 if y < ft else False
            if y >= ft:                                          # the sides of the hood around the face
                if view == 'back':
                    inside = abs(dx) <= 1.0
                elif view == 'side':
                    inside = (x + 0.5 - cx) * sx < -rx * 0.15 and abs(dx) <= 1.0 and y < ft + 4
                else:
                    inside = 0.62 <= abs(dx) <= 1.0 and y < ft + 3
            if inside:
                k = dx * -0.6 + min(dy, 1) * -0.8
                c = GREEN[2] if k > 0.6 else GREEN[1] if k > -0.3 else GREEN[0]
                px[(x, y)] = c
    top = min(y for (_, y) in px)
    xc = int(round(cx - 0.5))
    # the hood's point falls behind the head
    if view == 'side':                                   # the point hangs down the back of the head
        bx = int(round(cx - sx * rx))
        for k in range(3): px[(bx - sx * (1 if k else 0), top + 2 + k)] = GREEN[1] if k < 2 else GREEN[0]
        px[(bx - sx, top + 1)] = GREEN[1]
    else:                                                # a peak on top, leaning back
        px[(xc - (sx or 0), top - 1)] = GREEN[2]; px[(xc - (sx or 0), top - 2)] = GREEN[1]
    # team-coloured trim around the face opening
    if view != 'back':
        for (x, y) in list(px):
            if y == ft - 1 and abs(x + 0.5 - cx) <= rx * 0.7:
                px[(x, y)] = TEAM[1] if x % 2 else TEAM[0]
    paint(out, px, ft)


# ------------------------------------------------------------------ heads (v2: European, no wraps)
HAIRC = [(36, 21, 39), (52, 28, 39), (77, 43, 50), (101, 59, 43)]
BRZ = [(96, 44, 44), (136, 75, 43), (190, 119, 43), (232, 193, 112), (255, 240, 200)]
FELT = [(25, 51, 45), (37, 86, 46), (70, 130, 50), (117, 167, 67)]


def head_geom(hd, d):
    sx, view = VIEW[d]
    x0, x1, ft = hd['x0'], hd['x1'], hd['face_top']
    cx = (x0 + x1) / 2 + 0.5 - sx * 0.5
    rx = (x1 - x0 + 1) / 2
    return sx, view, cx, rx, ft


def dome(cx, cy, rx, ry, pal, y_max):
    px = {}
    for y in range(int(cy - ry - 1), y_max + 1):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx, dy = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            if dx * dx + min(dy, 1.0) ** 2 * (1 if dy < 0 else 0) <= 1 and abs(dx) <= 1:
                k = dx * -0.6 + max(-1.0, dy) * -0.8
                px[(x, y)] = pal[3] if k > 0.75 else pal[2] if k > 0.2 else pal[1] if k > -0.35 else pal[0]
    return px


def hair(out, hd, d, shaggy=False):
    """Dark hair on top of the head (the villager's head ends where the hat was)."""
    sx, view, cx, rx, ft = head_geom(hd, d)
    px = dome(cx, ft, rx + 0.2, 3.6, HAIRC, ft - 1)
    # fringe over the forehead / hair down the back of the head
    if view == 'front':
        for x in range(int(cx - rx), int(cx + rx) + 1):
            if (x * 3) % 4 == 0: px[(x, ft)] = HAIRC[1]
        px[(int(cx - rx), ft)] = HAIRC[0]; px[(int(cx + rx), ft)] = HAIRC[0]
        px[(int(cx - rx), ft + 1)] = HAIRC[0]; px[(int(cx + rx), ft + 1)] = HAIRC[0]
    elif view == 'side':
        xb = int(round(cx - sx * rx))
        for k in range(3): px[(xb + (0 if k < 2 else -sx * 0), ft + k)] = HAIRC[k % 2]
        px[(xb + sx, ft)] = HAIRC[1]
    else:
        for x in range(int(cx - rx), int(cx + rx) + 1):
            px[(x, ft)] = HAIRC[1 if x % 2 else 0]; px[(x, ft + 1)] = HAIRC[0]
    if shaggy:                                           # a few loose locks on top
        top = min(y for (_, y) in px)
        for ox in (-2, 0, 2):
            px[(int(cx + ox - sx), top - 1)] = HAIRC[1]
        px[(int(cx - sx * (rx + 1)), ft - 1)] = HAIRC[0]
    paint(out, px, ft)
    return px


def helmet(out, hd, d):
    """Bronze helmet (Chefatura): close-fitting dome, cheek guards down the sides of the face,
    a ridge crest of dyed horsehair in the team colour running front to back."""
    sx, view, cx, rx, ft = head_geom(hd, d)
    hair(out, hd, d)
    R = rx - 0.1; ry = 4.3; cy = ft - 0.3
    px = {}
    for y in range(int(cy - ry - 1), ft):
        for x in range(int(cx - R - 1), int(cx + R + 2)):
            dx, dy = (x + 0.5 - cx) / R, (y + 0.5 - cy) / ry
            if dx * dx + dy * dy <= 1:
                k = dx * -0.6 + dy * -0.8
                px[(x, y)] = BRZ[3] if k > 0.85 else BRZ[2] if k > 0.25 else BRZ[1] if k > -0.4 else BRZ[0]
    for (x, y) in list(px):                                             # brow band
        if y == ft - 1: px[(x, y)] = BRZ[1] if (x + 0.5 - cx) > -R * 0.4 else BRZ[2]
    g = (int(round(cx - R * 0.45 - 0.5)), int(round(cy - ry * 0.6)))
    if g in px: px[g] = BRZ[4]
    xl, xr = int(math.floor(cx - R + 0.5)), int(math.floor(cx + R - 0.5))
    if view == 'front':                                                 # cheek guards
        for y in (ft, ft + 1, ft + 2):
            px[(xl, y)] = BRZ[2]; px[(xr, y)] = BRZ[1]
    elif view == 'side':
        xf = xr if sx > 0 else xl; xb = xl if sx > 0 else xr
        for y in (ft, ft + 1, ft + 2): px[(xf - sx, y)] = BRZ[2]
        px[(xb, ft)] = BRZ[1]                                           # neck guard
    else:
        for x in range(xl, xr + 1): px[(x, ft)] = BRZ[1] if x % 2 else BRZ[0]
    top = min(y for (_, y) in px); xc = int(round(cx - 0.5))
    if view == 'side':
        for k in range(6):                                              # crest arc, front to back
            x = xc + sx * (2 - k); y = top - 1 + (0 if 1 <= k <= 4 else 1)
            px[(x, y)] = TEAM[0] if k < 2 else TEAM[1]; px[(x, y - 1)] = TEAM[1] if k < 3 else TEAM[2]
        px[(xc - sx * 4, top + 1)] = TEAM[2]; px[(xc - sx * 4, top + 2)] = TEAM[3]
    else:
        for k in range(3):
            px[(xc, top - 1 - k)] = TEAM[0] if k < 2 else TEAM[1]; px[(xc + 1, top - 1 - k)] = TEAM[1] if k < 2 else TEAM[2]
        if view == 'back':
            for k in range(2): px[(xc, top + k)] = TEAM[1]; px[(xc + 1, top + k)] = TEAM[2]
    paint(out, px, ft)


def felt_cap(out, hd, d):
    """Archer: hair showing, a pointed felt cap pushed back on the head, feather in the band."""
    sx, view, cx, rx, ft = head_geom(hd, d)
    hair(out, hd, d)
    px = {}
    base = ft - 2
    tilt = -(sx or 0)                                   # the point leans back
    for y in range(base - 5, base + 1):
        t = (base - y) / 5                              # 0 at the brim, 1 at the tip
        half = (rx + 0.4) * (1 - t) ** 0.8
        mid = cx + tilt * t * 2.5
        for x in range(int(mid - half - 1), int(mid + half + 2)):
            if abs(x + 0.5 - mid) <= half:
                k = (x + 0.5 - mid) / max(half, 0.5) * -0.6 + 0.5 * t
                px[(x, y)] = FELT[3] if k > 0.7 else FELT[2] if k > 0.1 else FELT[1]
    for x in range(int(cx - rx - 0.5), int(cx + rx + 1.5)):
        if (x, base) in px or abs(x + 0.5 - cx) <= rx + 0.5: px[(x, base)] = FELT[0] if view != 'front' else FELT[1]
    # feather stuck in the band, leaning back (team colour vane, pale quill)
    fx = int(round(cx - (sx or 1) * (rx - 0.5)))
    for k, (ox, oy) in enumerate([(0, -1), (-(sx or 1), -2), (-(sx or 1), -3), (-2 * (sx or 1), -4), (-2 * (sx or 1), -5)]):
        px[(fx + ox, base + oy)] = TEAM[0] if k in (1, 3) else TEAM[1] if k else (242, 220, 159)
    paint(out, px, ft)


# ------------------------------------------------------------------ weapons
def raster(points):
    pts = []
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        n = max(1, int(math.ceil(max(abs(x1 - x0), abs(y1 - y0)))))
        for k in range(n + 1):
            t = k / n
            p = (int(math.floor(x0 + (x1 - x0) * t + 0.5)), int(math.floor(y0 + (y1 - y0) * t + 0.5)))
            if p not in pts: pts.append(p)
    return pts


def stroke(px, pts, c):
    for (x, y) in raster(pts): px[(x, y)] = c


def spear_under(out, grip, v, back, front, hand=None):
    """Spear behind the body: only empty pixels get the spear (the head and arms hide it),
    except right at the hand, where the fist closes over the shaft."""
    tmp = out.copy(); spear(tmp, grip, v, back, front)
    m = (out[..., 3] == 0) & (tmp[..., 3] > 0)
    out[m] = tmp[m]


def spear(out, grip, v, back, front, keep=None, light=False, force_outline=False):
    """Wooden shaft along v through the grip, bronze leaf-shaped head at the front end."""
    gx, gy = grip; vx, vy = v; n = math.hypot(vx, vy) or 1; vx, vy = vx / n, vy / n
    px_, py_ = -vy, vx
    a = (gx - vx * back, gy - vy * back); b = (gx + vx * front, gy + vy * front)
    px = {}
    for k, (x, y) in enumerate(raster([a, b])):
        px[(x, y)] = (W_HI if light and k % 2 else W_MID)
    # head
    for k in range(5):
        half = [0.0, 1.0, 1.0, 0.6, 0.0][k]
        for j in (-1, 0, 1):
            if abs(j) > half + 0.01: continue
            x = int(math.floor(b[0] + vx * (k + 0.5) + px_ * j + 0.5)); y = int(math.floor(b[1] + vy * (k + 0.5) + py_ * j + 0.5))
            px[(x, y)] = (255, 240, 200) if (j < 0 and k < 3) else BRONZE[4] if j == 0 or k == 4 else BRONZE[3]
    # a ring of leather binding under the head
    x, y = int(math.floor(b[0] + 0.5)), int(math.floor(b[1] + 0.5)); px[(x, y)] = LEATHER[1]
    before = out.copy()
    paint(out, px)
    if force_outline:                                           # outlined even over the horse
        h_, w_ = out.shape[:2]
        for (x, y) in list(px):
            for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                X, Y = x + ex, y + ey
                if (X, Y) not in px and 0 <= X < w_ and 0 <= Y < h_: out[Y, X] = (*OUTL, 255)
    if keep is not None:                                        # the hand stays over the shaft
        for (y, x) in keep:
            out[y, x] = before[y, x]


SKINT = [(242, 189, 155), (238, 172, 138), (232, 153, 120), (197, 115, 102)]
STRING_C = (214, 206, 186)


def fist(out, x, y):
    """A closed hand (2x2 skin, outlined) over whatever it grips."""
    x, y = int(math.floor(x)), int(math.floor(y))
    px = {(x, y): SKINT[0], (x + 1, y): SKINT[1], (x, y + 1): SKINT[1], (x + 1, y + 1): SKINT[2]}
    h, w = out.shape[:2]
    for (X, Y), c in px.items():
        if 0 <= X < w and 0 <= Y < h: out[Y, X] = (*c, 255)
    for (X, Y) in px:
        for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            P = (X + ex, Y + ey)
            if P not in px and 0 <= P[0] < w and 0 <= P[1] < h and (not out[P[1], P[0], 3] or rgb(out, P[1], P[0]) in (W_MID, W_DK, W_HI, STRING_C)):
                out[P[1], P[0]] = (*OUTL, 255)


def hand_pixels(img, x, y, r=1):
    pts = []
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            X, Y = int(round(x)) + dx, int(round(y)) + dy
            if 0 <= X < img.shape[1] and 0 <= Y < img.shape[0] and img[Y, X, 3] and rgb(img, Y, X) in SKINS:
                pts.append((Y, X))
    return pts


# ------------------------------------------------------------------ lanceiro
def lanc_idle(d):
    a = pad(load_idle(d), 40, 44)
    b, hd = dress(a, d, 'lanceiro')
    if hd: helmet(b, hd, d)
    side = 1
    hp = hand_of(b, side)
    if hp:
        hx, hy = hp
        ys = np.where(b[..., 3] > 0)[0]; foot = ys.max()
        back = foot - hy - 0.5
        spear_under(b, (hx + 0.5, hy + 0.5), (0.1, -1), back, 25 - back)
    return b


def lanc_walk(d):
    """Walk: spear carried upright (leaning a little forward) in the hand that held the axe;
    it bobs with the hand (smoothed), the body passes in front of the shaft."""
    sx = VIEW[d][0]; bodies = []
    for k, f in enumerate(load_walk(d)):
        key = (d, k + 1)
        b0, info = strip_tool(f, WALK.get(key), hidden=(key in WALK and WALK[key] is None))
        bodies.append(b0)
    fts = [remove_hat(b0)[1]['face_top'] for b0 in bodies]
    med = int(np.median(fts)); out = []
    for b0, ft in zip(bodies, fts):
        b, hd = dress(b0, d, 'lanceiro', ft_force=(med if ft < med - 1 else None))
        if hd: helmet(b, hd, d)
        hp = hand_of(b, 1)
        out.append((b, (hp[0] + 0.5, hp[1] + 0.5) if hp else None))
    bodies = out
    hs = [g for _, g in bodies if g]
    mx, my = float(np.median([g[0] for g in hs])), float(np.median([g[1] for g in hs]))
    frames = []
    for b, g in bodies:
        g = (mx + max(-1.0, min(1.0, g[0] - mx)), my + max(-1.5, min(1.5, g[1] - my))) if g else (mx, my)
        ys = np.where(b[..., 3] > 0)[0]; foot = ys.max()
        back = min(6.0, foot - g[1] - 1)
        spear_under(b, g, (0.16 * sx, -1), back, 24 - back)
        frames.append(b)
    return frames


THRUST = {'e': (1, 0.08), 'se': (1, 0.45), 'ne': (1, -0.45), 's': (0.85, 0.5), 'n': (0.3, -1)}
SPEAR_LEN = {'e': 23, 'se': 21, 'ne': 21, 's': 14, 'n': 14}
#          body frame, spear offset along the thrust (px)
STAB = [(8, 0), (8, 0), (8, -2), (8, -3), (8, 3), (8, 5), (8, 3), (8, 1), (8, 0)]


def body_frame(D, i):
    """Attack frame i with the axe taken off, and the hand that held it."""
    a = load_atk(D, i); key = (D, i)
    if key in COVER:
        info = find_tool(a, ATK.get(key))
        if info: info['far'], info['hand'] = handle_ends(a, info)
        b0 = restore_body(a, clean_hanging(drop_specks(erase_head(a, info['head'])), a)) if info else a
    else:
        b0, info = strip_tool(a, ATK.get(key), hidden=key in ATK and ATK[key] is None)
    return b0, (info['hand'] if info else None)


def lanc_attack(D):
    """Spear thrust: the spear held level at the enemy, drawn back, then driven forward."""
    d = LONG[D]; frames = []
    vx, vy = THRUST[d]; n = math.hypot(vx, vy); vx, vy = vx / n, vy / n
    L = SPEAR_LEN[d]
    cache = {}
    for i, off in STAB:
        if i not in cache:
            b0, hand = body_frame(D, i)
            b0 = pad(b0, 60, 48)
            if hand is not None: hand = (hand[0] + 10, hand[1] + 8)
            b, hd = dress(b0, d, 'lanceiro')
            if hd: helmet(b, hd, d)
            if hand is None or d in ('s', 'n'):
                hp = hand_of(b, 1); hand = (hp[0] + 0.5, hp[1] + 0.5) if hp else (b.shape[1] / 2 + 4, b.shape[0] - 14)
            cache[i] = (b, hand)
        b, hand = cache[i]
        f = b.copy()
        g = (hand[0] + vx * off, hand[1] + vy * off)
        back = L * 0.35; front = L - back
        if d == 'n':
            spear_under(f, g, (vx, vy), back, front)        # going away from us: behind the body
        else:
            spear(f, g, (vx, vy), back, front)
            fist(f, g[0] - 1, g[1] - 1)
        frames.append(f)
    return frames


# ------------------------------------------------------------------ arqueiro
STRING = (214, 206, 186)
TIP = (168, 181, 178)
FEATHER = [(242, 220, 159), (214, 206, 186)]


def bow(out, c, f, half=8, draw=0.0, arrow=False, under=False, keep=None, vib=0):
    """Bow centred at c, its limbs vertical (a bow is held upright: upright stays upright in the
    iso view), bent toward the aim f; string pulled back along -f by `draw` px, arrow nocked."""
    fx, fy = f; n = math.hypot(fx, fy) or 1; fx, fy = fx / n, fy / n
    bx = fx if abs(fx) > 0.2 else 0.0                    # bend seen from the side only
    px = {}; limb = []
    for k in range(-half, half + 1):
        t = k / half
        bend = 2.0 * (1 - t * t) - 0.4
        limb.append((c[0] + bx * bend, c[1] + k))
    for i, p in enumerate(raster(limb)):
        px[p] = W_MID if abs(i - half) > 1 else LEATHER[1]          # leather grip in the middle
    t0, t1 = limb[0], limb[-1]
    nock = (c[0] - fx * (draw - 0.4) + vib * 0.8 * (1 if fx >= 0 else -1), c[1] - fy * (draw - 0.4) * 0.5)
    if draw > 0.6 or vib:
        sp = raster([t0, nock, t1])
    else:
        sp = raster([(t0[0] - bx * 0.6, t0[1]), (t1[0] - bx * 0.6, t1[1])])
    for p in sp:
        if p not in px: px[p] = STRING
    if arrow:
        head = (c[0] + fx * 5.5, c[1] + fy * 5.5 * 0.5)
        for p in raster([nock, head]): px[p] = W_HI
        hx, hy = int(math.floor(head[0] + 0.5)), int(math.floor(head[1] + 0.5))
        px[(hx, hy)] = TIP
        px[(int(math.floor(head[0] + fx + 0.5)), int(math.floor(head[1] + fy * 0.5 + 0.5)))] = (232, 240, 240)
        nx, ny = int(math.floor(nock[0] + 0.5)), int(math.floor(nock[1] + 0.5))
        px[(nx, ny)] = TEAM[1]; px[(nx - (1 if fx >= 0 else -1), ny)] = TEAM[0]
    before = out.copy()
    if under:
        tmp = out.copy(); paint(tmp, px)
        m = (out[..., 3] == 0) & (tmp[..., 3] > 0); out[m] = tmp[m]
    else:
        paint(out, px)
    if keep:
        for (y, x) in keep: out[y, x] = before[y, x]


def quiver(out, hd, d):
    """Leather quiver on the back with fletchings over the shoulder."""
    sx, view = VIEW[d]
    x0, x1, ft = hd['x0'], hd['x1'], hd['face_top']
    cx = (x0 + x1) / 2
    if view == 'back':
        top = (cx + 2.5, ft + 2); bot = (cx - 1.5, ft + 10)
    elif view == 'side':
        top = (cx - sx * 3.5, ft + 1); bot = (cx - sx * 5.0, ft + 9)
    else:
        top = (cx - (sx or 1) * 3.5, ft); bot = (cx - (sx or 1) * 4.5, ft + 7)
    px = {}
    for k, p in enumerate(raster([top, bot])):
        px[p] = LEATHER[3] if k % 3 == 0 else LEATHER[2]
        px[(p[0] + 1, p[1])] = LEATHER[1]
    tx, ty = int(math.floor(top[0] + 0.5)), int(math.floor(top[1] + 0.5))
    for i, (ox, oy) in enumerate([(0, -1), (1, -2), (-1, -2), (0, -3)]):
        px[(tx + ox, ty + oy)] = FEATHER[0] if i % 2 == 0 else FEATHER[1]
    px[(tx, ty)] = LEATHER[4]; px[(tx + 1, ty)] = LEATHER[4]          # rim
    if view == 'back':
        paint(out, px)
    else:
        tmp = out.copy(); paint(tmp, px)
        m = (out[..., 3] == 0) & (tmp[..., 3] > 0); out[m] = tmp[m]
    # the strap across the chest (front views)
    if view == 'front':
        for p in raster([(cx - (sx or 1) * 3, ft + 4), (cx + (sx or 1) * 3, ft + 9)]):
            x, y = p
            if 0 <= x < out.shape[1] and 0 <= y < out.shape[0] and out[y, x, 3] and rgb(out, y, x) in TEAM:
                out[y, x] = (*LEATHER[1], 255)


def arq_body(b0, d, ft_force=None):
    b, hd = dress(b0, d, 'arqueiro', ft_force=ft_force)
    if hd:
        if VIEW[d][1] == 'back': felt_cap(b, hd, d); quiver(b, hd, d)
        else: quiver(b, hd, d); felt_cap(b, hd, d)
    return b, hd


def arq_idle(d):
    a = pad(load_idle(d), 40, 44)
    b, hd = arq_body(a, d)
    hp = hand_of(b, 1)
    if hp:
        hx, hy = hp
        bow(b, (hx + 1.0, hy - 1.5), (1, 0), half=8, keep=hand_pixels(b, hx, hy), under=VIEW[d][1] == 'back')
    return b


def arq_walk(d):
    raw = []
    for k, f in enumerate(load_walk(d)):
        key = (d, k + 1)
        b0, info = strip_tool(f, WALK.get(key), hidden=(key in WALK and WALK[key] is None))
        raw.append(b0)
    fts = [remove_hat(b0)[1]['face_top'] for b0 in raw]
    med = int(np.median(fts)); bodies = []
    for b0, ft in zip(raw, fts):
        b, hd = arq_body(b0, d, ft_force=(med if ft < med - 1 else None))
        hp = hand_of(b, 1)
        bodies.append((b, (hp[0] + 0.5, hp[1] + 0.5) if hp else None))
    hs = [g for _, g in bodies if g]
    mx, my = float(np.median([g[0] for g in hs])), float(np.median([g[1] for g in hs]))
    frames = []
    for b, g in bodies:
        g = (mx + max(-1.0, min(1.0, g[0] - mx)), my + max(-1.5, min(1.5, g[1] - my))) if g else (mx, my)
        bow(b, (g[0] + 0.5, g[1] - 2), (1, 0), half=8, under=True)
        frames.append(b)
    return frames


AIM = {'e': (1, -0.05), 'se': (1, 0.5), 'ne': (1, -0.5), 's': (0.4, 1), 'n': (0.4, -1)}
#        bow raised?, draw (px), arrow?, string vibration
SHOT = [(0.0, False, 0), (1.0, True, 0), (2.5, True, 0), (4.0, True, 0), (4.5, True, 0), (4.5, True, 0),
        (0.0, False, 1), (0.0, False, -1), (0.0, False, 0)]


def arq_attack(D):
    d = LONG[D]
    b0, hand = body_frame(D, 8)
    b0 = pad(b0, 56, 48)
    if hand is not None: hand = (hand[0] + 8, hand[1] + 8)
    b, hd = arq_body(b0, d)
    if hand is None or d in ('s', 'n'):
        hp = hand_of(b, 1); hand = (hp[0] + 0.5, hp[1] + 0.5) if hp else (b.shape[1] / 2 + 4, b.shape[0] - 14)
    fx, fy = AIM[d]; n = math.hypot(fx, fy); fx, fy = fx / n, fy / n
    c = (hand[0] + fx * 4.0, hand[1] - 1.5)
    if d in ('e', 'se', 'ne'):                       # held out at arm's length, just past the hands
        row = int(hand[1]); xs = [x for x in range(b.shape[1]) if b[row, x, 3]]
        if xs: c = (max(xs) + 2.5, hand[1] - 1.5)
    frames = []
    side = d in ('e', 'se', 'ne')
    if side:                                         # shoulder on the front edge of the chest
        sy = hd['face_top'] + 4
        xs = [x for x in range(b.shape[1]) if b[sy, x, 3]]
        shoulder = (max(xs) - 1.0, sy + 0.5) if xs else (c[0] - 5, c[1])
    for draw, arrow, vib in SHOT:
        f = b.copy()
        bow(f, c, (fx, fy), half=8, draw=draw, arrow=arrow, vib=vib, under=(d == 'n'))
        if side:                                     # bow arm, straight out to the grip
            arm = {}
            for k, p in enumerate(raster([shoulder, (c[0] - 1.0, c[1])])):
                arm[p] = (192, 148, 115) if k < 2 else SKINT[1]
                arm[(p[0], p[1] + 1)] = (173, 119, 87) if k < 2 else SKINT[2]
            paint(f, arm)
        fist(f, c[0] - 0.5, c[1] - 1)                # hand on the bow grip
        if d != 'n':                                 # drawing hand on the string
            nx = c[0] - fx * max(draw, 1.0) - 1.0; ny = c[1] - fy * max(draw, 1.0) * 0.5 - 1.5
            if draw > 0.6 or side: fist(f, nx - (0.5 if side else 0), ny)
        frames.append(f)
    return frames


# ------------------------------------------------------------------ batedor
import horse3 as H3
RIDER_DIR = {'e': 'e', 'se': 'se', 'ne': 'ne'}
CANVAS_W, CANVAS_H = 72, 64
HOX, HOY = 8, 22                                   # where the 48x42 horse frame sits on the canvas
SEAT = (18.5, 15.0)                                # saddle on the horse frame (x, y)


def horse_img(pose, d):
    return H3.render(H3.horse(pose), mirror=False)


def rider_upper(b, hd):
    yb = hd['waist'] + 1
    up = b.copy(); up[yb + 1:] = 0
    cx = (hd['tx0'] + hd['tx1']) / 2
    return up, (cx, yb)


def scout_body(b0, d, ft_force=None):
    b, hd = dress(b0, d, 'lanceiro', ft_force=ft_force)
    if hd: hair(b, hd, d, shaggy=True)
    return b, hd


def mount(horse, up, seat_pt, d, bob=0):
    """Canvas: horse, team saddle blanket, rider's upper body, his near leg astride."""
    out = np.zeros((CANVAS_H, CANVAS_W, 4), np.uint8)
    out[HOY:HOY + horse.shape[0], HOX:HOX + horse.shape[1]] = horse
    sx_, sy_ = HOX + SEAT[0], HOY + SEAT[1] + bob
    # saddle blanket (team colour) over the back and down the flank
    bl = {}
    for y in range(int(sy_) - 1, int(sy_) + 4):
        for x in range(int(sx_) - 5, int(sx_) + 4):
            if out[y, x, 3] and (rgb(out, y, x) != OUTL or y >= int(sy_)):
                bl[(x, y)] = TEAM[0] if y == int(sy_) - 1 else TEAM[3] if y == int(sy_) + 3 else TEAM[1] if (x + y) % 5 else TEAM[2]
    paint(out, bl)
    # rider: belt sits on the saddle
    ox = int(round(sx_ - seat_pt[0])); oy = int(round(sy_ - seat_pt[1])) - 1
    ys, xs = np.where(up[..., 3] > 0)
    for y, x in zip(ys, xs):
        Y, X = y + oy, x + ox
        if 0 <= X < CANVAS_W and 0 <= Y < CANVAS_H: out[Y, X] = up[y, x]
    # near leg: thigh forward along the flank, knee, shin down, boot
    leg = {}
    hip = (sx_ + 0.5, sy_ - 0.5)
    knee = (sx_ + 3.5, sy_ + 2.5)
    ankle = (sx_ + 2.5, sy_ + 7.0)
    for p in raster([hip, knee]):
        leg[p] = LEATHER[4]; leg[(p[0], p[1] + 1)] = LEATHER[3]
    for p in raster([knee, ankle]):
        leg[p] = LEATHER[2]; leg[(p[0] + 1, p[1])] = LEATHER[1]
    bx, by = int(math.floor(ankle[0])), int(math.floor(ankle[1])) + 1
    for (x, y) in ((bx, by), (bx + 1, by), (bx + 2, by), (bx, by - 1), (bx + 1, by - 1)):
        leg[(x, y)] = (36, 21, 39)
    paint(out, leg)
    return out


def rider_idle(d):
    a = pad(load_idle(RIDER_DIR[d]), 40, 44)
    return scout_body(a, RIDER_DIR[d])


def bat_idle_strip(d):
    b, hd = rider_idle(d); up, seat = rider_upper(b, hd)
    hp = hand_of(up, 1)
    frames = []
    for p in H3.idle_poses(10):
        f = mount(horse_img(p, d), up, seat, d)
        if hp:
            ox = round(HOX + SEAT[0] - seat[0]); oy = round(HOY + SEAT[1] - seat[1]) - 1
            g = (hp[0] + 0.5 + ox, hp[1] + 0.5 + oy)
            spear(f, g, (0.2, -1), 4, 16); fist(f, g[0] - 1, g[1] - 1)
        frames.append(f)
    return frames


def bat_walk(d):
    b, hd = rider_idle(d); up, seat = rider_upper(b, hd)
    hp = hand_of(up, 1)
    frames = []
    for k, p in enumerate(H3.walk_poses(8)):
        bob = [0, 1, 1, 0, 0, 1, 1, 0][k]
        f = mount(horse_img(p, d), up, seat, d, bob=bob)
        if hp:
            ox = round(HOX + SEAT[0] - seat[0]); oy = round(HOY + SEAT[1] - seat[1]) - 1 + bob
            g = (hp[0] + 0.5 + ox, hp[1] + 0.5 + oy)
            spear(f, g, (0.35, -1), 4, 16); fist(f, g[0] - 1, g[1] - 1)
        frames.append(f)
    return frames


BAT_AIM = {'e': (1, -0.4), 'se': (1, -0.28), 'ne': (1, -0.55)}
BAT_D = {'e': 'East', 'se': 'South-East', 'ne': 'North-East'}


def bat_attack(d):
    D = BAT_D[d]; vx, vy = BAT_AIM[d]; n = math.hypot(vx, vy); vx, vy = vx / n, vy / n
    hz = horse_img(H3.idle_poses(10)[0], d)
    cache = {}; frames = []
    for i, off in STAB:
        if i not in cache:
            b0, hand = body_frame(D, i)
            h_, w_ = b0.shape[:2]; W_, H_ = max(48, w_), max(48, h_)
            b0 = pad(b0, W_, H_)
            if hand is not None: hand = (hand[0] + (W_ - w_) // 2, hand[1] + (H_ - h_))
            b, hd = scout_body(b0, RIDER_DIR[d])
            up, seat = rider_upper(b, hd)
            if hand is None:
                hp = hand_of(up, 1); hand = (hp[0] + 0.5, hp[1] + 0.5)
            cache[i] = (up, seat, hand)
        up, seat, hand = cache[i]
        f = mount(hz, up, seat, d)
        ox = round(HOX + SEAT[0] - seat[0]); oy = round(HOY + SEAT[1] - seat[1]) - 1
        g = (hand[0] + ox + vx * off, hand[1] + oy + vy * off)
        spear(f, g, (vx, vy), 5, 19, force_outline=True); fist(f, g[0] - 1, g[1] - 1)
        frames.append(f)
    return frames


# ------------------------------------------------------------------ preview helpers
def sheet(rows, path, cell=44, S=4):
    W = max(len(r) for r in rows) * cell; H = len(rows) * cell
    bg = Image.new('RGBA', (W, H), (236, 232, 220, 255))
    for j, r in enumerate(rows):
        for k, f in enumerate(r):
            im = Image.fromarray(f); w, h = im.size
            bg.alpha_composite(im, (k * cell + (cell - w) // 2, j * cell + cell - h))
    bg.resize((W * S, H * S), Image.NEAREST).save(path)


if __name__ == '__main__':
    out = sys.argv[1]
    idle = [lanc_idle(d) for d in ['n', 'ne', 'e', 'se', 's', 'sw', 'w', 'nw']]
    walk = lanc_walk('se')
    atk = {D: lanc_attack(D) for D in LONG}
    sheet([idle, walk, atk['South-East'], atk['East'], atk['South'], atk['North'], atk['North-East']], out + '/lanc.png')
    print('ok')
