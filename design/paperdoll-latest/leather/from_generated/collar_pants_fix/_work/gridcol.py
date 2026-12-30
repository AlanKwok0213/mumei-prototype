
import numpy as np
from PIL import Image, ImageDraw
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
hk=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
def comp(im):
    bg=np.full(im.shape[:2]+(3,),235,np.uint8)
    al=im[...,3:4].astype(np.float32)/255
    return (im[...,:3].astype(np.float32)*al+bg*(1-al)).astype(np.uint8)
scale=6
def grid(arr, y0, x0):
    im=Image.fromarray(arr).resize((arr.shape[1]*scale, arr.shape[0]*scale), Image.NEAREST)
    d=ImageDraw.Draw(im)
    h,w=arr.shape[:2]
    for x in range(x0 - x0%5, x0+w, 5):
        px=(x-x0)*scale
        d.line([(px,0),(px,im.height)], fill=(255,0,255) if x%10==0 else (180,180,255))
        if x%10==0:
            d.text((px+1,1), str(x), fill=(255,0,0))
    for y in range(y0 - y0%5, y0+h, 5):
        py=(y-y0)*scale
        d.line([(0,py),(im.width,py)], fill=(255,0,255) if y%10==0 else (180,180,255))
        if y%10==0:
            d.text((1,py+1), str(y), fill=(255,0,0))
    return np.array(im)
y0,x0,y1,x1=132,312,178,378
a=grid(src[y0:y1,x0:x1], y0, x0)
b=grid(comp(hk)[y0:y1,x0:x1], y0, x0)
gap=np.full((a.shape[0],6,3),20,np.uint8)
Image.fromarray(np.concatenate([a,gap,b],1)).save(base+'collar_pants_fix/_work/view/near_grid.png')
y0,x0,y1,x1=132,385,185,450
a=grid(src[y0:y1,x0:x1], y0, x0)
b=grid(comp(hk)[y0:y1,x0:x1], y0, x0)
gap=np.full((a.shape[0],6,3),20,np.uint8)
Image.fromarray(np.concatenate([a,gap,b],1)).save(base+'collar_pants_fix/_work/view/far_grid.png')
