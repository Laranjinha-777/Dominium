import sys
from PIL import Image
# usage: cmp.py name scale dirA dirB ...  -> out4/c_<name>.png (frame 0 of each dir side by side)
n, sc, dirs = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
ims=[]
for d in dirs:
    im=Image.open(f'{d}/bld_humanos_{n}.png'); w=im.width//8
    ims.append(im.crop((0,0,w,im.height)))
H=max(i.height for i in ims)+4
W=Image.new('RGBA',(sum(i.width+6 for i in ims),H),(126,160,84,255)); x=0
for im in ims: W.alpha_composite(im,(x,H-im.height-2)); x+=im.width+6
W.resize((W.width*sc,W.height*sc),Image.NEAREST).save(f'out4/c_{n}.png')
