
from PIL import Image
import numpy as np, cv2
R='/workspace/mumei-combat-blueprint/start/'
def load(v,k): return np.asarray(Image.open(R+f'{v}/chars/char_{v}_{k}.png').convert('RGBA'))
def maskbbox(x):
    rgb=x[...,:3].astype(int); a=x[...,3]
    H=x.shape[0]
    dark=(rgb.max(2)<60)&(a>200)
    dark[int(H*0.28):]=False
    n,lab,st,_=cv2.connectedComponentsWithStats(dark.astype(np.uint8),8)
    i=1+np.argmax(st[1:,cv2.CC_STAT_AREA])
    return tuple(int(v) for v in st[i,:4]), int(st[i,4])
for k in ['japanese','european','chinese']:
  for v in ['v13','v15']:
    x=load(v,k); rgb=x[...,:3].astype(int); a=x[...,3]
    mag=(rgb[...,0]+rgb[...,2])/2-rgb[...,1]
    m=a>200
    print(v,k,maskbbox(x),'magenta',int(((mag>25)&m).sum()),'semi',int(((a>10)&(a<245)).sum()))
