import sys
from PIL import Image, ImageDraw, ImageFont
# uso: previa_rotulada.py SAIDA ZOOM tira.png=rotulo ...   -> grava SAIDA.png e SAIDA.gif
out = sys.argv[1]; Z = int(sys.argv[2]); items = sys.argv[3:]
ims, labels = [], []
for it in items:
    p, lab = it.split('=')
    ims.append(Image.open(p).convert('RGBA')); labels.append(lab)
H = max(i.height for i in ims) + 6
try: font = ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf', 8 * Z // 2 + 6)
except Exception: font = ImageFont.load_default()
frames = []
for f in range(8):
    W = Image.new('RGBA', (sum(i.width // 8 + 10 for i in ims), H), (126, 160, 84, 255)); x = 0; xs = []
    for im in ims:
        w = im.width // 8
        W.alpha_composite(im.crop((f * w, 0, f * w + w, im.height)), (x + 5, H - im.height - 3)); xs.append((x, w + 10)); x += w + 10
    B = W.resize((W.width * Z, W.height * Z), Image.NEAREST)
    C = Image.new('RGBA', (B.width, B.height + 10 * Z), (40, 34, 44, 255)); C.alpha_composite(B, (0, 0))
    g = ImageDraw.Draw(C)
    for (x0, w), lab in zip(xs, labels):
        tw = g.textlength(lab, font=font)
        g.text((x0 * Z + (w * Z - tw) / 2, B.height + 2 * Z), lab, fill=(240, 230, 210), font=font)
    frames.append(C.convert('RGB'))
frames[0].save(out + '.png')
frames[0].save(out + '.gif', save_all=True, append_images=frames[1:], duration=125, loop=0)
print(frames[0].size)
