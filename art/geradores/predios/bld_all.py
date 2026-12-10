"""Basic buildings of the human tribal age (Dominium), drawn with the iso renderer.
Lore direction: humans are not strong but organised, adaptive tool-makers - even in the tribal
age their buildings are built with method: dry-stone footings, squared log walls, tied thatch,
and the tribe's mark (team colour) on banners and hides."""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from iso import *
from bld_casa import casa


# ----------------------------------------------------------------------------- props
def post(I, tx, ty, z0, z1, lit=True, point=False, w=2):
    """Vertical log/pole, w px wide, optionally sharpened."""
    x, y = I.P(tx, ty, z0)
    top = I.P(tx, ty, z1)[1]
    for yy in range(int(round(top)), int(round(y)) + 1):
        for k in range(w):
            c = WOOD[4] if k == 0 and lit else (WOOD[3] if k == 0 else WOOD[2])
            if (yy * 3 + k) % 7 == 0: c = WOOD[2]
            I.px(x - w // 2 + k, yy, c)
    if point:
        I.px(x - w // 2, top - 1, WOOD[3]); I.px(x - w // 2 + (w > 1), top - 2, WOOD[4] if lit else WOOD[3])


def banner(I, tx, ty, z_pole, h=8, w=6, side=1):
    """Pole with the tribe's banner (team colour) and a little fringe."""
    post(I, tx, ty, 0, z_pole, w=1)
    x, y = I.P(tx, ty, z_pole)
    I.px(x, y - 1, WOOD[4]); I.px(x, y - 2, WOOD[3])          # pole tip
    for j in range(h):
        for i in range(1, w + 1):
            if j == h - 1 and i % 2 == 0: continue                # fringe
            c = TEAM[2] if i < w * 0.6 else TEAM[1]
            if j == 0: c = TEAM[3]
            if 2 <= j <= 3 and 2 <= i <= 3: c = BONEC                 # bone-white tribe sign
            I.px(x + side * i, y + 1 + j + (i // 3) * (1 if side > 0 else 0), c)


BONEC = (242, 220, 159)


def log_end(I, x, y, r=2):
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            d = dx * dx + dy * dy
            if d <= r * r + 0.5:
                c = WOOD[5] if d <= (r - 1) ** 2 else WOOD[3]
                if d == 0: c = WOOD[4]
                I.px(x + dx, y + dy, c)


def log_pile(I, tx, ty, z=0, rows=(4, 3, 2), r=2):
    """Stacked logs seen from their cut ends (pointing at the viewer's left)."""
    x, y = I.P(tx, ty, z)
    for k, n in enumerate(rows):
        for i in range(n):
            cx = x + i * (2 * r + 1) + k * (r + 0.5) - (rows[0] * (2 * r + 1)) / 2
            cy = y - k * (2 * r) - r
            # log body going back (up-right)
            for t in range(1, 7):
                I.px(cx + t, cy - t * 0.5 - r, WOOD[3]); I.px(cx + t, cy - t * 0.5 - r + 1, WOOD[2])
            log_end(I, int(cx), int(cy), r)


def stone_pile(I, tx, ty, n=6, seed=1, ore=None):
    x, y = I.P(tx, ty, 0)
    pts = [(0, 0), (-4, -1), (4, -1), (-2, -4), (2, -4), (0, -7), (-6, 1), (6, 1)][:n]
    for k, (ox, oy) in enumerate(pts):
        r = 2.4 if k < 3 else 2.0
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                if (dx / r) ** 2 + (dy / (r * 0.85)) ** 2 <= 1:
                    lit = dx + dy < 0
                    c = STONE[4] if lit else STONE[3]
                    if dx + dy < -2: c = STONE[5]
                    if dy >= 2: c = STONE[2]
                    I.px(x + ox + dx, y + oy + dy, c)
        if ore and k % 2 == 0:
            I.px(x + ox, y + oy - 1, ore[1]); I.px(x + ox - 1, y + oy, ore[0])


def barrel(I, tx, ty, z=0):
    x, y = I.P(tx, ty, z)
    for j in range(7):
        for i in range(-2, 3):
            c = WOOD[4] if i < 0 else WOOD[3]
            if j in (1, 5): c = STONE[2]                        # iron hoops
            if i == 2: c = WOOD[2]
            I.px(x + i, y - j, c)
    for i in range(-2, 3): I.px(x + i, y - 7, WOOD[5] if i < 1 else WOOD[4])


def sack(I, tx, ty):
    x, y = I.P(tx, ty, 0)
    rows = [(-1, 1), (-2, 2), (-2, 2), (-3, 3), (-3, 3), (-2, 2)]
    for j, (a, b) in enumerate(rows):
        for i in range(a, b + 1):
            c = (192, 148, 115) if i < 0 else (173, 119, 87)
            if j == 0: c = WOOD[3]
            I.px(x + i, y - 5 + j, c)


def fire_pit(I, tx, ty):
    x, y = I.P(tx, ty, 0)
    ring = [(-4, 0), (-3, -1), (-1, -2), (1, -2), (3, -1), (4, 0), (3, 1), (1, 2), (-1, 2), (-3, 1)]
    for dx, dy in ring:
        I.px(x + dx, y + dy, STONE[4] if dy <= 0 else STONE[3])
    flame = [(0, -1, 0), (-1, -1, 1), (1, -1, 1), (0, -2, 2), (-1, -2, 1), (0, -3, 3), (1, -3, 2), (0, -4, 4), (0, -5, 3)]
    for dx, dy, k in flame:
        I.px(x + dx, y + dy, FIRE[k])
    I.px(x - 2, y, WOOD[2]); I.px(x + 2, y, WOOD[2])


def pelt_rack(I, tx, ty):
    """Wolf pelt stretched on a wooden frame to dry - the same pelts the tribal warriors wear."""
    post(I, tx, ty, 0, 12, w=1); post(I, tx + 0.45, ty, 0, 12, w=1)
    a, b = I.P(tx, ty, 11), I.P(tx + 0.45, ty, 11)
    I.line(a, b, WOOD[3])
    for j in range(8):
        for t in range(1, 7):
            x = a[0] + (b[0] - a[0]) * t / 7; y = a[1] + (b[1] - a[1]) * t / 7 + 1 + j
            c = FUR[3] if j < 2 else (FUR[2] if (t + j) % 3 else FUR[1])
            if j == 7 and t % 2: continue
            I.px(x, y, c)


def dummy(I, tx, ty):
    """Straw training dummy on a stake."""
    post(I, tx, ty, 0, 14, w=1)
    x, y = I.P(tx, ty, 14)
    for j in range(9):
        for i in range(-2, 3):
            if j < 3 and abs(i) == 2: continue
            c = THATCH[4] if i < 0 else THATCH[3]
            if j == 4: c = WOOD[2]                                # rope
            I.px(x + i, y + j - 4, c)
    for i in range(-5, 6):
        I.px(x + i, y + 5 - 4, WOOD[3])                           # arms


def spear_rack(I, tx, ty):
    a, b = I.P(tx, ty, 6), I.P(tx + 0.6, ty, 6)
    post(I, tx, ty, 0, 7, w=1); post(I, tx + 0.6, ty, 0, 7, w=1)
    I.line(a, b, WOOD[3])
    for k in range(4):
        t = (k + 0.5) / 4
        x = a[0] + (b[0] - a[0]) * t; y = a[1] + (b[1] - a[1]) * t
        for j in range(-10, 4):
            I.px(x - j * 0.15, y + j, WOOD[4] if j > -8 else STONE[4])
        I.px(x + 10 * 0.15, y - 11, STONE[5])


def palisade(I, pts, z=14, lit=True):
    """Row of sharpened logs from one footprint point to another."""
    (ax, ay), (bx, by) = pts
    L = max(abs(bx - ax), abs(by - ay))
    n = int(L / 0.14) + 1
    for k in range(n):
        t = k / max(n - 1, 1)
        post(I, ax + (bx - ax) * t, ay + (by - ay) * t, 0, z - (k % 2), lit=lit, point=True, w=2)


def sail_quad(I, cx, cy, ang, length, width, cloth):
    """One windmill sail: a spar with a cloth panel, rotated by ang (deg, screen plane)."""
    a = math.radians(ang); ux, uy = math.cos(a), math.sin(a); px, py = -uy, ux
    for t in range(2, length):
        I.px(cx + ux * t, cy + uy * t, WOOD[2])
        if t > 4:
            for s in range(1, width + 1):
                c = cloth[0] if s < width * 0.6 else cloth[1]
                if (t + s) % 4 == 0: c = WOOD[3]                    # lattice
                I.px(cx + ux * t + px * s, cy + uy * t + py * s, c)


# ----------------------------------------------------------------------------- buildings
def centro():
    """Centro da Vila (3x3): the chieftain's longhall where the tribe gathers its goods."""
    I = Iso(3, 66)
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
        return FIRE[2]
    for f in (0.15, 0.75):
        I.wall_paint(x0, y0, x1, y1, 5, 25, 'left', L * f, L * f + 5, 8, 13, win)
    I.wall_paint(x0, y0, x1, y1, 5, 25, 'right', 6, 11, 8, 13, win)
    I.gable_roof_x(x0, y0, x1, y1, 25, 44, over=0.22, front_fn=thatch(True), back_fn=thatch(False),
                   gable_fn=lambda x, y: WOOD[2] if x % 2 else WOOD[1])
    # carved crossed ridge horns at both ends
    for xe in (x0 - 0.22, x1 + 0.22):
        p = I.P(xe, (y0 + y1) / 2, 44)
        for k in range(4):
            I.px(p[0] - k, p[1] - 1 - k, WOOD[4]); I.px(p[0] + k, p[1] - 1 - k, WOOD[3])
    # smoke vent on the ridge
    vx, vy = I.P(1.5, (y0 + y1) / 2, 44)
    for i in range(-2, 3):
        I.px(vx + i, vy - 1, WOOD[2]); I.px(vx + i, vy - 2, WOOD[1])
    # yard: fire pit, banner, stores, pelt rack
    fire_pit(I, 1.2, 2.62)
    banner(I, 0.32, 2.45, 34, h=9, w=7)
    barrel(I, 2.75, 1.4); barrel(I, 2.8, 1.75)
    sack(I, 2.65, 2.25); sack(I, 2.85, 2.0)
    pelt_rack(I, 1.95, 2.55)
    I.finish((I.P(1.7, 1.5)[0], I.P(1.7, 1.5)[1], 44, 16, 0.4))
    return I


def serraria():
    """Serraria (2x2): open lumber shed - logs under a tied-thatch roof, sawhorse, chopping block."""
    I = Iso(2, 46)
    x0, y0, x1, y1 = 0.35, 0.3, 1.45, 1.5
    # back wall of planks (only the back/left side closed), open front
    I.box(x0, y0, x0 + 0.08, y1, 0, 18, planks_v(True), planks_v(False))
    I.box(x0, y0, x1, y0 + 0.08, 0, 18, planks_v(True), planks_v(False))
    log_pile(I, 0.75, 1.1, rows=(4, 3, 2), r=2)
    for (px_, py_) in [(x1, y0), (x1, y1), (x0, y1)]:
        post(I, px_, py_, 0, 18, lit=px_ < 1)
    I.gable_roof_x(x0, y0, x1, y1, 18, 28, over=0.18, front_fn=thatch(True), back_fn=thatch(False),
                   gable_fn=lambda x, y: WOOD[2] if x % 2 else WOOD[1])
    # sawhorse with a log, chopping stump with an axe, plank stack
    sx, sy = I.P(1.55, 1.55, 0)
    for i in range(-6, 7):
        I.px(sx + i, sy - 5 - i * 0.5, WOOD[4] if i < 0 else WOOD[3]); I.px(sx + i, sy - 4 - i * 0.5, WOOD[2])
    for lx in (-4, 4):
        I.line((sx + lx - 2, sy + 1 - lx * 0.5), (sx + lx + 1, sy - 4 - lx * 0.5), WOOD[2])
    cx, cy = I.P(1.6, 0.85, 0)
    for j in range(4):
        for i in range(-3, 4):
            I.px(cx + i, cy - j, WOOD[3] if i < 1 else WOOD[2])
    for i in range(-3, 4): I.px(cx + i, cy - 4, WOOD[5] if i < 1 else WOOD[4])
    I.line((cx + 1, cy - 5), (cx + 3, cy - 10), WOOD[3]); I.px(cx + 3, cy - 11, STONE[4]); I.px(cx + 4, cy - 11, STONE[3])
    for k in range(3):
        a, b = I.P(0.55, 1.75 - k * 0.0, 1 + k * 1.5), I.P(1.25, 1.75, 1 + k * 1.5)
        I.line(a, b, WOOD[4 - k % 2]); I.line((a[0], a[1] + 1), (b[0], b[1] + 1), WOOD[2])
    banner(I, 1.7, 0.45, 22, h=7, w=5)
    I.finish((I.P(1.05, 1.05)[0], I.P(1.05, 1.05)[1], 28, 11, 0.38))
    return I


def mineracao():
    """Acampamento de Mineração (2x2): plank lean-to over the tools, cart of stone, ore piles."""
    I = Iso(2, 44)
    x0, y0, x1, y1 = 0.3, 0.3, 1.3, 1.05
    I.box(x0, y0, x1, y0 + 0.1, 0, 16, planks_v(True), planks_v(False))
    I.box(x0, y0, x0 + 0.1, y1, 0, 16, planks_v(True), planks_v(False))
    for (px_, py_) in [(x1, y1), (x1, y0 + 0.1), (x0 + 0.1, y1)]:
        post(I, px_, py_, 0, 13, lit=True)
    # lean-to roof of planks sloping toward the front
    back = I.poly([I.P(x0 - 0.1, y0 - 0.1, 17), I.P(x1 + 0.15, y0 - 0.1, 17), I.P(x1 + 0.15, y1 + 0.15, 12), I.P(x0 - 0.1, y1 + 0.15, 12)])
    I.fill(back, lambda x, y: WOOD[1] if (x - y // 2) % 4 == 0 else (WOOD[4] if (x // 4) % 2 else WOOD[3]))
    # pickaxes and baskets under the roof
    tx, ty = I.P(0.6, 0.75, 0)
    I.line((tx, ty), (tx + 2, ty - 9), WOOD[3]); I.line((tx - 2, ty - 9), (tx + 5, ty - 10), STONE[4])
    stone_pile(I, 1.6, 1.0, n=7)
    stone_pile(I, 1.0, 1.7, n=5, ore=[(122, 62, 6), (255, 202, 40)])
    stone_pile(I, 1.75, 1.6, n=4, ore=[(66, 80, 102), (143, 162, 186)])
    # cart
    cx, cy = I.P(0.55, 1.55, 0)
    for j in range(5):
        for i in range(-6, 7):
            c = WOOD[4] if j < 1 else (WOOD[3] if i < 0 else WOOD[2])
            I.px(cx + i, cy - 4 - j - i * 0.0, c)
    for i in range(-5, 6, 2):
        I.px(cx + i, cy - 10, STONE[4]); I.px(cx + i + 1, cy - 10, STONE[3]); I.px(cx + i, cy - 11, STONE[5])
    for wx in (-4, 4):
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if dx * dx + dy * dy <= 5:
                    I.px(cx + wx + dx, cy - 1 + dy, WOOD[1] if dx * dx + dy * dy > 2 else WOOD[3])
    I.line((cx + 6, cy - 6), (cx + 11, cy - 3), WOOD[3])
    banner(I, 1.65, 0.35, 20, h=7, w=5)
    I.finish((I.P(1.0, 1.0)[0], I.P(1.0, 1.0)[1], 28, 11, 0.38))
    return I


def moinho():
    """Moinho (2x2): a small post windmill - humans adapting the wind to grind grain."""
    I = Iso(2, 70)
    # trestle base and stone plinth
    I.box(0.7, 0.7, 1.3, 1.3, 0, 4, stone_wall(True), stone_wall(False))
    for (px_, py_) in [(0.75, 1.25), (1.25, 1.25), (1.25, 0.75)]:
        post(I, px_, py_, 4, 12, lit=px_ < 1)
    # mill body (tall plank box) and roof
    x0, y0, x1, y1 = 0.6, 0.62, 1.4, 1.38
    I.box(x0, y0, x1, y1, 12, 34, planks_v(True), planks_v(False))
    def door(u, v, w, h):
        if u < 1 or u >= w - 1 or v >= h - 1: return WOOD[0]
        return WOOD[2]
    L = (x1 - x0) * 16 * 1.118
    I.wall_paint(x0, y0, x1, y1, 12, 34, 'left', L * 0.35, L * 0.35 + 6, 0, 9, door)
    I.gable_roof_x(x0, y0, x1, y1, 34, 44, over=0.15, front_fn=thatch(True), back_fn=thatch(False),
                   gable_fn=lambda x, y: WOOD[2] if x % 2 else WOOD[1])
    # sails on the front-left face (hub on the wall, rotated 45 degrees for a classic X)
    hx, hy = I.P((x0 + x1) / 2, y1 + 0.12, 28)
    cloth = [(192, 148, 115), (173, 119, 87)]
    for ang in (45, 135, 225, 315):
        sail_quad(I, hx, hy, ang, 22, 4, cloth)
    for dy in range(-1, 2):
        for dx in range(-1, 2):
            I.px(hx + dx, hy + dy, WOOD[1] if dx or dy else WOOD[4])
    # ladder / tail pole and grain sacks
    I.line(I.P(x1, 1.0, 12), I.P(1.85, 1.0, 0), WOOD[3])
    sack(I, 1.75, 1.65); sack(I, 1.55, 1.8); sack(I, 0.35, 1.6)
    banner(I, 0.3, 1.2, 20, h=7, w=5)
    I.finish((I.P(1.05, 1.05)[0], I.P(1.05, 1.05)[1], 26, 11, 0.38))
    return I


def quartel():
    """Quartel (3x3): palisaded war-yard - barracks longhouse, spear rack, straw dummy, banners."""
    I = Iso(3, 60)
    # barracks hall at the back
    x0, y0, x1, y1 = 0.35, 0.35, 2.6, 1.25
    I.box(x0 - 0.05, y0 - 0.05, x1 + 0.05, y1 + 0.05, 0, 4, stone_wall(True), stone_wall(False))
    I.box(x0, y0, x1, y1, 4, 20, logs_h(True), logs_h(False))
    L = (x1 - x0) * 16 * 1.118
    def door(u, v, w, h):
        if u < 1 or u >= w - 1 or v >= h - 1: return WOOD[0]
        return WOOD[1] if v > 6 else WOOD[2]
    I.wall_paint(x0, y0, x1, y1, 4, 20, 'left', L * 0.5, L * 0.5 + 9, 0, 12, door)
    I.gable_roof_x(x0, y0, x1, y1, 20, 33, over=0.2, front_fn=thatch(True), back_fn=thatch(False),
                   gable_fn=lambda x, y: WOOD[2] if x % 2 else WOOD[1])
    # yard props
    spear_rack(I, 0.55, 1.75)
    dummy(I, 1.6, 1.95)
    barrel(I, 2.55, 1.55)
    # palisade on the front edges with a gap for the gate
    palisade(I, [(0.12, 2.85), (1.15, 2.85)], z=9)
    palisade(I, [(1.85, 2.85), (2.85, 2.85)], z=9)
    palisade(I, [(2.85, 1.45), (2.85, 2.85)], z=9, lit=False)
    banner(I, 1.15, 2.85, 26, h=9, w=6, side=-1)
    banner(I, 1.85, 2.85, 26, h=9, w=6)
    I.finish((I.P(1.6, 1.6)[0], I.P(1.6, 1.6)[1], 46, 18, 0.38))
    return I


ALL = {'casa': (casa, 2), 'centro': (centro, 3), 'serraria': (serraria, 2),
       'mineracao': (mineracao, 2), 'moinho': (moinho, 2), 'quartel': (quartel, 3)}

if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for k, (fn, n) in ALL.items():
        im = fn().save(f'{out}/bld_humanos_{k}.png')
        print(k, im.size)
