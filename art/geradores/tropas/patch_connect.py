s = open('troops.py', encoding='utf8').read()

s = s.replace('''def hand_pixels(img, x, y, r=1):''', '''SKINT = [(242, 189, 155), (238, 172, 138), (232, 153, 120), (197, 115, 102)]
STRING_C = (214, 206, 186)


def fist(out, x, y):
    """A closed hand (2x2 skin, outlined) over whatever it grips."""
    x, y = int(math.floor(x)), int(math.floor(y))
    px = {(x, y): SKINT[0], (x + 1, y): SKINT[1], (x, y + 1): SKINT[1], (x + 1, y + 1): SKINT[2]}
    h, w = out.shape[:2]
    for (X, Y), c in px.items():
        if 0 <= X < w and 0 <= Y < h: out[Y, X] = (*c, 255)
    for (X, Y) in px:
        for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            P = (X + ex, Y + ey)
            if P not in px and 0 <= P[0] < w and 0 <= P[1] < h and (not out[P[1], P[0], 3] or rgb(out, P[1], P[0]) in (W_MID, W_DK, W_HI, STRING_C)):
                out[P[1], P[0]] = (*OUTL, 255)


def hand_pixels(img, x, y, r=1):''', 1)

old = '''        else:
            spear(f, g, (vx, vy), back, front, keep=hand_pixels(f, hand[0] - 0.5, hand[1] - 0.5))
        frames.append(f)
    return frames'''
assert old in s
s = s.replace(old, '''        else:
            spear(f, g, (vx, vy), back, front)
            fist(f, g[0] - 1, g[1] - 1)
        frames.append(f)
    return frames''', 1)

old = '''    frames = []
    for draw, arrow, vib in SHOT:
        f = b.copy()
        bow(f, c, (fx, fy), half=8, draw=draw, arrow=arrow, vib=vib, under=(d == 'n'),
            keep=hand_pixels(f, hand[0] - 0.5, hand[1] - 0.5))
        frames.append(f)
    return frames'''
assert old in s
s = s.replace(old, '''    frames = []
    side = d in ('e', 'se', 'ne')
    if side:                                         # shoulder on the front edge of the chest
        sy = hd['face_top'] + 4
        xs = [x for x in range(b.shape[1]) if b[sy, x, 3]]
        shoulder = (max(xs) - 1.0, sy + 0.5) if xs else (c[0] - 5, c[1])
    for draw, arrow, vib in SHOT:
        f = b.copy()
        bow(f, c, (fx, fy), half=8, draw=draw, arrow=arrow, vib=vib, under=(d == 'n'))
        if side:                                     # bow arm, straight out to the grip
            arm = {}
            for k, p in enumerate(raster([shoulder, (c[0] - 1.0, c[1])])):
                arm[p] = (192, 148, 115) if k < 2 else SKINT[1]
                arm[(p[0], p[1] + 1)] = (173, 119, 87) if k < 2 else SKINT[2]
            paint(f, arm)
        fist(f, c[0] - 0.5, c[1] - 1)                # hand on the bow grip
        if d != 'n':                                 # drawing hand on the string
            nx = c[0] - fx * max(draw, 1.0) - 1.0; ny = c[1] - fy * max(draw, 1.0) * 0.5 - 1.5
            if draw > 0.6 or side: fist(f, nx - (0.5 if side else 0), ny)
        frames.append(f)
    return frames''', 1)

a = s.index("# ------------------------------------------------------------------ batedor")
b = s.index("# ------------------------------------------------------------------ preview helpers")
s = s[:a] + open('batedor_v2.py', encoding='utf8').read() + "\n\n" + s[b:]
open('troops.py', 'w', encoding='utf8').write(s)
print('patched')
