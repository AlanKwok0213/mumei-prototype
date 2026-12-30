
import numpy as np
from PIL import Image, ImageDraw
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
def comp(im):
    bg=np.full(im.shape[:2]+(3,),235,np.uint8)
    al=im[...,3:4].astype(np.float32)/255
    return (im[...,:3].astype(np.float32)*al+bg*(1-al)).astype(np.uint8)
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))

def cap(left, top, bot, right, cut_before=None):
    m=v6.copy()
    if cut_before is not None:
        m[top-1:bot+2, 318:cut_before, 3]=0
    scale=16
    im=Image.new('L',(768*scale,768*scale),0)
    d=ImageDraw.Draw(im)
    # rounded rectangle end
    d.rounded_rectangle((left*scale, top*scale, right*scale, bot*scale), radius=int((bot-top)*scale/2), fill=255)
    cm=np.array(im.resize((768,768), Image.BOX))
    add=cm>8
    # only near the end
    yy,xx=np.mgrid[0:768,0:768]
    add=add & (xx<=right) & (yy>=top-1) & (yy<=bot+1)
    m[add,:3]=np.where(m[add,3:4]>0, m[add,:3], np.array([70,50,36],np.uint8))
    m[add,3]=np.maximum(m[add,3], cm[add])
    return m

c1=cap(322.2, 150.2, 154.2, 328)
c2=cap(323.0, 150.0, 154.6, 329)
c3=cap(322.5, 149.6, 154.8, 330)
cands=[c1,c2,c3]
for n,im in zip('123', cands):
    Image.fromarray(im).save(base+f'collar_pants_fix/_work/capend_{n}.png')
box=(314,142,346,162)
x0,y0,x1,y1=box
parts=[src[y0:y1,x0:x1], comp(v6)[y0:y1,x0:x1]]+[comp(im)[y0:y1,x0:x1] for im in cands]
gap=np.full((y1-y0,2,3),80,np.uint8)
row=parts[0]
for p in parts[1:]:
    row=np.concatenate([row,gap,p],axis=1)
Image.fromarray(row).resize((row.shape[1]*8,row.shape[0]*8), Image.NEAREST).save(base+'collar_pants_fix/_work/view/capend.png')
