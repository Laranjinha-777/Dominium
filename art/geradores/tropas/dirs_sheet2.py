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
old = pickle.load(open(SP + '/batedor_8dir_v1.pkl', 'rb'))
old = {k: np.pad(v, ((8, 0), (4, 4), (0, 0))) for k, v in old.items()}     # mesma moldura de 72
NAMES = {'s': 's (frente)', 'se': 'se', 'e': 'e (perfil)', 'ne': 'ne', 'n': 'n (costas)', 'nw': 'nw (espelho do ne)',
         'w': 'w (espelho do e)', 'sw': 'sw (espelho do se)'}
S, gap, lbl = 4, 14, 22
cw = fr['s'].shape[0] * S
GRID = [['nw', 'n', 'ne'], ['w', None, 'e'], ['sw', 's', 'se']]
Wd = 3 * cw + 2 * gap
top_h = 3 * (cw + lbl) + 2 * gap
row1 = np.concatenate([on_grass(fr[d], 1) for d in BD.ORDER], 1)
row2 = np.concatenate([on_grass(fr[d], 2) for d in BD.ORDER], 1)
CMP = ('s', 'se', 'ne', 'n')
ca = np.concatenate(sum([[show(old[k], 3)[..., :3], np.full((72 * 3, 8, 3), 255, np.uint8)] for k in CMP], [])[:-1], 1)
cb = np.concatenate(sum([[show(fr[k], 3)[..., :3], np.full((72 * 3, 8, 3), 255, np.uint8)] for k in CMP], [])[:-1], 1)
H = top_h + 30 + row1.shape[0] + 10 + row2.shape[0] + 30 + ca.shape[0] + 24 + cb.shape[0] + 10
im = Image.new('RGB', (max(Wd, row2.shape[1], ca.shape[1]), H), 'white')
d = ImageDraw.Draw(im)
for r, row in enumerate(GRID):
    for c, k in enumerate(row):
        x = c * (cw + gap); y = r * (cw + lbl + gap)
        if k is None:
            d.text((x + 80, y + cw // 2), 'Batedor parado\n8 direcoes', fill=(30, 30, 30))
            continue
        d.text((x + 4, y + 4), NAMES[k], fill=(30, 30, 30))
        im.paste(Image.fromarray(show(fr[k], S)[..., :3]), (x, y + lbl))
y = top_h + 10
d.text((4, y), 'No gramado, tamanho do jogo (1x) e 2x: ' + ' / '.join(BD.ORDER), fill=(30, 30, 30)); y += 20
im.paste(Image.fromarray(row1), (0, y)); y += row1.shape[0] + 10
im.paste(Image.fromarray(row2), (0, y)); y += row2.shape[0] + 10
d.text((4, y), 'Antes (folha anterior): s / se / ne / n', fill=(30, 30, 30)); y += 20
im.paste(Image.fromarray(ca), (0, y)); y += ca.shape[0] + 4
d.text((4, y), 'Agora', fill=(30, 30, 30)); y += 20
im.paste(Image.fromarray(cb), (0, y))
im.save(r'C:/Users/Usuario/Dominium/previa_chefatura/batedor_parado_8dir_v2.png')
print(im.size)
