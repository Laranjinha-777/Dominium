import pickle, numpy as np, os
from PIL import Image
d = pickle.load(open('troops_final.pkl', 'rb'))
ROOT = 'C:/Users/Usuario/Dominium/public/assets/unidades'
FLIP = {'se', 'ne'}   # arte de base olha para a esquerda nessas diagonais; o jogo quer baixo/cima-direita
PAD = 14
for t, anims in d.items():
    for a, dirs in anims.items():
        os.makedirs(f'{ROOT}/humanos_{t}/{a}', exist_ok=True)
        for dr, frames in dirs.items():
            out = []
            for f in frames:
                f = np.asarray(f).astype(np.uint8)
                if a != 'morrer':
                    big = np.zeros((72, 72, 4), np.uint8)
                    h = min(f.shape[0], 72 - PAD)
                    assert not f[h:, :, 3].any(), (t, a, dr, 'cortaria')
                    big[PAD:PAD + h] = f[:h]
                    f = big
                if dr in FLIP: f = f[:, ::-1]
                out.append(f)
            strip = np.concatenate(out, axis=1)
            p = f'{ROOT}/humanos_{t}/{a}/unit_humanos_{t}_{a}_{dr}.png'
            Image.fromarray(strip, 'RGBA').save(p)
            ys = np.nonzero(strip[..., 3].any(1))[0]
            print(p.split('/')[-1], strip.shape[1] // strip.shape[0], 'frames', 'rows', ys.min(), ys.max())
