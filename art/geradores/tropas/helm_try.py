import sys, pickle
sys.path.insert(0, r"C:/Users/Usuario/Dominium/art/geradores/tropas/dados")
import troops
import numpy as np
import batedor_se as BS
import helmet3d as HH
from sheet import sheet
old_fn = BS.helmet_se
old, _, _ = BS.compose()
outs = [old]
for anc in ((24.0, 14.0), (24.0, 13.0), (23.0, 13.0)):
    BS.helmet_se = lambda f, anc=anc: HH.paint(f, HH.render('se', anc))
    c, _, _ = BS.compose()
    outs.append(c)
BS.helmet_se = old_fn
pickle.dump(outs, open(r"C:/Users/Usuario/Dominium/art/geradores/tropas/dados/helm_try.pkl", "wb"))
sheet(outs, r"C:/Users/Usuario/Dominium/art/geradores/tropas/dados/helm_try2.png", S=6, per_row=4, crop=(10, 0, 50, 40))
print("ok")
