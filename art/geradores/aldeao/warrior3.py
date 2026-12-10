"""Guerreiro Tribal v3: everything derived from what the artist drew in each frame.
 - wolf hood  = the straw hat's crown recoloured to wolf fur (keeps position/perspective/shading
                of every frame), brim trimmed to the head, ears on top, snout toward the facing
                side, the hat band becomes the tribe mark (team colour)
 - flint axe  = the villager's own axe head, recoloured to knapped stone, leather lashing
 - body       = fur mantle on the shoulders, leather jerkin, team belt, leather leg wraps"""
import sys, os, math
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import tools
from tools import find_tool, OUTL
from warrior import rgb, SHIRT, TEAM, HAT
from warrior2 import body, FUR, VIEW, BONE

FLINT_OF = {}
for c in [(252, 254, 254), (217, 235, 249), (235, 244, 253), (194, 203, 216)]: FLINT_OF[c] = (168, 181, 178)
for c in [(182, 191, 207), (168, 175, 189)]: FLINT_OF[c] = (129, 151, 150)
for c in [(155, 162, 177), (142, 147, 157), (140, 148, 165), (125, 134, 153), (141, 146, 158)]: FLINT_OF[c] = (87, 114, 119)
for c in [(116, 112, 111), (140, 135, 133), (93, 92, 92), (104, 101, 102), (89, 87, 86)]: FLINT_OF[c] = (57, 74, 80)
for c in [(75, 74, 74), (58, 54, 54), (82, 82, 82), (71, 58, 62)]: FLINT_OF[c] = (32, 46, 55)
LASH = (173, 119, 87)
EYE = (255, 202, 40)
HAT_TO_FUR = {(242, 220, 159): FUR[4], (209, 159, 91): FUR[4], (234, 166, 50): FUR[3], (217, 150, 49): FUR[3],
              (192, 130, 58): FUR[3], (178, 116, 57): FUR[3], (151, 88, 54): FUR[2], (160, 95, 53): FUR[2],
              (130, 96, 80): FUR[2], (101, 59, 43): FUR[1], (90, 52, 39): FUR[1], (81, 49, 37): FUR[1],
              (67, 41, 36): FUR[1]}
BAND = {(96, 0, 96): TEAM[2], (176, 0, 176): TEAM[1], (255, 0, 255): TEAM[1], (255, 128, 255): TEAM[0], (39, 40, 53): TEAM[2]}


def flint_axe(a, info):
    """Recolour the axe head (positions found on the original frame) to flint + leather lashing."""
    out = a.copy()
    for y, x in info['head']:
        c = rgb(a, y, x)
        if c in FLINT_OF:
            out[y, x] = (*FLINT_OF[c], 255)
        elif max(c) - min(c) < 60 and c != OUTL:
            v = sum(c) / 3
            out[y, x] = (*((168, 181, 178) if v > 200 else (129, 151, 150) if v > 150 else (87, 114, 119) if v > 110 else (57, 74, 80)), 255)
    hs = set(info['head'])
    wood = [(y, x) for y in range(a.shape[0]) for x in range(a.shape[1]) if a[y, x, 3] and rgb(a, y, x) in tools.WOOD
            and min(abs(y - py) + abs(x - px) for py, px in hs) <= 2]
    wood.sort(key=lambda p: min(abs(p[0] - py) + abs(p[1] - px) for py, px in hs))
    for y, x in wood[:2]:
        out[y, x] = (*LASH, 255)
    return out


def hood(a, d, protect=frozenset()):
    """Turn the hat into a wolf-head hood. Returns (image, face_top)."""
    op = a[..., 3] > 0
    h, w = op.shape
    rows = np.where(op.any(1))[0]; top = rows.min()
    def hatpx(y):
        return [x for x in range(w) if op[y, x] and (rgb(a, y, x) in HAT or rgb(a, y, x) in BAND)]
    hat_rows = [y for y in range(top, top + 10) if hatpx(y)]
    if not hat_rows:
        return a, None
    width = {y: (max(hatpx(y)) - min(hatpx(y)) + 1) for y in hat_rows}
    wmax = max(width.values())
    brim_rows = [y for y in hat_rows if width[y] >= 0.7 * wmax]
    bs, be = min(brim_rows), max(brim_rows)
    crown_rows = [y for y in hat_rows if y < bs] or [bs]
    cxs = [x for y in crown_rows for x in hatpx(y)]
    cx0, cx1 = min(cxs), max(cxs)
    if cx1 - cx0 < 6:
        m = (cx0 + cx1) / 2; cx0, cx1 = int(m - 3), int(m + 3)
    lo, hi = cx0 - 1, cx1 + 1
    sx, view = VIEW[d]
    out = a.copy()
    fur = set()
    for y in range(top, be + 3):
        for x in range(w):
            if not op[y, x] or (y, x) in protect:
                continue
            c = rgb(a, y, x)
            reach_lo = lo - (2 if (sx < 0 and bs <= y <= be and view != 'back') else 0)
            reach_hi = hi + (2 if (sx > 0 and bs <= y <= be and view != 'back') else 0)
            if y <= be and not (reach_lo <= x <= reach_hi):
                out[y, x] = 0                    # everything of the brim outside the head goes
                continue
            if y >= be + 1:
                if not (lo <= x <= hi) and (c == OUTL or c in HAT or c == (67, 41, 36)):
                    out[y, x] = 0                    # brim's lower outline / shadow beside the head
                if y == be + 2 or not (lo <= x <= hi):
                    continue
            in_hat = c in HAT or c in BAND or (c == OUTL and y <= be)
            if not in_hat:
                continue
            if c in HAT_TO_FUR:
                out[y, x] = (*HAT_TO_FUR[c], 255); fur.add((x, y))
            elif c in BAND:
                out[y, x] = (*BAND[c], 255); fur.add((x, y))
            elif c in HAT:
                out[y, x] = (*FUR[2], 255); fur.add((x, y))
    for (x, y) in list(fur):
        for ex, ey in ((1, 0), (-1, 0), (0, -1)):
            X, Y = x + ex, y + ey
            if 0 <= X < w and 0 <= Y < h and not out[Y, X, 3]:
                out[Y, X] = (*OUTL, 255)
    ty = min(crown_rows)
    ear_x = [cx0 + 1, cx1 - 1]
    if view == 'side':
        ear_x = [cx1 - 1] if sx > 0 else [cx0 + 1]
    for ex in ear_x:
        col_top = [yy for (xx, yy) in fur if xx == ex]
        ty = min(col_top) if col_top else ty
        for (X, Y, c) in [(ex, ty - 1, FUR[3]), (ex, ty - 2, FUR[2])]:
            if 0 <= Y < h:
                out[Y, X] = (*c, 255)
                for ox in (-1, 1):
                    if 0 <= X + ox < w and not out[Y, X + ox, 3]: out[Y, X + ox] = (*OUTL, 255)
        if ty - 3 >= 0 and not out[ty - 3, ex, 3]: out[ty - 3, ex] = (*OUTL, 255)
    if view != 'back':
        if sx == 0:
            m = (cx0 + cx1) // 2
            for X in (m - 2, m + 2):
                if (X, be - 1) in fur: out[be - 1, X] = (*EYE, 255)
            if (m, be) in fur: out[be, m] = (*FUR[0], 255)
        else:
            xs_b = [x for x in range(w) if (x, be) in fur]
            if xs_b:
                xf = max(xs_b) if sx > 0 else min(xs_b)
                out[be, xf] = (*FUR[0], 255)
                xe = xf - sx * 3
                if (xe, be - 1) in fur: out[be - 1, xe] = (*EYE, 255)
    return out, be + 1


def warrior(a, d, tool=None):
    protect = set()
    if tool is not None and not tool.get('skip'):
        info = find_tool(a, tool.get('box'))
        if info is not None:
            hs = set(info['head'])
            protect |= hs
            # the handle near the head, and the outline around both, must survive the brim trim
            for y in range(a.shape[0]):
                for x in range(a.shape[1]):
                    if a[y, x, 3] and min(abs(y - py) + abs(x - px) for py, px in hs) <= 4                             and (rgb(a, y, x) in tools.WOOD or rgb(a, y, x) == OUTL):
                        if rgb(a, y, x) == OUTL or any(0 <= y + dy < a.shape[0] and 0 <= x + dx < a.shape[1]
                                                       and (y + dy, x + dx) in hs for dy in (-2, -1, 0, 1, 2) for dx in (-2, -1, 0, 1, 2)):
                            protect.add((y, x))
            a = flint_axe(a, info)
    b, ft = hood(a, d, frozenset(protect))
    if ft is None:
        return a
    return body(b, ft, VIEW[d][1])


AXE_DOWN = [
    "o.",
    "W.",
    "W.",
    "W.",
    "Lo",
    "WSo",
    "WSSo",
    "WSSo",
    "oSo.",
    "o.",
]


def idle(a, d):
    b = warrior(a, d)
    skin = set(tools.SKIN) | {(242, 189, 155), (238, 172, 138), (232, 153, 120), (197, 115, 102)}
    ys, xs = np.where(b[..., 3] > 0)
    cxm = (xs.min() + xs.max()) / 2
    pts = [(y, x) for y, x in zip(ys, xs) if rgb(b, y, x) in skin and x > cxm + 2]
    if not pts:
        return b
    hy = max(p[0] for p in pts); hx = max(p[1] for p in pts if p[0] >= hy - 1)
    C = {'W': tools.W_MID, 'L': LASH, 'S': (87, 114, 119), 'o': OUTL}
    out = b.copy(); h, w = b.shape[:2]
    for j, row in enumerate(AXE_DOWN):
        for i, ch in enumerate(row):
            if ch == '.': continue
            X, Y = hx + i, hy + 1 + j
            if 0 <= X < w and 0 <= Y < h:
                if ch == 'o' and out[Y, X, 3] and rgb(out, Y, X) != OUTL: continue
                col = C[ch]
                if ch == 'S' and i == 1: col = (129, 151, 150)
                out[Y, X] = (*col, 255)
    for j in range(len(AXE_DOWN)):
        X, Y = hx - 1, hy + 1 + j
        if 0 <= X < w and 0 <= Y < h and not out[Y, X, 3]: out[Y, X] = (*OUTL, 255)
    return out
