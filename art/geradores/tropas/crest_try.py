import sys
SP = r"C:/Users/Usuario/Dominium/art/geradores/tropas/dados"
sys.path.insert(0, SP)
import troops, numpy as np
from PIL import Image
import batedor_se as BS, helmet3d as HELM
from sheet import show
from grass import on_grass
VAR = [(42, 0.7, 15.0), (42, 0.9, 15.0), (38, 1.0, 15.0), (42, 1.0, 15.0)]
big, small = [], []
for yaw, ck, ay in VAR:
    def hf(f, yaw=yaw, ck=ck, ay=ay):
        HELM.paint(f, HELM.render('se', (24.0, ay), yaw=yaw, crest_k=ck))
        px = {}
        for y in range(17, 21):
            px[(19, y)] = BS.SC[2] if y < 20 else BS.SC[1]
            px[(20, y)] = BS.SC[4] if y == 17 else BS.SC[3] if y < 20 else BS.SC[2]
        HELM.paint(f, px)
    BS.helmet_se = hf
    c, *_ = BS.compose()
    big.append(show(c[0:34, 14:46], 7)[..., :3]); small.append(on_grass(c, 2))
gap = lambda h: np.full((h, 8, 3), 255, np.uint8)
r1 = np.concatenate(sum([[b, gap(b.shape[0])] for b in big], [])[:-1], 1)
r2 = np.concatenate(sum([[s, gap(s.shape[0])] for s in small], [])[:-1], 1)
W = max(r1.shape[1], r2.shape[1])
pad = lambda r: np.concatenate([r, np.full((r.shape[0], W - r.shape[1], 3), 255, np.uint8)], 1)
Image.fromarray(np.concatenate([pad(r1), np.full((8, W, 3), 255, np.uint8), pad(r2)], 0)).save(SP + "/crest_try.png")
print('ok')
