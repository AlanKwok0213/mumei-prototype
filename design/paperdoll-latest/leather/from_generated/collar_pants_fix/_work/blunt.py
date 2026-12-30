
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))

def comp(im):
    bg=np.full(im.shape[:2]+(3,),235,np.uint8)
    al=im[...,3:4].astype(np.float32)/255
    return (im[...,:3].astype(np.float32)*al+bg*(1-al)).astype(np.uint8)

# I: remove thin tip x323, keep x324
i=v6.copy()
i[152,323,3]=0
i[153,323,3]=0

# J: remove x323 and lower x324, round with partial alpha
j=v6.copy()
j[152,323,3]=0
j[153,323,3]=0
j[153,324,3]=0
# soften corners
j[151,324,3]=180
j[152,324,3]=220

# K: keep shape but soften the point with partial alpha and round lower corner by adding soft pixels
k=v6.copy()
k[152,323,3]=160
k[153,323,3]=200
# add soft rounded lower pixels
for (y,x,a,col) in [
    (154,324,200,(86,64,48)),
    (154,325,220,(78,58,44)),
    (154,326,180,(90,68,52)),
    (153,326,160,(120,96,80)),
]:
    k[y,x,:3]=col
    k[y,x,3]=a

# L: rounded end by cutting point and adding a small rounded lower curve connected, soft
L=v6.copy()
L[152,323,3]=0
L[153,323,3]=90
for (y,x,a,col) in [
    (154,324,230,(80,60,46)),
    (154,325,255,(74,54,40)),
    (154,326,230,(82,60,46)),
    (155,325,160,(70,50,38)),
    (155,326,180,(72,52,40)),
    (155,327,140,(78,56,42)),
]:
    L[y,x,:3]=col
    L[y,x,3]=a

src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
box=(318,144,346,162)
x0,y0,x1,y1=box
parts=[src[y0:y1,x0:x1], comp(v6)[y0:y1,x0:x1], comp(i)[y0:y1,x0:x1], comp(j)[y0:y1,x0:x1], comp(k)[y0:y1,x0:x1], comp(L)[y0:y1,x0:x1]]
gap=np.full((y1-y0,2,3),140,np.uint8)
row=parts[0]
for p in parts[1:]:
    row=np.concatenate([row,gap,p],axis=1)
Image.fromarray(row).resize((row.shape[1]*8,row.shape[0]*8), Image.NEAREST).save(base+'collar_pants_fix/_work/view/blunt.png')
for name,im in [('I',i),('J',j),('K',k),('L',L)]:
    Image.fromarray(im).save(base+f'collar_pants_fix/_work/blunt_{name}.png')
