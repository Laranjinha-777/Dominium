import sys, pickle
SP = r"C:/Users/Usuario/Dominium/art/geradores/tropas/dados"
sys.path.insert(0, SP)
import troops, numpy as np
from PIL import Image, ImageDraw
import batedor_dirs as BD
from sheet import show
from grass import on_grass
fr = BD.all_dirs()
pickle.dump(fr, open(SP + '/batedor_8dir.pkl', 'wb'))
NAMES = {'s': 's (frente)', 'se': 'se', 'e': 'e (perfil)', 'ne': 'ne', 'n': 'n (costas)', 'nw': 'nw (espelho do ne)',
         'w': 'w (espelho do e)', 'sw': 'sw (espelho do se)'}
S, gap, lbl = 4, 14, 22
cw = 64 * S
GRID = [['nw', 'n', 'ne'], ['w', None, 'e'], ['sw', 's', 'se']]
Wd = 3 * cw + 2 * gap
top_h = 3 * (cw + lbl) + 2 * gap
# rosto antes/depois (se)
old = pickle.load(open(SP + '/se_idle_v2.pkl', 'rb'))
fa = show(old[8:26, 16:40], 10)[..., :3]; fb = show(fr['se'][8:26, 16:40], 10)[..., :3]
row1 = np.concatenate([on_grass(fr[d], 1) for d in BD.ORDER], 1)
row2 = np.concatenate([on_grass(fr[d], 2) for d in BD.ORDER], 1)
H = top_h + 30 + row1.shape[0] + 10 + row2.shape[0] + 30 + fa.shape[0] + 30
im = Image.new('RGB', (max(Wd, row2.shape[1]), H), 'white')
d = ImageDraw.Draw(im)
for r, row in enumerate(GRID):
    for c, k in enumerate(row):
        x = c * (cw + gap); y = r * (cw + lbl + gap)
        if k is None:
            d.text((x + 70, y + cw // 2), 'Batedor parado\n8 direcoes', fill=(30, 30, 30))
            continue
        d.text((x + 4, y + 4), NAMES[k], fill=(30, 30, 30))
        im.paste(Image.fromarray(show(fr[k], S)[..., :3]), (x, y + lbl))
y = top_h + 10
d.text((4, y), 'No gramado, tamanho do jogo (1x) e 2x: ' + ' / '.join(BD.ORDER), fill=(30, 30, 30))
y += 20
im.paste(Image.fromarray(row1), (0, y)); y += row1.shape[0] + 10
im.paste(Image.fromarray(row2), (0, y)); y += row2.shape[0] + 10
d.text((4, y), "Rosto na diagonal 'se': antes / agora", fill=(30, 30, 30)); y += 20
im.paste(Image.fromarray(fa), (0, y)); im.paste(Image.fromarray(fb), (fa.shape[1] + 14, y))
im.save(r'C:/Users/Usuario/Dominium/previa_chefatura/batedor_parado_8dir.png')
print(im.size)
