
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
def comp(im):
    bg=np.full(im.shape[:2]+(3,),235,np.uint8)
    al=im[...,3:4].astype(np.float32)/255
    return (im[...,:3].astype(np.float32)*al+bg*(1-al)).astype(np.uint8)
hk=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
a=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_whole_a.png').convert('RGBA'))
b=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_whole_b.png').convert('RGBA'))
box=(136,312,175,380)
y0,x0,y1,x1=box
parts=[src[y0:y1,x0:x1], comp(hk)[y0:y1,x0:x1], comp(a)[y0:y1,x0:x1], comp(b)[y0:y1,x0:x1]]
gap=np.full((y1-y0,2,3),0,np.uint8)
row=parts[0]
for p in parts[1:]:
    row=np.concatenate([row,gap,p],1)
Image.fromarray(row).resize((row.shape[1]*6,row.shape[0]*6), Image.NEAREST).save(base+'collar_pants_fix/_work/view/ab_near.png')
print('a vs b diff', int(np.any(a!=b,axis=2).sum()))
