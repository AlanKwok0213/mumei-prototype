
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
rest=np.array(Image.open(base+'collar_pants_fix/_work/view/rest_hk_ov.png').convert('RGB'))
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
hk=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
def comp(im):
    bg=np.full(im.shape[:2]+(3,),40,np.uint8)
    al=im[...,3:4].astype(np.float32)/255
    return (im[...,:3].astype(np.float32)*al+bg*(1-al)).astype(np.uint8)
def lined(img,y0,x0):
    out=img.copy(); H,W=out.shape[:2]
    for y in range(y0,y0+H):
        if y%5==0: out[y-y0,:]=[255,0,0]
    for x in range(x0,x0+W):
        if x%5==0: out[:,x-x0]=[255,0,0]
    return out
y0,x0,y1,x1=132,380,185,445
row=np.concatenate([lined(src[y0:y1,x0:x1],y0,x0), np.full((y1-y0,2,3),255,np.uint8), lined(rest[y0:y1,x0:x1],y0,x0), np.full((y1-y0,2,3),255,np.uint8), lined(comp(hk)[y0:y1,x0:x1],y0,x0)],1)
Image.fromarray(row).resize((row.shape[1]*6,row.shape[0]*6), Image.NEAREST).save(base+'collar_pants_fix/_work/view/farasm.png')
y0,x0,y1,x1=136,316,180,385
row=np.concatenate([lined(src[y0:y1,x0:x1],y0,x0), np.full((y1-y0,2,3),255,np.uint8), lined(rest[y0:y1,x0:x1],y0,x0), np.full((y1-y0,2,3),255,np.uint8), lined(comp(hk)[y0:y1,x0:x1],y0,x0)],1)
Image.fromarray(row).resize((row.shape[1]*6,row.shape[0]*6), Image.NEAREST).save(base+'collar_pants_fix/_work/view/nearasm.png')
