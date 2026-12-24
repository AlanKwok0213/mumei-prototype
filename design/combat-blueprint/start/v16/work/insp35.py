
from PIL import Image
import numpy as np, cv2
R='/workspace/mumei-combat-blueprint/start/'
k='japanese'
c=np.asarray(Image.open(f'comp6_{k}.png').convert('RGBA')).astype(int)
# purple pixels
rgb=c[...,:3]; pur=(rgb[...,0]>rgb[...,1]+20)&(rgb[...,2]>rgb[...,1]+20)&(c[...,3]>8)
pur[400:]=False
ys,xs=np.where(pur)
print('purple',len(ys))
for i in np.linspace(0,len(ys)-1,30).astype(int):
    y,x=ys[i],xs[i]
    print(y,x,c[y,x].tolist())
