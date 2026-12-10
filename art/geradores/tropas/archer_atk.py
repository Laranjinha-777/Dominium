"""Arqueiro shooting: the villager's own bow arm (its pixels, RotSprite-rotated about the shoulder)
comes up and points where the FACE looks; bow at the hand, string drawn to the chest, release."""
import math
import numpy as np
import troops as T
import roman as R
import heads2 as H
import roman_hold2 as RH
import death as DT
import archer as AR
from rig import put
from warrior import rgb, TEAM

OUTL = (32, 32, 32)


def arm_mask(b, d):
    """Pixels of the bow arm below the shoulder pad (skin + sleeve), as found in the idle."""
    sx, view = H.VIEW[d]
    ft = AR.face_top(d)
    if view == 'side':
        g = RH.hand_cols(b, 0)
    else:
        g = R.hand_above_hem(b, -1)
    hx, hy = g
    top = ft + 11                                                  # below the shoulder pad
    m = np.zeros(b.shape[:2], bool)
    for y in range(top, hy + 1):
        for x in range(hx - 4, hx + 4):
            if b[y, x, 3] and rgb(b, y, x) in RH.ARMSKIN | {(150, 73, 76), (189, 104, 96), (207, 123, 105), (166, 78, 81)}:
                m[y, x] = True
    # keep the connected blob that holds the hand
    from collections import deque
    keep = np.zeros_like(m); q = deque([(hy, x) for x in range(hx - 3, hx + 4) if m[hy, x]])
    for p in q: keep[p] = True
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            Y, X = y + dy, x + dx
            if m[Y, X] and not keep[Y, X]: keep[Y, X] = True; q.append((Y, X))
    return keep, (hx, hy), top


def lift_arm(d, ang, b=None, shift=(0, 0)):
    """Body with the bow arm rotated by ang (degrees, clockwise on screen) about the shoulder.
    Returns (frame, hand_xy_after, arm_pixels)."""
    if b is None: b = AR.dress_archer(d)
    m, (hx, hy), top = arm_mask(b, d)
    ys, xs = np.where(m)
    piece = {(int(x), int(y)): rgb(b, y, x) for y, x in zip(ys, xs)}
    toprow = [x for (x, y) in piece if y == top] or list(xs)
    pivot = ((min(toprow) + max(toprow) + 1) / 2, top)
    f = b.copy()
    h, w = f.shape[:2]
    f[m] = 0
    # what the arm covered: inside the silhouette -> continue the torso row; outside -> outline edge
    for y, x in zip(ys, xs):
        row = [X for X in range(w) if f[y, X, 3] and not m[y, X]]
        if row and min(row) < x < max(row):
            cands = [X for X in row if rgb(f, y, X) != OUTL]
            if cands:
                X = min(cands, key=lambda X: abs(X - x)); f[y, x] = f[y, X]
    DT.outline_cut(f, m)
    DT.clean_outline(f)
    rot = DT.rotsprite(piece, ang, pivot) if ang else dict(piece)
    rot = {(x + shift[0], y + shift[1]): c for (x, y), c in rot.items()}
    for (x, y), c in rot.items(): f[y, x] = (*c, 255)
    for (x, y) in rot:
        for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            X, Y = x + ex, y + ey
            if (X, Y) not in rot and 0 <= X < w and 0 <= Y < h:
                if not f[Y, X, 3] or rgb(f, Y, X) not in RH.ARMSKIN: f[Y, X] = (*OUTL, 255)
    th = math.radians(ang); co, si = math.cos(th), math.sin(th)
    px_, py_ = hx + 0.5 - pivot[0], hy + 0.5 - pivot[1]
    hand = (px_ * co - py_ * si + pivot[0] + shift[0], px_ * si + py_ * co + pivot[1] + shift[1])
    return f, hand, rot


ARROW_HEAD = (196, 200, 210)
FEATH = AR.FEATHER


def shot_bow(f, grip, u, bend, nock, behind=False, arrow=True):
    """Vertical bow at grip bulging along u (screen aim), string to nock (or straight if None),
    arrow from the nock along u past the bow."""
    gx, gy = grip
    half = 6.0
    ux, uy = u
    out = 1 if ux >= 0 else -1
    bul = bend * abs(ux) + 0.6                                     # seen face-on (s/n) the arc is flat
    wood_pts = []
    for k in range(13):
        t = (k - half) / half
        x = gx + out * bul * (1 - t * t) - out * 0.6 * (abs(t) > 0.85)
        y = gy + t * half + uy * bul * (1 - t * t) * 0.5
        wood_pts.append((x, y))
    wood = {}
    for i, p in enumerate(T.raster(wood_pts)):
        wood[p] = AR.WOOD[2] if i % 4 == 1 else AR.WOOD[1]
    top = (wood_pts[1][0] - out, wood_pts[1][1]); bot = (wood_pts[-2][0] - out, wood_pts[-2][1])
    if nock is None:
        strng = T.raster([top, bot])
    else:
        strng = T.raster([top, nock]) + T.raster([nock, bot])
    arr = {}
    if arrow and nock is not None:
        L = math.hypot(gx - nock[0], gy - nock[1]) + 3.5
        n = math.hypot(ux, uy); vx, vy = ux / n, uy / n
        a = (nock[0], nock[1]); b = (nock[0] + vx * L, nock[1] + vy * L)
        pts = T.raster([a, b])
        for i, p in enumerate(pts):
            arr[p] = ARROW_HEAD if i >= len(pts) - 2 else (TEAM[0] if i == 0 else FEATH[1] if i == 1 else T.W_MID)
    tmp = f.copy()
    px = {}
    for p in strng: px[p] = AR.STRING
    px.update(arr); px.update(wood)
    for (x, y), c in px.items(): tmp[y, x] = (*c, 255)
    h, w = f.shape[:2]
    for (x, y) in list(wood) + list(arr):                           # outlined like the spear shaft
        for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            X, Y = x + ex, y + ey
            if (X, Y) not in px and 0 <= X < w and 0 <= Y < h and (not f[Y, X, 3] or not behind):
                if not f[Y, X, 3] or rgb(f, Y, X) not in RH.ARMSKIN: tmp[Y, X] = (*OUTL, 255)
    m = np.any(tmp != f, axis=-1)
    if behind: m &= f[..., 3] == 0
    f[m] = tmp[m]
    return f


LOOK = {'s': (0, 1), 'se': (-1, 0.5), 'e': (1, 0), 'ne': (-1, -0.5), 'n': (0, -1)}
ARM = {'e': (-88, (3, -1)), 'se': (62, (0, 0)), 'ne': (112, (0, 0)), 's': (0, (-1, -4)), 'n': (0, (-1, -4))}
AIM_SIDE = {'s': (-0.75, 0.66), 'n': (-0.75, -0.66)}


def pose(d, lift=1.0, draw=1.0, arrow=True, release=False):
    """lift 0..1 arm up; draw 0..1 string pulled; release: string straight, arrow gone."""
    sx, view = H.VIEW[d]
    ang, (sx_, sy_) = ARM[d]
    f, hand, rot = lift_arm(d, ang * lift, shift=(round(sx_ * lift), round(sy_ * lift)))
    AR.quiver(f, f.copy(), d)
    ux, uy = LOOK[d]
    n = math.hypot(ux, uy); u = (ux / n, uy / n)
    if d in AIM_SIDE: u = AIM_SIDE[d]                              # s / n: upright bow on the bow-arm side
    grip = (math.floor(hand[0]) + (1 if u[0] > 0.3 else -1 if u[0] < -0.3 else 0), math.floor(hand[1]) - 1)
    if lift < 0.99:
        AR.bow(f, f.copy(), int(grip[0]), int(grip[1]), 1 if u[0] > 0 else -1, height=12,
               angle=math.radians(-60 * (1 - lift)) * (1 if u[0] >= 0 else -1), outline=True)
        return f
    pull = 1.5 + 4.5 * draw
    nock = None if release else (grip[0] - u[0] * pull + 0.5, grip[1] - u[1] * pull * (0.6 if view != 'side' else 1) + 0.5)
    shot_bow(f, (grip[0] + 0.5, grip[1] + 0.5), u, 2.2 + 1.2 * draw, nock, behind=(view == 'back'),
             arrow=arrow and not release)
    if nock is not None and view != 'back':                         # the drawing fist at the nock
        T.fist(f, nock[0] - 0.5, nock[1] - 1.0)
    return f


def toward(f, d, hand, draw, arrow, release):
    """Shooting at the viewer (s): bow canted across the chest (top to the bow side), arc bulging at
    us, string drawn up to the chin, arrow pointing down at the viewer.  Away (n): the same bow seen
    from behind, only what sticks out of the body shows."""
    sx, view = H.VIEW[d]
    front = view == 'front'
    gx, gy = math.floor(hand[0]) + 0.5, math.floor(hand[1]) + 0.5
    half = 8.5
    if front: gx, gy = 35.5, 35.5
    tilt = math.radians(-90 if front else 38)                      # top leans to the bow side (screen left)
    ca, sa = math.cos(tilt), math.sin(tilt)
    rot = lambda dx, dy: (gx + dx * ca - dy * sa, gy + dx * sa + dy * ca)
    bend = (2.0 + 1.5 * draw) if front else (1.4 + 1.2 * draw)
    pts = [rot(-bend * (1 - t * t) + 0.6 * (abs(t) > 0.85), t * half) for t in [(k - 6) / 6 for k in range(13)]]
    wood = {}
    for i, p in enumerate(T.raster(pts)):
        wood[p] = AR.WOOD[2] if i % 4 == 1 else AR.WOOD[1]
    tip0 = rot(1.0, -half + 1); tip1 = rot(1.0, half - 1)
    nock = None if release else rot(1.0 + 4.0 * draw, -0.5 * draw)
    strng = T.raster([tip0, tip1]) if nock is None else T.raster([tip0, nock]) + T.raster([nock, tip1])
    arr = {}
    if arrow and nock is not None:
        end = rot(-bend - 1.5, 1.0)                                # past the grip, toward us (down-left)
        ap = T.raster([nock, end])
        for i, p in enumerate(ap):
            arr[p] = ARROW_HEAD if i >= len(ap) - 2 else (TEAM[0] if i == 0 else T.W_MID)
    px = {}
    for p in strng: px[p] = AR.STRING
    px.update(arr); px.update(wood)
    tmp = f.copy(); h, w = f.shape[:2]
    for (x, y), c in px.items(): tmp[y, x] = (*c, 255)
    for (x, y) in list(wood) + list(arr):
        for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            X, Y = x + ex, y + ey
            if (X, Y) not in px and 0 <= X < w and 0 <= Y < h:
                if not f[Y, X, 3] or (front and rgb(f, Y, X) not in RH.ARMSKIN): tmp[Y, X] = (*OUTL, 255)
    m = np.any(tmp != f, axis=-1)
    if not front: m &= f[..., 3] == 0
    f[m] = tmp[m]
    if front and nock is not None:
        T.fist(f, nock[0] - 0.5, nock[1] - 1.0)
    return f


def attack(d):
    """8 frames: rest, raise, nock, half draw, full draw, hold, release (arrow gone, string snaps), lower."""
    return [AR.idle(d),
            pose(d, lift=0.5),
            pose(d, lift=1, draw=0.0),
            pose(d, lift=1, draw=0.5),
            pose(d, lift=1, draw=1.0),
            pose(d, lift=1, draw=1.0),
            pose(d, lift=1, draw=0.0, release=True),
            pose(d, lift=0.5)]
