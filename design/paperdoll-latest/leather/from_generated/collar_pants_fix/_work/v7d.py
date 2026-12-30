
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
for name in ['jerkin_collar_v7try.png','jerkin_collar_v8try.png']:
    im=np.array(Image.open(base+'collar_pants_fix/_work/'+name).convert('RGBA'))
    d=np.any(v6!=im, axis=2)
    ys,xs=np.where(d)
    print(name, 'diff', len(xs))
    for y,x in zip(ys,xs):
        print(' ',y,x,'v6',v6[y,x].tolist(),'new',im[y,x].tolist())
