import sys, pickle
SP = r"C:/Users/Usuario/Dominium/art/geradores/tropas/dados"
sys.path.insert(0, SP)
import troops, numpy as np
from PIL import Image, ImageDraw
import batedor_dirs as BD
from sheet import show
from grass import on_grass
base = pickle.load(open(SP + '/atk_dirs.pkl', 'rb'))
base['e'] = pickle.load(open(SP + '/atk3.pkl', 'rb'))
for d, m in BD.MIRROR.items(): base[d] = [f[:, ::-1].copy() for f in base[m]]
pickle.dump(base, open(SP + '/batedor_atk_8dir.pkl', 'wb'))
n = len(base['s']); assert all(len(v) == n and v[0].shape[:2] == (80, 80) for v in base.values())
S, gap, lbl = 3, 8, 16
cw = 80 * S
GRID = [['nw', 'n', 'ne'], ['w', None, 'e'], ['sw', 's', 'se']]
Wd = 3 * cw + 2 * gap
top_h = 3 * (cw + lbl) + 2 * gap
frames = []
for k in range(n):
    im = Image.new('RGB', (Wd, top_h + 20 + 80 + 6), 'white')
    d = ImageDraw.Draw(im)
    for r, row in enumerate(GRID):
        for c, key in enumerate(row):
            x = c * (cw + gap); y = r * (cw + lbl + gap)
            if key is None:
                d.text((x + 70, y + cw // 2), 'Batedor atacando', fill=(30, 30, 30)); continue
            d.text((x + 4, y + 2), key, fill=(30, 30, 30))
            im.paste(Image.fromarray(show(base[key][k], S)[..., :3]), (x, y + lbl))
    d.text((4, top_h + 4), 'tamanho do jogo: ' + ' / '.join(BD.ORDER), fill=(30, 30, 30))
    row = np.concatenate([on_grass(base[key][k], 1) for key in BD.ORDER], 1)
    im.paste(Image.fromarray(row), (0, top_h + 20))
    frames.append(im)
frames[0].save(r'C:/Users/Usuario/Dominium/previa_chefatura/batedor_atacar_8dir.gif', save_all=True, append_images=frames[1:], duration=100, loop=0)
print('ok', n, frames[0].size)
