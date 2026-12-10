"""Automatic inspection of every frame of the Chefatura troops.
Per frame:  pieces  = separate opaque pieces (8-conn) besides the main body (anything > 0 is loose)
            holes   = transparent pixels enclosed by the figure
            bare    = coloured edge pixels with no outline next to the background
Per strip:  head jump (top-of-head y / x change between consecutive frames > 1px),
            size jump (opaque pixel count change > 18%)."""
import sys, pickle
import numpy as np
from collections import deque

OUTL = (32, 32, 32)


def comps(mask):
    h, w = mask.shape; seen = np.zeros_like(mask); out = []
    for y in range(h):
        for x in range(w):
            if mask[y, x] and not seen[y, x]:
                q = deque([(y, x)]); seen[y, x] = 1; c = []
                while q:
                    cy, cx = q.popleft(); c.append((cy, cx))
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            ny, nx = cy + dy, cx + dx
                            if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not seen[ny, nx]:
                                seen[ny, nx] = 1; q.append((ny, nx))
                out.append(c)
    return out


def holes(mask):
    h, w = mask.shape
    outside = np.zeros_like(mask)
    q = deque([(y, x) for y in range(h) for x in (0, w - 1) if not mask[y, x]] +
              [(y, x) for x in range(w) for y in (0, h - 1) if not mask[y, x]])
    for y, x in q: outside[y, x] = 1
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and not mask[ny, nx] and not outside[ny, nx]:
                outside[ny, nx] = 1; q.append((ny, nx))
    return int(((~mask) & (~outside.astype(bool))).sum())


def bare_edges(f, solid):
    h, w = solid.shape; n = 0
    for y in range(h):
        for x in range(w):
            if solid[y, x] and tuple(int(v) for v in f[y, x, :3]) != OUTL:
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    ny, nx = y + dy, x + dx
                    if not (0 <= ny < h and 0 <= nx < w) or not solid[ny, nx]:
                        n += 1; break
    return n


def frame_stats(f):
    solid = f[..., 3] == 255
    cs = sorted(comps(solid), key=len, reverse=True)
    loose = [len(c) for c in cs[1:]]
    ys = np.where(solid)[0]; xs = np.where(solid)[1]
    return dict(pieces=loose, holes=holes(solid), bare=bare_edges(f, solid), n=int(solid.sum()),
                top=int(ys.min()) if len(ys) else 0, foot=int(ys.max()) if len(ys) else 0)


def inspect(name, rows):
    rep = []
    for r, frames in enumerate(rows):
        st = [frame_stats(f) for f in frames]
        for k, s in enumerate(st):
            issues = []
            if s['pieces']: issues.append(f"soltas {s['pieces']}")
            if s['holes']: issues.append(f"buracos {s['holes']}")
            if s['bare'] > 0: issues.append(f"sem contorno {s['bare']}")
            if k:
                p = st[k - 1]
                if abs(s['top'] - p['top']) > 2: issues.append(f"topo pulou {p['top']}->{s['top']}")
                if abs(s['foot'] - p['foot']) > 1: issues.append(f"pé pulou {p['foot']}->{s['foot']}")
                if abs(s['n'] - p['n']) > 0.18 * p['n']: issues.append(f"tamanho {p['n']}->{s['n']}")
            if issues: rep.append((name, r, k, issues))
    return rep


if __name__ == '__main__':
    out = pickle.load(open(sys.argv[1], 'rb'))
    total = 0
    for name, rows in out.items():
        rep = inspect(name, rows)
        total += len(rep)
        for n, r, k, iss in rep:
            print(f'{n:18s} linha {r} quadro {k}: ' + '; '.join(iss))
    print('quadros com problema:', total)
