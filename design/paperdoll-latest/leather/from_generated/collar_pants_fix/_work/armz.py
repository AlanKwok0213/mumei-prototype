
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
def comp(im, bgc=30):
    bg=np.full(im.shape[:2]+(3,),bgc,np.uint8)
    al=im[...,3:4].astype(np.float32)/255
    return (im[...,:3].astype(np.float32)*al+bg*(1-al)).astype(np.uint8)
hk=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
# grid overlay
def grid(img):
    out=img.copy()
    for y in range(0,out.shape[0],10):
        out[y,:]=[255,0,0]
    for x in range(0,out.shape[1],10):
        out[:,x]=[255,0,0]
    return out
y0,x0,y1,x1=175,315,250,375
a=src[y0:y1,x0:x1]
b=comp(hk)[y0:y1,x0:x1]
# label grid every 10 px with coordinates? draw lines
def lined(img, y0, x0):
    out=img.copy()
    H,W=out.shape[:2]
    for y in range(y0, y0+H):
        if y%10==0:
            out[y-y0,:]=[255,40,40]
    for x in range(x0, x0+W):
        if x%10==0:
            out[:,x-x0]=[255,40,40]
    return out
row=np.concatenate([lined(a,y0,x0), np.full((y1-y0,2,3),255,np.uint8), lined(b,y0,x0)],1)
Image.fromarray(row).resize((row.shape[1]*6,row.shape[0]*6), Image.NEAREST).save(base+'collar_pants_fix/_work/view/armz.png')
# far collar
y0,x0,y1,x1=132,385,190,450
a=src[y0:y1,x0:x1]; b=comp(hk)[y0:y1,x0:x1]
row=np.concatenate([lined(a,y0,x0), np.full((y1-y0,2,3),255,np.uint8), lined(b,y0,x0)],1)
Image.fromarray(row).resize((row.shape[1]*6,row.shape[0]*6), Image.NEAREST).save(base+'collar_pants_fix/_work/view/farz.png')
