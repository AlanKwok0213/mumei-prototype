
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
hk=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_sidemask.png').convert('RGBA'))
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB')).astype(int)
m=np.load(base+'collar_pants_fix/_work/leather_mask.npy')
yy,xx=np.mgrid[0:768,0:768]
# skin: source bright-ish peach, not leather mask
skin=(src[...,0]>150)&(src[...,0]>src[...,2]+25)&(src[...,1]>110)&(~m)
cand=(hk[...,3]>20)&skin&(yy<190)&(yy>130)
print('skin-like jerkin collar pixels', int(cand.sum()))
ys,xs=np.where(cand)
for y,x in zip(ys,xs):
    print(f'{x},{y} a{int(hk[y,x,3])} src{tuple(int(v) for v in src[y,x])} j{tuple(int(v) for v in hk[y,x,:3])}')
