import numpy as np, sys, roman_anim3 as A3
from PIL import Image
BG=(236,232,220,255)
tiles=[]
for d in sys.argv[2].split(','):
    fr=getattr(A3,sys.argv[1])(d)
    for i in map(int,sys.argv[3].split(',')):
        f=fr[i]; tiles.append(f)
allm=np.any([t[...,3]>0 for t in tiles],axis=0); ys,xs=np.where(allm)
tiles=[t[ys.min():ys.max()+1, xs.min():xs.max()+1] for t in tiles]
W=tiles[0].shape[1]+2; H=tiles[0].shape[0]
c=Image.new('RGBA',(W*len(tiles),H),BG)
for k,t in enumerate(tiles): c.alpha_composite(Image.fromarray(np.ascontiguousarray(t)),(k*W,0))
c.resize((c.width*int(sys.argv[4]),c.height*int(sys.argv[4])),Image.NEAREST).save('hz.png')
