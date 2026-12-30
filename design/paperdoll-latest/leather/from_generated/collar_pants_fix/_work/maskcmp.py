
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
m=np.load(base+'collar_pants_fix/_work/leather_mask.npy')
hk=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
out=np.full_like(src, 235)
out[m]=src[m]
def comp(im):
    bg=np.full(im.shape[:2]+(3,),235,np.uint8)
    al=im[...,3:4].astype(np.float32)/255
    return (im[...,:3].astype(np.float32)*al+bg*(1-al)).astype(np.uint8)
box=(136,312,175,380)
y0,x0,y1,x1=box
parts=[src[y0:y1,x0:x1], out[y0:y1,x0:x1], comp(hk)[y0:y1,x0:x1]]
gap=np.full((y1-y0,2,3),0,np.uint8)
row=parts[0]
for p in parts[1:]:
    row=np.concatenate([row,gap,p],1)
Image.fromarray(row).resize((row.shape[1]*7,row.shape[0]*7), Image.NEAREST).save(base+'collar_pants_fix/_work/view/maskcmp_near.png')
box=(136,385,185,450)
y0,x0,y1,x1=box
parts=[src[y0:y1,x0:x1], out[y0:y1,x0:x1], comp(hk)[y0:y1,x0:x1]]
row=parts[0]
for p in parts[1:]:
    row=np.concatenate([row,gap[:y1-y0],p],1)
Image.fromarray(row).resize((row.shape[1]*7,row.shape[0]*7), Image.NEAREST).save(base+'collar_pants_fix/_work/view/maskcmp_far.png')
# alpha difference mask vs jerkin in collar
jm=hk[...,3]>20
yy,xx=np.mgrid[0:768,0:768]
near=(yy>=136)&(yy<=175)&(xx>=312)&(xx<=380)
print('near mask not jerkin', int((m&near&~jm).sum()), 'jerkin not mask', int((jm&near&~m).sum()))
far=(yy>=136)&(yy<=185)&(xx>=385)&(xx<=450)
print('far mask not jerkin', int((m&far&~jm).sum()), 'jerkin not mask', int((jm&far&~m).sum()))
