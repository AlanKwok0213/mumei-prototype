
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
hk=np.array(Image.open(base+'collar_pants_fix/_work/hkf_00.png').convert('RGB'))
print('hk', hk.shape, 'src', src.shape)
# find character bbox in hk
d=np.abs(hk.astype(int)-242).sum(2)
ys,xs=np.where(d>30)
print('hk bbox', xs.min(), xs.max(), ys.min(), ys.max())
d2=np.abs(src.astype(int)-src[5,5].astype(int)).sum(2)
ys,xs=np.where(d2>30)
print('src bbox', xs.min(), xs.max(), ys.min(), ys.max(), 'bg', src[5,5])
Image.fromarray(hk).save(base+'collar_pants_fix/_work/view/hk_full.png')
