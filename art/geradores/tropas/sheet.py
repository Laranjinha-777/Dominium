import numpy as np, sys
from PIL import Image
import roman as R, roman_anim3 as A3
BG=(236,232,220,255)
def sheet(rows, path, S=6):
    h=max(f.shape[0] for r in rows for f in r); w=max(f.shape[1] for r in rows for f in r)
    n=max(len(r) for r in rows)
    c=Image.new('RGBA',((w+2)*n,(h+2)*len(rows)),BG)
    for j,r in enumerate(rows):
        for k,f in enumerate(r):
            c.alpha_composite(Image.fromarray(f),(k*(w+2),j*(h+2)))
    c=c.resize((c.width*S,c.height*S),Image.NEAREST); c.save(path)
def crop(fr):
    ys,xs=np.where(np.any([f[...,3]>0 for f in fr],axis=0))
    return [f[ys.min():ys.max()+1, xs.min():xs.max()+1] for f in fr]
which=sys.argv[1]
D=['s','se','e','ne','n']
if which=='walk':
    sheet([crop(A3.walk(d)) for d in D],'walk_sheet.png',5)
else:
    sheet([crop(A3.attack(d)) for d in D],'atk_sheet.png',4)
