
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=Image.open(base+'_work/source.jpg').convert('RGB')
print('source size', src.size)
f0=Image.open(base+'collar_pants_fix/_work/v6f_00.png').convert('RGB')
print('frame size', f0.size)
# find content bbox of frame
a=np.array(f0)
mask=np.any(a<235, axis=2)
ys,xs=np.where(mask)
print('f0 bbox', xs.min(), ys.min(), xs.max(), ys.max())
s=np.array(src)
sm=np.any(s<235, axis=2)
sy,sx=np.where(sm)
print('src bbox', sx.min(), sy.min(), sx.max(), sy.max())
