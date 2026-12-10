"""Casa (2x2) - a family hut of the tribal-era humans: low dry-stone footing, log walls,
thick thatched gable roof, door with the tribe's mark (team colour), firewood stack."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from iso import *


def casa():
    I = Iso(2, 50)
    m = 0.32                                  # margin inside the 2x2 footprint
    x0, y0, x1, y1 = m, m + 0.15, 2 - m, 2 - m
    # stone footing
    I.box(x0 - 0.05, y0 - 0.05, x1 + 0.05, y1 + 0.05, 0, 4, stone_wall(True), stone_wall(False))
    # log walls
    lf, rf = I.box(x0, y0, x1, y1, 4, 21, logs_h(True), logs_h(False))
    # door (front-left wall): frame, leather curtain, the tribe's mark painted across it
    L = (x1 - x0) * 16 * 1.118                     # wall length in px
    def door(u, v, w, h):
        if u < 1 or u >= w - 1 or v >= h - 1: return WOOD[0]             # frame
        if v >= h - 3: return WOOD[1]                                    # dark lintel shadow
        if 1 <= u < w - 1 and v >= 1:                                    # hide curtain with the tribe's mark
            if int(v) in (4, 5): return TEAM[2] if u < w / 2 else TEAM[1]
            if int(v) == 6: return TEAM[3] if u < w / 2 else TEAM[2]
            return WOOD[4] if u < w / 2 else WOOD[3]
        return WOOD[1]
    I.wall_paint(x0, y0, x1, y1, 4, 21, 'left', L * 0.36, L * 0.36 + 9, 0, 14, door)
    # window (shaded wall) with warm light inside
    def win(u, v, w, h):
        if u < 1 or u >= w - 1 or v < 1 or v >= h - 1: return WOOD[1]
        return FIRE[2] if v > 1 else FIRE[3]
    I.wall_paint(x0, y0, x1, y1, 4, 21, 'right', L * 0.45, L * 0.45 + 5, 6, 11, win)
    # roof
    I.gable_roof_x(x0, y0, x1, y1, 21, 36, over=0.2,
                   front_fn=thatch(True), back_fn=thatch(False),
                   gable_fn=lambda x, y: WOOD[2] if x % 2 else WOOD[1])
    # smoke hole / ridge pole ends
    R0 = I.P(x0 - 0.2, (y0 + y1) / 2, 36); R1 = I.P(x1 + 0.2, (y0 + y1) / 2, 36)
    for P_ in (R0, R1):
        I.px(P_[0], P_[1] - 1, WOOD[3]); I.px(P_[0], P_[1] - 2, WOOD[2])
    # firewood stack against the shaded wall
    for k in range(3):
        for j in range(3 - (k > 1)):
            cx, cy = I.P(x1 + 0.22, y1 - 0.35 - j * 0.16, 2 + k * 3)
            I.px(cx, cy, WOOD[5]); I.px(cx + 1, cy, WOOD[4]); I.px(cx, cy + 1, WOOD[3]); I.px(cx + 1, cy + 1, WOOD[2])
    sx, sy = I.P(1.35, 1.2)
    I.finish((sx, sy, 30, 12, 0.4))
    return I


if __name__ == '__main__':
    out = sys.argv[1]
    im = casa().save(out)
    print(im.size)
