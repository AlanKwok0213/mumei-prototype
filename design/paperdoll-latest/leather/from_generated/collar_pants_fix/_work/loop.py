
import numpy as np
from PIL import Image
from scipy import ndimage
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
hk=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
rest=np.array(Image.open(base+'collar_pants_fix/_work/view/rest_hk_ov.png').convert('RGB'))
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
op=hk[...,3]>20
lab,n=ndimage.label(op)
print('components', n)
for i in range(1,n+1):
    ys,xs=np.where(lab==i)
    print(i, 'count', len(xs), 'bbox', xs.min(), ys.min(), xs.max(), ys.max())
# holes inside jerkin
filled=ndimage.binary_fill_holes(op)
holes=filled & ~op
labh,nh=ndimage.label(holes)
print('holes', nh)
for i in range(1,nh+1):
    ys,xs=np.where(labh==i)
    print('hole', i, 'count', len(xs), 'bbox', xs.min(), ys.min(), xs.max(), ys.max())
