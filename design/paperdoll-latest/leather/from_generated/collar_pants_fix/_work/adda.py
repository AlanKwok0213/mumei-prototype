
import numpy as np
from PIL import Image
from scipy import ndimage
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
hk=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
a=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_whole_a.png').convert('RGBA'))
add=(a[...,3]>20)&(hk[...,3]<=20)
yy,xx=np.mgrid[0:768,0:768]
near=add & (yy<190) & (xx<380)
print('near added', int(near.sum()))
ys,xs=np.where(near)
for y,x in sorted(zip(ys,xs)):
    print(f'{x},{y} {tuple(int(v) for v in src[y,x])}')
vis=np.full(src.shape,235,np.uint8)
vis[hk[...,3]>20]=hk[...,:3][hk[...,3]>20]
vis[near]=[255,0,0]
Image.fromarray(vis[135:200,310:385]).resize((300,260), Image.NEAREST).save(base+'collar_pants_fix/_work/view/adda_near.png')
