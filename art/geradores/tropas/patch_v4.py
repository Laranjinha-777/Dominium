import re

# ---------------- heads: smaller side crest (2 rows, tapering back)
s = open('heads2.py', encoding='utf8').read()
old = '''        for k in range(7):
            x = xc + sx * (3 - k); y = top - 1 + (1 if k in (0, 6) else 0)
            px[(x, y)] = TEAM[0] if k < 3 else TEAM[1]
            px[(x, y - 1)] = TEAM[1] if k < 4 else TEAM[2]
            if 1 <= k <= 5: px[(x, y - 2)] = TEAM[1] if k < 3 else TEAM[2]'''
assert old in s
s = s.replace(old, '''        for k in range(6):
            x = xc + sx * (2 - k); y = top - 1 + (1 if k == 5 else 0)
            px[(x, y)] = TEAM[0] if k < 2 else TEAM[1] if k < 4 else TEAM[2]
            if 1 <= k <= 3: px[(x, y - 1)] = TEAM[1] if k < 3 else TEAM[2]''')
open('heads2.py', 'w', encoding='utf8').write(s)

# ---------------- troops: quiver fletching in cream / bone, not team
s = open('troops.py', encoding='utf8').read()
s = s.replace("FEATHER = [(242, 220, 159), TEAM[1]]", "FEATHER = [(242, 220, 159), (214, 206, 186)]")
# scout javelin: longer, aimed over the horse's head, light shaft
old = '''        g = (hand[0] + ox + vx * off, min(hand[1] + oy, HOY + SEAT[1] - 4) + vy * off)
        spear(f, g, (vx, vy), 6, 13); fist(f, g[0] - 1, g[1] - 1)'''
assert old in s
s = s.replace(old, '''        g = (hand[0] + ox + vx * off, hand[1] + oy + vy * off)
        spear(f, g, (vx, vy), 5, 19, light=True); fist(f, g[0] - 1, g[1] - 1)''')
s = s.replace("BAT_AIM = {'e': (1, 0.1), 'se': (1, 0.25), 'ne': (1, -0.25)}", "BAT_AIM = {'e': (1, -0.22), 'se': (1, -0.1), 'ne': (1, -0.4)}")
s = s.replace("def spear(out, grip, v, back, front, keep=None):", "def spear(out, grip, v, back, front, keep=None, light=False):")
s = s.replace("        px[(x, y)] = W_MID\n", "        px[(x, y)] = (W_HI if light and k % 2 else W_MID)\n")
# rider leg: light trousers, dark shin, black boot (contrast on the horse)
s = s.replace("        leg[p] = TEAM[0]; leg[(p[0], p[1] + 1)] = TEAM[2]", "        leg[p] = LEATHER[4]; leg[(p[0], p[1] + 1)] = LEATHER[3]")
s = s.replace("        leg[p] = LEATHER[3]; leg[(p[0] + 1, p[1])] = LEATHER[2]", "        leg[p] = LEATHER[2]; leg[(p[0] + 1, p[1])] = LEATHER[1]")
s = s.replace("        leg[(x, y)] = LEATHER[0]\n    paint(out, leg)", "        leg[(x, y)] = (36, 21, 39)\n    paint(out, leg)")
# spearman thrust toward the south: level, not into the ground
s = s.replace("THRUST = {'e': (1, 0.08), 'se': (1, 0.5), 'ne': (1, -0.5), 's': (0.55, 0.75), 'n': (0.3, -1)}",
              "THRUST = {'e': (1, 0.08), 'se': (1, 0.45), 'ne': (1, -0.45), 's': (0.85, 0.5), 'n': (0.3, -1)}")
open('troops.py', 'w', encoding='utf8').write(s)

# ---------------- troops2: spear behind the head when walking; clean attack bodies; archer NE
s = open('troops2.py', encoding='utf8').read()
old = '''        if kind == 'lanceiro':
            foot = np.where(b[..., 3] > 0)[0].max()
            back = min(6.0, foot - g[1] - 1)
            spear(b, g, (0.14 * sx, -1), back, 24 - back); fist(b, g[0] - 1, g[1] - 1)'''
assert old in s
s = s.replace(old, '''        if kind == 'lanceiro':
            foot = np.where(b[..., 3] > 0)[0].max()
            back = min(6.0, foot - g[1] - 1)
            spear_behind_head(b, g, (0.14 * sx, -1), back, 24 - back)
            fist(b, g[0] - 1, g[1] - 1)''')
s = s.replace('''def walk(d, kind):''', '''def spear_behind_head(b, g, v, back, front):
    """In the hand (on top) below the shoulders, behind the head above them."""
    tmp = b.copy(); spear(tmp, g, v, back, front)
    ys = np.where(b[..., 3] > 0)[0]; top = ys.min()
    shoulder = top + 13
    h = b.shape[0]
    for y in range(h):
        for x in range(b.shape[1]):
            if tmp[y, x, 3] and np.any(tmp[y, x] != b[y, x]):
                if y >= shoulder or not b[y, x, 3]:
                    b[y, x] = tmp[y, x]


def walk(d, kind):''')
old = '''    b, hd = body(b0, d, kind, b0)
    return b, hd, hand'''
assert old in s
s = s.replace(old, '''    b, hd = body(b0, d, kind, b0)
    b = orphan_outline(T.tools.clean_floating(b, None, maxn=8))
    return b, hd, hand''')
# archer NE: the bow is in front of him (away from us): behind the body, no arm over the back
old = '''    side = d in ('e', 'se', 'ne')'''
assert old in s
s = s.replace(old, '''    side = d in ('e', 'se')''')
s = s.replace('''        bow(f, c, (fx, fy), half=8, draw=draw, arrow=arrow, vib=vib)
        if side:''', '''        if d in ('ne', 'n'):
            tmp = f.copy(); bow(tmp, c, (fx, fy), half=8, draw=draw, arrow=arrow, vib=vib)
            m = (f[..., 3] == 0) & (tmp[..., 3] > 0); f[m] = tmp[m]
        else:
            bow(f, c, (fx, fy), half=8, draw=draw, arrow=arrow, vib=vib)
        if side:''')
s = s.replace('''    if side:
        row = int(hand[1]); xs = [x for x in range(b.shape[1]) if b[row, x, 3]]''', '''    if d == 'ne':
        row = int(hand[1]); xs = [x for x in range(b.shape[1]) if b[row, x, 3]]
        if xs: c = (max(xs) + 1.5, hand[1] - 2.5)
    if side:
        row = int(hand[1]); xs = [x for x in range(b.shape[1]) if b[row, x, 3]]''')
open('troops2.py', 'w', encoding='utf8').write(s)
print('ok')
