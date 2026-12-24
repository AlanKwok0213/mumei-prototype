
from PIL import Image
import numpy as np, cv2
R='/workspace/mumei-combat-blueprint/start/'
def load(v,k): return np.asarray(Image.open(R+f'{v}/chars/char_{v}_{k}.png').convert('RGBA'))
def eyes15(x):
    rgb=x[...,:3].astype(int); a=x[...,3]; H=x.shape[0]
    w=(rgb.min(2)>170)&(a>200); w[int(H*0.25):]=False
    n,lab,st,cen=cv2.connectedComponentsWithStats(w.astype(np.uint8),8)
    idx=sorted(range(1,n),key=lambda i:-st[i,4])[:2]
    return [tuple(np.round(cen[i],1)) for i in idx], [tuple(int(v) for v in st[i,:4]) for i in idx]
for k in ['japanese','european','chinese']:
    print('v15',k,eyes15(load('v15',k)))
    x=load('v13',k); rgb=x[...,:3].astype(int); a=x[...,3]; H=x.shape[0]
    dark=(rgb.max(2)<45)&(a>200); dark[int(H*0.25):]=False
    n,lab,st,cen=cv2.connectedComponentsWithStats(dark.astype(np.uint8),8)
    idx=sorted(range(1,n),key=lambda i:-st[i,4])[:3]
    print('v13',k,[(tuple(int(v) for v in st[i,:4]),int(st[i,4])) for i in idx])
