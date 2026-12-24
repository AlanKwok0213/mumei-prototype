
from PIL import Image
import numpy as np
for k in ['european','chinese']:
    for src in ['comp16',]:
        c=np.asarray(Image.open(f'{src}_{k}.png').convert('RGBA')).astype(int)
    ys,xs=np.nonzero(c[...,3]>10); top=ys.min()
    print(k,'top',top)
    for y in range(top-2, top+22):
        cols=np.nonzero(c[y,:,3]>10)[0]
        segs=[]
        for x in cols:
            r,g,b,a=c[y,x]
            segs.append(f"{x}:{r},{g},{b},{a}")
        print(y,' '.join(segs))
