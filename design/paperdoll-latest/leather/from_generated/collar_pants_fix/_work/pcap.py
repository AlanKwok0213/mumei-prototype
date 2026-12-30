
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
def comp(im):
    bg=np.full(im.shape[:2]+(3,),235,np.uint8)
    al=im[...,3:4].astype(np.float32)/255
    return (im[...,:3].astype(np.float32)*al+bg*(1-al)).astype(np.uint8)
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
p=np.array(Image.open(base+'collar_pants_fix/_work/cap_P.png').convert('RGBA'))
r=np.array(Image.open(base+'collar_pants_fix/_work/cap_R.png').convert('RGBA'))
box=(316,144,344,160)
x0,y0,x1,y1=box
parts=[src[y0:y1,x0:x1], comp(v6)[y0:y1,x0:x1], comp(p)[y0:y1,x0:x1], comp(r)[y0:y1,x0:x1]]
gap=np.full((y1-y0,1,3),80,np.uint8)
row=parts[0]
for im in parts[1:]:
    row=np.concatenate([row,gap,im],axis=1)
Image.fromarray(row).resize((row.shape[1]*10,row.shape[0]*10), Image.NEAREST).save(base+'collar_pants_fix/_work/view/pcap.png')
