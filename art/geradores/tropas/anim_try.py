import sys, pickle
SP = r"C:/Users/Usuario/Dominium/art/geradores/tropas/dados"
sys.path.insert(0, SP)
import troops, numpy as np
from PIL import Image
import batedor_dirs as BD
from sheet import show
kind = sys.argv[1]; dirs = sys.argv[2].split(',')
fn = BD.idle if kind == 'idle' else BD.walk
out = {d: fn(d) for d in dirs}
pickle.dump(out, open(SP + f'/anim_{kind}.pkl', 'wb'))
# folha: uma linha por direção, quadros lado a lado a 3x
rows = []
for d in dirs:
    cells = [show(f, 3)[..., :3] for f in out[d]]
    rows.append(np.concatenate(sum([[c, np.full((c.shape[0], 4, 3), 255, np.uint8)] for c in cells], [])[:-1], 1))
Wm = max(r.shape[1] for r in rows)
rows = [np.concatenate([r, np.full((r.shape[0], Wm - r.shape[1], 3), 255, np.uint8)], 1) for r in rows]
Image.fromarray(np.concatenate(sum([[r, np.full((6, Wm, 3), 255, np.uint8)] for r in rows], [])[:-1], 0)).save(SP + f'/anim_{kind}.png')
print('ok', {d: len(v) for d, v in out.items()})
