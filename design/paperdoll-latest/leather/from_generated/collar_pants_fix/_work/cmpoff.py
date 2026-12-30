
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
def comp(im):
    bg=np.full(im.shape[:2]+(3,),235,np.uint8)
    al=im[...,3:4].astype(np.float32)/255
    return (im[...,:3].astype(np.float32)*al+bg*(1-al)).astype(np.uint8)
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
off=np.array(Image.open(base+'parts/leather_jerkin_torso.png').convert('RGBA'))
v5=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v5.png').convert('RGBA'))
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
hk=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
box=(130,310,200,450)
y0,x0,y1,x1=box
parts=[src[y0:y1,x0:x1], comp(off)[y0:y1,x0:x1], comp(v5)[y0:y1,x0:x1], comp(v6)[y0:y1,x0:x1], comp(hk)[y0:y1,x0:x1]]
gap=np.full((y1-y0,3,3),20,np.uint8)
row=parts[0]
for p in parts[1:]:
    row=np.concatenate([row,gap,p],1)
Image.fromarray(row).resize((row.shape[1]*3,row.shape[0]*3), Image.NEAREST).save(base+'collar_pants_fix/_work/view/cmp_off.png')
