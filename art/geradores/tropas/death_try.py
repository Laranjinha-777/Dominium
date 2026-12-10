import sys, pickle
SP = r"C:/Users/Usuario/Dominium/art/geradores/tropas/dados"
import numpy as np
from PIL import Image
import batedor_death_dirs as BX
sys.path.insert(0, SP)
from sheet import show
dirs = sys.argv[1].split(','); S = int(sys.argv[2]) if len(sys.argv) > 2 else 2
out = {d: BX.death(d) for d in dirs}
pickle.dump(out, open(SP + '/death_dirs.pkl', 'wb'))
rows = [np.concatenate([show(f[20:110, 10:120], S)[..., :3] for f in out[d]], 1) for d in dirs]
Image.fromarray(np.concatenate(rows, 0)).save(SP + '/death_try.png')
print('ok')
