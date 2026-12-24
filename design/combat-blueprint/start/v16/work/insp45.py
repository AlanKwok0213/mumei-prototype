
from PIL import Image
import numpy as np, cv2
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(int)
for k,src in [('japanese','comp6'),('european','comp7'),('chinese','comp7')]:
    c=load(f'{src}_{k}.png')
    v=load(R+f'v15/chars/char_v15_{k}.png'); vp=np.zeros_like(c); vp[40:]=v
    wa=np.load(f'p6_wa_{k}.npy').astype(int)
    print('==',k)
    if k=='european':
        for y in range(70,110,4):
            print(y,' '.join(f'{x}:'+','.join(map(str,c[y,x])) for x in range(190,240,6)))
    # eyes region
    wh=(vp[...,:3].min(2)>200)&(vp[...,3]>200)
    ys,xs=np.where(wh)
    print('white eyes bbox', xs.min(),xs.max(),ys.min(),ys.max(), 'changed', int((np.abs(c-vp).sum(2)[wh]>10).sum()), 'of', wh.sum())
