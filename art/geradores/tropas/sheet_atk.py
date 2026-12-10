import sys, numpy as np
from PIL import Image
import importlib, os; A = importlib.import_module(os.environ.get("ATK", "archer_atk"))
dirs = sys.argv[1].split(',')
out = sys.argv[2]
S = 6
rows = []
for d in dirs:
    fr = A.attack(d)
    cells = []
    for f in fr:
        c = f[12:52, 12:56]
        bg = np.zeros((*c.shape[:2], 4), np.uint8); bg[...] = (120, 150, 110, 255)
        a = c[..., 3:4] / 255.0
        bg[..., :3] = (c[..., :3] * a + bg[..., :3] * (1 - a)).astype(np.uint8)
        im = Image.fromarray(bg).resize((c.shape[1]*S, c.shape[0]*S), Image.NEAREST)
        cells.append(np.array(im))
        cells.append(np.full((im.size[1], 4, 4), 255, np.uint8))
    rows.append(np.concatenate(cells, 1))
    rows.append(np.full((4, rows[-1].shape[1], 4), 255, np.uint8))
Image.fromarray(np.concatenate(rows, 0)).save(out)
