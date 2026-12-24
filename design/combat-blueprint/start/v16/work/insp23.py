
from PIL import Image
import numpy as np, cv2
for k in ['japanese','european','chinese']:
    a=np.asarray(Image.open(f'comp6_{k}.png').convert('RGBA')).astype(int)
    H,W=a.shape[:2]
    al=a[...,3]
    solid=(al>128).astype(np.uint8)
    filled=solid.copy(); m2=np.zeros((H+2,W+2),np.uint8)
    inv=1-solid; ff=inv.copy(); cv2.floodFill(ff,m2,(0,0),0)
    holes=(ff>0)&(solid==0)
    n,lab,st,_=cv2.connectedComponentsWithStats(holes.astype(np.uint8),8)
    print(k,'holes',[(tuple(int(v) for v in st[i,:4]),int(st[i,4])) for i in range(1,n) if st[i,4]>3])
    # semi transparent pixels inside head
    semi=(al>8)&(al<200)
    print('  semi',semi[:int(H*0.3)].sum())
