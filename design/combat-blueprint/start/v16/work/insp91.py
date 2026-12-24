
from PIL import Image
import numpy as np
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(int)
for k in ['japanese','european','chinese']:
    w=np.load(f'p6_wa_{k}.npy').astype(int)
    v=load(R+f'v15/chars/char_v15_{k}.png'); vp=np.zeros_like(w); vp[40:]=v
    white=(vp[...,:3].min(2)>170)&(vp[...,3]>200)
    ys,xs=np.where(white[:350])
    print(k,'white bbox',xs.min(),xs.max(),ys.min(),ys.max(),len(xs))
    # slit darkness in wa near eyes: print mean of wa in eye box
    y0,y1,x0,x1=ys.min()-6,ys.max()+6,xs.min()-6,xs.max()+6
    sub=w[y0:y1,x0:x1,:3].mean(2)
    print('   wa eye box mean',sub.mean().round(1),'max',sub.max().round(1))
