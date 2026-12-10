import sys, pickle
SP = r"C:/Users/Usuario/Dominium/art/geradores/tropas/dados"
sys.path.insert(0, SP)
import troops, numpy as np
from PIL import Image, ImageDraw
import batedor_dirs as BD
from sheet import show
from grass import on_grass
base = dict(pickle.load(open(SP + '/death_dirs.pkl', 'rb')))
base['e'] = pickle.load(open(SP + '/death_e.pkl', 'rb'))
for d, m in BD.MIRROR.items(): base[d] = [f[:, ::-1].copy() for f in base[m]]
pickle.dump(base, open(SP + '/batedor_death_8dir.pkl', 'wb'))
n = len(base['s']); assert all(len(v) == n and v[0].shape[:2] == (120, 120) for v in base.values())
S, gap, lbl = 2, 8, 16
cw = 120 * S
GRID = [['nw', 'n', 'ne'], ['w', None, 'e'], ['sw', 's', 'se']]
Wd = max(3 * cw + 2 * gap, 8 * 120)
top_h = 3 * (cw + lbl) + 2 * gap
frames = []
for k in range(n):
    im = Image.new('RGB', (Wd, top_h + 20 + 120 + 6), 'white')
    d = ImageDraw.Draw(im)
    for r, row in enumerate(GRID):
        for c, key in enumerate(row):
            x = c * (cw + gap); y = r * (cw + lbl + gap)
            if key is None:
                d.text((x + 80, y + cw // 2), 'Batedor morrendo', fill=(30, 30, 30)); continue
            d.text((x + 4, y + 2), key, fill=(30, 30, 30))
            im.paste(Image.fromarray(show(base[key][k], S)[..., :3]), (x, y + lbl))
    d.text((4, top_h + 4), 'tamanho do jogo: ' + ' / '.join(BD.ORDER), fill=(30, 30, 30))
    row = np.concatenate([on_grass(base[key][k], 1) for key in BD.ORDER], 1)
    im.paste(Image.fromarray(row), (0, top_h + 20))
    frames.append(im)
frames[0].save(r'C:/Users/Usuario/Dominium/previa_chefatura/batedor_morrer_8dir.gif', save_all=True, append_images=frames[1:],
               duration=[80] * (n - 1) + [1240], loop=0)
print('ok', n, frames[0].size)
