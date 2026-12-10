"""Human death v6 - articulated crumple (classic sprite-shooter style motion: the body folds
down in place in stages instead of pivoting like a plank).
The idle sprite is split into three rigid parts that move separately:
   torso (head, arms, chest)  |  thighs  |  shins (boots)
 1  the blow: torso snaps back, he lets go of his weapon (it drops beside him)
 2  knees give way: the shins fold back onto the ground (legs only)
 3  he sinks back onto his heels: the thighs fold down (legs only)
 4  the torso - intact, never squashed - tips over backwards around the hips until it lies
    flat on the ground; the head hits last
 5  dust on impact, then a dark pool spreads under him
Works for every direction (the torso always falls to the side opposite where he faces;
sw/w/nw are mirrored by the game)."""
import math
import numpy as np
from PIL import Image
from human_death2 import shift, over, place, shadow, F, GROUND
from human_death5 import rotsprite, close_outline, pool, put, OUTL, LOW, DUST

FACE_X = {'e': 1, 'se': 1, 'ne': 1, 's': 1, 'n': 1}     # torso falls to the left (back) in all built views


def rows_of(img):
    ys = np.where(img[..., 3] > 0)[0]
    return ys.min(), ys.max()


def split(base):
    top, foot = rows_of(base)
    H = foot - top
    hip = foot - int(round(H * 0.40))
    knee = foot - int(round(H * 0.22))
    torso = base.copy(); torso[hip:] = 0
    thigh = base.copy(); thigh[:hip] = 0; thigh[knee:] = 0
    shin = base.copy(); shin[:knee] = 0
    return torso, thigh, shin, dict(top=top, foot=foot, hip=hip, knee=knee)


def fold(seg, y0, y1, k, keep=2, slide=0):
    """Compress the rows y0..y1 of a leg segment down onto its bottom row: k=0 unchanged,
    k=1 squeezed into `keep` rows (a folded leg seen from above); can slide sideways."""
    h = y1 - y0 + 1
    nh = max(keep, int(round(h - (h - keep) * k)))
    out = np.zeros_like(seg)
    for i in range(nh):
        src = y0 + min(h - 1, int(i * h / nh))
        out[y1 - nh + 1 + i] = shift(seg[src:src + 1], slide)[0]
    return out, h - nh                     # new segment, how much the joint above drops


def lean(torso, k, hip):
    """Torso sway (shear above the hips, no squash)."""
    if k == 0: return torso
    top = rows_of(torso)[0]
    out = np.zeros_like(torso)
    for y in range(top, hip):
        t = (hip - y) / max(hip - top, 1)
        out[y] = shift(torso[y:y + 1], int(round(k * t ** 1.2)))[0]
    return out


AXE_GROUND = [            # the warrior's flint axe lying on the ground
    ".oooo..oooo.",
    "oWWWWooSSSSo",
    "oWWWWLLSSSSo",
    ".oooo.oSSSo.",
    "......ooooo.",
]


def axe_prop(x, y):
    C = {'W': (126, 74, 48), 'L': (173, 119, 87), 'S': (87, 114, 119), 'o': OUTL}
    out = np.zeros((F, F, 4), np.uint8)
    for j, row in enumerate(AXE_GROUND):
        for i, ch in enumerate(row):
            if ch != '.' and 0 <= x + i < F and 0 <= y + j <= LOW:
                c = C[ch]
                if ch == 'S' and j == 1: c = (129, 151, 150)
                out[y + j, x + i] = (*c, 255)
    return out


def ease_in(t):
    return t * t * (1.6 - 0.6 * t)


def death(pose, weapon=False):
    base = place(pose)
    torso0, thigh0, shin0, J = split(base)
    xs = np.where(base[..., 3] > 0)[1]
    cx0 = (xs.min() + xs.max()) / 2
    frames = []
    axe_at = (int(round(cx0 + 3)), GROUND - 4)

    def compose(k_shin, k_thigh, lean_k, tilt, dx=0, prop=False, blood=None, dust=None):
        # legs: shins fold first, then thighs; each fold lowers everything above it
        shin, d1 = fold(shin0, J['knee'], J['foot'], k_shin, keep=2, slide=int(round(-2 * k_shin)))
        thigh, d2 = fold(shift(thigh0, 0, d1), J['hip'] + d1, J['knee'] - 1 + d1, k_thigh, keep=2,
                         slide=int(round(-1 * k_thigh)))
        torso = shift(lean(torso0, lean_k, J['hip']), 0, d1 + d2)
        hip_y = J['hip'] + d1 + d2
        if tilt:
            hx = cx0 - 1
            torso = rotsprite(torso, tilt, (hx, hip_y + 0.5))
        body = over(over(shin, thigh), torso)
        body = shift(body, dx)
        ys_, xs_ = np.where(body[..., 3] > 0)
        if ys_.max() > GROUND:
            body = shift(body, 0, GROUND - ys_.max()); ys_, xs_ = np.where(body[..., 3] > 0)
        f = shadow((xs_.min() + xs_.max()) / 2 + 1, (xs_.max() - xs_.min()) / 2 + 2, 3.0, 0.6)
        if blood is not None: f = over(f, blood)
        if prop: f = over(f, axe_prop(*axe_at))
        f = over(f, body)
        if dust: dust(f, xs_)
        frames.append(f)
        return body

    W = weapon
    # 1) the blow - torso snaps back (left), the weapon falls from his hand
    compose(0, 0, -2, 0, prop=False)
    compose(0, 0, -3, 0, dx=-1, prop=W)
    compose(0.15, 0, -2, 0, dx=-1, prop=W)
    # 2) knees give way (legs only)
    for k in (0.35, 0.6, 0.85, 1.0):
        compose(k, 0, -1, 0, dx=-1, prop=W)
    compose(1.0, 0, 0, 0, dx=-1, prop=W)                    # a beat on his knees
    # 3) sinks back onto his heels (legs only)
    for k in (0.4, 0.8, 1.0):
        compose(1.0, k, -1, 0, dx=-1, prop=W)
    # 4) the torso tips over backwards around the hips, accelerating
    for t in (0.07, 0.18, 0.33, 0.52, 0.72, 0.9, 1.0):
        compose(1.0, 1.0, 0, 90 * ease_in(t), dx=-1, prop=W)
    # 5) impact dust (head end), then stillness and the blood pool
    def dust_a(f, xs_):
        hx = xs_.min() + 2
        for i, (ox, oy) in enumerate([(-2, 0), (0, -1), (3, 0), (5, -1), (1, 1)]):
            put(f, hx + ox, GROUND + oy, DUST[i % 2], 200)
    def dust_b(f, xs_):
        hx = xs_.min() + 2
        for i, (ox, oy) in enumerate([(-4, -1), (7, -1), (-1, -2), (4, -2)]):
            put(f, hx + ox, GROUND + oy, DUST[i % 2], 110)
    body = compose(1.0, 1.0, 0, 90, dx=-1, prop=W, dust=dust_a)
    compose(1.0, 1.0, 0, 90, dx=-1, prop=W, dust=dust_b)
    bys, bxs = np.where(body[..., 3] > 0)
    pcx = bxs.min() + (bxs.max() - bxs.min()) * 0.35          # under the chest / head side
    for r in (2.0, 3.0, 4.0, 5.0, 6.0, 6.8, 7.4, 7.8, 8.0):
        compose(1.0, 1.0, 0, 90, dx=-1, prop=W, blood=pool(pcx, min(GROUND - 0.5, LOW + 0.4 - r * 0.42), r))
    return frames
