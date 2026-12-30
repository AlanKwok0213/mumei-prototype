
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
def comp(im):
    bg=np.full(im.shape[:2]+(3,),235,np.uint8)
    al=im[...,3:4].astype(np.float32)/255
    return (im[...,:3].astype(np.float32)*al+bg*(1-al)).astype(np.uint8)
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGBA'))
if src.shape[2]==4:
    pass
src_rgb=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))

def add_src(pixels, darken=False):
    m=v6.copy()
    for y,x in pixels:
        col=src_rgb[y,x].astype(int)
        if darken:
            col=np.clip(col*0.55,0,255).astype(int)
        m[y,x,:3]=col
        m[y,x,3]=255
    return m

# source curve pixels near tip
p1=[(154,322),(154,323)]
p2=[(154,322),(154,323),(155,321),(155,322)]
p3=[(154,322),(154,323),(155,321),(155,322),(156,320),(156,321)]
p4=[(154,322),(154,323),(155,321),(155,322),(156,320),(156,321),(157,319),(157,320)]
cands=[add_src(p1), add_src(p2), add_src(p3), add_src(p4), add_src(p3, True)]
for n,im in zip(['p1','p2','p3','p4','p3d'], cands):
    Image.fromarray(im).save(base+f'collar_pants_fix/_work/sc_{n}.png')
box=(312,142,350,168)
x0,y0,x1,y1=box
parts=[src_rgb[y0:y1,x0:x1], comp(v6)[y0:y1,x0:x1]]+[comp(im)[y0:y1,x0:x1] for im in cands]
gap=np.full((y1-y0,2,3),80,np.uint8)
row=parts[0]
for p in parts[1:]:
    row=np.concatenate([row,gap,p],axis=1)
Image.fromarray(row).resize((row.shape[1]*7,row.shape[0]*7), Image.NEAREST).save(base+'collar_pants_fix/_work/view/shortcurve.png')
