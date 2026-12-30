
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
j=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
o=np.array(Image.open(base+'collar_pants_fix/_work/collar_over_v6.png').convert('RGBA'))
print('overlay opaque', int((o[...,3]>0).sum()), 'bbox', end=' ')
ys,xs=np.where(o[...,3]>0)
print(xs.min(), ys.min(), xs.max(), ys.max())
# tip pixels
for y in range(150,155):
    print(y, 'jer', [(x,int(j[y,x,3])) for x in range(322,328)], 'ov', [(x,int(o[y,x,3])) for x in range(322,328)])
