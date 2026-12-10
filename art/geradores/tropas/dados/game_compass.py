import numpy as np
from PIL import Image
ROOT = 'C:/Users/Usuario/Dominium/public/assets/unidades'
MIRROR = {'w': 'e', 'sw': 'se', 'nw': 'ne'}
DIRS = ['e', 'se', 's', 'sw', 'w', 'nw', 'n', 'ne']
ANIMS = ['parado', 'andar', 'atacar', 'morrer']
def strip(t, a, d):
    src = MIRROR.get(d, d)
    im = np.asarray(Image.open(f'{ROOT}/humanos_{t}/{a}/unit_humanos_{t}_{a}_{src}.png').convert('RGBA'))
    fw = im.shape[0]; n = im.shape[1] // fw
    fr = [im[:, i*fw:(i+1)*fw] for i in range(n)]
    if d in MIRROR: fr = [f[:, ::-1] for f in fr]
    return fr
def foot(fr):
    return max(np.nonzero(f[..., 3].any(1))[0].max() for f in fr)
CW, CH, GROUND = 64, 58, 50
for t in ['lanceiro', 'arqueiro']:
    S = {(a, d): strip(t, a, d) for a in ANIMS for d in DIRS}
    walkfoot = {d: foot(S['andar', d]) for d in DIRS}
    out = []
    for k in range(30):
        W = Image.new('RGBA', (CW*8, CH*4), (126, 160, 84, 255))
        for r, a in enumerate(ANIMS):
            for c, d in enumerate(DIRS):
                fr = S[a, d]; fw = fr[0].shape[0]
                if a == 'morrer':
                    f0 = np.nonzero(fr[0][..., 3].any(1))[0].max()
                    ft = min(foot(fr), f0 + 2); i = min(k, len(fr)-1)
                else:
                    ft = foot(fr)
                    if a in ('parado', 'atacar'): ft = min(ft, walkfoot[d])
                    i = k % len(fr)
                W.alpha_composite(Image.fromarray(np.ascontiguousarray(fr[i]), 'RGBA'), (c*CW + CW//2 - fw//2, r*CH + GROUND - ft))
        out.append(W.resize((W.width*2, W.height*2), Image.NEAREST))
    out[0].save(f'C:/Users/Usuario/Dominium/previa_chefatura/{t}_jogo_8dir.gif', save_all=True, append_images=out[1:], duration=[90]*29+[1200], loop=0, disposal=2)
    out[12].save(f'{t}_compass.png')
print('ok')
