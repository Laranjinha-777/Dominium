import sys
from PIL import Image
# uso: quadros.py SAIDA.png ZOOM tira.png y0 y1  -> os 8 quadros lado a lado, recortados na altura
out, Z, p, y0, y1 = sys.argv[1], int(sys.argv[2]), sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
im = Image.open(p).convert('RGBA'); w = im.width // 8
T = Image.new('RGBA', ((w + 2) * 8, y1 - y0), (126, 160, 84, 255))
for f in range(8): T.alpha_composite(im.crop((f * w, y0, f * w + w, y1)), (f * (w + 2), 0))
T.resize((T.width * Z, T.height * Z), Image.NEAREST).save(out)
