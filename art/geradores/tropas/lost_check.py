import numpy as np, troops as T
from troops import rgb, raster, OUTL
import tools

def axe_mask(a, info):
    h, w = a.shape[:2]; m = np.zeros((h, w), bool)
    for y, x in info['head']: m[y, x] = True
    far, H = T.handle_ends(a, info)[0], info['H']
    for (x, y) in raster([far, H]):
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                X, Y = x + dx, y + dy
                if 0 <= X < w and 0 <= Y < h and a[Y, X, 3] and rgb(a, Y, X) in tools.WOOD: m[Y, X] = True
    # outline touching the axe
    ring = np.zeros_like(m)
    for y, x in zip(*np.where(m)):
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                Y, X = y + dy, x + dx
                if 0 <= Y < h and 0 <= X < w and a[Y, X, 3] and rgb(a, Y, X) == OUTL: ring[Y, X] = True
    return m | ring

def lost(a, b, info):
    allowed = axe_mask(a, info) if info else np.zeros(a.shape[:2], bool)
    gone = (a[..., 3] > 0) & (b[..., 3] == 0) & ~allowed
    return gone

if __name__ == '__main__':
    for d in ['n','ne','e','se','s']:
        res=[]
        for k, f in enumerate(T.load_walk(d)):
            key=(d,k+1); b, info = T.strip_tool(f, T.WALK.get(key), hidden=(key in T.WALK and T.WALK[key] is None), fill=False)
            res.append(int(lost(f,b,info).sum()))
        print('walk',d,res)
    for D in ['North','North-East','East','South-East','South']:
        res=[]
        for i in range(1,10):
            a=T.load_atk(D,i); key=(D,i)
            b,info=T.strip_tool(a,T.ATK.get(key),hidden=key in T.ATK and T.ATK[key] is None)
            res.append(int(lost(a,b,info).sum()))
        print('atk',D,res)
