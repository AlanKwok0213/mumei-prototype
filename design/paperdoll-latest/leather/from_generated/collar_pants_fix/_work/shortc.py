
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
def comp(im):
    bg=np.full(im.shape[:2]+(3,),235,np.uint8)
    al=im[...,3:4].astype(np.float32)/255
    return (im[...,:3].astype(np.float32)*al+bg*(1-al)).astype(np.uint8)
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
t=v6.copy()
for y,x in [(154,322),(154,323)]:
    t[y,x,:3]=src[y,x]
    t[y,x,3]=255
u=t.copy()
for y,x in [(155,320),(155,321)]:
    u[y,x,:3]=src[y,x]
    u[y,x,3]=255
w=u.copy()
for y,x in [(156,318),(156,319)]:
    w[y,x,:3]=src[y,x]
    w[y,x,3]=255
box=(312,142,346,164)
x0,y0,x1,y1=box
parts=[src[y0:y1,x0:x1], comp(v6)[y0:y1,x0:x1], comp(t)[y0:y1,x0:x1], comp(u)[y0:y1,x0:x1], comp(w)[y0:y1,x0:x1]]
gap=np.full((y1-y0,1,3),80,np.uint8)
row=parts[0]
for im in parts[1:]:
    row=np.concatenate([row,gap,im],axis=1)
Image.fromarray(row).resize((row.shape[1]*8,row.shape[0]*8), Image.NEAREST).save(base+'collar_pants_fix/_work/view/shortc.png')
for name,im in [('T',t),('U',u),('W',w)]:
    Image.fromarray(im).save(base+f'collar_pants_fix/_work/short_{name}.png')
