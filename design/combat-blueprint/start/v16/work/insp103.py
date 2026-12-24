
from PIL import Image
import numpy as np, cv2
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(int)
ims=[]
for k in ['japanese','european','chinese']:
    c=load(f'comp16_{k}.png')
    r,g,b,al=c[...,0],c[...,1],c[...,2],c[...,3]
    pur=(r>g+25)&(b>g+25)&(al>0)
    bg=(al<10).astype(np.uint8)
    n,lab=cv2.connectedComponents(bg)
    border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]]))); border.discard(0)
    outer=np.isin(lab,list(border))
    near=cv2.dilate(outer.astype(np.uint8),np.ones((7,7),np.uint8)).astype(bool)
    print(k,'purple',pur.sum(),'outer-edge purple',(pur&near).sum(),'interior purple',(pur&~near).sum(),'semi',((al>0)&(al<250)).sum())
    vis=(c[...,:3]*(al[...,None]/255)+np.array([255,0,255])*(1-al[...,None]/255)).astype(np.uint8)
    ims.append(vis)
