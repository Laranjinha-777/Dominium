import sys, pickle
SP = r"C:/Users/Usuario/Dominium/art/geradores/tropas/dados"
sys.path.insert(0, SP)
import troops, numpy as np
from PIL import Image
import batedor_atk_dirs as BA
from sheet import show
dirs = sys.argv[1].split(','); S = int(sys.argv[2]) if len(sys.argv) > 2 else 3
out = {d: BA.attack(d) for d in dirs}
pickle.dump(out, open(SP + '/atk_dirs.pkl', 'wb'))
rows = []
for d in dirs:
    cells = [show(f, S)[..., :3] for f in out[d]]
    rows.append(np.concatenate(sum([[c, np.full((c.shape[0], 4, 3), 255, np.uint8)] for c in cells], [])[:-1], 1))
Wm = max(r.shape[1] for r in rows)
rows = [np.concatenate([r, np.full((r.shape[0], Wm - r.shape[1], 3), 255, np.uint8)], 1) for r in rows]
Image.fromarray(np.concatenate(sum([[r, np.full((6, Wm, 3), 255, np.uint8)] for r in rows], [])[:-1], 0)).save(SP + '/atk_try.png')
print('ok')
