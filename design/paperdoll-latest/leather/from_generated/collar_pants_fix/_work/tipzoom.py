
import numpy as np
from PIL import Image, ImageDraw
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
hk=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
m=np.load(base+'collar_pants_fix/_work/leather_mask.npy')
def comp(im):
    bg=np.full(im.shape[:2]+(3,),235,np.uint8)
    al=im[...,3:4].astype(np.float32)/255
    return (im[...,:3].astype(np.float32)*al+bg*(1-al)).astype(np.uint8)
# near collar
box=(132,312,175,375)
y0,x0,y1,x1=box
a=src[y0:y1,x0:x1]
b=comp(hk)[y0:y1,x0:x1]
# mask overlay
c=src[y0:y1,x0:x1].copy()
mm=m[y0:y1,x0:x1]
c[mm]=(c[mm]*0.5+np.array([0,200,255])*0.5).astype(np.uint8)
gap=np.full((y1-y0,3,3),20,np.uint8)
row=np.concatenate([a,gap,b,gap,c],1)
Image.fromarray(row).resize((row.shape[1]*6,row.shape[0]*6), Image.NEAREST).save(base+'collar_pants_fix/_work/view/near_tip6.png')
# far collar
box=(132,385,175,445)
y0,x0,y1,x1=box
a=src[y0:y1,x0:x1]
b=comp(hk)[y0:y1,x0:x1]
c=src[y0:y1,x0:x1].copy()
mm=m[y0:y1,x0:x1]
c[mm]=(c[mm]*0.5+np.array([0,200,255])*0.5).astype(np.uint8)
row=np.concatenate([a,gap[:y1-y0],b,gap[:y1-y0],c],1)
Image.fromarray(row).resize((row.shape[1]*6,row.shape[0]*6), Image.NEAREST).save(base+'collar_pants_fix/_work/view/far_tip6.png')
