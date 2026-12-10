s = open('troops2.py', encoding='utf8').read()
old = '''    fts = [remove_hat(f)[1]['face_top'] for f, _ in S]
    med = int(np.median(fts))'''
assert old in s
s = s.replace(old, '''    fts = [remove_hat(f)[1]['face_top'] for f, _ in S]
    med = int(np.median(fts))
    ancs = [H.hat_anchor(f) for f, _ in S]
    H.SNAP = (float(np.median([a[0] for a in ancs])), int(np.median([a[1] for a in ancs])))''')
old = '''        out.append(b)
    return out



def orphan_outline('''
assert old in s
s = s.replace(old, '''        out.append(b)
    H.SNAP = None
    return [lone_pixels(b) for b in out]


def lone_pixels(b):
    """Single coloured pixels hanging off the figure (1 or no neighbour)."""
    out = b.copy(); h, w = b.shape[:2]
    for y in range(h):
        for x in range(w):
            if out[y, x, 3] == 255 and rgb(out, y, x) != OUTL:
                nb = sum(1 for Y in range(max(0, y - 1), min(h, y + 2)) for X in range(max(0, x - 1), min(w, x + 2))
                         if (Y, X) != (y, x) and out[Y, X, 3] == 255)
                if nb <= 1: out[y, x] = 0
    return orphan_outline(out)


def orphan_outline(''')
old = '''def walk(d, kind):
    frames = walk_body(d, kind)
    hands = smooth_hands(frames)
    sx = VIEW[d][0]
    out = []
    for b, g in zip(frames, hands):
        b = b.copy()
        if kind == 'lanceiro':
            foot = np.where(b[..., 3] > 0)[0].max()
            back = min(6.0, foot - g[1] - 1)
            spear_behind_head(b, g, (0.14 * sx, -1), back, 24 - back)
            fist(b, g[0] - 1, g[1] - 1)
        elif kind == 'arqueiro':
            bow(b, (g[0] + 1.0, g[1] - 1.5), (1, 0), half=8); fist(b, g[0] - 0.5, g[1] - 1)
        out.append(b)
    return out'''
assert old in s
s = s.replace(old, '''def walk(d, kind):
    """The weapon follows the frame's real hand. When the arm swings behind the body (no hand
    near its usual place), the weapon stays against the body, behind it - never floating."""
    frames = walk_body(d, kind)
    sx = VIEW[d][0]
    raw = []
    for b in frames:
        hp = hand_of(b, 1); raw.append((hp[0] + 0.5, hp[1] + 0.5) if hp else None)
    ok = [h for h in raw if h]
    mx, my = float(np.median([h[0] for h in ok])), float(np.median([h[1] for h in ok]))
    out = []
    for b, h in zip(frames, raw):
        b = b.copy()
        seen = h is not None and abs(h[0] - mx) <= 3 and abs(h[1] - my) <= 3
        if seen:
            g = h
        else:                                        # hand behind the body: weapon against its edge
            row = int(my); xs = [x for x in range(b.shape[1]) if b[row, x, 3] == 255]
            g = ((max(xs) - 0.5) if xs else mx, my)
        if kind == 'lanceiro':
            foot = np.where(b[..., 3] > 0)[0].max()
            back = min(6.0, foot - g[1] - 1)
            if seen:
                spear_behind_head(b, g, (0.14 * sx, -1), back, 24 - back); fist(b, g[0] - 1, g[1] - 1)
            else:
                tmp = b.copy(); spear(tmp, g, (0.14 * sx, -1), back, 24 - back)
                m = (b[..., 3] == 0) & (tmp[..., 3] > 0); b[m] = tmp[m]
        elif kind == 'arqueiro':
            if seen:
                bow(b, (g[0] + 1.0, g[1] - 1.5), (1, 0), half=8); fist(b, g[0] - 0.5, g[1] - 1)
            else:
                tmp = b.copy(); bow(tmp, (g[0] + 0.5, g[1] - 1.5), (1, 0), half=8)
                m = (b[..., 3] == 0) & (tmp[..., 3] > 0); b[m] = tmp[m]
        out.append(b)
    return out''')
open('troops2.py', 'w', encoding='utf8').write(s)
print('ok')
