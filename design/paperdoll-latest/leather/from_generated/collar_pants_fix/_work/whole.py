
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
def comp(im, bgc=235):
    bg=np.full(im.shape[:2]+(3,),bgc,np.uint8)
    al=im[...,3:4].astype(np.float32)/255
    return (im[...,:3].astype(np.float32)*al+bg*(1-al)).astype(np.uint8)
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
off=np.array(Image.open(base+'parts/leather_jerkin_torso.png').convert('RGBA'))
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
hk=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
print('src', src.shape, 'off', off.shape, 'bbox off', end=' ')
ys,xs=np.where(off[...,3]>0); print(xs.min(), xs.max(), ys.min(), ys.max())
ys,xs=np.where(v6[...,3]>0); print('v6', xs.min(), xs.max(), ys.min(), ys.max())
# whole top crops
box=(120,340,300,470)
y0,x0,y1,x1=box
parts=[src[y0:y1,x0:x1], comp(off)[y0:y1,x0:x1], comp(v6)[y0:y1,x0:x1], comp(hk)[y0:y1,x0:x1]]
gap=np.full((y1-y0,4,3),60,np.uint8)
row=parts[0]
for p in parts[1:]:
    row=np.concatenate([row,gap,p],axis=1)
Image.fromarray(row).resize((row.shape[1]*2, row.shape[0]*2), Image.NEAREST).save(base+'collar_pants_fix/_work/view/whole_parts.png')
jpg=np.array(Image.open(base+'_work/source.jpg').convert('RGB'))
Image.fromarray(jpg).save(base+'collar_pants_fix/_work/view/source_full.jpg')
print('jpg', jpg.shape)
