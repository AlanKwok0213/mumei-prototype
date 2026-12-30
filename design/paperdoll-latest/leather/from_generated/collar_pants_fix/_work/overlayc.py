
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
hk=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
off=np.array(Image.open(base+'parts/leather_jerkin_torso.png').convert('RGBA'))
def outline(a):
    a=a>40
    e=np.zeros_like(a)
    e[1:] |= a[1:]&~a[:-1]; e[:-1] |= a[:-1]&~a[1:]
    e[:,1:] |= a[:,1:]&~a[:,:-1]; e[:,:-1] |= a[:,:-1]&~a[:,1:]
    return e
vis=src.copy()
vis[outline(hk[...,3])]=[255,0,0]
vis[outline(off[...,3])]=[0,80,255]
y0,x0,y1,x1=136,312,175,380
c=vis[y0:y1,x0:x1]
Image.fromarray(c).resize((c.shape[1]*8,c.shape[0]*8), Image.NEAREST).save(base+'collar_pants_fix/_work/view/outline_near.png')
y0,x0,y1,x1=136,385,180,450
c=vis[y0:y1,x0:x1]
Image.fromarray(c).resize((c.shape[1]*8,c.shape[0]*8), Image.NEAREST).save(base+'collar_pants_fix/_work/view/outline_far.png')
