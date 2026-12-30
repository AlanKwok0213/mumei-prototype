
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
def comp(im):
    bg=np.full(im.shape[:2]+(3,),235,np.uint8)
    al=im[...,3:4].astype(np.float32)/255
    return (im[...,:3].astype(np.float32)*al+bg*(1-al)).astype(np.uint8)
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
box=(316,140,350,168)
x0,y0,x1,y1=box
a=src[y0:y1,x0:x1]
b=comp(v6)[y0:y1,x0:x1]
gap=np.full((y1-y0,2,3),80,np.uint8)
row=np.concatenate([a,gap,b],axis=1)
Image.fromarray(row).resize((row.shape[1]*8,row.shape[0]*8), Image.NEAREST).save(base+'collar_pants_fix/_work/view/isotip.png')
# also check asm script
