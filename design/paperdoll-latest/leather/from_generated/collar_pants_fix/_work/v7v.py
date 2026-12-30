
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
def comp(path):
    im=np.array(Image.open(path).convert('RGBA'))
    bg=np.full(im.shape[:2]+(3,),235,np.uint8)
    a=im[...,3:4].astype(np.float32)/255
    return (im[...,:3].astype(np.float32)*a+bg*(1-a)).astype(np.uint8)
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
v6=comp(base+'collar_pants_fix/_work/jerkin_collar_v6try.png')
v7=comp(base+'collar_pants_fix/_work/jerkin_collar_v7try.png')
v8=comp(base+'collar_pants_fix/_work/jerkin_collar_v8try.png')
box=(316,142,350,166)
x0,y0,x1,y1=box
parts=[src[y0:y1,x0:x1], v6[y0:y1,x0:x1], v7[y0:y1,x0:x1], v8[y0:y1,x0:x1]]
gap=np.full((y1-y0,2,3),150,np.uint8)
row=parts[0]
for p in parts[1:]:
    row=np.concatenate([row,gap,p],axis=1)
Image.fromarray(row).resize((row.shape[1]*8,row.shape[0]*8), Image.NEAREST).save(base+'collar_pants_fix/_work/view/v7v.png')
