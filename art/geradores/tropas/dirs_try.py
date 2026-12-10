import sys, pickle
SP = r"C:/Users/Usuario/Dominium/art/geradores/tropas/dados"
sys.path.insert(0, SP)
import troops, numpy as np
from PIL import Image
import batedor_dirs as BD
from sheet import show
ds = sys.argv[1].split(',')
out = sys.argv[2]
S = int(sys.argv[3]) if len(sys.argv) > 3 else 7
fr = [BD.compose(d) for d in ds]
pickle.dump(dict(zip(ds, fr)), open(SP + '/dirs_try.pkl', 'wb'))
cells = [show(f, S)[..., :3] for f in fr]
Image.fromarray(np.concatenate(sum([[c, np.full((c.shape[0], 8, 3), 255, np.uint8)] for c in cells], [])[:-1], 1)).save(SP + '/' + out)
print('ok')
