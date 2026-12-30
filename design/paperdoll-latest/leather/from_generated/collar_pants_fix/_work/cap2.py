
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
def comp(im):
    bg=np.full(im.shape[:2]+(3,),235,np.uint8)
    al=im[...,3:4].astype(np.float32)/255
    return (im[...,:3].astype(np.float32)*al+bg*(1-al)).astype(np.uint8)
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))

def put(im,y,x,rgb,a=255):
    im[y,x,:3]=rgb
    im[y,x,3]=a

dark=(62,44,32)
mid=(86,62,46)

# P: small rounded cap under tip, connected
p=v6.copy()
put(p,154,323,dark)
put(p,154,324,mid)
put(p,154,325,mid,180)

# Q: rounded cap, left end curved
q=v6.copy()
put(q,153,322,dark,160)
put(q,154,323,dark)
put(q,154,324,mid)
put(q,155,324,mid,200)
put(q,155,325,mid,160)

# R: blunt rounded by softening corners and adding lower rounded pixel only at end
r=v6.copy()
r[152,323,3]=180
r[153,323,3]=220
put(r,154,324,dark,200)
put(r,154,325,mid,140)

# S: make end thicker and rounded, fill underside gap near end only
s=v6.copy()
for y,x,a in [(153,326,255),(153,327,255),(153,328,220),(154,325,255),(154,326,255),(154,327,200),(155,327,180)]:
    put(s,y,x,mid,a)

cands=[('P',p),('Q',q),('R',r),('S',s)]
for name,im in cands:
    Image.fromarray(im).save(base+f'collar_pants_fix/_work/cap_{name}.png')
box=(314,142,348,164)
x0,y0,x1,y1=box
parts=[src[y0:y1,x0:x1], comp(v6)[y0:y1,x0:x1]]+[comp(im)[y0:y1,x0:x1] for _,im in cands]
gap=np.full((y1-y0,2,3),80,np.uint8)
row=parts[0]
for im in parts[1:]:
    row=np.concatenate([row,gap,im],axis=1)
Image.fromarray(row).resize((row.shape[1]*7,row.shape[0]*7), Image.NEAREST).save(base+'collar_pants_fix/_work/view/cap2.png')
