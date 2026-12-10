import sys, numpy as np
from PIL import Image
import archer_atk as A, archer as AR
d = sys.argv[1]; out = sys.argv[2]
fr = [AR.dress_archer(d), A.attack(d)[0], A.attack(d)[4]]
S = 12; cells=[]
for f in fr:
    c = f[14:50, 16:52]
    bg = np.zeros((*c.shape[:2], 4), np.uint8); bg[...] = (120, 150, 110, 255)
    a = c[..., 3:4] / 255.0
    bg[..., :3] = (c[..., :3] * a + bg[..., :3] * (1 - a)).astype(np.uint8)
    im = np.array(Image.fromarray(bg).resize((c.shape[1]*S, c.shape[0]*S), Image.NEAREST))
    for i in range(0, im.shape[0], S): im[i, :, :3] = im[i, :, :3] * 0.85
    for i in range(0, im.shape[1], S): im[:, i, :3] = im[:, i, :3] * 0.85
    cells += [im, np.full((im.shape[0], 6, 4), 255, np.uint8)]
Image.fromarray(np.concatenate(cells, 1)).save(out)
print(fr[0].shape)
