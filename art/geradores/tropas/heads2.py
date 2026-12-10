"""Fixed head pieces (one per direction and troop), drawn once on the idle frame's head geometry
and pasted on every frame at the tracked position of the villager's hat.
Each piece rebuilds the top of the head: helmet/cap/hair, a real forehead and eyebrows (the
villager's straw brim hid them, which made the face look squashed)."""
import math
import numpy as np
from warrior import remove_hat, HAT, rgb
import troops as T

OUTL = (32, 32, 32)
SKIN = [(242, 189, 155), (238, 172, 138), (232, 153, 120), (197, 115, 102)]
BROW = (77, 43, 50)
HAIRC = [(36, 21, 39), (52, 28, 39), (77, 43, 50), (101, 59, 43)]
BRZ = [(96, 44, 44), (136, 75, 43), (190, 119, 43), (232, 193, 112), (255, 240, 200)]
FELT = [(25, 51, 45), (37, 86, 46), (70, 130, 50), (117, 167, 67)]
TEAM = T.TEAM
BAND = {(96, 0, 96), (39, 40, 53), (67, 41, 36), (176, 0, 176), (255, 0, 255), (255, 128, 255)}
PUPIL = {(20, 42, 26), (16, 20, 28)}
EYEW = {(252, 254, 254)}
VIEW = T.VIEW


def hat_anchor(a):
    """Top row of the hat and the centre of its crown (2 top rows) - moves with the head."""
    ys, xs = np.where(a[..., 3] > 0)
    pts = [(y, x) for y, x in zip(ys, xs) if rgb(a, y, x) in HAT]
    if not pts:
        return None
    top = min(p[0] for p in pts)
    crown = [x for y, x in pts if y <= top + 1]
    return (float(np.mean(crown)), top)


def hat_box(a):
    ys, xs = np.where(a[..., 3] > 0)
    pts = [(y, x) for y, x in zip(ys, xs) if rgb(a, y, x) in HAT]
    if not pts: return None
    return min(p[1] for p in pts), min(p[0] for p in pts), max(p[1] for p in pts), max(p[0] for p in pts)


# ------------------------------------------------------------------ geometry of each direction
def geom(d):
    a = T.load_idle(d)
    b, hd = remove_hat(a)
    x0, x1, ft = hd['x0'], hd['x1'], hd['face_top']
    sx, view = VIEW[d]
    # eye columns (row ft+2 holds the eyes in every front/side view)
    eyes = [x for x in range(x0, x1 + 1) if a[ft + 2, x, 3] and (rgb(a, ft + 2, x) in PUPIL | EYEW)]
    return dict(a=a, x0=x0, x1=x1, ft=ft, sx=sx, view=view, eyes=eyes, anchor=hat_anchor(a))


# ------------------------------------------------------------------ pieces
def outline_into(px, ft):
    """1px outline around the piece's coloured pixels, never inside the face (rows >= ft)."""
    keys = [k for k, c in px.items() if c != OUTL]
    for (x, y) in keys:
        for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            P = (x + ex, y + ey)
            if P not in px and P[1] < ft:
                px[P] = OUTL
    return px


def face_rows(g, px, hair_front=0):
    """Rows ft and ft+1: forehead and eyebrows (front/side) or hair (back)."""
    x0, x1, ft, sx, view = g['x0'], g['x1'], g['ft'], g['sx'], g['view']
    if view == 'back':
        for y in (ft, ft + 1):
            for x in range(x0 + 1, x1):
                px[(x, y)] = HAIRC[1] if (x + y) % 3 else HAIRC[2]
        return
    inner = range(x0 + 1, x1)
    for x in inner:
        lit = (x - x0) / max(1, x1 - x0)
        px[(x, ft)] = SKIN[0] if 0.25 < lit < 0.6 else SKIN[1]
        px[(x, ft + 1)] = SKIN[1] if 0.2 < lit < 0.7 else SKIN[2]
    # eyebrows over the eyes
    for x in g['eyes']:
        if (x, ft + 1) in px and g['a'][ft + 2, x, 3] and rgb(g['a'], ft + 2, x) in PUPIL | EYEW:
            px[(x, ft + 1)] = BROW
    # the head's own outline on the sides
    px[(x0, ft)] = OUTL; px[(x0, ft + 1)] = OUTL; px[(x1, ft)] = OUTL; px[(x1, ft + 1)] = OUTL
    if view == 'side':                                   # back of the head is hair, not forehead
        back = [x for x in inner if (x - (x0 + x1) / 2) * sx < -1]
        for x in back:
            px[(x, ft)] = HAIRC[1]; px[(x, ft + 1)] = HAIRC[1] if (x * 2) % 3 else HAIRC[0]
    if hair_front:                                       # a fringe of loose locks
        for x in inner:
            if x % 2 == 0: px[(x, ft)] = HAIRC[2]


def dome(px, cx, base_y, rx, ry, pal):
    """Rounded cap from base_y up, lit from the top-left (pal dark->light, 4+ tones)."""
    for y in range(int(base_y - ry) - 1, base_y + 1):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            dx = (x + 0.5 - cx) / rx; dy = (y + 0.5 - (base_y + 0.5)) / ry
            if dx * dx + dy * dy <= 1.0 and dy <= 0.05:
                k = dx * -0.6 + dy * -0.8
                px[(x, y)] = pal[3] if k > 0.85 else pal[2] if k > 0.3 else pal[1] if k > -0.3 else pal[0]


def helmet_piece(g):
    """Bronze helmet: dome, brow band, cheek guards (front), neck guard, team horsehair crest."""
    px = {}
    x0, x1, ft, sx, view = g['x0'], g['x1'], g['ft'], g['sx'], g['view']
    face_rows(g, px)
    cx = (x0 + x1 + 1) / 2
    rx = (x1 - x0 + 1) / 2 + 0.3
    dome(px, cx, ft - 1, rx, 5.6, BRZ)
    for x in range(int(cx - rx), int(cx + rx) + 1):                 # brow band
        if (x, ft - 1) in px: px[(x, ft - 1)] = BRZ[1] if x > cx - 1 else BRZ[2]
    glint = (int(cx - rx * 0.45), ft - 4)
    if glint in px: px[glint] = BRZ[4]
    if view == 'front':                                             # cheek guards
        for y in (ft, ft + 1, ft + 2):
            px[(x0 + 1, y)] = BRZ[2]; px[(x1 - 1, y)] = BRZ[1]
    elif view == 'side':
        fx = x1 - 1 if sx > 0 else x0 + 1
        for y in (ft, ft + 1, ft + 2): px[(fx, y)] = BRZ[2]
        bx = x0 + 1 if sx > 0 else x1 - 1
        for y in (ft, ft + 1): px[(bx, y)] = BRZ[1]                # neck guard
    else:
        for x in range(x0 + 1, x1): px[(x, ft)] = BRZ[1] if x % 2 else BRZ[0]
    top = min(y for (_, y) in px)
    xc = int(round(cx - 0.5))
    if view == 'side':                                              # crest arc front -> back
        for k in range(6):
            x = xc + sx * (2 - k); y = top - 1 + (1 if k == 5 else 0)
            px[(x, y)] = TEAM[0] if k < 2 else TEAM[1] if k < 4 else TEAM[2]
            if 1 <= k <= 3: px[(x, y - 1)] = TEAM[1] if k < 3 else TEAM[2]
    else:
        for k in range(3):
            px[(xc, top - 1 - k)] = TEAM[0] if k < 2 else TEAM[1]
            px[(xc + 1, top - 1 - k)] = TEAM[1] if k < 2 else TEAM[2]
    return outline_into(px, g['ft'])


def felt_piece(g):
    """Archer: hair under a pointed felt cap pushed back, feather (team colour) in the band."""
    px = {}
    x0, x1, ft, sx, view = g['x0'], g['x1'], g['ft'], g['sx'], g['view']
    face_rows(g, px)
    cx = (x0 + x1 + 1) / 2
    rx = (x1 - x0 + 1) / 2 + 0.2
    dome(px, cx, ft - 1, rx, 3.2, HAIRC)                            # hair
    lean = -(sx or 0)
    base = ft - 2
    for y in range(base - 6, base + 1):                             # the cap: a cone leaning back
        t = (base - y) / 6
        half = (rx - 0.2) * (1 - t) ** 0.9 + 0.3
        mid = cx + lean * t * 2.6
        for x in range(int(mid - half) - 1, int(mid + half) + 2):
            if abs(x + 0.5 - mid) <= half:
                k = (x + 0.5 - mid) / max(half, 0.5) * -0.7 + t * 0.4
                px[(x, y)] = FELT[3] if k > 0.6 else FELT[2] if k > 0.0 else FELT[1]
    for x in range(int(cx - rx), int(cx + rx) + 1):                 # brim
        px[(x, base)] = FELT[0] if (x - cx) * (sx or 1) < 0 else FELT[1]
    if view != 'back':                                              # hair showing at the temples
        px[(x0 + 1, ft - 1)] = HAIRC[1]; px[(x1 - 1, ft - 1)] = HAIRC[1]
    fx = int(round(cx - (sx or 1) * (rx - 1)))
    for k, (ox, oy) in enumerate([(0, -1), (-(sx or 1), -2), (-(sx or 1), -3), (-2 * (sx or 1), -4), (-2 * (sx or 1), -5)]):
        px[(fx + ox, base + oy)] = (242, 220, 159) if k == 0 else TEAM[0] if k % 2 else TEAM[1]
    return outline_into(px, g['ft'])


def hair_piece(g):
    """Scout: bare head, thick dark hair with a few loose locks."""
    px = {}
    x0, x1, ft, sx, view = g['x0'], g['x1'], g['ft'], g['sx'], g['view']
    face_rows(g, px, hair_front=(view == 'front'))
    cx = (x0 + x1 + 1) / 2
    rx = (x1 - x0 + 1) / 2 + 0.3
    dome(px, cx, ft - 1, rx, 4.6, HAIRC)
    top = min(y for (_, y) in px)
    for ox in (-2, 0, 2):                                           # locks on top
        px[(int(cx + ox - (sx or 0)), top - 1)] = HAIRC[1]
    if view == 'side':
        bx = x0 if sx > 0 else x1
        for y in (ft - 1, ft, ft + 1): px[(bx - (1 if sx > 0 else -1) * 0, y)] = HAIRC[1]
    return outline_into(px, g['ft'])


SNAP = None
PIECES = {'lanceiro': helmet_piece, 'arqueiro': felt_piece, 'batedor': hair_piece}
_cache = {}


def piece(d, kind):
    key = (d, kind)
    if key not in _cache:
        g = geom(d)
        _cache[key] = (PIECES[kind](g), g)
    return _cache[key]


def apply_head(frame, d, kind, ref=None):
    """Erase the villager's hat and paste the fixed head piece at the hat's tracked position.
    ref: the original frame (before any recolouring), used to find the hat."""
    src = ref if ref is not None else frame
    anc = hat_anchor(src); box = hat_box(src)
    px, g = piece(d, kind)
    if anc is None:
        return frame
    if SNAP is not None and abs(anc[0] - SNAP[0]) <= 1.5 and abs(anc[1] - SNAP[1]) <= 1.5:
        anc = SNAP                                   # a tilted hat is not a moving head
    dx = int(round(anc[0] - g['anchor'][0])); dy = anc[1] - g['anchor'][1]
    out = frame.copy(); h, w = out.shape[:2]
    # erase the hat (its colours, band and outline) inside its box
    x0, y0, x1, y1 = box
    for y in range(max(0, y0 - 1), min(h, y1 + 2)):
        for x in range(max(0, x0 - 1), min(w, x1 + 2)):
            if src[y, x, 3] and (rgb(src, y, x) in HAT or rgb(src, y, x) in BAND or rgb(src, y, x) == OUTL) \
                    and y <= g['ft'] + dy:
                out[y, x] = 0
    # the villager's own dark hair below the piece (back/side views) becomes our brown hair
    DARKH = {(39, 40, 53), (75, 74, 74), (82, 82, 82), (58, 54, 54), (16, 20, 28), (71, 58, 62)}
    if g['view'] != 'front':
        for y in range(g['ft'] + dy, min(h, g['ft'] + dy + 5)):
            for x in range(max(0, g['x0'] + dx), min(w, g['x1'] + dx + 1)):
                if out[y, x, 3] and rgb(out, y, x) in DARKH:
                    out[y, x] = (*HAIRC[1 if (x + y) % 3 else 0], 255)
    for (x, y), c in px.items():
        X, Y = x + dx, y + dy
        if 0 <= X < w and 0 <= Y < h:
            if c == OUTL and out[Y, X, 3] and rgb(out, Y, X) != OUTL and (x, y) not in px:
                continue
            out[Y, X] = (*c, 255)
    return out
