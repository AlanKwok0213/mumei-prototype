
from PIL import Image
import numpy as np, cv2
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(np.float32)
def fill_holes(m):
    inv=(1-m).astype(np.uint8); m2=np.zeros((m.shape[0]+2,m.shape[1]+2),np.uint8)
    cv2.floodFill(inv,m2,(0,0),0)
    return (m|inv).astype(np.uint8)
for k,src in [('japanese','comp6'),('european','comp7'),('chinese','comp7')]:
    c=load(f'{src}_{k}.png'); wa=np.load(f'p6_wa_{k}.npy')
    H,W=c.shape[:2]
    sil=fill_holes((wa[...,3]>40).astype(np.uint8))>0
    inner=cv2.erode(sil.astype(np.uint8),np.ones((5,5),np.uint8))>0
    yy=np.arange(H)[:,None]
    hole=inner&(c[...,3]<200)&(yy<0.30*H)
    n,lab,st,_=cv2.connectedComponentsWithStats(hole.astype(np.uint8),8)
    print(k,[(int(st[i,0]),int(st[i,1]),int(st[i,2]),int(st[i,3]),int(st[i,4])) for i in range(1,n) if st[i,4]>3])
    # semi alpha counts
    sa=(c[...,3]>10)&(c[...,3]<245)
    print(' semi',int(sa[:int(0.3*H)].sum()), 'semi all', int(sa.sum()))
