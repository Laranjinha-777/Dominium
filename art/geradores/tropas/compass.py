import numpy as np, sys, roman_attack2 as RA
from PIL import Image
BG=(236,232,220,255)
k=int(sys.argv[1]) if len(sys.argv)>1 else 4
D=['s','se','e','ne','n']
fr={d:RA.attack(d)[k] for d in D}
fr['sw']=fr['se'][:, ::-1]; fr['w']=fr['e'][:, ::-1]; fr['nw']=fr['ne'][:, ::-1]
pos={'nw':(0,0),'n':(1,0),'ne':(2,0),'w':(0,1),'e':(2,1),'sw':(0,2),'s':(1,2),'se':(2,2)}
allm=np.any([f[...,3]>0 for f in fr.values()],axis=0); ys,xs=np.where(allm)
W=xs.max()-xs.min()+3; H=ys.max()-ys.min()+3
c=Image.new('RGBA',(W*3,H*3),BG)
for d,(cx,cy) in pos.items():
    t=fr[d][ys.min():ys.max()+1, xs.min():xs.max()+1]
    c.alpha_composite(Image.fromarray(np.ascontiguousarray(t)),(cx*W,cy*H))
c.resize((c.width*4,c.height*4),Image.NEAREST).save(sys.argv[2] if len(sys.argv)>2 else 'hz.png')
