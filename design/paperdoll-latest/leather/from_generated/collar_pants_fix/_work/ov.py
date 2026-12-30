
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB')).astype(np.uint8)
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
v5=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v5.png').convert('RGBA'))

def edge(a):
    m=a>20
    e=np.zeros_like(m)
    e[1:-1,1:-1]=m[1:-1,1:-1] & ~(m[:-2,1:-1]&m[2:,1:-1]&m[1:-1,:-2]&m[1:-1,2:])
    return e

def overlay(part, box, path, scale=10):
    x0,y0,x1,y1=box
    im=src[y0:y1,x0:x1].copy()
    e=edge(part[...,3])[y0:y1,x0:x1]
    im[e]=(0,255,0)
    Image.fromarray(im).resize((im.shape[1]*scale, im.shape[0]*scale), Image.NEAREST).save(path)

overlay(v6,(314,138,372,170), base+'collar_pants_fix/_work/view/ov_v6_near.png', 12)
overlay(v5,(314,138,372,170), base+'collar_pants_fix/_work/view/ov_v5_near.png', 12)
overlay(v6,(388,136,444,176), base+'collar_pants_fix/_work/view/ov_v6_far.png', 10)
overlay(v5,(388,136,444,176), base+'collar_pants_fix/_work/view/ov_v5_far.png', 10)
print('ok')
