import numpy as np, roman_hold2 as RH
from PIL import Image
BG=(236,232,220,255)
D=['s','se','e','ne','n']
fr=[RH.idle(d) for d in D]; fr=fr+[fr[i][:, ::-1] for i in (3,2,1)]
allm=np.any([f[...,3]>0 for f in fr],axis=0); ys,xs=np.where(allm)
tiles=[f[ys.min():ys.max()+1, xs.min():xs.max()+1] for f in fr]
W=tiles[0].shape[1]+2; H=tiles[0].shape[0]
c=Image.new('RGBA',(W*len(tiles),H),BG)
for k,t in enumerate(tiles): c.alpha_composite(Image.fromarray(np.ascontiguousarray(t)),(k*W,0))
c.resize((c.width*7,c.height*7),Image.NEAREST).save('hz.png')
