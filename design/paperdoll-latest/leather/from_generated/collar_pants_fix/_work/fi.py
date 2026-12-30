
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
fi=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_far_i.png').convert('RGBA'))
d=np.any(v6!=fi, axis=2)
ys,xs=np.where(d)
print('diff', len(xs), 'bbox', xs.min(), xs.max(), ys.min(), ys.max())
for y,x in zip(ys,xs):
    print(y,x,'v6',v6[y,x].tolist(),'i',fi[y,x].tolist())
bg=np.full(v6.shape[:2]+(3,),235,np.uint8)
def comp(im):
    a=im[...,3:4].astype(np.float32)/255
    return (im[...,:3].astype(np.float32)*a+bg*(1-a)).astype(np.uint8)
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
box=(388,136,440,175)
x0,y0,x1,y1=box
parts=[src[y0:y1,x0:x1], comp(v6)[y0:y1,x0:x1], comp(fi)[y0:y1,x0:x1]]
gap=np.full((y1-y0,3,3),160,np.uint8)
row=np.concatenate([parts[0],gap,parts[1],gap,parts[2]],axis=1)
Image.fromarray(row).resize((row.shape[1]*8,row.shape[0]*8), Image.NEAREST).save(base+'collar_pants_fix/_work/view/far_i_cmp.png')
