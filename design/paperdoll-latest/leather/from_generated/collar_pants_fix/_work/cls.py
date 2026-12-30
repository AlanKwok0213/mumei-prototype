
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
hk=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
# color classify near collar
y0,x0,y1,x1=136,312,172,372
crop=src[y0:y1,x0:x1]
# save enlarged source and part
def comp(im):
    bg=np.full(im.shape[:2]+(3,),235,np.uint8)
    al=im[...,3:4].astype(np.float32)/255
    return (im[...,:3].astype(np.float32)*al+bg*(1-al)).astype(np.uint8)
a=crop
b=comp(hk)[y0:y1,x0:x1]
gap=np.full((y1-y0,2,3),0,np.uint8)
row=np.concatenate([a,gap,b],1)
Image.fromarray(row).resize((row.shape[1]*10,row.shape[0]*10), Image.NEAREST).save(base+'collar_pants_fix/_work/view/cls_near.png')
