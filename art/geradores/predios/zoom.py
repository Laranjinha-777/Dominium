import sys
from PIL import Image
out, name, f = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 0
im = Image.open(f'{out}/bld_humanos_{name}.png'); w = im.width // 8
W = Image.new('RGBA', (w, im.height), (126, 160, 84, 255)); W.alpha_composite(im.crop((f * w, 0, f * w + w, im.height)))
W.resize((w * 7, im.height * 7), Image.NEAREST).save(f'{out}/z_{name}.png')
