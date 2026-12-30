
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
bg=np.full(src.shape,235,np.uint8)
a=v6[...,3:4].astype(np.float32)/255.0
comp=(v6[...,:3].astype(np.float32)*a+bg*(1-a)).astype(np.uint8)
box=(312,136,390,210)
x0,y0,x1,y1=box
s=src[y0:y1,x0:x1]
c=comp[y0:y1,x0:x1]
gap=np.full((y1-y0,3,3),180,np.uint8)
both=np.concatenate([s,gap,c],axis=1)
Image.fromarray(both).resize((both.shape[1]*6, both.shape[0]*6), Image.NEAREST).save(base+'collar_pants_fix/_work/view/shoulder_cmp.png')
print('ok')
