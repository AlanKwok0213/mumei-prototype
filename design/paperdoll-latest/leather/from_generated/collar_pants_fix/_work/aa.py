
import numpy as np
from PIL import Image, ImageFilter
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
def comp(im):
    bg=np.full(im.shape[:2]+(3,),235,np.uint8)
    al=im[...,3:4].astype(np.float32)/255
    return (im[...,:3].astype(np.float32)*al+bg*(1-al)).astype(np.uint8)
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
# supersample alpha blur only near tip
a=Image.fromarray(v6[...,3])
big=a.resize((768*4,768*4), Image.NEAREST)
blur=big.filter(ImageFilter.GaussianBlur(1.6))
small=np.array(blur.resize((768,768), Image.BOX))
m=v6.copy()
yy,xx=np.mgrid[0:768,0:768]
region=(xx>=318)&(xx<=332)&(yy>=146)&(yy<=158)
m[...,3]=np.where(region, small, m[...,3])
# keep interior opaque
m[...,3]=np.where(region & (v6[...,3]==255) & (small>200), 255, m[...,3])
Image.fromarray(m).save(base+'collar_pants_fix/_work/aa_near.png')
box=(314,140,350,166)
x0,y0,x1,y1=box
parts=[src[y0:y1,x0:x1], comp(v6)[y0:y1,x0:x1], comp(m)[y0:y1,x0:x1]]
gap=np.full((y1-y0,2,3),80,np.uint8)
row=parts[0]
for p in parts[1:]:
    row=np.concatenate([row,gap,p],axis=1)
Image.fromarray(row).resize((row.shape[1]*8,row.shape[0]*8), Image.NEAREST).save(base+'collar_pants_fix/_work/view/aa_near.png')
