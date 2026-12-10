import sys, pickle
sys.path.insert(0, r"C:/Users/Usuario/Dominium/art/geradores/tropas/dados")
import troops
import numpy as np
import batedor_se as BS
import batedor_r3 as B
import helmet3d as HH
from sheet import sheet

def cheek(f):
    px = {}
    for y in range(17, 21):
        px[(19, y)] = B.SC[2] if y < 20 else B.SC[1]
        px[(20, y)] = B.SC[4] if y == 17 else B.SC[3] if y < 20 else B.SC[2]
    HH.paint(f, px)

old_fn = BS.helmet_se
outs = []
f, *_ = BS.rider_se(); outs.append(f)
for kw in (dict(yaw=35, crest_k=0.8), dict(yaw=42, crest_k=0.8), dict(yaw=50, crest_k=0.8), dict(yaw=42, crest_k=0.65)):
    def hf(f, kw=kw):
        HH.paint(f, HH.render('se', (24.0, 15.0), **kw)); cheek(f)
    BS.helmet_se = hf
    f, *_ = BS.rider_se(); outs.append(f)
BS.helmet_se = old_fn
sheet(outs, r"C:/Users/Usuario/Dominium/art/geradores/tropas/dados/helm_try4.png", S=9, per_row=5, crop=(12, 0, 38, 26))
print('ok')
