
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
v5=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v5.png').convert('RGBA'))
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))

def comp(arr):
    bg=np.full(arr.shape[:2]+(3,), 235, np.uint8)
    a=arr[...,3:4].astype(np.float32)/255.0
    return (arr[...,:3].astype(np.float32)*a + bg*(1-a)).astype(np.uint8)

def row(imgs, box, path, scale=8):
    x0,y0,x1,y1=box
    parts=[]
    for im in imgs:
        parts.append(im[y0:y1,x0:x1])
        parts.append(np.full((y1-y0,3,3),190,np.uint8))
    both=np.concatenate(parts[:-1], axis=1)
    Image.fromarray(both).resize((both.shape[1]*scale, both.shape[0]*scale), Image.NEAREST).save(path)

row([src, comp(v5), comp(v6)], (312,132,380,180), base+'collar_pants_fix/_work/view/cmp_near_56.png', 8)
row([src, comp(v5), comp(v6)], (386,134,446,180), base+'collar_pants_fix/_work/view/cmp_far_56.png', 8)
print('ok')
