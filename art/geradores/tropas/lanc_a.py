"""Lanceiro 'Hoplita' (look A), facing SE, hand-placed head/torso + rigged limbs, shield and spear."""
import math
import numpy as np
from rig import Fig, put
import lanc_se2 as B
import concepts as C

W, H = 54, 54
GROUND = 49
CX = 22


def figure(bob=0, feet=((0, 0, 0), (0, 0, 0)), shield_dy=0, thrust=None, lean=0):
    f = Fig(W, H)
    hip_y = GROUND - 6 + bob
    ty = hip_y - 8; tx = CX - 6 + lean
    (dxa, dya, la), (dxb, dyb, lb) = feet
    B.leg(f, (CX - 2.0 + lean * 0.5, hip_y), (CX - 2.5 + dxa, GROUND - 1 + dya - la), la, far=True)
    B.leg(f, (CX + 1.8 + lean * 0.5, hip_y), (CX + 1.8 + dxb, GROUND - 1 + dyb - lb), lb)
    C.stamp(f, C.TORSO_A, tx, ty)
    hy = ty - 10
    C.stamp(f, C.HEAD_A, tx, hy)
    C.stamp(f, C.CREST_A, tx + 4, hy - 4)
    if thrust is None:
        # shield arm: forearm across the front, shield on it
        B.arm(f, (tx + 1.5, ty + 2.0), (tx + 0.4, ty + 4.8 + shield_dy * 0.5), (tx + 0.8, ty + 7.0 + shield_dy))
        C.shield_round(f, tx - 0.5, ty + 5.5 + shield_dy)
        g = (tx + 12.8, ty + 6.5)
        B.spear(f, g, (0.1, -1), GROUND - g[1] - 1.5, 25 - (GROUND - g[1] - 1.5))
        B.arm(f, (tx + 10.5, ty + 2.0), (tx + 12.2, ty + 4.6), (g[0] - 0.5, g[1]))
        B.fist(f, g[0] - 1, g[1] - 1)
    else:
        hand, v = thrust
        # shield raised in front (left), spear over it in the right hand
        B.arm(f, (tx + 1.5, ty + 2.0), (tx + 1.2, ty + 4.5), (tx + 2.5, ty + 5.5))
        C.shield_round(f, tx + 1.5, ty + 5.0)
        B.arm(f, (tx + 10.5, ty + 2.0), ((tx + 10.5 + hand[0]) / 2 + 0.5, (ty + 2.0 + hand[1]) / 2 - 1.0), hand)
        B.spear(f, hand, v, 3, 17)
        B.fist(f, hand[0] - 1, hand[1] - 1)
    return f.render()


def idle():
    return [figure(bob=b, shield_dy=b) for b in (0, 0, 1, 1)]


def walk():
    out = []
    for k in range(6):
        ph = k / 6 * 2 * math.pi
        s = math.sin(ph)
        la = max(0.0, math.cos(ph)) * 1.5; lb = max(0.0, -math.cos(ph)) * 1.5
        feet = ((-s * 2.2, -s * 1.1, la), (s * 2.2, s * 1.1, lb))
        bob = -1 if k in (1, 4) else 0
        out.append(figure(bob=bob, feet=feet, shield_dy=0))
    return out


def attack():
    """Overhand thrust over the shield (hoplite style): draw back above the shoulder, stab forward."""
    v = (1.0, 0.35)
    seq = [(0, 0), (-1.5, 0), (-3, 0), (3, 1), (5, 1), (3, 1), (1, 0), (0, 0)]
    out = []
    for off, lean in seq:
        hand = (CX + 6.5 + off, GROUND - 14.0 + off * 0.35)
        out.append(figure(thrust=(hand, v), lean=lean, feet=((-1.5, -0.5, 0), (1.5, 0.8, 0))))
    return out
