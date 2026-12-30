
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
for i in (0,4,8,12):
    im=np.array(Image.open(base+f'collar_pants_fix/_work/v6f_{i:02d}.png').convert('RGB')).astype(int)
    # dark leather
    lum=im.mean(2)
    dark=(lum<90)&(im[...,0]>im[...,2])
    ys,xs=np.where(dark)
    print(i, 'dark bbox', xs.min(), ys.min(), xs.max(), ys.max(), 'count', len(xs))
    # top of dark
    for y in range(ys.min(), ys.min()+8):
        xx=np.where(dark[y])[0]
        if len(xx):
            print('  y', y, 'x', xx.min(), xx.max())
