
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
def comp(im):
    bg=np.full(im.shape[:2]+(3,),235,np.uint8)
    al=im[...,3:4].astype(np.float32)/255
    return (im[...,:3].astype(np.float32)*al+bg*(1-al)).astype(np.uint8)
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
m=v6.copy()
# add source outline continuation of near outer edge
pts=[]
for y in range(152,160):
    for x in range(314,326):
        if m[y,x,3]>0: continue
        r,g,b=src[y,x].astype(int)
        lum=(r+g+b)/3
        # outline-ish darker than skin and background, not pale skin
        if lum<200 and r<210 and not (r>200 and g>170):
            # avoid skin: skin is light peach
            if lum<175:
                m[y,x,:3]=src[y,x]
                m[y,x,3]=255
                pts.append((y,x,int(r),int(g),int(b)))
Image.fromarray(m).save(base+'collar_pants_fix/_work/outline_near.png')
box=(312,140,352,172)
x0,y0,x1,y1=box
parts=[src[y0:y1,x0:x1], comp(v6)[y0:y1,x0:x1], comp(m)[y0:y1,x0:x1]]
gap=np.full((y1-y0,2,3),80,np.uint8)
row=parts[0]
for p in parts[1:]:
    row=np.concatenate([row,gap,p],axis=1)
Image.fromarray(row).resize((row.shape[1]*7,row.shape[0]*7), Image.NEAREST).save(base+'collar_pants_fix/_work/view/outline_near.png')
open(base+'collar_pants_fix/_work/view/outline_near.txt','w').write('\n'.join(map(str,pts)))
