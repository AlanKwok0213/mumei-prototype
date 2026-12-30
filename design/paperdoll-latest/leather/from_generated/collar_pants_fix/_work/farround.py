
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
def comp(im):
    bg=np.full(im.shape[:2]+(3,),235,np.uint8)
    al=im[...,3:4].astype(np.float32)/255
    return (im[...,:3].astype(np.float32)*al+bg*(1-al)).astype(np.uint8)
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
fi=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_far_i.png').convert('RGBA'))

def setp(m,y,x,rgb,a=255):
    m[y,x,:3]=rgb
    m[y,x,3]=a

# K: round far top-left corner and darken pale underside, extend left edge down slightly
K=v6.copy()
K[143,395,3]=120
K[143,396,3]=220
K[144,395,3]=230
# darken pale underside
for y in range(146,154):
    for x in range(394,404):
        if K[y,x,3]>0:
            lum=K[y,x,:3].astype(int).mean()
            if lum>110:
                K[y,x,:3]=(np.array(K[y,x,:3],dtype=int)*0.62).astype(np.uint8)
# extend left edge down so end is blunt
setp(K,151,395,(92,68,52),230)
setp(K,151,396,(110,82,64),255)
setp(K,152,396,(120,90,70),220)
setp(K,152,397,(130,98,76),230)

# L: round corner more, darken underside, no extension
L=fi.copy()
L[143,395,3]=0
L[144,395,3]=180
L[143,396,3]=200

cands=[K,L]
for n,im in zip('KL', cands):
    Image.fromarray(im).save(base+f'collar_pants_fix/_work/far_{n}.png')
box=(388,138,416,160)
x0,y0,x1,y1=box
parts=[src[y0:y1,x0:x1], comp(v6)[y0:y1,x0:x1], comp(fi)[y0:y1,x0:x1]]+[comp(im)[y0:y1,x0:x1] for im in cands]
gap=np.full((y1-y0,2,3),80,np.uint8)
row=parts[0]
for p in parts[1:]:
    row=np.concatenate([row,gap,p],axis=1)
Image.fromarray(row).resize((row.shape[1]*8,row.shape[0]*8), Image.NEAREST).save(base+'collar_pants_fix/_work/view/farround.png')
