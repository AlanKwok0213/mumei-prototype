
import numpy as np
from PIL import Image
import os
print(sorted(os.listdir('.')))
for f in ['jp_ab2_cut.png','eu_ab1_cut.png','cn_ab2_cut.png']:
    im=np.asarray(Image.open(f).convert('RGBA')); a=im[...,3]
    ys,xs=np.where(a>10); print(f, im.shape, xs.min(),xs.max(),ys.min(),ys.max())
    top=ys.min()
    for fr in [0.03,0.08,0.12,0.16,0.2,0.25,0.3]:
        r=int(top+fr*(ys.max()-top)); xx=np.where(a[r]>10)[0]
        print('  ',fr,r,xx.min() if len(xx) else None, xx.max() if len(xx) else None)
