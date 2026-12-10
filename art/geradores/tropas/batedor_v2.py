# ------------------------------------------------------------------ batedor
import horse3 as H3
RIDER_DIR = {'e': 'e', 'se': 'se', 'ne': 'ne'}
CANVAS_W, CANVAS_H = 64, 64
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
        leg[p] = WRAP[TEAM[0]]; leg[(p[0], p[1] + 1)] = WRAP[TEAM[1]]
    for p in raster([knee, ankle]):
        leg[p] = WRAP[TEAM[1]]; leg[(p[0] + 1, p[1])] = WRAP[TEAM[2]]
    bx, by = int(math.floor(ankle[0])), int(math.floor(ankle[1])) + 1
    for (x, y) in ((bx, by), (bx + 1, by), (bx + 2, by), (bx, by - 1), (bx + 1, by - 1)):
        leg[(x, y)] = LEATHER[0]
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


BAT_AIM = {'e': (1, 0.1), 'se': (1, 0.25), 'ne': (1, -0.25)}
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
        spear(f, g, (vx, vy), 6, 13); fist(f, g[0] - 1, g[1] - 1)
        frames.append(f)
    return frames
