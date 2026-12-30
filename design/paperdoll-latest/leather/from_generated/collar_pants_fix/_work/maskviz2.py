
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
m=np.load(base+'collar_pants_fix/_work/leather_mask.npy')
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
hk=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
off=np.array(Image.open(base+'parts/leather_jerkin_torso.png').convert('RGBA'))
def outline(a):
    a=a>40
    e=np.zeros_like(a)
    e[1:] |= a[1:] & ~a[:-1]
    e[:-1] |= a[:-1] & ~a[1:]
    e[:,1:] |= a[:,1:] & ~a[:,:-1]
    e[:,:-1] |= a[:,:-1] & ~a[:,1:]
    return e
vis=src.copy()
vis[m]=(vis[m]*0.7+np.array([0,160,230])*0.3).astype(np.uint8)
vis[outline(hk[...,3])]=[255,0,0]
vis[outline(off[...,3])]=[255,220,0]
Image.fromarray(vis[120:330,300:460]).resize((480,630), Image.NEAREST).save(base+'collar_pants_fix/_work/view/maskviz2.png')
# difference alpha
print('hk vs off alpha diff', int(np.sum((hk[...,3]>20)!=(off[...,3]>20))))
