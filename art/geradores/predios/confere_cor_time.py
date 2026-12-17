from PIL import Image; import glob, numpy as np, os, sys
from collections import Counter
# uso: confere_cor_time.py PASTA  -> lista as tiras com pixels quase magenta colados na cor do time
# (o jogo só recolore os 4 tons exatos; o que fugir deles fica rosa na tela)
T=np.array([(96,0,96),(176,0,176),(255,0,255),(255,128,255)])
for p in sorted(glob.glob(sys.argv[1]+'/*.png')):
    a=np.array(Image.open(p).convert('RGBA')).astype(int); op=a[...,3]>40
    r,g,b=a[...,0],a[...,1],a[...,2]
    d=np.abs(a[...,None,:3]-T).sum(-1).min(-1); team=(d<=24)&op
    mag=(r-g>70)&(b-g>70)&(np.abs(r-b)<70)&~team&op
    # vizinho de pixel do time (8-viz)
    n=np.zeros_like(team)
    for dy in(-1,0,1):
        for dx in(-1,0,1): n|=np.roll(np.roll(team,dy,0),dx,1)
    sus=mag&n
    if sus.sum()>6:
        c=Counter(map(tuple,a[sus][:,:3])); print(os.path.basename(p), int(mag.sum()), int(sus.sum()), c.most_common(5))
