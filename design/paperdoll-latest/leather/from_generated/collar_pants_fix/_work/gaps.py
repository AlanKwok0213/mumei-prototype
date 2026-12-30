
import os, sys
os.chdir('/workspace/paperdoll_1228/leather_parts_1230/from_generated')
import numpy as np
from PIL import Image
from scipy import ndimage

for i in (0,4,8,12):
    im=np.array(Image.open(f'collar_pants_fix/_work/ord_new_{i:02d}.png').convert('RGB')).astype(int)
    bg=(np.abs(im-242).sum(2)<12)
    # background components
    lab,n=ndimage.label(bg)
    # border labels
    border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))
    holes=[]
    for k in range(1,n+1):
        if k in border: continue
        ys,xs=np.where(lab==k)
        if len(ys)<3: continue
        holes.append((len(ys), int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())))
    holes.sort(reverse=True)
    print('frame', i, 'enclosed bg holes', holes[:12])

    # pale pixels that are not bg but very light, inside lower body
    lum=im.mean(2)
    pale=(lum>180)&(~bg)
    # restrict to legs y 430-700
    sub=pale[430:700,220:560]
    print('  pale light pixels in lower crop', int(sub.sum()))
