import numpy as np, troops as T, troops2 as T2, lost_check as L
from warrior import remove_hat
from tools import find_tool
from PIL import Image

def mask_final(O, F, info, side_legs):
    h, w = O.shape[:2]
    allowed = L.axe_mask(O, info) if info else np.zeros((h, w), bool)
    _, hd = remove_hat(O)
    hat = np.zeros((h, w), bool)
    if hd: hat[:hd['face_top'] + 2] = True
    legs = np.zeros((h, w), bool)
    if side_legs and hd:
        ys = [y for y in range(h) for x in range(w) if O[y, x, 3] and tuple(int(v) for v in O[y, x, :3]) in T.TEAM]
        wy = (min(ys) + max(ys)) // 2; legs[wy + 4:] = True
    return (O[..., 3] > 0) & (F[..., 3] == 0) & ~allowed & ~hat & ~legs

def report(kind):
    rows = []; vis = []
    for d in ['n','ne','e','se','s']:
        O = T.load_walk(d); F = T2.walk(d, kind); r = []; vr = []
        for k, (o, f) in enumerate(zip(O, F)):
            key = (d, k + 1)
            info = None if (key in T.WALK and T.WALK[key] is None) else find_tool(o, T.WALK.get(key))
            m = mask_final(o, f, info, d not in ('n', 's'))
            r.append(int(m.sum()))
            g = f.copy(); g[m] = (255, 0, 0, 255); vr.append(g)
        rows.append((d, r)); vis.append(vr)
    return rows, vis

if __name__ == '__main__':
    import sys
    kind = sys.argv[1]
    rows, vis = report(kind)
    for d, r in rows: print(kind, 'andar', d, r)
    T.sheet(vis, f'lost_{kind}.png', cell=48, S=5)
