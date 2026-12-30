
import numpy as np
from PIL import Image
from scipy import ndimage
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
hk=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
off=np.array(Image.open(base+'parts/leather_jerkin_torso.png').convert('RGBA'))
m=np.load(base+'collar_pants_fix/_work/leather_mask.npy')
yy,xx=np.mgrid[0:768,0:768]
j=hk.copy()
opaque=hk[...,3]>20

# restore source leather colors on existing jerkin
leatherish=m
recolor=opaque & leatherish
j[recolor,:3]=src[recolor]
print('recolor', int(recolor.sum()), 'opaque not mask', int((opaque & ~m).sum()))

# candidate additions: source leather near existing collar, not already opaque
near_zone=(yy>=136)&(yy<=178)&(xx>=316)&(xx<=386)
far_zone=(yy>=136)&(yy<=182)&(xx>=388)&(xx<=442)
dist=ndimage.distance_transform_edt(~opaque)
add=m & ~opaque & (dist<=3) & (near_zone | far_zone)
print('add collar', int(add.sum()))
ys,xs=np.where(add)
for y,x in zip(ys,xs):
    print(f'  add {x},{y} src {tuple(int(v) for v in src[y,x])} dist {dist[y,x]:.1f}')
j[add,:3]=src[add]
j[add,3]=255

# also restore official partial edge pixels on near outer end if source is dark collar edge
offadd=(off[...,3]>20) & (hk[...,3]<20) & near_zone & (xx<336) & (yy<160)
print('official extra near', int(offadd.sum()))
ys,xs=np.where(offadd)
for y,x in zip(ys,xs):
    print(f'  off {x},{y} offa {int(off[y,x,3])} src {tuple(int(v) for v in src[y,x])} m {int(m[y,x])}')

Image.fromarray(j).save(base+'collar_pants_fix/_work/jerkin_whole_b.png')

def comp(im):
    bg=np.full(im.shape[:2]+(3,),235,np.uint8)
    al=im[...,3:4].astype(np.float32)/255
    return (im[...,:3].astype(np.float32)*al+bg*(1-al)).astype(np.uint8)
for name,b in [('near',(136,312,178,382)),('far',(134,382,192,455)),('all',(125,305,325,455))]:
    y0,x0,y1,x1=b
    parts=[src[y0:y1,x0:x1], comp(hk)[y0:y1,x0:x1], comp(j)[y0:y1,x0:x1]]
    gap=np.full((y1-y0,2,3),0,np.uint8)
    row=parts[0]
    for p in parts[1:]:
        row=np.concatenate([row,gap,p],1)
    sc=5 if name!='all' else 2
    Image.fromarray(row).resize((row.shape[1]*sc,row.shape[0]*sc), Image.NEAREST).save(base+f'collar_pants_fix/_work/view/whole_b_{name}.png')
