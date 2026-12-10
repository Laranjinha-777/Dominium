import sys, pickle, numpy as np
from PIL import Image
def show(c, S):
    bg = np.zeros((*c.shape[:2], 4), np.uint8); bg[...] = (236, 232, 220, 255)
    al = c[..., 3:4] / 255.0; bg[..., :3] = (c[..., :3] * al + bg[..., :3] * (1 - al)).astype(np.uint8)
    return np.array(Image.fromarray(bg).resize((c.shape[1]*S, c.shape[0]*S), Image.NEAREST))
def sheet(frames, out, S=3, per_row=5, crop=(0, 0, 64, 64)):
    x0, y0, x1, y1 = crop
    cells = [show(f[y0:y1, x0:x1], S) for f in frames]
    h, w = cells[0].shape[:2]
    rows = []
    for i in range(0, len(cells), per_row):
        r = cells[i:i + per_row]
        r += [np.full_like(cells[0], 255)] * (per_row - len(r))
        rows.append(np.concatenate(sum([[c, np.full((h, 4, 4), 255, np.uint8)] for c in r], [])[:-1], 1))
    Image.fromarray(np.concatenate(sum([[r, np.full((4, rows[0].shape[1], 4), 255, np.uint8)] for r in rows], [])[:-1], 0)).save(out)
if __name__ == '__main__':
    sheet(pickle.load(open(sys.argv[1], 'rb')), sys.argv[2], S=int(sys.argv[3]) if len(sys.argv) > 3 else 3)
