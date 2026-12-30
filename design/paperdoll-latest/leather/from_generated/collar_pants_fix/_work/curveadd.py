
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
# copy source outline pixels along the near outer shoulder curve, only darker outline
added=[]
for y in range(153,172):
    for x in range(308,336):
        if m[y,x,3]>0: continue
        r,g,b=[int(v) for v in src[y,x]]
        lum=(r+g+b)/3
        # outline: gray-brown darker than skin, not background
        if 70 < lum < 190 and r-b < 55 and not (r>190 and g>160 and b>140):
            # skin is peach: r much > b and lum high
            if r-b > 40 and lum > 150:
                continue
            m[y,x,:3]=src[y,x]
            m[y,x,3]=255
            added.append((y,x,r,g,b,int(lum)))
Image.fromarray(m).save(base+'collar_pants_fix/_work/curve_near.png')
box=(308,142,356,180)
x0,y0,x1,y1=box
parts=[src[y0:y1,x0:x1], comp(v6)[y0:y1,x0:x1], comp(m)[y0:y1,x0:x1]]
gap=np.full((y1-y0,2,3),80,np.uint8)
row=parts[0]
for p in parts[1:]:
    row=np.concatenate([row,gap,p],axis=1)
Image.fromarray(row).resize((row.shape[1]*6,row.shape[0]*6), Image.NEAREST).save(base+'collar_pants_fix/_work/view/curve_near.png')
open(base+'collar_pants_fix/_work/view/curve_near.txt','w').write('\n'.join(map(str,added)))
