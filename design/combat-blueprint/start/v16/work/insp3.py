
from PIL import Image
import numpy as np
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(int)
for k in ['japanese','european','chinese']:
  for nm,p in [('v15',R+f'v15/chars/char_v15_{k}.png'),('v13',R+f'v13/chars/char_v13_{k}.png'),('wa',f'wa_{k}.png'),('c4',f'comp4_{k}.png')]:
    a=load(p); H=a.shape[0]
    reg=a[:int(H*0.28)]
    rgb=reg[...,:3]; al=reg[...,3]
    mag=(rgb[...,0]+rgb[...,2])/2-rgb[...,1]
    edge=(al>10)&(al<245)
    m=edge&(mag>25)&(rgb[...,0]>rgb[...,1]+15)&(rgb[...,2]>rgb[...,1]+15)
    print(k,nm,'edge px',edge.sum(),'magenta-ish edge px',m.sum(), 'semi px in head', edge.sum())
