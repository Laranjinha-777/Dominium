import sys, pickle
SP = r"C:/Users/Usuario/Dominium/art/geradores/tropas/dados"
sys.path.insert(0, SP)
import troops, numpy as np
from PIL import Image, ImageDraw
import batedor_se as BS
from sheet import show
from grass import on_grass
new, grip, proj = BS.compose()
pickle.dump(new, open(SP + "/se_idle_v2.pkl", "wb"))
prof = pickle.load(open(SP + "/idle14.pkl", "rb"))[0]
oldp = np.array(Image.open(SP + "/se_parado_v1_preview.png").convert("RGB"))
old5 = oldp[0:320, 336:656]                      # célula 5x da 1ª versão (a que você viu)
old2 = oldp[336:464, 136:264]                    # no gramado 2x
old1 = oldp[474:538, 72:136]                     # no gramado 1x
S = 5; gap = 16; LBL = 34
cells = [show(prof, S)[..., :3], old5, show(new, S)[..., :3]]
W = 3 * 64 * S + 2 * gap
H = LBL + 64 * S + 34 + 136
im = Image.new("RGB", (W, H), "white")
for i, c in enumerate(cells): im.paste(Image.fromarray(np.ascontiguousarray(c)), (i * (64 * S + gap), LBL))
y = LBL + 64 * S + 34
g1 = [on_grass(prof, 1), old1, on_grass(new, 1)]
g2 = [on_grass(prof, 2), old2, on_grass(new, 2)]
x = 0
for a in g1: im.paste(Image.fromarray(np.ascontiguousarray(a)), (x, y + 36)); x += 72
x += 24
for a in g2: im.paste(Image.fromarray(np.ascontiguousarray(a)), (x, y)); x += 136
d = ImageDraw.Draw(im)
for i, t in enumerate(("Perfil (aprovado)", "Diagonal 'se' - antes", "Diagonal 'se' - agora")):
    d.text((i * (64 * S + gap) + 6, 10), t, fill=(30, 30, 30))
d.text((6, LBL + 64 * S + 10), "No gramado, na ordem perfil / antes / agora: tamanho do jogo (1x) e 2x", fill=(30, 30, 30))
im.save(r"C:/Users/Usuario/Dominium/previa_chefatura/batedor_se_parado_v2.png")
print("ok", im.size)
