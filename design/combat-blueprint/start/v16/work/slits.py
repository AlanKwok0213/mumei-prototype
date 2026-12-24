
from PIL import Image
import numpy as np, cv2
R='/workspace/mumei-combat-blueprint/start/'
for k in ['japanese','european','chinese']:
    x=np.asarray(Image.open(R+f'v13/chars/char_v13_{k}.png').convert('RGBA')).astype(int)
    rgb=x[...,:3]; a=x[...,3]
    lum=rgb.mean(2)
    # slits: inside mask, brighter than surrounding black, not skin (skin is orange)
    m=(lum>45)&(lum<170)&(a>200)&(rgb[...,2]>rgb[...,0]-25)
    m[260:]=False
    n,lab,st,cen=cv2.connectedComponentsWithStats(m.astype(np.uint8),8)
    idx=sorted(range(1,n),key=lambda i:-st[i,4])[:6]
    print(k,[(tuple(int(v) for v in st[i,:4]),int(st[i,4]),tuple(np.round(cen[i],1))) for i in idx])
