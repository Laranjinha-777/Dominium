"""Arqueiro shooting, v2.  The villager's own arms are lifted as whole blocks (shoulder pad, upper arm,
forearm, hand, with their outline) and turned by exact right angles, so no pixel is resampled.
Bow arm points where the FACE looks; the bow stands upright at the hand, outside the body; the
drawing hand pulls the string from the bow back to the chin."""
import math
import numpy as np
import troops as T
import heads2 as H
import death as DT
import archer as AR
from warrior import rgb, TEAM

OUTL = (32, 32, 32)
ARROW_HEAD = (196, 200, 210)

# per view: bow-arm block (x0, x1, y0, y1) inclusive, how it moves, drawing-arm block or None (fist)
CFG = {
    #       bow arm block       bow-arm move                draw arm block       draw-arm move
    's':  dict(bow=(27, 31, 31, 42), bmove=('raise', 3),   drw=(41, 45, 31, 42), dmove='cw',  out=-1, aim=(-1.0, 0.45), H=6, B=2),
    'n':  dict(bow=(27, 31, 31, 42), bmove=('raise', 3),   drw=(41, 45, 31, 42), dmove='cw',  out=-1, aim=(-1.0, -0.45), H=6, B=2),
    'e':  dict(bow=(30, 34, 31, 43), bmove=('ccw', 0), anchor=(34, 32), fill=(31, 35, 32, 42), drw=None,             dmove=None,  out=+1, aim=(1.0, 0.0), H=7, B=3),
    'se': dict(bow=(28, 30, 32, 42), bmove=('cw', +1), anchor=(30, 33),     drw=(39, 43, 33, 43), dmove='cw',  out=-1, aim=(-1.0, 0.25), H=7, B=3),
    'ne': dict(bow=(29, 34, 36, 42), bmove=('cw', -1), anchor=(31, 34), fill=(33, 35, 36, 41), drw=(40, 44, 35, 42), dmove='hide',  out=-1, aim=(-1.0, -0.25), H=7, B=3),
}


def cut_block(f, blk):
    """Take the block's pixels out of the frame; return them as an RGBA array."""
    x0, x1, y0, y1 = blk
    piece = f[y0:y1 + 1, x0:x1 + 1].copy()
    f[y0:y1 + 1, x0:x1 + 1] = 0
    return piece


def reseal(f):
    """After an arm is taken off, close the body edge it leaves with outline and drop stray outline."""
    h, w = f.shape[:2]
    add = []
    for y in range(h):
        for x in range(w):
            if f[y, x, 3] and rgb(f, y, x) != OUTL:
                for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    X, Y = x + ex, y + ey
                    if 0 <= X < w and 0 <= Y < h and not f[Y, X, 3]: add.append((Y, X))
    for Y, X in add: f[Y, X] = (*OUTL, 255)
    DT.clean_outline(f)


def fill_torso(f, box):
    """Where an arm covered the torso, continue the torso: each row repeats the torso pixels
    found just to the right of the box."""
    x0, x1, y0, y1 = box
    for y in range(y0, y1 + 1):
        src = [tuple(f[y, x]) for x in range(x1 + 1, x1 + 6) if f[y, x, 3] and rgb(f, y, x) != OUTL]
        if not src: continue
        for i, x in enumerate(range(x1, x0 - 1, -1)):
            f[y, x] = src[i % len(src)]


def paste(f, piece, x, y, slope=0, over=True):
    """Paste an RGBA piece with its top-left at (x, y); slope shifts each column down by
    slope*col_from_right/4 (stepped, for a gently tilted arm)."""
    h, w = piece.shape[:2]
    H_, W_ = f.shape[:2]
    for j in range(w):
        dy = (slope * (w - 1 - j)) // 4 if slope else 0
        for i in range(h):
            if piece[i, j, 3]:
                X, Y = x + j, y + i + dy
                if 0 <= X < W_ and 0 <= Y < H_ and (over or not f[Y, X, 3]):
                    f[Y, X] = piece[i, j]


def hand_end(piece, side):
    """Rows of skin at the hand end (leftmost or rightmost opaque column that isn't outline)."""
    h, w = piece.shape[:2]
    cols = range(w) if side == 'left' else range(w - 1, -1, -1)
    for j in cols:
        rows = [i for i in range(h) if piece[i, j, 3] and tuple(piece[i, j, :3]) != OUTL]
        if rows: return j, rows
    return None


def bow_pixels(apex_x, gy, out, Hh, B):
    """Upright bow: belly bulges `out`; returns (wood dict, top tip, bottom tip)."""
    wood = {}
    prev = None
    for t in range(-Hh, Hh + 1):
        x = apex_x - out * round(B * (t / Hh) ** 2)
        y = gy + t
        if prev is not None and abs(x - prev[0]) > 1:              # keep the limb continuous
            for xx in range(prev[0] - out, x, -out): wood[(xx, y)] = T.W_MID
        c = T.W_DK if abs(t) <= 1 else (T.W_HI if abs(t) == Hh else T.W_MID)
        wood[(x, y)] = c
        prev = (x, y)
    top = (apex_x - out * B, gy - Hh + 1)
    bot = (apex_x - out * B, gy + Hh - 1)
    return wood, top, bot


def draw_bow(f, apex_x, gy, out, Hh, B, nock, arrow, aim, behind=False, keep=(), grip_y=None):
    wood, top, bot = bow_pixels(apex_x, gy, out, Hh, B)
    tips = (wood_tip(wood, top), wood_tip(wood, bot))
    if nock is None:
        strng = T.raster([tips[0], tips[1]])
    else:
        strng = T.raster([tips[0], nock]) + T.raster([nock, tips[1]])
    arr = {}
    if arrow and nock is not None:
        ax, ay = aim if aim is not None else (apex_x - nock[0], grip_y - nock[1])
        n = math.hypot(ax, ay); ax, ay = ax / n, ay / n
        L = abs(apex_x - nock[0]) / max(abs(ax), 1e-6) + 2.5
        pts = T.raster([nock, (nock[0] + ax * L, nock[1] + ay * L)])
        for i, p in enumerate(pts):
            arr[p] = ARROW_HEAD if i >= len(pts) - 2 else (TEAM[0] if i == 0 else T.W_MID)
    h, w = f.shape[:2]
    px = {}
    for p in strng: px[p] = T.STRING_C
    px.update(arr); px.update(wood)
    tmp = f.copy()
    for (x, y), c in px.items():
        if 0 <= x < w and 0 <= y < h: tmp[y, x] = (*c, 255)
    for (x, y) in list(wood) + list(arr):
        for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            X, Y = x + ex, y + ey
            if (X, Y) not in px and 0 <= X < w and 0 <= Y < h and not f[Y, X, 3]:
                tmp[Y, X] = (*OUTL, 255)
    m = np.any(tmp != f, axis=-1)
    if behind: m &= f[..., 3] == 0
    for (x, y) in keep:                                            # the gripping hand stays on top
        if 0 <= x < w and 0 <= y < h: m[y, x] = False
    f[m] = tmp[m]


def wood_tip(wood, tip):
    """Nearest wood pixel to the nominal tip (where the string ties)."""
    return min(wood, key=lambda p: (p[0] - tip[0]) ** 2 + (p[1] - tip[1]) ** 2)


def pose(d, draw=0.0, arrow=True, release=False):
    """Arm up, bow upright at the hand.  draw 0..1 = string pulled from slack to the chin."""
    c = CFG[d]
    sx, view = H.VIEW[d]
    f = AR.dress_archer(d)
    q = f.copy(); AR.quiver(q, f.copy(), d)                       # the quiver exactly as in the idle
    qmask = np.any(q != f, axis=-1)
    bowp = cut_block(f, c['bow'])
    drwp = cut_block(f, c['drw']) if c['drw'] else None
    if c.get('fill'): fill_torso(f, c['fill'])
    reseal(f)
    f[qmask] = q[qmask]
    x0, x1, y0, y1 = c['bow']
    kind, k = c['bmove']
    if kind == 'raise':                                            # front/back: forearm comes up to the chest
        arm = bowp.copy()
        fore = arm[6:].copy(); arm[6:] = 0
        paste(f, arm, x0, y0)
        paste(f, fore, x0, y0 + 6 - k)
        j, rows = hand_end(fore[::-1], 'left') if False else (None, None)
        hx = x0 + 1; hy = y0 + 6 - k + fore.shape[0] - 2
        gy = hy - 1
        apex = x0 - 1
    elif kind == 'ccw':                                            # profile, facing right
        arm = np.rot90(bowp, 1)
        ax, ay = c['anchor']
        paste(f, arm, ax, ay)
        j, rows = hand_end(arm, 'right')
        hx = ax + j; gy = ay + (rows[0] + rows[-1]) // 2
        apex = hx + 1
    else:                                                          # diagonals: arm points left
        arm = np.rot90(bowp, -1)
        w = arm.shape[1]
        ax, ay = c['anchor'][0] - w + 1, c['anchor'][1]
        paste(f, arm, ax, ay, slope=k)
        j, rows = hand_end(arm, 'left')
        hx = ax + j; gy = ay + (rows[0] + rows[-1]) // 2 + (k * (w - 1 - j)) // 4
        apex = hx - 1
    out = c['out']
    Hh, B = c['H'], c['B']
    # slack string sits B px behind the apex; full draw ends at the chin
    slack_x = apex - out * B
    chin = {'s': (33, 33), 'n': (34, 39), 'e': (39, 33), 'se': (32, 33), 'ne': (33, 32)}[d]
    if release:
        nock = None
    else:
        nx = round(slack_x + (chin[0] - slack_x) * draw)
        ny = round(gy + (chin[1] - gy) * draw) if view != 'side' else gy - 1
        nock = (nx, ny)
    keep = [(x, y) for y in range(f.shape[0]) for x in range(f.shape[1])
            if f[y, x, 3] and rgb(f, y, x) in T.SKINS and abs(x - hx) <= 1 and abs(y - gy) <= 2]
    draw_bow(f, apex, gy, out, Hh, B, nock, arrow and not release, (1.0, 0.0) if view == 'side' else None,
             behind=(view == 'back'), keep=keep, grip_y=gy - 1)
    hand = nock if nock is not None else (chin if release else (slack_x, gy))
    # drawing hand
    if drwp is not None and c['dmove'] == 'cw':
        darm = np.rot90(drwp, -1)
        dx1 = c['drw'][1]
        reach = hand[0]
        j, rows = hand_end(darm, 'left')
        ax = reach - j
        hy_ = 33 if view == 'back' else hand[1]                     # from behind: elbow out at shoulder height
        ay = hy_ - (rows[0] + rows[-1]) // 2
        ax = max(ax, dx1 - darm.shape[1] + 1 - 8)
        paste(f, darm, ax, ay, over=(view != 'back'))
    elif view != 'back' or c['dmove'] == 'hide':
        T.fist(f, hand[0] - 1, hand[1] - 1)
    return f


def attack(d):
    """8 frames: rest, aim (arrow nocked), draw 1/3, 2/3, full, hold, release, recover."""
    return [AR.idle(d),
            pose(d, 0.0),
            pose(d, 0.35),
            pose(d, 0.7),
            pose(d, 1.0),
            pose(d, 1.0),
            pose(d, release=True),
            pose(d, release=True)]
