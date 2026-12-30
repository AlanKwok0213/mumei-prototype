
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
v5=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v5.png').convert('RGBA'))
c=v5.copy()
for y,x in [(159,429),(159,430),(159,431),(160,430),(160,431),(160,432),(161,430),(161,431),(161,433),(157,428),(158,429)]:
    c[y,x,3]=0
for y in range(144,150):
    c[y,394,3]=0
for y,x in [(154,322),(154,323),(155,321)]:
    c[y,x]=0

def comp(arr):
    bg=np.full(arr.shape[:2]+(3,), 235, np.uint8)
    a=arr[...,3:4].astype(np.float32)/255.0
    return (arr[...,:3].astype(np.float32)*a + bg*(1-a)).astype(np.uint8)

def save_pair(arr, box, path, scale=12):
    x0,y0,x1,y1=box
    cc=comp(arr)[y0:y1,x0:x1]
    s=src[y0:y1,x0:x1]
    gap=np.full((y1-y0, 2, 3), 180, np.uint8)
    both=np.concatenate([s, gap, cc], axis=1)
    Image.fromarray(both).resize((both.shape[1]*scale, both.shape[0]*scale), Image.NEAREST).save(path)
save_pair(c, (388,136,444,178), base+'collar_pants_fix/_work/view/tryD_far.png')
save_pair(c, (314,138,380,175), base+'collar_pants_fix/_work/view/tryD_near.png')
Image.fromarray(c).save(base+'collar_pants_fix/_work/jerkin_collar_v6try.png')
print('saved')
