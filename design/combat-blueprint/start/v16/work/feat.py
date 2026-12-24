
from PIL import Image
import numpy as np, cv2
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(int)
for k in ['japanese','european','chinese']:
  for v in ['v13','v15']:
    x=load(R+f'{v}/chars/char_{v}_{k}.png'); rgb=x[...,:3]; a=x[...,3]; H=x.shape[0]
    dark=((rgb.max(2)<40)&(a>200)).astype(np.uint8); dark[int(H*0.24):]=0
    dark=cv2.morphologyEx(dark,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
    n,lab,st,cen=cv2.connectedComponentsWithStats(dark,8)
    i=1+np.argmax(st[1:,4])
    mk=(lab==i).astype(np.uint8)
    # fill holes
    ff=mk.copy(); h,w=mk.shape; m2=np.zeros((h+2,w+2),np.uint8)
    inv=1-ff
    cv2.floodFill(inv,m2,(0,0),0)
    filled=mk|inv
    ys,xs=np.where(filled>0)
    print(v,k,'mask bbox',xs.min(),ys.min(),xs.max(),ys.max(),'cen',round(xs.mean(),1),round(ys.mean(),1))
    if v=='v15':
        w_=(rgb.min(2)>170)&(a>200); w_[int(H*0.25):]=False
        n2,l2,s2,c2=cv2.connectedComponentsWithStats(w_.astype(np.uint8),8)
        idx=sorted(range(1,n2),key=lambda j:-s2[j,4])[:2]
        print('   eyes',[tuple(np.round(c2[j],1)) for j in sorted(idx,key=lambda j:c2[j][0])])
    else:
        lum=rgb.mean(2)
        inner=cv2.erode(filled,np.ones((9,9),np.uint8))>0
        s=(lum>38)&inner
        n2,l2,s2,c2=cv2.connectedComponentsWithStats(s.astype(np.uint8),8)
        idx=sorted(range(1,n2),key=lambda j:-s2[j,4])[:5]
        print('   slits',[(tuple(int(q) for q in s2[j,:4]),int(s2[j,4]),tuple(np.round(c2[j],1))) for j in idx])
