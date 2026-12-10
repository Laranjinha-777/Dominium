import numpy as np
from PIL import Image
G_ = (74, 112, 58)
def on_grass(f, S):
    bg = np.zeros((*f.shape[:2], 3)); bg[...] = G_
    al = f[..., 3:4] / 255.0; im = (f[..., :3] * al + bg * (1 - al)).astype(np.uint8)
    return np.array(Image.fromarray(im).resize((f.shape[1] * S, f.shape[0] * S), Image.NEAREST))
def grass_sheet(fr, out, big=(1, 2, 5, 9), crop=(30, 20, 120, 92)):
    x0, y0, x1, y1 = crop
    row1 = np.concatenate([on_grass(f[y0:y1, x0:x1], 1) for f in fr], 1)
    row2 = np.concatenate([on_grass(fr[i][y0:y1, x0:x1], 2) for i in big], 1)
    W = max(row1.shape[1], row2.shape[1])
    pad = lambda r: np.concatenate([r, np.full((r.shape[0], W - r.shape[1], 3), 255, np.uint8)], 1)
    Image.fromarray(np.concatenate([pad(row1), pad(row2)], 0)).save(out)
