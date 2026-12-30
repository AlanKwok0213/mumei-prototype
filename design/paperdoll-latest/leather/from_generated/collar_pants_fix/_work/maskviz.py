
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
m=np.load(base+'collar_pants_fix/_work/leather_mask.npy')
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
hk=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
vis=src.copy()
vis[m]=(vis[m]*0.55+np.array([0,180,255])*0.45).astype(np.uint8)
# jerkin outline
a=hk[...,3]>40
edge=a & ~np.pad(a[1:,:],((0,1),(0,0))) | a & ~np.pad(a[:-1,:],((1,0),(0,0))) | a & ~np.pad(a[:,1:],((0,0),(0,1))) | a & ~np.pad(a[:,:-1],((0,0),(1,0)))
vis[edge]=[255,0,0]
Image.fromarray(vis[120:330,300:460]).resize((320,420), Image.NEAREST).save(base+'collar_pants_fix/_work/view/maskviz.png')
ys,xs=np.where(m)
print('mask bbox', xs.min(), xs.max(), ys.min(), ys.max())
