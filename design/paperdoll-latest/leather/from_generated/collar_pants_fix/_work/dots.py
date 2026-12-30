import numpy as np
from PIL import Image
pel=np.array(Image.open('parts/leather_trousers_pelvis_briefs.png').convert('RGBA'))
ext=np.array(Image.open('collar_pants_fix/_work/pelvis_ext.png').convert('RGBA'))
src=np.array(Image.open('collar_fix/_work/src_on_jerkin.png').convert('RGB'))
# find light pixels
for y in range(350,385):
    xs=[]
    for x in range(330,450):
        if ext[y,x,3]>20 and ext[y,x,:3].astype(int).mean()>160:
            xs.append((x, tuple(int(v) for v in ext[y,x]), tuple(int(v) for v in src[y,x]), int(pel[y,x,3])))
    if xs:
        print(y, xs[:12], 'n', len(xs))
print('pel alpha unique', np.unique(pel[...,3])[:20], '...', np.unique(pel[...,3])[-5:])
