
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB')).astype(np.int16)
hk=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
off=np.array(Image.open(base+'parts/leather_jerkin_torso.png').convert('RGBA'))
m=np.load(base+'collar_pants_fix/_work/leather_mask.npy')
a=hk[...,3]>40
# where jerkin opaque, color diff vs source
diff=np.abs(hk[...,:3].astype(np.int16)-src).sum(2)
both=a
print('opaque', int(a.sum()), 'color diff>60', int((both & (diff>60)).sum()), 'diff>120', int((both&(diff>120)).sum()))
# jerkin opaque but source not leather
print('jerkin opaque outside mask', int((a & ~m).sum()))
# mask inside jerkin bbox but jerkin transparent
yy,xx=np.mgrid[0:768,0:768]
region=(yy>=130)&(yy<=325)&(xx>=310)&(xx<=455)
print('mask in region not jerkin', int((m & region & ~a).sum()))
vis=np.full(src.shape, 235, np.uint8)
vis[m & region]=(180,210,230)
vis[a]=(hk[...,:3][a])
# highlight mismatches
vis[a & (diff>80)]=[255,0,0]
vis[m & region & ~a]=[0,255,0]
Image.fromarray(vis[125:330,300:460]).resize((320,410), Image.NEAREST).save(base+'collar_pants_fix/_work/view/bodydiff.png')
# stray fragments: connected components of jerkin
from scipy import ndimage
lab,n=ndimage.label(hk[...,3]>20)
print('components', n)
for i in range(1,n+1):
    ys,xs=np.where(lab==i)
    print(i, len(xs), xs.min(), xs.max(), ys.min(), ys.max())
