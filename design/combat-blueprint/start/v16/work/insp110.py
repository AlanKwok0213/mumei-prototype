
from PIL import Image
import numpy as np, cv2
for k in ['chinese','european','japanese']:
    w=np.load(f'p6_wa_{k}.npy').astype(int)
    c=np.asarray(Image.open(f'comp16_{k}.png').convert('RGBA')).astype(int)
    wa=w[...,3]>40
    ca=c[...,3]>10
    outside=ca & ~cv2.dilate(wa.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)
    ys=np.nonzero(outside.any(1))[0]
    print(k,'outside',outside.sum(), 'rows', ys.min() if len(ys) else None, ys.max() if len(ys) else None)
    n,lab,st,_=cv2.connectedComponentsWithStats(outside.astype(np.uint8))
    for i in range(1,n):
        if st[i,4]>=4: print('  comp',st[i].tolist())
