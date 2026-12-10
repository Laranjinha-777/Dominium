import sys
from PIL import Image
out = sys.argv[1]; names = sys.argv[2:]
ims = [Image.open(f'{out}/bld_humanos_{n}.png') if n not in ('quartel','casa','centro','serraria','mineracao','moinho') else Image.open(f'C:/Users/Usuario/Dominium/public/assets/predios/bld_humanos_{n}.png') for n in names]
H = max(i.height for i in ims) + 6
frames = []
for f in range(8):
    W = Image.new('RGBA', (sum(i.width // 8 + 8 for i in ims), H), (126, 160, 84, 255)); x = 0
    for im in ims:
        w = im.width // 8
        W.alpha_composite(im.crop((f * w, 0, f * w + w, im.height)), (x, H - im.height - 3)); x += w + 8
    frames.append(W.resize((W.width * 4, W.height * 4), Image.NEAREST))
frames[0].save(f'{out}/prev0.png'); frames[2].save(f'{out}/prev2.png')
frames[0].save(f'{out}/prev.gif', save_all=True, append_images=frames[1:], duration=125, loop=0, disposal=2)
