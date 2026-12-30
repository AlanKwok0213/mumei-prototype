
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
v5=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v5.png').convert('RGBA'))

def comp(arr):
    bg=np.full(arr.shape[:2]+(3,), 235, np.uint8)
    a=arr[...,3:4].astype(np.float32)/255.0
    return (arr[...,:3].astype(np.float32)*a + bg*(1-a)).astype(np.uint8)

box=(312,130,450,230)
x0,y0,x1,y1=box
s=src[y0:y1,x0:x1]
a=comp(v5)[y0:y1,x0:x1]
b=comp(v6)[y0:y1,x0:x1]
gap=np.full((y1-y0,3,3),180,np.uint8)
both=np.concatenate([s,gap,a,gap,b],axis=1)
Image.fromarray(both).resize((both.shape[1]*4, both.shape[0]*4), Image.NEAREST).save(base+'collar_pants_fix/_work/view/full_collar_cmp.png')

# far left zoom
box=(390,138,420,162)
x0,y0,x1,y1=box
s=src[y0:y1,x0:x1]
b=comp(v6)[y0:y1,x0:x1]
gap=np.full((y1-y0,2,3),180,np.uint8)
both=np.concatenate([s,gap,b],axis=1)
Image.fromarray(both).resize((both.shape[1]*12, both.shape[0]*12), Image.NEAREST).save(base+'collar_pants_fix/_work/view/farleft_zoom.png')
print('ok')
