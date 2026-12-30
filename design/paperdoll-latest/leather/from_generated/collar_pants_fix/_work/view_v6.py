
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
v5=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v5.png').convert('RGBA'))
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
ov=np.array(Image.open(base+'collar_pants_fix/_work/collar_over_v5.png').convert('RGBA'))
print('diff v5 v6', int(np.any(v5!=v6, axis=2).sum()))
ys,xs=np.where(np.any(v5!=v6, axis=2))
print('diff bbox', xs.min(), ys.min(), xs.max(), ys.max(), 'count', len(xs))
print('overlay opaque', int((ov[...,3]>0).sum()), 'bbox', end=' ')
oy,ox=np.where(ov[...,3]>0)
print(ox.min(), oy.min(), ox.max(), oy.max())

def comp(arr):
    bg=np.full(arr.shape[:2]+(3,), 235, np.uint8)
    a=arr[...,3:4].astype(np.float32)/255.0
    return (arr[...,:3].astype(np.float32)*a + bg*(1-a)).astype(np.uint8)

box=(312,128,450,320)
x0,y0,x1,y1=box
s=src[y0:y1,x0:x1]
c=comp(v6)[y0:y1,x0:x1]
gap=np.full((y1-y0,4,3),200,np.uint8)
both=np.concatenate([s,gap,c],axis=1)
Image.fromarray(both).resize((both.shape[1]*3, both.shape[0]*3), Image.NEAREST).save(base+'collar_pants_fix/_work/view/v6_full.png')
print('saved')
