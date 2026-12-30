
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
m=np.load(base+'collar_pants_fix/_work/leather_mask.npy')
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
hk=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
vis=src.copy()
vis[m]=(vis[m]*0.6+np.array([0,170,240])*0.4).astype(np.uint8)
a=hk[...,3]>30
e=np.zeros_like(a)
e[1:] |= a[1:]&~a[:-1]; e[:-1] |= a[:-1]&~a[1:]
e[:,1:] |= a[:,1:]&~a[:,:-1]; e[:,:-1] |= a[:,:-1]&~a[:,1:]
vis[e]=[255,0,0]
Image.fromarray(vis[110:340,280:500]).resize((440,460), Image.NEAREST).save(base+'collar_pants_fix/_work/view/maskfull.png')
# color samples
print('src corner', src[5,5], src[10,700])
