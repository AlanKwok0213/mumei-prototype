
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
def comp(im):
    bg=np.full(im.shape[:2]+(3,),235,np.uint8)
    al=im[...,3:4].astype(np.float32)/255
    return (im[...,:3].astype(np.float32)*al+bg*(1-al)).astype(np.uint8)
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
box=(300,130,450,250)
x0,y0,x1,y1=box
a=src[y0:y1,x0:x1]
b=comp(v6)[y0:y1,x0:x1]
gap=np.full((y1-y0,3,3),120,np.uint8)
row=np.concatenate([a,gap,b],axis=1)
Image.fromarray(row).resize((row.shape[1]*3,row.shape[0]*3), Image.NEAREST).save(base+'collar_pants_fix/_work/view/iso2_cmp.png')
# overlay edges
edge=np.zeros_like(v6[...,0],bool)
al=v6[...,3]>0
edge[1:]=edge[1:] | (al[1:]!=al[:-1])
edge[:,1:]=edge[:,1:] | (al[:,1:]!=al[:,:-1])
ov=src.copy()
ov[edge]=(255,0,0)
Image.fromarray(ov[y0:y1,x0:x1]).resize(((x1-x0)*3,(y1-y0)*3), Image.NEAREST).save(base+'collar_pants_fix/_work/view/iso2_ov.png')
