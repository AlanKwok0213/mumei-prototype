
from PIL import Image
import numpy as np, cv2
for k in ['chinese','european','japanese']:
    w=np.load(f'p6_wa_{k}.npy').astype(int)
    c=np.asarray(Image.open(f'comp16_{k}.png').convert('RGBA')).astype(int)
    ys,xs=np.nonzero(c[...,3]>10); top=ys.min()
    band=np.zeros(c.shape[:2],bool); band[:top+110]=True
    wbg=w[...,3]<128
    dbg=cv2.distanceTransform(wbg.astype(np.uint8),cv2.DIST_L2,3)
    lum=c[...,:3].mean(2)
    hair=(c[...,3]>10)&band&(dbg>1.5)&(lum<110)
    print(k,'hair-outside',hair.sum())
    n,lab,st,_=cv2.connectedComponentsWithStats(hair.astype(np.uint8),8)
    for i in range(1,n):
        if st[i,4]>=2: print('  ',st[i].tolist())
    # also any comp pixel in band with dbg>3
    far=(c[...,3]>10)&band&(dbg>3)
    print('  far',far.sum())
