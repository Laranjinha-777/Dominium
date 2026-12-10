import sys, pickle
SP = r"C:/Users/Usuario/Dominium/art/geradores/tropas/dados"
sys.path.insert(0, SP)
import troops
import numpy as np
from PIL import Image, ImageDraw
import batedor_se as BS
from sheet import show
from grass import on_grass
new, grip, proj = BS.compose()
old = pickle.load(open(SP + "/se_idle0.pkl", "rb"))
prof = pickle.load(open(SP + "/idle14.pkl", "rb"))[0]
pickle.dump(new, open(SP + "/se_idle_v2.pkl", "wb"))
# zoom no conjunto
Image.fromarray(show(new, 8)).save(SP + "/se_v6z.png")
# antes/depois: perfil aprovado | 'se' antes | 'se' agora, a 5x; embaixo no gramado 1x e 2x
S = 5
cells = [show(f, S) for f in (prof, old, new)]
gap = 12
top = np.full((64 * S + 40, 3 * 64 * S + 2 * gap, 4), 255, np.uint8)
for i, c in enumerate(cells): top[40:, i * (64 * S + gap): i * (64 * S + gap) + 64 * S] = c
g1 = [on_grass(f, 1) for f in (prof, old, new)]
g2 = [on_grass(f, 2) for f in (prof, old, new)]
row = np.full((128 + 16, top.shape[1], 3), 255, np.uint8)
x = 0
for a in g1: row[32:96, x:x + 64] = a; x += 72
x += 16
for a in g2: row[8:136, x:x + 128] = a; x += 136
im = Image.new("RGB", (top.shape[1], top.shape[0] + row.shape[0] + 30), "white")
im.paste(Image.fromarray(top[..., :3]), (0, 0)); im.paste(Image.fromarray(row), (0, top.shape[0] + 30))
d = ImageDraw.Draw(im)
for i, t in enumerate(("Perfil (aprovado)", "Diagonal 'se' - antes", "Diagonal 'se' - agora")):
    d.text((i * (64 * S + gap) + 8, 12), t, fill=(30, 30, 30))
d.text((8, top.shape[0] + 10), "No gramado: tamanho do jogo (1x) e 2x", fill=(30, 30, 30))
im.save(r"C:/Users/Usuario/Dominium/previa_chefatura/batedor_se_parado_v2.png")
print("ok")
