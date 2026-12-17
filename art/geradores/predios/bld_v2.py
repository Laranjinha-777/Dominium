"""Basic human buildings v2 - readable at a glance.
Each building gets (1) a silhouette of its own, (2) a hanging sign with a pixel icon of what
it is for, and (3) a short looping animation (8 frames) - so it can be told apart instantly:
  Centro da Vila : biggest hall, tall banner, fire pit + smoke from the vent
  Casa           : small home, chimney smoke
  Serraria       : big log pile with cut ends, sawhorse, AXE sign
  Mineracao      : timber-framed mine mouth dug into a rock, rails + ore cart, PICK sign, ore glints
  Moinho         : windmill whose sails turn, grain sacks, WHEAT sign
  Quartel        : war yard - dummy, spear rack, low palisade, two banners, SPEARS+SHIELD sign
Output: horizontal strip of 8 frames, each size*32 px wide."""
import sys, os, math
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from iso import *
from bld_all import post, log_end, stone_pile, barrel, sack, pelt_rack, spear_rack, palisade, BONEC

FR = 8
SMOKE = [(168, 181, 178), (129, 151, 150), (87, 114, 119)]
GOLD = [(122, 62, 6), (217, 148, 20), (255, 202, 40), (255, 248, 196)]
IRON = [(66, 80, 102), (143, 162, 186), (234, 240, 248)]


def blend(I, x, y, c, a):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < I.W and 0 <= y < I.H and a > 0:
        d = I.img[y, x].astype(float)
        if d[3] == 0:
            I.img[y, x] = (*c, int(a * 255))
        elif tuple(int(v) for v in d[:3]) in TEAM:
            # cor do time não se mistura: fora dos 4 tons exatos o jogo não a troca pela cor do jogador
            if a >= 0.5: I.img[y, x, :3] = c
        else:
            I.img[y, x, :3] = (np.array(c) * a + d[:3] * (1 - a)).astype(np.uint8)


def smoke(I, x, y, f, n=4, rise=18, drift=4, size=2.2):
    """Puffs rising from (x, y), looping over FR frames."""
    for k in range(n):
        ph = ((f / FR) + k / n) % 1.0
        cx = x + math.sin(ph * 5 + k) * 1.2 + ph * drift
        cy = y - ph * rise
        r = 0.8 + ph * size
        a = 0.85 * (1 - ph) ** 0.8
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                if dx * dx + dy * dy <= r * r:
                    c = SMOKE[0] if dx + dy < 0 else SMOKE[1]
                    blend(I, cx + dx, cy + dy, c, a)


def wave_banner(I, tx, ty, z_pole, f, h=8, w=6, side=1, emblem=True):
    post(I, tx, ty, 0, z_pole, w=1)
    x, y = I.P(tx, ty, z_pole)
    I.px(x, y - 1, WOOD[4]); I.px(x, y - 2, WOOD[3])
    for i in range(1, w + 1):
        dy = int(round(math.sin(2 * math.pi * f / FR - i * 0.9) * (i / w) * 1.6))
        for j in range(h):
            if j == h - 1 and i % 2 == 0: continue
            c = TEAM[2] if i < w * 0.6 else TEAM[1]
            if j == 0: c = TEAM[3]
            if emblem and 2 <= j <= 4 and 2 <= i <= 3: c = BONEC
            I.px(x + side * i, y + 1 + j + dy, c)


ICONS = {
    'axe': [".SSS...",
            "SSSSSW.",
            "SSSSSW.",
            ".SSS.W.",
            ".....W.",
            ".....W.",
            ".....W."],
    'pick': [".SSSSS.",
             "S..W..S",
             "...W...",
             "...W...",
             "...W...",
             "...W...",
             "...W..."],
    'wheat': ["G..G..G",
              "GG.G.GG",
              ".GGGGG.",
              "..GGG..",
              "..RRR..",
              ".W.W.W.",
              "W..W..W"],
    'war': ["S.....S",
            ".W...W.",
            "..TTT..",
            ".TTBTT.",
            "..TTT..",
            ".W...W.",
            "W.....W"],
}
ICOL = {'S': (234, 240, 248), 'W': (192, 148, 115), 'G': (255, 202, 40), 'R': TEAM[3], 'T': TEAM[2], 'B': BONEC}


def sign(I, tx, ty, icon, z=14, f=0):
    """Hanging wooden sign on a post with a pixel icon - says what the building is for."""
    post(I, tx, ty, 0, z + 2, w=1)
    x, y = I.P(tx, ty, z)
    swing = int(round(math.sin(2 * math.pi * f / FR) * 0.6))
    I.line((x, y - 1), (x + 6, y - 1), WOOD[3])
    bx, by = x + 1 + swing, y + 1
    for j in range(11):
        for i in range(11):
            edge = i in (0, 10) or j in (0, 10)
            c = WOOD[0] if edge else (WOOD[2] if (j // 3) % 2 else WOOD[1])
            I.px(bx + i, by + j, c)
    for j, row in enumerate(ICONS[icon]):
        for i, ch in enumerate(row):
            if ch != '.':
                I.px(bx + 2 + i, by + 2 + j, ICOL[ch])
    I.px(bx + 2, by - 1, STONE[3]); I.px(bx + 8, by - 1, STONE[3])     # little chains


def fire(I, tx, ty, f):
    x, y = I.P(tx, ty, 0)
    for dx, dy in [(-4, 0), (-3, -1), (-1, -2), (1, -2), (3, -1), (4, 0), (3, 1), (1, 2), (-1, 2), (-3, 1)]:
        I.px(x + dx, y + dy, STONE[4] if dy <= 0 else STONE[3])
    hgt = [5, 6, 4, 6, 5, 4, 6, 5][f % FR]
    for j in range(hgt):
        wdt = max(0, 2 - j // 2)
        for i in range(-wdt, wdt + 1):
            k = 4 if (j < 1 and i == 0) else (3 if j < 2 else (2 if j < 4 else 1))
            I.px(x + i + (1 if (j + f) % 3 == 0 and j > 2 else 0), y - 1 - j, FIRE[k])
    for i in (-2, 2): I.px(x + i, y, WOOD[2])


# --------------------------------------------------------------------------- buildings
def casa(f):
    from bld_casa import casa as casa_v1
    I = casa_v1()
    # stone chimney on the back slope + smoke
    cx, cy = I.P(1.45, 0.75, 30)
    for j in range(9):
        for i in range(-2, 2):
            c = STONE[4] if i < 0 else STONE[3]
            if j % 3 == 0: c = STONE[2]
            I.px(cx + i, cy - j, c)
    for i in range(-3, 3): I.px(cx + i, cy - 9, STONE[5] if i < 0 else STONE[4])
    I.outline()
    smoke(I, cx, cy - 11, f, n=4, rise=16, drift=4)
    return I


def centro(f):
    I = Iso(3, 74)
    x0, y0, x1, y1 = 0.45, 0.55, 2.55, 2.05
    I.box(x0 - 0.06, y0 - 0.06, x1 + 0.06, y1 + 0.06, 0, 5, stone_wall(True), stone_wall(False))
    I.box(x0, y0, x1, y1, 5, 25, logs_h(True), logs_h(False))
    L = (x1 - x0) * 16 * 1.118
    def door(u, v, w, h):
        if u < 1 or u >= w - 1 or v >= h - 1: return WOOD[0]
        if v >= h - 3: return WOOD[1]
        if int(v) in (5, 6): return TEAM[2] if u < w / 2 else TEAM[1]
        if int(v) == 7: return TEAM[3] if u < w / 2 else TEAM[2]
        return WOOD[4] if u < w / 2 else WOOD[3]
    I.wall_paint(x0, y0, x1, y1, 5, 25, 'left', L * 0.42, L * 0.42 + 11, 0, 16, door)
    def win(u, v, w, h):
        if u < 1 or u >= w - 1 or v < 1 or v >= h - 1: return WOOD[1]
        return FIRE[2] if (f + int(u)) % 5 else FIRE[3]
    for fpos in (0.15, 0.75):
        I.wall_paint(x0, y0, x1, y1, 5, 25, 'left', L * fpos, L * fpos + 5, 8, 13, win)
    I.wall_paint(x0, y0, x1, y1, 5, 25, 'right', 6, 11, 8, 13, win)
    I.gable_roof_x(x0, y0, x1, y1, 25, 44, over=0.22, front_fn=thatch(True), back_fn=thatch(False),
                   gable_fn=lambda x, y: WOOD[2] if x % 2 else WOOD[1])
    for xe in (x0 - 0.22, x1 + 0.22):
        p = I.P(xe, (y0 + y1) / 2, 44)
        for k in range(5):
            I.px(p[0] - k, p[1] - 1 - k, WOOD[4]); I.px(p[0] + k, p[1] - 1 - k, WOOD[3])
    vx, vy = I.P(1.5, (y0 + y1) / 2, 44)
    for i in range(-2, 3):
        I.px(vx + i, vy - 1, WOOD[2]); I.px(vx + i, vy - 2, WOOD[1])
    barrel(I, 2.75, 1.4); barrel(I, 2.8, 1.75)
    sack(I, 2.65, 2.25); sack(I, 2.85, 2.0)
    pelt_rack(I, 1.95, 2.55)
    I.outline()
    # the tribe's great banner on the ridge + one at the door, fire pit, smoke
    wave_banner(I, 0.32, 2.45, 36, f, h=10, w=8)
    rx, ry = I.P(1.5, (y0 + y1) / 2, 44)
    fire(I, 1.2, 2.62, f)
    smoke(I, vx, vy - 3, f, n=4, rise=20, drift=5, size=2.6)
    I.outline()
    return I


def serraria(f):
    I = Iso(2, 50)
    x0, y0, x1, y1 = 0.3, 0.25, 1.2, 1.15
    I.box(x0, y0, x0 + 0.08, y1, 0, 17, planks_v(True), planks_v(False))
    I.box(x0, y0, x1, y0 + 0.08, 0, 17, planks_v(True), planks_v(False))
    for (px_, py_) in [(x1, y0), (x1, y1), (x0, y1)]:
        post(I, px_, py_, 0, 17, lit=px_ < 1)
    I.gable_roof_x(x0, y0, x1, y1, 17, 26, over=0.16, front_fn=thatch(True), back_fn=thatch(False),
                   gable_fn=lambda x, y: WOOD[2] if x % 2 else WOOD[1])
    # BIG log pile in the yard: cut ends facing us - unmistakable lumber
    bx, by = I.P(1.35, 1.75, 0)
    rows = [(5, 0), (4, 1), (3, 2)]
    r = 3
    for k, (n, off) in enumerate(rows):
        for i in range(n):
            cx = bx - 15 + i * 7 + off * 3.5
            cy = by - 3 - k * 6
            for t in range(1, 9):                              # log bodies going back
                I.px(cx + t, cy - t * 0.5 - r, WOOD[3]); I.px(cx + t, cy - t * 0.5 - r + 1, WOOD[2])
            for dy in range(-r, r + 1):
                for dx in range(-r, r + 1):
                    d = dx * dx + dy * dy
                    if d <= r * r + 1:
                        c = WOOD[1] if d > (r - 0.5) ** 2 else (WOOD[5] if d > 2 else WOOD[4])
                        if d == 4 or d == 5: c = WOOD[4]       # growth ring
                        I.px(cx + dx, cy + dy, c)
    # chopping stump with an axe in it
    cx, cy = I.P(1.75, 0.75, 0)
    for j in range(4):
        for i in range(-3, 4): I.px(cx + i, cy - j, WOOD[3] if i < 1 else WOOD[2])
    for i in range(-3, 4): I.px(cx + i, cy - 4, WOOD[5] if i < 1 else WOOD[4])
    I.line((cx + 1, cy - 5), (cx + 3, cy - 10), WOOD[3]); I.px(cx + 3, cy - 11, STONE[4]); I.px(cx + 4, cy - 11, STONE[4]); I.px(cx + 4, cy - 10, STONE[3])
    I.outline()
    sign(I, 1.95, 1.25, 'axe', z=13, f=f)
    I.outline()
    return I


def mineracao(f):
    I = Iso(2, 50)
    # rock mound with a timber-framed mine mouth on its front-left face
    mx, my = I.P(0.95, 0.95, 0)
    seeds = [(mx + (hsh(k, 1) - 0.5) * 52, my - 8 + (hsh(k, 2) - 0.5) * 40, k) for k in range(26)]
    for y in range(I.H):
        for x in range(I.W):
            dx, dy = (x + 0.5 - mx) / 26, (y + 0.5 - (my - 8)) / 22
            if dx * dx + dy * dy <= 1 and y < my + 6:
                ds = sorted(((x - sx) ** 2 + (y - sy) ** 2, k) for sx, sy, k in seeds)
                (d1, k1), (d2, _) = ds[0], ds[1]
                if math.sqrt(d2) - math.sqrt(d1) < 1.1:
                    c = STONE[1]                                   # crack between boulders
                else:
                    sx, sy, _ = seeds[k1]
                    lit = (x - sx) * -0.6 + (y - sy) * -0.8 + (mx - x) * 0.15 + (my - 8 - y) * 0.2
                    c = STONE[5] if lit > 5 else (STONE[4] if lit > 0 else (STONE[3] if lit > -5 else STONE[2]))
                I.img[y, x] = (*c, 255)
    # mine mouth: dark opening with a timber frame
    ex, ey = mx - 6, my + 2
    for j in range(13):
        for i in range(-5, 6):
            if j > 10 and abs(i) > 3: continue
            I.px(ex + i, ey - j, WOOD[0] if abs(i) < 4 and j < 11 else STONE[1])
    for j in range(13):
        I.px(ex - 5, ey - j, WOOD[4]); I.px(ex - 6, ey - j, WOOD[3])
        I.px(ex + 5, ey - j, WOOD[3]); I.px(ex + 6, ey - j, WOOD[2])
    for i in range(-7, 8):
        I.px(ex + i, ey - 13, WOOD[4]); I.px(ex + i, ey - 14, WOOD[3])
    # rails coming out of the mine + ore cart
    for t in range(0, 22):
        x, y = ex - 2 + t * 0.95, ey + 1 + t * 0.48
        I.px(x, y, STONE[3]); I.px(x - 3, y + 1.5, STONE[3])
        if t % 3 == 0:
            I.line((x - 4, y + 2), (x + 1, y - 1), WOOD[2])
    cx, cy = ex + 13, ey + 7
    for j in range(5):
        for i in range(-6, 7):
            I.px(cx + i, cy - 3 - j, WOOD[4] if j < 1 else (WOOD[3] if i < 0 else WOOD[2]))
    for i in range(-5, 6):
        I.px(cx + i, cy - 9, STONE[4] if i % 3 else GOLD[2]); I.px(cx + i, cy - 10 - (i % 2), STONE[5] if i % 4 else GOLD[2])
    for wx in (-4, 4):
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if dx * dx + dy * dy <= 5:
                    I.px(cx + wx + dx, cy - 1 + dy, WOOD[1] if dx * dx + dy * dy > 2 else STONE[3])
    stone_pile(I, 1.7, 1.55, n=5, ore=[GOLD[0], GOLD[2]])
    stone_pile(I, 0.4, 1.7, n=4, ore=[IRON[0], IRON[1]])
    I.outline()
    sign(I, 1.85, 0.75, 'pick', z=13, f=f)
    # ore glints
    glints = [I.P(1.7, 1.55, 6), I.P(0.4, 1.7, 5), (cx - 2, cy - 10), I.P(1.55, 1.45, 4)]
    gx, gy = glints[f % len(glints)]
    if f % 2 == 0:
        for dx, dy, c in [(0, 0, GOLD[3]), (1, 0, GOLD[2]), (-1, 0, GOLD[2]), (0, 1, GOLD[2]), (0, -1, GOLD[2])]:
            I.px(gx + dx, gy - 2 + dy, c)
    I.outline()
    return I


def moinho(f):
    I = Iso(2, 78)
    I.box(0.7, 0.7, 1.3, 1.3, 0, 4, stone_wall(True), stone_wall(False))
    for (px_, py_) in [(0.75, 1.25), (1.25, 1.25), (1.25, 0.75)]:
        post(I, px_, py_, 4, 12, lit=px_ < 1)
    x0, y0, x1, y1 = 0.6, 0.62, 1.4, 1.38
    I.box(x0, y0, x1, y1, 12, 34, planks_v(True), planks_v(False))
    L = (x1 - x0) * 16 * 1.118
    I.wall_paint(x0, y0, x1, y1, 12, 34, 'left', L * 0.35, L * 0.35 + 6, 0, 9,
                 lambda u, v, w, h: WOOD[0] if (u < 1 or u >= w - 1 or v >= h - 1) else WOOD[2])
    I.gable_roof_x(x0, y0, x1, y1, 34, 44, over=0.15, front_fn=thatch(True), back_fn=thatch(False),
                   gable_fn=lambda x, y: WOOD[2] if x % 2 else WOOD[1])
    I.line(I.P(x1, 1.0, 12), I.P(1.85, 1.0, 0), WOOD[3])
    sack(I, 1.75, 1.65); sack(I, 1.55, 1.85); sack(I, 1.9, 1.45)
    I.outline()
    # big turning sails (cloth panels in a wooden lattice) - turn 90 deg over the loop
    hx, hy = I.P((x0 + x1) / 2, y1 + 0.12, 28)
    rot = f * (90 / FR)
    for k in range(4):
        a = math.radians(45 + rot + k * 90); ux, uy = math.cos(a), math.sin(a); px, py = -uy, ux
        for t in range(2, 27):
            I.px(hx + ux * t, hy + uy * t, WOOD[1])
            if t > 6:
                for s in range(1, 6):
                    c = (192, 148, 115) if s < 4 else (173, 119, 87)
                    if t % 5 == 0 or s == 5: c = WOOD[3]
                    I.px(hx + ux * t + px * s, hy + uy * t + py * s, c)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if dx * dx + dy * dy <= 5: I.px(hx + dx, hy + dy, WOOD[1] if dx * dx + dy * dy > 1 else WOOD[4])
    I.outline()
    sign(I, 0.3, 1.75, 'wheat', z=12, f=f)
    I.outline()
    return I


def quartel(f):
    I = Iso(3, 66)
    x0, y0, x1, y1 = 0.3, 0.3, 2.65, 1.15
    I.box(x0 - 0.05, y0 - 0.05, x1 + 0.05, y1 + 0.05, 0, 4, stone_wall(True), stone_wall(False))
    I.box(x0, y0, x1, y1, 4, 20, logs_h(True), logs_h(False))
    L = (x1 - x0) * 16 * 1.118
    I.wall_paint(x0, y0, x1, y1, 4, 20, 'left', L * 0.5, L * 0.5 + 9, 0, 12,
                 lambda u, v, w, h: WOOD[0] if (u < 1 or u >= w - 1 or v >= h - 1) else (WOOD[1] if v > 6 else WOOD[2]))
    # shields hung on the hall wall, painted with the tribe's colour
    def shield(u, v, w, h):
        d = ((u - w / 2) / (w / 2)) ** 2 + ((v - h / 2) / (h / 2)) ** 2
        if d > 1: return None
        if d > 0.55: return WOOD[1]
        if d < 0.12: return BONEC                       # boss
        return TEAM[2] if u < w / 2 else TEAM[1]
    for fx_ in (0.12, 0.28, 0.74, 0.9):
        I.wall_paint(x0, y0, x1, y1, 4, 20, 'left', L * fx_, L * fx_ + 7, 6, 13, shield)
    I.gable_roof_x(x0, y0, x1, y1, 20, 33, over=0.2, front_fn=thatch(True), back_fn=thatch(False),
                   gable_fn=lambda x, y: WOOD[2] if x % 2 else WOOD[1])
    I.outline()
    # training yard in front: spear rack, dummy that sways, barrel
    spear_rack(I, 0.5, 1.7)
    sway = int(round(math.sin(2 * math.pi * f / FR) * 1.2))
    post(I, 1.55, 2.0, 0, 14, w=1)
    dx_, dy_ = I.P(1.55, 2.0, 14)
    for j in range(9):
        for i in range(-2, 3):
            if j < 3 and abs(i) == 2: continue
            c = THATCH[4] if i < 0 else THATCH[3]
            if j == 4: c = WOOD[2]
            I.px(dx_ + i + (sway if j < 4 else 0), dy_ + j - 4, c)
    for i in range(-5, 6): I.px(dx_ + i + sway, dy_ + 1, WOOD[3])
    barrel(I, 2.5, 1.55)
    # low palisade on the far right side only, keeps the yard visible
    palisade(I, [(2.85, 1.35), (2.85, 2.85)], z=10, lit=False)
    I.outline()
    wave_banner(I, 1.1, 2.75, 26, f, h=10, w=7, side=-1)
    wave_banner(I, 1.9, 2.75, 26, (f + 3) % FR, h=10, w=7)
    sign(I, 2.35, 2.6, 'war', z=13, f=f)
    I.outline()
    return I


ALL = {'centro': (centro, 3), 'casa': (casa, 2), 'serraria': (serraria, 2),
       'mineracao': (mineracao, 2), 'moinho': (moinho, 2), 'quartel': (quartel, 3)}


def strip(fn, n):
    frames = [fn(f) for f in range(FR)]
    tops = [np.where(fr.img[..., 3] > 0)[0].min() for fr in frames]
    top = max(0, min(tops) - 1)
    H = frames[0].H - top
    W = n * 32
    out = Image.new('RGBA', (W * FR, H))
    for k, fr in enumerate(frames):
        out.paste(Image.fromarray(fr.img[top:]), (k * W, 0))
    return out


if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    only = sys.argv[2:] or list(ALL)
    for k in only:
        fn, n = ALL[k]
        im = strip(fn, n)
        im.save(f'{out}/bld_humanos_{k}.png')
        print(k, im.size)
