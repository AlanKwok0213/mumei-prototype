
import numpy as np
from PIL import Image
from scipy import ndimage
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
hk=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
off=np.array(Image.open(base+'parts/leather_jerkin_torso.png').convert('RGBA'))
m=np.load(base+'collar_pants_fix/_work/leather_mask.npy')
yy,xx=np.mgrid[0:768,0:768]

# garment seed: current jerkin opaque
seed=hk[...,3]>40
# source leather connected to seed, limited to torso box
box=(yy>=132)&(yy<=322)&(xx>=318)&(xx<=446)
cand=m & box
# keep components that touch seed
lab,n=ndimage.label(cand | seed)
keep=np.zeros_like(cand)
ids=set(np.unique(lab[seed]))-{0}
for i in ids:
    keep |= lab==i
garment=keep & box
# remove thin arm outline components? already connected?
print('garment', int(garment.sum()), 'seed', int(seed.sum()), 'components cand', n)

j=hk.copy()
# restore source colors on garment where source is leather
use=garment & m
j[use,:3]=src[use]
j[use,3]=255
# add source leather missing from jerkin if inside garment
add=garment & m & (hk[...,3]<40)
print('added', int(add.sum()))
ys,xs=np.where(add)
if len(xs):
    print('add bbox', xs.min(), xs.max(), ys.min(), ys.max())
    for y,x in zip(ys, xs):
        pass
# drop jerkin pixels outside garment and outside mask? keep body pixels that are jerkin but not mask if they are leather interior
drop=(hk[...,3]>0) & ~garment
print('drop outside garment', int(drop.sum()))

Image.fromarray(j).save(base+'collar_pants_fix/_work/jerkin_whole_a.png')

def comp(im):
    bg=np.full(im.shape[:2]+(3,),235,np.uint8)
    al=im[...,3:4].astype(np.float32)/255
    return (im[...,:3].astype(np.float32)*al+bg*(1-al)).astype(np.uint8)
boxc=(125,305,325,455)
y0,x0,y1,x1=boxc
parts=[src[y0:y1,x0:x1], comp(hk)[y0:y1,x0:x1], comp(j)[y0:y1,x0:x1]]
gap=np.full((y1-y0,3,3),20,np.uint8)
row=parts[0]
for p in parts[1:]:
    row=np.concatenate([row,gap,p],1)
Image.fromarray(row).resize((row.shape[1]*2,row.shape[0]*2), Image.NEAREST).save(base+'collar_pants_fix/_work/view/whole_a.png')
# collar zooms
for name,b in [('near',(136,312,175,380)),('far',(136,385,190,455))]:
    y0,x0,y1,x1=b
    parts=[src[y0:y1,x0:x1], comp(hk)[y0:y1,x0:x1], comp(j)[y0:y1,x0:x1]]
    gap=np.full((y1-y0,2,3),0,np.uint8)
    row=parts[0]
    for p in parts[1:]:
        row=np.concatenate([row,gap,p],1)
    Image.fromarray(row).resize((row.shape[1]*5,row.shape[0]*5), Image.NEAREST).save(base+f'collar_pants_fix/_work/view/whole_a_{name}.png')
