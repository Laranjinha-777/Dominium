"""Flicker detector: between consecutive frames of a looping animation, find clusters of pixels
that vanish (opaque -> empty) or appear, after allowing 1px of movement (a pixel only 'vanishes'
if nothing opaque is within 1px of it in the next frame). Big clusters = a part popping."""
import sys, pickle
import numpy as np
import frame_check as C


def dilate(m, r=1):
    out = m.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            out |= np.roll(np.roll(m, dy, 0), dx, 1)
    return out


def pops(frames, minsize=5):
    res = []
    n = len(frames)
    for k in range(n):
        a = frames[k][..., 3] == 255; b = frames[(k + 1) % n][..., 3] == 255
        gone = a & ~dilate(b, 1); new = b & ~dilate(a, 1)
        for kind, m in (('some', gone), ('aparece', new)):
            for c in C.comps(m):
                if len(c) >= minsize:
                    ys = [p[0] for p in c]; xs = [p[1] for p in c]
                    res.append((k, kind, len(c), (min(xs), min(ys), max(xs), max(ys))))
    return res


if __name__ == '__main__':
    out = pickle.load(open(sys.argv[1], 'rb'))
    for name, rows in out.items():
        if 'parado' in name and len(rows[0]) == 1: continue
        for r, frames in enumerate(rows):
            for k, kind, n, box in pops(frames):
                print(f'{name:16s} dir{r} {k}->{(k+1)%len(frames)} {kind} {n}px em {box}')
